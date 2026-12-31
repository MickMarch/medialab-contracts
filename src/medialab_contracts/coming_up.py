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
    DONE_WITH = "done_with"
    """Somebody is done with a title in the library."""
    NEW_PERSON = "new_person"
    """Somebody signed in and waits to be let in."""


class AttentionAction(str, Enum):
    """What can be done about an item. Posted to ``/attention/{id}/{action}``,
    except those in ``ATTENTION_CHOICES``."""

    TRY_ANOTHER = "try_another"
    """The best copy that did not fail before takes the place of this one."""
    TRY_AGAIN = "try_again"
    CHOOSE_VERSION = "choose_version"
    GIVE_UP = "give_up"
    ASK_ADMIN = "ask_admin"
    ADD_REST = "add_rest"
    LEAVE = "leave"
    ALLOW = "allow"
    """As ``ADD_REST``, while nothing of it was added yet."""
    DECLINE = "decline"
    SEARCH_LONGER = "search_longer"
    FEWER_SEEDERS = "fewer_seeders"
    SEARCH_AGAIN = "search_again"
    BY_EPISODE = "by_episode"
    DELETE = "delete"
    KEEP = "keep"
    APPROVE = "approve"
    APPROVE_ADMIN = "approve_admin"
    REFUSE = "refuse"
    RIGHT_SHOW = "right_show"
    """What was held after the download goes into the library after all."""
    WRONG_SHOW = "wrong_show"
    """It is deleted and never picked again, and another copy is looked for."""
    KEEP_WAITING = "keep_waiting"
    """A download that nobody shares goes on, and is asked about again later."""


ATTENTION_CHOICES = frozenset({AttentionAction.CHOOSE_VERSION, AttentionAction.DELETE})
"""These first show something to choose from or to confirm, with the addresses that
are there for it, and the item goes once that is done."""

_ATTENTION_LABELS = {
    AttentionAction.TRY_ANOTHER: "Try another copy",
    AttentionAction.TRY_AGAIN: "Try again",
    AttentionAction.CHOOSE_VERSION: "Choose a version",
    AttentionAction.GIVE_UP: "Give up",
    AttentionAction.ADD_REST: "Add the rest",
    AttentionAction.LEAVE: "Leave it at this",
    AttentionAction.ALLOW: "Add it",
    AttentionAction.DECLINE: "Do not add it",
    AttentionAction.SEARCH_LONGER: "Search longer",
    AttentionAction.FEWER_SEEDERS: "Accept fewer seeders",
    AttentionAction.SEARCH_AGAIN: "Search again",
    AttentionAction.BY_EPISODE: "Episode by episode",
    AttentionAction.DELETE: "Delete",
    AttentionAction.KEEP: "Keep",
    AttentionAction.APPROVE: "Approve",
    AttentionAction.APPROVE_ADMIN: "Approve as admin",
    AttentionAction.REFUSE: "Refuse",
    AttentionAction.RIGHT_SHOW: "It's the right one",
    AttentionAction.WRONG_SHOW: "Wrong show",
    AttentionAction.KEEP_WAITING: "Keep waiting",
}


def attention_label(action: AttentionAction, admin: str | None = None) -> str:
    """The text of its button. ``admin`` is who to ask, when there is only one."""
    if action is AttentionAction.ASK_ADMIN:
        return f"Ask {admin or 'an admin'}"
    return _ATTENTION_LABELS[action]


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
    MAY_BE_WRONG = "MAY_BE_WRONG"
    """It was downloaded, but its sound or length does not fit the show."""
    NOBODY_SHARES = "NOBODY_SHARES"
    """Nobody has the parts of it that are missing."""
    OTHER = "OTHER"


class AttentionItem(BaseModel):
    id: str = ""
    """The same for as long as the matter is open."""
    kind: AttentionKind
    text: str = ""
    """What is the matter, in full, for the person who asks."""
    actions: list[AttentionAction] = []
    """What this person can do about it, best first. Empty while an admin is on it."""
    admin: str | None = None
    """The admin to ask, when there is only one."""
    media_type: MediaType | None = None
    """``None`` for a new person."""
    tmdb_id: int = 0
    title: str
    """The name of a new person."""
    year: str | None = None
    season: int | None = None
    episode: int | None = None
    job_id: str | None = None
    """Set for a stuck download."""
    cause: AttentionCause | None = None
    """Set for a stuck download."""
    added_by: AddedBy | None = None
    """Who added it, who is done with it, or the new person."""
    item_id: str | None = None
    """The library title that somebody is done with."""
    limit: LimitReason | None = None
    """Set for a download over a limit."""
    size_bytes: int | None = None
    """How large the download over the limit is, or the title somebody is done with."""
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""


class AttentionResponse(BaseModel):
    """``GET /attention``: what this person can do something about, or waits for."""

    items: list[AttentionItem]


class AttentionResult(BaseModel):
    """What came of an action, in words."""

    text: str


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
    country: str | None = None
    """Set for a show that shares its name with another: "UK"."""


class ComingUpResponse(BaseModel):
    """``GET /coming-up``. A title is in the first list that applies, from
    ``downloading`` on; what needs attention is listed besides."""

    attention: list[AttentionItem] = []
    """For a general user only their own downloads."""
    people_waiting: list[HouseholdPerson] = []
    """Not filled anymore: new people are in ``attention``."""
    downloading: list[ComingUpCard] = []
    waiting: list[ComingUpCard] = []
    ready: list[ComingUpCard] = []
    """What arrived in the last days, newest first."""
    out_now: list[FollowedTitle] = []
    """Movies that are out at home and that no copy is looked for."""
    not_out: UpcomingResponse
