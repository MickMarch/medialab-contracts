"""Who may use the Discord bot.

The bot reports everyone who writes to it privately; a person with access to the
web UI approves them. Everyone else gets nothing from the bot but a brush-off.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

BOT_NAME_MAX_LENGTH = 100


class BotPersonState(str, Enum):
    WAITING = "waiting"
    """Wrote to the bot and is not approved."""
    APPROVED = "approved"


class BotPersonSeenRequest(BaseModel):
    """Body of ``PUT /bot/people/{discord_user_id}``: the names Discord shows."""

    username: str = Field(min_length=1, max_length=BOT_NAME_MAX_LENGTH)
    """Unique on Discord, unlike the display name, which anyone can copy."""
    display_name: str = Field(min_length=1, max_length=BOT_NAME_MAX_LENGTH)


class BotPerson(BaseModel):
    discord_user_id: str
    """As text: it is larger than a JavaScript number holds."""
    username: str
    display_name: str
    state: BotPersonState
    last_seen_at: datetime | None = None
    """When they last wrote to the bot; ``None`` until they do."""
    messages_on: bool | None = None
    """Whether they are told when new media is ready; ``None`` from a gateway
    that does not say."""


class BotPeopleResponse(BaseModel):
    """Approved people first, then those waiting, newest first."""

    people: list[BotPerson]
