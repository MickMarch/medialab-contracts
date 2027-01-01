"""The notification centre: what changed about followed titles and what finished
downloading. Kept by the orchestrator, beside the messages sent to Discord."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from medialab_contracts.media import MediaType


class NotificationKind(str, Enum):
    DATE = "date"
    """A first release date."""
    MOVED = "moved"
    IN_CINEMAS = "in_cinemas"
    OUT_AT_HOME = "out_at_home"
    ANNOUNCED = "announced"
    """A season without a date."""
    SEASON_STARTS = "season_starts"
    CANCELLED = "cancelled"
    ENDED = "ended"
    READY = "ready"
    """A finished download."""


class NotificationPart(BaseModel):
    """One episode of a notification about several."""

    id: int
    episode: int
    created_at: datetime
    is_new: bool = False


class Notification(BaseModel):
    id: int
    """Of the newest part where there are several."""
    kind: NotificationKind
    media_type: MediaType
    tmdb_id: int | None = None
    title: str
    text: str
    poster_path: str | None = None
    created_at: datetime
    is_new: bool = False
    """Nobody has seen it on the page yet."""
    parts: list[NotificationPart] = []
    """The episodes of one season that came in together, newest first; empty for
    a notification about one thing."""


class NotificationsResponse(BaseModel):
    """Newest first."""

    notifications: list[Notification]


class NotificationCountResponse(BaseModel):
    new: int


class NotificationsSeenRequest(BaseModel):
    up_to: int = Field(ge=0)
    """The newest id that was shown; later ones stay new."""
