"""Names offered while someone is still typing in a search box."""

from enum import Enum

from pydantic import BaseModel

from medialab_contracts.media import MediaType

SUGGEST_QUERY_MIN_LENGTH = 3
SUGGEST_QUERY_MAX_LENGTH = 100
SUGGESTIONS_MAX = 7


class SuggestKind(str, Enum):
    """What to look for."""

    TITLES = "titles"
    MOVIES = "movies"
    SHOWS = "shows"
    PEOPLE = "people"


class Suggestion(BaseModel):
    media_type: MediaType | None = None
    """``None`` for a person."""
    tmdb_id: int
    name: str
    year: str | None = None
    image_path: str | None = None
    """TMDB path of the poster, or of the photo of a person."""
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""


class SuggestionsResponse(BaseModel):
    """Best match first, at most ``SUGGESTIONS_MAX``."""

    suggestions: list[Suggestion]
