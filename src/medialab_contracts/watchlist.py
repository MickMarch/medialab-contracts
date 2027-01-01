"""The watchlist owned by the orchestrator: the shows and movies that are
downloaded automatically."""

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, field_validator, model_validator

from medialab_contracts.household import AddedBy
from medialab_contracts.media import MediaType
from medialab_contracts.numbering import NumberingMode

DEFAULT_FOLLOW_RESOLUTION = "1080p"
FIRST_SEASON = 1
"""Season 0 holds the specials."""
PICK_RESOLUTIONS: tuple[str, ...] = ("4K", DEFAULT_FOLLOW_RESOLUTION, "720p")
"""Resolutions an automatic pick can target, best first."""


class WatchlistKind(str, Enum):
    SAVED = "saved"
    FOLLOWING = "following"
    """Followed, a show or a movie; the level says whether it is downloaded too."""


class FollowLevel(str, Enum):
    DOWNLOAD = "download"
    """Download automatically."""
    UPDATES = "updates"
    """Only news about release dates. Stored as a paused follow."""

    @classmethod
    def of(cls, paused: bool) -> "FollowLevel":
        return cls.UPDATES if paused else cls.DOWNLOAD


class FollowStartMode(str, Enum):
    NEW_ONLY = "new_only"
    """Episodes airing on or after the follow date."""
    FROM = "from"
    """A season and episode onward, inclusive."""
    BEGINNING = "beginning"
    """Season 1 episode 1 onward."""
    SEASONS = "seasons"
    """The named seasons, whole."""


class FollowStart(BaseModel):
    mode: FollowStartMode
    season: int | None = None
    episode: int | None = None
    seasons: list[int] = []
    """The chosen seasons of a ``seasons`` start, in order; empty for any other."""

    @field_validator("seasons")
    @classmethod
    def _in_order(cls, seasons: list[int]) -> list[int]:
        if any(season < FIRST_SEASON for season in seasons):
            raise ValueError("Specials are never chosen; seasons count from 1.")
        return sorted(set(seasons))

    @model_validator(mode="after")
    def _validate_scope(self) -> "FollowStart":
        if (self.mode is FollowStartMode.SEASONS) != bool(self.seasons):
            raise ValueError("A 'seasons' start names its seasons, and no other start does.")
        if self.mode is FollowStartMode.FROM:
            if self.season is None or self.episode is None:
                raise ValueError("A 'from' start needs both season and episode.")
        elif self.season is not None or self.episode is not None:
            raise ValueError(f"A '{self.mode.value}' start must not set season or episode.")
        return self


class FollowOptions(BaseModel):
    """What a follow picks: resolution, episode numbering and audio preference."""

    start: FollowStart
    new_episodes: bool = True
    """Whether episodes that air from now on are added too. Without them the follow
    ends by itself once everything chosen is there."""
    resolution: str = DEFAULT_FOLLOW_RESOLUTION
    numbering: NumberingMode = NumberingMode.AUTO
    episode_group_id: str | None = None
    """The TMDB episode group; set exactly when ``numbering`` is ``group``."""
    prefer_multi_audio: bool = False
    """Rank dual or multi audio releases first; a preference, never a filter."""

    @model_validator(mode="after")
    def _wants_something(self) -> "FollowOptions":
        if self.start.mode is FollowStartMode.NEW_ONLY and not self.new_episodes:
            raise ValueError("A 'new_only' start without new episodes wants nothing.")
        return self

    @model_validator(mode="after")
    def _validate_group(self) -> "FollowOptions":
        if self.numbering is NumberingMode.GROUP:
            if not self.episode_group_id:
                raise ValueError("A 'group' numbering needs episode_group_id.")
        elif self.episode_group_id is not None:
            raise ValueError(f"A '{self.numbering.value}' numbering must not set a group.")
        return self


class FollowRequest(FollowOptions):
    """Body of ``PUT /watchlist/show/{tmdb_id}/follow``."""

    level: FollowLevel | None = None
    """``None`` keeps the level of a followed title; a new one downloads."""


class FollowState(FollowOptions):
    paused: bool = False
    followed_at: datetime
    last_checked_at: datetime | None = None
    last_submitted: str | None = None
    """The last episode code this follow submitted, e.g. ``S02E05``."""


class MovieQuality(str, Enum):
    HOME = "home"
    """Wait for the digital or disc version."""
    CAM_FIRST = "cam_first"
    """Take a cinema recording as soon as there is one, and replace it later."""


class MovieStage(str, Enum):
    """Where an automatically downloaded movie stands."""

    WAITING = "waiting"
    """Nothing to search for yet."""
    SEARCHING = "searching"
    DOWNLOADING = "downloading"
    HAS_CAM = "has_cam"
    """A cinema recording is in the library until the home release is out."""
    REPLACING = "replacing"
    """The home release is downloading; the cam goes once it is there."""
    STOPPED = "stopped"
    """Its download failed or was deleted; Retry searches again."""


class MovieAvailability(BaseModel):
    """When a movie can be had, from TMDB's release dates; the earliest in any
    region. ``None`` when TMDB has no such date."""

    cinema_date: date | None = None
    home_date: date | None = None
    """Digital or on disc."""
    is_cancelled: bool = False


class MovieReleaseState(MovieAvailability):
    """``GET /watchlist/movie/{tmdb_id}/release``: which buttons fit a movie."""

    in_cinemas: bool = False
    """Out in cinemas and not yet at home."""
    out_at_home: bool = False
    """Also true for an older film without a listed home release."""


class MovieFollowOptions(BaseModel):
    quality: MovieQuality = MovieQuality.HOME
    resolution: str = DEFAULT_FOLLOW_RESOLUTION


class MovieFollowRequest(MovieFollowOptions):
    """Body of ``PUT /watchlist/movie/{tmdb_id}/follow``."""

    level: FollowLevel | None = None
    """``None`` keeps the level of a followed title; a new one downloads."""

    @field_validator("resolution")
    @classmethod
    def _can_be_picked(cls, value: str) -> str:
        if value not in PICK_RESOLUTIONS:
            raise ValueError(f"resolution must be one of {', '.join(PICK_RESOLUTIONS)}")
        return value


class MovieFollowState(MovieFollowOptions):
    paused: bool = False
    followed_at: datetime
    last_checked_at: datetime | None = None
    stage: MovieStage = MovieStage.WAITING
    availability: MovieAvailability = MovieAvailability()
    """As of the last check."""
    release: MovieReleaseState | None = None
    """As of the last daily reading of the dates, which also covers updates only."""


class WatchlistAddRequest(BaseModel):
    """Body of ``PUT /watchlist/{media_type}/{tmdb_id}``; stored so listing never calls TMDB."""

    title: str
    year: str | None = None
    poster_path: str | None = None
    overview: str = ""


class WatchlistItem(BaseModel):
    tmdb_id: int
    media_type: MediaType
    kind: WatchlistKind = WatchlistKind.SAVED
    title: str
    year: str | None = None
    poster_path: str | None = None
    overview: str = ""
    added_at: datetime
    in_library: bool = False
    follow: FollowState | None = None
    """Set for a followed show."""
    movie: MovieFollowState | None = None
    """Set for a followed movie."""
    added_by: AddedBy | None = None
    """``None`` for what was there before people had names."""
    waits_for_admin: bool = False
    """The rest is over a limit."""


class WatchlistResponse(BaseModel):
    items: list[WatchlistItem]


class SubmissionState(str, Enum):
    SUBMITTED = "submitted"
    IGNORED = "ignored"


class SeasonFollowMode(str, Enum):
    """How the follow poll treats one season of a followed show. See
    ``docs/specs/follow-season-packs.md``."""

    PACK = "pack"
    """Search the season pack with the standard pack profile."""
    PACK_NOT_FOUND = "pack_not_found"
    """The pack search found nothing; the season waits for the user's decision."""
    PACK_RETRY_TIMEOUT = "pack_retry_timeout"
    """One more pack attempt with the long search timeout."""
    PACK_RETRY_SEEDERS = "pack_retry_seeders"
    """One more pack attempt with the low seeder floor."""
    EPISODES = "episodes"
    """Episode by episode, as for a season still airing."""


class SeasonFollowState(BaseModel):
    season: int
    mode: SeasonFollowMode
    attempts: int = 0
    """Pack searches tried so far."""
    last_tried_at: datetime | None = None
    job_id: str | None = None
    """The pack job once one was submitted."""


class SeasonDecisionRequest(BaseModel):
    """Body of ``POST /watchlist/show/{tmdb_id}/seasons/{season}/decision``."""

    mode: SeasonFollowMode

    @field_validator("mode")
    @classmethod
    def _choosable(cls, mode: SeasonFollowMode) -> SeasonFollowMode:
        if mode is SeasonFollowMode.PACK_NOT_FOUND:
            raise ValueError("pack_not_found is set by the poll, not chosen.")
        return mode


class ReleaseKind(str, Enum):
    CINEMA = "cinema"
    HOME = "home"
    EPISODE = "episode"
    SEASON_START = "season_start"


class FollowedTitle(BaseModel):
    tmdb_id: int
    media_type: MediaType
    title: str
    year: str | None = None
    poster_path: str | None = None
    level: FollowLevel = FollowLevel.DOWNLOAD
    in_cinemas: bool = False
    """A movie out in cinemas and not yet at home."""
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""
    added_by: AddedBy | None = None


class UpcomingRelease(FollowedTitle):
    kind: ReleaseKind
    day: date
    season: int | None = None
    episode: int | None = None

    @model_validator(mode="after")
    def _validate_scope(self) -> "UpcomingRelease":
        needs_season = self.kind in (ReleaseKind.EPISODE, ReleaseKind.SEASON_START)
        if needs_season != (self.season is not None):
            raise ValueError("season is set for a show's release, and only then")
        if (self.kind is ReleaseKind.EPISODE) != (self.episode is not None):
            raise ValueError("episode is set for an episode, and only then")
        return self


class TitleEnding(str, Enum):
    CANCELLED = "cancelled"
    ENDED = "ended"


class EndedTitle(FollowedTitle):
    ending: TitleEnding


class MovieInCinemas(FollowedTitle):
    home_date: date | None = None
    """When it is out at home; ``None`` without a date yet."""


class UndatedTitle(FollowedTitle):
    """Nothing about a movie means that it has no release date."""

    is_read: bool = False
    """False until its dates were read; the rest is unknown then."""
    awaited_season: int | None = None
    """The season that is announced without a date."""
    is_rest_of_season: bool = False
    """Part of ``awaited_season`` was out already."""
    last_episode_on: date | None = None
    """When a show had its latest episode."""


class UpcomingResponse(BaseModel):
    """``GET /watchlist/upcoming``: the dates ahead of everything followed."""

    releases: list[UpcomingRelease]
    """Soonest first."""
    in_cinemas: list[MovieInCinemas] = []
    """Playing now; the next one at home first. One with a home date is in ``releases`` too."""
    undated: list[UndatedTitle]
    """Followed, not in cinemas and with no date ahead; an announced season
    first, then by title."""
    ended: list[EndedTitle] = []
    """Cancelled titles, then the shows that have ended; each by title."""
    read_at: datetime | None = None
    """When the dates were last read; ``None`` before the first reading."""
