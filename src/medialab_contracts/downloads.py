"""One-tap downloads: the best release of a title without a list to pick from,
and what to do when the movie is in the library already."""

from enum import Enum

from pydantic import BaseModel, Field

from medialab_contracts.media import MediaType


class ExistingCopy(str, Enum):
    """What a download does about a copy of the same movie in the library. A
    copy that is only a cinema recording is always replaced."""

    ASK = "ask"
    """Refuse, so that the user can choose."""
    KEEP = "keep"
    REPLACE = "replace"
    """Delete the old copy once the new one is in the library."""


class ReleaseQuality(str, Enum):
    HOME = "home"
    """Anything but a recording from before the home release."""
    CAPTURE = "capture"
    """Only a cam, telesync, telecine or screener."""


class BestDownloadRequest(BaseModel):
    """Body of ``POST /download/best``."""

    media_type: MediaType
    tmdb_id: int
    title: str = Field(min_length=1)
    year: int | None = None
    season: int | None = None
    episode: int | None = None
    existing: ExistingCopy = ExistingCopy.ASK


class DownloadOffer(BaseModel):
    """The best release at a lower resolution than the preferred one."""

    release_name: str
    source_url: str
    resolution: str
    size_bytes: int
    seeders: int


class BestDownloadResult(BaseModel):
    """A started download, or an offer to answer, or neither when nothing was found."""

    resolution: str
    """The preferred resolution that was looked for."""
    job_id: str | None = None
    release_name: str | None = None
    offer: DownloadOffer | None = None
    not_out_yet: bool = False
    """A movie before its home release: nothing was looked for, since whatever is
    found by then is a cinema recording or a fake."""
    waits_for_admin: bool = False
    """Over a limit for a general user, so an admin was asked."""
