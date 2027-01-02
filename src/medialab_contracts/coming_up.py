"""The Coming Up page: when everything that was added can be watched, one card per
title, and what needs somebody. See "Part 2" in ``docs/specs/household.md``."""

from collections import Counter
from collections.abc import Iterable
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, model_validator

from medialab_contracts.errors import MissReason
from medialab_contracts.household import AddedBy, HouseholdPerson
from medialab_contracts.media import MediaType
from medialab_contracts.progress import JobProgress
from medialab_contracts.shows import EpisodeKey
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

GROUP_ACTIONS = (
    AttentionAction.TRY_ANOTHER,
    AttentionAction.TRY_AGAIN,
    AttentionAction.KEEP_WAITING,
    AttentionAction.ASK_ADMIN,
    AttentionAction.GIVE_UP,
)
"""What can be done about everything in a group at once, in the order of its buttons."""
GROUP_ITEMS_MAX = 500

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


class StuckReason(str, Enum):
    """What the episodes of a title that need somebody have in common."""

    NOBODY_SHARES = "nobody_shares"
    STOPPED_PARTWAY = "stopped_partway"
    """Part of it arrived, and nobody shares the rest."""
    GONE = "gone"
    DOWNLOAD_ERROR = "download_error"
    NOT_STARTED = "not_started"
    NOT_PLACED = "not_placed"
    """Downloaded, but not in the library."""
    NOT_SCANNED = "not_scanned"
    """In the library, but Jellyfin did not hear about it."""
    MAY_BE_WRONG = "may_be_wrong"
    OVER_LIMIT = "over_limit"
    MOVIE_STOPPED = "movie_stopped"
    OTHER = "other"


STUCK_LABELS = {
    StuckReason.NOBODY_SHARES: "Nobody shares these",
    StuckReason.STOPPED_PARTWAY: "Stopped partway, the last sharer left",
    StuckReason.GONE: "The download is gone",
    StuckReason.DOWNLOAD_ERROR: "The copy stopped downloading",
    StuckReason.NOT_STARTED: "The download did not start",
    StuckReason.NOT_PLACED: "Downloaded, but not put in the library",
    StuckReason.NOT_SCANNED: "In the library, but Jellyfin did not hear about it",
    StuckReason.MAY_BE_WRONG: "May be another show",
    StuckReason.OVER_LIMIT: "Over the limit",
    StuckReason.MOVIE_STOPPED: "The download stopped",
    StuckReason.OTHER: "Something went wrong",
}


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
    progress: float | None = None
    """How much of a stuck download arrived, from 0 to 1."""
    reason: StuckReason | None = None
    """For what keeps a title from coming."""


class AttentionResponse(BaseModel):
    """``GET /attention``: what this person can do something about, or waits for."""

    items: list[AttentionItem]
    can_search: bool = False
    """Whether this person may look for other copies with other options."""
    search: "OptionsSearch | None" = None
    """The one that is going on, or that found something."""


class AttentionResult(BaseModel):
    """What came of an action, in words."""

    text: str


class StuckGroup(BaseModel):
    """Everything of a title that is stuck for the same reason."""

    reason: StuckReason
    items: list[AttentionItem]
    """In episode order."""
    actions: list[AttentionAction] = []
    """Those of ``GROUP_ACTIONS`` that more than one of the items offers."""


def shared_actions(items: Iterable[AttentionItem]) -> list[AttentionAction]:
    """Those of ``GROUP_ACTIONS`` that more than one of these offers."""
    offered = Counter(action for item in items for action in item.actions)
    return [action for action in GROUP_ACTIONS if offered[action] > 1]


class GroupAnswerRequest(BaseModel):
    """``POST /titles/{type}/{id}/attention/{action}``: one answer for several items."""

    item_ids: list[str] = Field(min_length=1, max_length=GROUP_ITEMS_MAX)
    """Those that the person saw. What was settled meanwhile is left out."""


class GroupRun(BaseModel):
    """How far one answer for several items is."""

    title: str = ""
    action: AttentionAction
    total: int
    done: int = 0
    """Looked at, whatever came of it."""
    is_running: bool = True
    text: str = ""
    """What came of it, once it is over."""


class SearchOption(str, Enum):
    """What an admin accepts for this one time."""

    LOWER_QUALITY = "lower_quality"
    """Below 720p, or a name without a resolution."""
    FEWER_SHARERS = "fewer_sharers"
    """At least one."""


class OptionsSearchRequest(BaseModel):
    """``POST /titles/{type}/{id}/search``: look for other copies of these."""

    item_ids: list[str] = Field(default=[], max_length=GROUP_ITEMS_MAX)
    """Stuck downloads."""
    episodes: list[EpisodeKey] = Field(default=[], max_length=GROUP_ITEMS_MAX)
    """Those that no copy was found for."""
    options: list[SearchOption] = Field(min_length=1)

    @model_validator(mode="after")
    def _needs_something(self) -> "OptionsSearchRequest":
        if not (self.item_ids or self.episodes):
            raise ValueError("Say what to look for.")
        return self


class AcceptFoundRequest(BaseModel):
    """``POST /titles/{type}/{id}/search/accept``."""

    search_id: str
    """What was seen: a newer search may have found something else."""


class FoundCopy(BaseModel):
    item_id: str | None = None
    """The stuck download that it takes the place of."""
    season: int | None = None
    episode: int | None = None
    release_name: str
    resolution: str | None = None
    """``None`` when the name says none, which mostly is below 720p."""
    size_bytes: int = 0
    seeders: int = 0
    arrived: float = 0
    """How much of the stuck download is there, from 0 to 1; it is deleted."""


class OptionsSearch(BaseModel):
    """A search with other options and what it found. Nothing starts before that is
    accepted."""

    id: str
    media_type: MediaType
    tmdb_id: int
    title: str = ""
    options: list[SearchOption]
    text: str = ""
    """How far it is, short enough for a closed card."""
    details: str = ""
    """What was found, once it is over."""
    total: int
    done: int = 0
    is_running: bool = True
    found: list[FoundCopy] = []


class TitleCounts(BaseModel):
    """How a title stands, in episodes. Every episode is in one count. A download
    of more than the known episodes counts as one, and so does a movie."""

    asked: int | None = None
    """All of the below together: what was asked for and is out. ``None`` for a
    title that is not on the list, or was not read yet."""
    ready: int = 0
    """In the library, however long ago."""
    downloading: int = 0
    """Got data in the last hour, or is being put in the library."""
    slow: int = 0
    starting: int = 0
    """Sent, and not started yet."""
    needs_you: int = 0
    """Stuck, and the person who looks can do something about it."""
    with_admin: int = 0
    """Stuck, and somebody else has to."""
    not_found: int = 0
    looking_for: int = 0
    """Wanted, and not searched for yet."""
    gone: int = 0
    """Downloaded once, and not in the library now."""


class MissedPart(BaseModel):
    """What was searched for without finding a good copy."""

    season: int | None = None
    """``None`` for a movie."""
    episode: int | None = None
    reason: MissReason
    searched_at: datetime


class PartState(str, Enum):
    DOWNLOADING = "downloading"
    SLOW = "slow"
    """Started, and got no data for an hour."""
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
    job_id: str | None = None
    """Of a download that no title is known for."""
    parts: list[ComingUpPart] = []
    """In episode order. Empty while the first copy is looked for."""
    counts: TitleCounts = TitleCounts()
    looking_for: int = 0
    """How many more are wanted now, with no good copy found yet; 1 for a movie."""
    not_found: list[MissedPart] = []
    """Those of them that were searched for in vain, in episode order."""
    groups: list[StuckGroup] = []
    """Those that the person who looks is told about, by reason."""
    run: GroupRun | None = None
    """An answer for several of them that is being carried out, or just was."""
    search: OptionsSearch | None = None
    """For an admin."""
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
    ``needs_you`` on."""

    attention: list[AttentionItem] = []
    """For a general user only their own downloads. Those of a title are also in
    the groups of its card."""
    needs_you: list[ComingUpCard] = []
    """Titles that the person who looks can do something about."""
    people_waiting: list[HouseholdPerson] = []
    """Not filled anymore: new people are in ``attention``."""
    downloading: list[ComingUpCard] = []
    waiting: list[ComingUpCard] = []
    ready: list[ComingUpCard] = []
    """What arrived in the last days, newest first."""
    other_runs: list[GroupRun] = []
    """Answers for titles that have no card here, such as one given up completely."""
    out_now: list[FollowedTitle] = []
    """Movies that are out at home and that no copy is looked for."""
    not_out: UpcomingResponse


AttentionResponse.model_rebuild()
