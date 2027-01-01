"""The library page: every title Jellyfin holds, the files behind one, and
what deleting a title, a season or an episode would remove. medialab-jellyfin
lists them; the orchestrator plans and deletes."""

from datetime import datetime
from enum import Enum
from typing import Annotated, Self

from pydantic import BaseModel, Field, StringConstraints, model_validator

from medialab_contracts.media import MediaType

LIBRARY_ITEM_ID_PATTERN = r"^[0-9a-f]{32}$"
"""Jellyfin item ids. Anything else is refused, since the id goes into a URL."""

LibraryItemId = Annotated[str, StringConstraints(pattern=LIBRARY_ITEM_ID_PATTERN)]


class LibraryTitle(BaseModel):
    item_id: str
    media_type: MediaType
    title: str
    year: int | None = None
    tmdb_id: int | None = None
    """None when Jellyfin has not matched the title."""
    path: str
    """As Jellyfin sees it, which is a host path, not a container one."""
    paths: list[str] = []
    """Every version of a movie, ``path`` among them; just the folder for a show."""
    size_bytes: int = 0
    resolution: str | None = None
    """For a show, the most common one among its episodes."""
    added_at: datetime | None = None
    has_poster: bool = False
    episode_count: int | None = None
    # The rest is filled only when asked for with ``details=true``.
    genres: list[str] = []
    people: list[str] = []
    """Actors, directors and creators, as Jellyfin names them."""
    rating: float | None = None
    """TMDB's, from 0 to 10."""
    runtime_minutes: int | None = None
    """Of a movie."""
    is_ended: bool | None = None
    """Whether a show is over; None when unknown, and for a movie."""
    is_watched: bool | None = None
    """By anyone; a show when one person saw all of it."""


class LibraryTitlesResponse(BaseModel):
    titles: list[LibraryTitle]
    outdated_since: datetime | None = None
    """When this was read, if Jellyfin did not answer since."""


class LibraryFile(BaseModel):
    path: str
    size_bytes: int = 0
    resolution: str | None = None
    season: int | None = None
    episode: int | None = None
    episode_end: int | None = None
    """The last episode of a file that holds more than one."""


class LibraryFilesResponse(BaseModel):
    title: LibraryTitle
    files: list[LibraryFile]


class LibraryListingResponse(BaseModel):
    """Every title with its files, for work on the whole library."""

    titles: list[LibraryFilesResponse]


class LibrarySelection(BaseModel):
    """A whole title, one season of a show, one episode, or one file: a movie
    or an episode can be there in several versions."""

    item_id: LibraryItemId
    season: int | None = Field(default=None, ge=0)
    episode: int | None = Field(default=None, ge=0)
    path: str | None = None
    """One of the title's ``LibraryFile`` paths, matched against them exactly."""

    @model_validator(mode="after")
    def _episode_needs_season(self) -> Self:
        if self.episode is not None and self.season is None:
            raise ValueError("an episode needs its season")
        return self


class LibraryDeleteRequest(LibrarySelection):
    fingerprint: str
    """From the plan the user confirmed; a changed plan is refused."""
    stop_following: bool = False


class LibraryDeletionPlan(LibrarySelection):
    title: str
    media_type: MediaType
    tmdb_id: int | None = None
    files: list[str] = []
    """Every file that would go, relative to the media type's folder."""
    size_bytes: int = 0
    torrent: bool = False
    following: bool = False
    """The show is on Auto-download."""
    refused: str | None = None
    fingerprint: str = ""


LIBRARY_PLANS_MAX = 50
"""How many titles can be planned, and so deleted, together."""


class LibraryPlansRequest(BaseModel):
    """Whole titles, to be deleted together."""

    item_ids: list[LibraryItemId] = Field(min_length=1, max_length=LIBRARY_PLANS_MAX)


class LibraryPlansResponse(BaseModel):
    plans: list[LibraryDeletionPlan]
    """By ``item_id``: a title Jellyfin no longer has is left out. One that cannot
    be deleted says why in ``refused``."""


class LibraryDeleteResult(BaseModel):
    title: str
    files_removed: int
    bytes_freed: int


class PlayState(BaseModel):
    """What one Jellyfin user did with a movie, an episode or a show. A rename
    can give a title a new item id, so this is saved before one and put back
    after it."""

    user_id: LibraryItemId
    season: int | None = None
    episode: int | None = None
    """Both None for the title itself."""
    played: bool = False
    play_count: int = 0
    position_ticks: int = 0
    last_played_at: datetime | None = None
    favorite: bool = False


class PlayStatesResponse(BaseModel):
    playing: bool
    """Someone is watching the title now."""
    states: list[PlayState]
    """Only those that hold something."""


class PlayStatesRestoreRequest(BaseModel):
    states: list[PlayState]


class PlayStatesRestoreResult(BaseModel):
    unchanged: int = 0
    """Still there, or changed by the user since."""
    restored: int = 0
    missing: list[PlayState] = []
    """Could not be put back: the user or the episode is not there."""


class TidyMove(BaseModel):
    """A file or folder, relative to the media type's folder."""

    old: str
    new: str


class TidyTitle(BaseModel):
    """What renaming one title to Jellyfin's documented layout would do."""

    item_ids: list[LibraryItemId]
    """More than one when copies of a movie are joined as versions of it."""
    media_type: MediaType
    title: str
    year: int | None = None
    tmdb_id: int | None = None
    old_folders: list[str] = []
    new_folder: str = ""
    moves: list[TidyMove] = []
    notes: list[str] = []
    """What stays as it is within the title, and why."""
    left_alone: str | None = None
    """Why nothing of it can be renamed."""
    fingerprint: str = ""


class TidyPreview(BaseModel):
    titles: list[TidyTitle]
    """Those that would change, and those left alone."""
    tidy_count: int = 0
    """Titles that already have the right names."""


class TidyRunRequest(BaseModel):
    fingerprints: list[str] = Field(min_length=1)
    """Of the previewed titles to rename; one that changed since is refused."""


class TidyState(str, Enum):
    WAITING = "waiting"
    MOVING = "moving"
    CHECKING = "checking"
    """Renamed; Jellyfin has yet to list it under its new name."""
    DONE = "done"
    SKIPPED = "skipped"
    UNDONE = "undone"


class TidyProgress(BaseModel):
    title: TidyTitle
    state: TidyState
    detail: str = ""


class TidyRun(BaseModel):
    id: int
    started_at: datetime
    running: bool
    """False with titles left over means it stopped, and can be continued."""
    undoing: bool = False
    stopped: str = ""
    """Why it stopped early."""
    titles: list[TidyProgress]


class TidyRunResponse(BaseModel):
    run: TidyRun | None = None
    """The last one."""


class LeftoverKind(str, Enum):
    FOLDER = "folder"
    """A title's folder without a video."""
    TEXT = "text"
    SAMPLE = "sample"
    PROGRAM = "program"
    DOWNLOAD = "download"
    """Still in the staging folder, with no job that needs it."""
    TORRENT = "torrent"
    """Listed by qBittorrent, with no job that needs it."""


class Leftover(BaseModel):
    kind: LeftoverKind
    name: str
    reason: str
    """Why it is one, and what is not certain about it."""
    files: list[str] = []
    """What would go, relative to the media folder."""
    size_bytes: int = 0
    suggested: bool = False
    """Safe to remove as far as medialab can tell."""
    fingerprint: str


class LeftoversResponse(BaseModel):
    leftovers: list[Leftover]


class LeftoversRemoveRequest(BaseModel):
    fingerprints: list[str] = Field(min_length=1)
    """Of the listed leftovers to remove; one that changed since is kept."""


class LeftoversRemoveResult(BaseModel):
    removed: int
    bytes_freed: int
    problems: list[str] = []
    """What was kept after all, and why."""
