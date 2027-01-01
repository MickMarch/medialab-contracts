"""Messages that tell a person new media is ready, and how each one was delivered.

The orchestrator words and tracks every message; the bot sends the waiting ones
and reports what Discord said. A message stays ``waiting`` until Discord accepts
or finally refuses it, so nothing is lost to a dropped connection.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, model_validator


class NoticeDetail(str, Enum):
    """How much a message gives away."""

    OFF = "off"
    DISCREET = "discreet"
    """Says that something is ready, never what."""
    FULL = "full"
    """Names the title, season and episode."""


class NoticeState(str, Enum):
    WAITING = "waiting"
    """Not yet confirmed by Discord; sent again on every poll."""
    SENT = "sent"
    FAILED = "failed"
    """Refused for good, such as a person who blocks private messages."""


class NoticeOutcome(str, Enum):
    """What came of one attempt to send a message."""

    SENT = "sent"
    FAILED = "failed"
    RETRY = "retry"
    """A disconnect, rate limit or outage: the message keeps waiting."""


class NoticeWarning(str, Enum):
    """Why messages need a look."""

    FAILED = "failed"
    OVERDUE = "overdue"
    """A message has waited too long."""
    BOT_SILENT = "bot_silent"
    """People are signed up but the bot has stopped asking for messages."""


class PendingNotice(BaseModel):
    id: int
    recipient_id: str
    """The Discord user id, as text: it is larger than a JavaScript number holds."""
    content: str
    nonce: str
    """The same on every attempt, so Discord drops a quick repeat."""
    show_menu: bool = False
    """The bot's menu goes with it, as in the first message to a new person."""
    show_attention: bool = False
    """A button goes with it that shows what needs this person."""
    replaces: str | None = None
    """The Discord message that says less than this one; deleted once this is sent."""


class PendingNoticesResponse(BaseModel):
    notices: list[PendingNotice]


class NoticeResult(BaseModel):
    id: int
    outcome: NoticeOutcome
    message_id: str | None = None
    error: str = ""

    @model_validator(mode="after")
    def _explain_a_problem(self) -> "NoticeResult":
        if self.outcome is not NoticeOutcome.SENT and not self.error:
            raise ValueError("A message that was not sent needs an error.")
        return self


class NoticeResultsRequest(BaseModel):
    """Body of ``POST /notices/results``."""

    results: list[NoticeResult]


class NoticeView(BaseModel):
    """One message in the history."""

    id: int
    recipient_id: str
    content: str
    state: NoticeState
    created_at: datetime
    sent_at: datetime | None = None
    attempts: int = 0
    last_error: str = ""


class NoticesResponse(BaseModel):
    """The message history, newest first, and whether anything needs a look."""

    detail: NoticeDetail
    recipients: int
    notices: list[NoticeView]
    warnings: list[NoticeWarning]
