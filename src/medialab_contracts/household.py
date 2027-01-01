"""Who uses medialab and what they may do. See "Part 3" in ``docs/specs/household.md``.

People sign in with a Jellyfin account and are let in by an admin. The gateway
decides what a person may do; every call says who it is for in ``PERSON_HEADER``.
"""

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, SecretStr, StringConstraints, field_serializer

ACCOUNT_ID_PATTERN = r"^[0-9a-f]{32}$"
"""A Jellyfin user id, which is also the id of the person."""
ACCOUNT_NAME_MAX_LENGTH = 200
PASSWORD_MAX_LENGTH = 1000
PERSON_NAME_MAX_LENGTH = 40
PICTURE_MAX_BYTES = 10 * 1024 * 1024

EMERGENCY_CALLER = "emergency"
"""``PERSON_HEADER`` of someone who signed in with the emergency key: an admin
without a name."""
DISCORD_CALLER_PREFIX = "discord:"
"""``PERSON_HEADER`` of someone who writes to the bot, before their Discord id."""

PersonName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=PERSON_NAME_MAX_LENGTH,
        # One line: a name appears within messages to others.
        pattern=r"^[^\p{Cc}\p{Zl}\p{Zp}]*$",
    ),
]


class Role(str, Enum):
    GENERAL = "general"
    ADMIN = "admin"


class PersonState(str, Enum):
    WAITING = "waiting"
    """Signed in with a right password, and not let in yet."""
    APPROVED = "approved"


class AccessCode(str, Enum):
    """Why the gateway refuses a person. Each is the ``code`` of an error."""

    SIGNED_OUT = "SIGNED_OUT"
    """Not signed in anymore: removed, disabled in Jellyfin, or never let in."""
    ADMIN_ONLY = "ADMIN_ONLY"
    NOT_YOURS = "NOT_YOURS"
    """Somebody else added the title."""
    SIGN_IN_REFUSED = "SIGN_IN_REFUSED"
    """Wrong name, wrong password or a disabled account: never says which."""
    TOO_MANY_TRIES = "TOO_MANY_TRIES"


class AddedBy(BaseModel):
    """Who added a title or a download."""

    id: str
    name: str
    picture_tag: str | None = None


class HouseholdPerson(BaseModel):
    id: str
    name: str
    """As shown; the account name until another is entered."""
    account_name: str
    """What they type to sign in."""
    role: Role
    state: PersonState
    is_enabled: bool = True
    """Whether Jellyfin still has the account and lets it in."""
    discord_user_id: str | None = None
    picture_tag: str | None = None
    """Changes with the picture; ``None`` without one."""
    last_seen_at: datetime | None = None


class HouseholdResponse(BaseModel):
    """Approved people first, then those waiting."""

    people: list[HouseholdPerson]


class SignInRequest(BaseModel):
    """A Jellyfin name and password. The password shows in no log or error."""

    account_name: str = Field(min_length=1, max_length=ACCOUNT_NAME_MAX_LENGTH)
    password: SecretStr = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)
    """Never empty: an account without a password could be used by anyone."""
    address: str = ""
    """Where the person signs in from, to limit how often they may try."""

    @field_serializer("password", when_used="json")
    def _send_password(self, password: SecretStr) -> str:
        return password.get_secret_value()


class SignInResult(BaseModel):
    state: PersonState
    session: str | None = None
    """``PERSON_HEADER`` of this person from now on; ``None`` while they wait."""
    admins: list[str] = []
    """Who can let a waiting person in."""


class Caller(BaseModel):
    """``GET /household/me``: who a call is for."""

    person: HouseholdPerson | None = None
    """``None`` for the emergency key and for a Discord person without an account."""
    name: str | None = None
    role: Role


class ApproveRequest(BaseModel):
    role: Role = Role.GENERAL


class PersonUpdate(BaseModel):
    """Only what is given changes. A person changes their own name; the rest takes an admin."""

    name: PersonName | None = None
    role: Role | None = None
    discord_user_id: str | None = None
    """An empty text disconnects."""


class JellyfinAccount(BaseModel):
    id: str = Field(pattern=ACCOUNT_ID_PATTERN)
    name: str
    is_enabled: bool = True
    picture_tag: str | None = None


class JellyfinAccountsResponse(BaseModel):
    accounts: list[JellyfinAccount]


class QuickAddResult(BaseModel):
    """That something was added with one tap."""

    can_undo: bool = False
    """It was not there before, so whoever asked can take it back for a minute."""


class CancelResult(BaseModel):
    """What stopped when a title that is not ready yet was cancelled."""

    is_removed: bool = False
    """It was on the list."""
    downloads: int = 0
