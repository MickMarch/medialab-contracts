"""Title detail with credits, person pages and people search: built by
torrent-downloader from TMDB, annotated and paged by the orchestrator, rendered
by the web UI. Spec: docs/specs/title-and-person-pages.md in the workspace."""

from enum import Enum

from pydantic import BaseModel

from medialab_contracts.discover import TMDB_IMAGE_BASE_URL
from medialab_contracts.media import MediaType
from medialab_contracts.watchlist import FollowLevel, WatchlistKind

PEOPLE_PAGE_SIZES: tuple[int, ...] = (10, 20, 50)
"""Credits per page a person page offers."""
DEFAULT_CREDITS_PAGE_SIZE: int = PEOPLE_PAGE_SIZES[0]


class ImageSize(str, Enum):
    """TMDB image widths for people and title pages; posters use ``PosterSize``."""

    PROFILE = "w185"
    PROFILE_LARGE = "h632"
    BACKDROP = "w1280"


def image_url(path: str | None, size: ImageSize) -> str | None:
    """Full TMDB image URL for ``path`` (which starts with ``/``), or None."""
    if not path:
        return None
    return f"{TMDB_IMAGE_BASE_URL}/{size.value}{path}"


class CreditSort(str, Enum):
    """``popular``: TMDB popularity, highest first. ``newest``: year, latest first,
    undated (unreleased) titles at the top."""

    POPULAR = "popular"
    NEWEST = "newest"


class CreditKind(str, Enum):
    """Which of a person's credits to list: every title, movies only or shows only."""

    ALL = "all"
    MOVIE = "movie"
    SHOW = "show"


class CastMember(BaseModel):
    person_id: int
    name: str
    character: str = ""
    """A show's roles are joined with " / "."""
    profile_path: str | None = None
    order: int = 0
    episode_count: int | None = None


class CrewMember(BaseModel):
    person_id: int
    name: str
    job: str
    """A show's jobs are joined with " / "."""
    department: str = ""
    profile_path: str | None = None


class TitleDetail(BaseModel):
    media_type: MediaType
    tmdb_id: int
    imdb_id: str | None = None
    """None when TMDB has none, or from a service that does not send it yet."""
    title: str
    year: str | None = None
    tagline: str = ""
    overview: str = ""
    genres: list[str] = []
    runtime_minutes: int | None = None
    status: str = ""
    vote_average: float = 0.0
    certification: str = ""
    poster_path: str | None = None
    backdrop_path: str | None = None
    original_language: str = ""
    production_companies: list[str] = []
    networks: list[str] = []
    seasons: int | None = None
    episodes: int | None = None
    budget: int = 0
    revenue: int = 0
    key_crew: list[CrewMember] = []
    cast: list[CastMember] = []
    """Billing order."""
    crew: list[CrewMember] = []
    on_watchlist: bool = False
    watchlist_kind: WatchlistKind | None = None
    follow_level: FollowLevel | None = None
    """Set when the title is followed."""
    in_library: bool = False
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""


class PersonCredit(BaseModel):
    """One title a person worked on; cast and crew parts on it are merged."""

    media_type: MediaType
    tmdb_id: int
    title: str
    year: str | None = None
    poster_path: str | None = None
    overview: str = ""
    vote_average: float = 0.0
    popularity: float = 0.0
    roles: str = ""
    guest: bool = False
    """A TV acting credit of a few episodes and nothing else; sorted last by popularity."""
    on_watchlist: bool = False
    watchlist_kind: WatchlistKind | None = None
    follow_level: FollowLevel | None = None
    """Set when the title is followed."""
    in_library: bool = False
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""


class PersonSummary(BaseModel):
    """Who a person is; shared by the full detail and a page of credits."""

    person_id: int
    name: str
    profile_path: str | None = None
    biography: str = ""
    birthday: str | None = None
    deathday: str | None = None
    place_of_birth: str | None = None
    known_for_department: str = ""


class PersonDetail(PersonSummary):
    credits: list[PersonCredit] = []
    """Every credit, unpaged and unsorted."""


class PersonCreditsPage(PersonSummary):
    """A person and one page of their filtered, sorted credits."""

    credits: list[PersonCredit] = []
    total: int
    page: int
    page_size: int
    sort: CreditSort
    kind: CreditKind


class PersonHit(BaseModel):
    person_id: int
    name: str
    profile_path: str | None = None
    known_for_department: str = ""
    known_for: list[str] = []


class PeopleSearchResponse(BaseModel):
    results: list[PersonHit]
    page: int
    total_pages: int
    total_results: int
