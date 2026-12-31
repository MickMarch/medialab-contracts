"""Shared transfer DTOs owned by torrent-downloader, consumed by the bot and
the orchestrator."""

from pydantic import BaseModel

from medialab_contracts.media import MediaType


class TransferInfo(BaseModel):
    """Runtime state snapshot for a single torrent."""

    name: str
    size: int
    progress: float
    hash: str
    state: str
    download_speed: int
    upload_speed: int
    eta_seconds: int
    save_path: str
    content_path: str = ""
    """Absolute host path of the torrent's root file or folder, as qBittorrent
    reports it. Its basename is the on-disk name the orchestrator renames from;
    the display ``name`` is not reliable for that. Empty when unknown."""
    seeders: int | None = None
    """How many have a whole copy, as the trackers or the connected people say."""
    availability: float | None = None
    """Copies that the connected people and this download have between them; below 1
    a part is missing."""
    idle_seconds: int | None = None
    """How long ago data last came or went, or it was added."""


class TransferHashInfo(BaseModel):
    """Cached metadata for a torrent, keyed by hash, looked up at completion."""

    media_type: MediaType
    host_path: str
    tmdb_id: int
