"""The Coming Up page: when everything that was added can be watched, one card per
title, and what needs somebody. See "Part 2" in ``docs/specs/household.md``."""

from enum import Enum

from pydantic import BaseModel

from medialab_contracts.household import AddedBy, HouseholdPerson
from medialab_contracts.media import MediaType
from medialab_contracts.progress import JobProgress
from medialab_contracts.watchlist import (
    FollowedTitle,
    FollowLevel,
    UpcomingRelease,
    UpcomingResponse,
)


class AttentionKind(str, Enum):
    STUCK_DOWNLOAD = "stuck_download"
    SEASON_NOT_FOUND = "season_not_found"
    """No download of the whole season exists; how to go on is a choice."""
    MOVIE_STOPPED = "movie_stopped"
    """The copy of a movie on the list failed or was deleted, and none is looked for."""
    OVER_LIMIT = "over_limit"
    """More than a general user may add; an admin decides about the rest."""


class LimitReason(str, Enum):
    """Which limit of a general user the next download would pass."""

    SIZE = "size"
    """What one request may take."""
    DISK = "disk"
    """What stays free on the disk."""


class OverLimitDecision(BaseModel):
    """What an admin decides about a download over a limit: the rest of a title,
    or the season or episode that was asked for by itself."""

    season: int | None = None
    episode: int | None = None
    is_allowed: bool


class AttentionCause(str, Enum):
    """Why a download is stuck."""

    TORRENT_GONE = "TORRENT_GONE"
    """It vanished with nothing placed; only another copy helps."""
    DOWNLOAD_ERROR = "DOWNLOAD_ERROR"
    RENAME = "RENAME"
    SCAN = "SCAN"
    OTHER = "OTHER"


class AttentionItem(BaseModel):
    kind: AttentionKind
    media_type: MediaType
    tmdb_id: int
    title: str
    year: str | None = None
    season: int | None = None
    episode: int | None = None
    job_id: str | None = None
    """Set for a stuck download."""
    cause: AttentionCause | None = None
    """Set for a stuck download."""
    added_by: AddedBy | None = None
    limit: LimitReason | None = None
    """Set for a download over a limit."""
    size_bytes: int | None = None
    """How large the download over the limit is."""


class PartState(str, Enum):
    DOWNLOADING = "downloading"
    FINISHING = "finishing"
    """Downloaded, on its way into the library."""
    WAITING = "waiting"
    READY = "ready"


class ComingUpPart(BaseModel):
    """One download of a title: a movie, an episode, or a season that came as one."""

    job_id: str
    season: int | None = None
    episode: int | None = None
    state: PartState
    progress: JobProgress | None = None


class ComingUpCard(BaseModel):
    media_type: MediaType
    tmdb_id: int
    """0 for a download that belongs to no known title."""
    title: str
    year: str | None = None
    poster_path: str | None = None
    level: FollowLevel | None = None
    """``None`` for a title that is not on the list."""
    in_cinemas: bool = False
    parts: list[ComingUpPart] = []
    """In episode order. Empty while the first copy is looked for."""
    looking_for: int = 0
    """How many more are wanted now, with no good copy found yet; 1 for a movie."""
    next_release: UpcomingRelease | None = None
    added_by: AddedBy | None = None
    is_delayed: bool = False
    """Something of it needs attention."""
    waits_for_admin: bool = False
    """The rest is over a limit."""


class ComingUpResponse(BaseModel):
    """``GET /coming-up``. A title is in the first list that applies, from
    ``downloading`` on; what needs attention is listed besides."""

    attention: list[AttentionItem] = []
    """Empty for a general user."""
    people_waiting: list[HouseholdPerson] = []
    """New people, for an admin."""
    downloading: list[ComingUpCard] = []
    waiting: list[ComingUpCard] = []
    ready: list[ComingUpCard] = []
    """What arrived in the last days, newest first."""
    out_now: list[FollowedTitle] = []
    """Movies that are out at home and that no copy is looked for."""
    not_out: UpcomingResponse
