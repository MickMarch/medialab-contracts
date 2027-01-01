import medialab_contracts
from medialab_contracts import (
    ATTENTION_CHOICES,
    STUCK_LABELS,
    AttentionAction,
    AttentionItem,
    AttentionKind,
    AttentionResponse,
    ComingUpCard,
    ComingUpPart,
    ComingUpResponse,
    MediaType,
    PartState,
    StuckReason,
    UpcomingResponse,
    attention_label,
)

NOTHING = UpcomingResponse(releases=[], undated=[])


def test_a_page_with_nothing_on_it() -> None:
    page = ComingUpResponse(not_out=NOTHING)
    assert not (page.attention or page.downloading or page.waiting or page.ready or page.out_now)


def test_a_card_survives_the_wire() -> None:
    part = ComingUpPart(job_id="j", season=2, episode=6, state=PartState.DOWNLOADING)
    card = ComingUpCard(media_type=MediaType.SHOW, tmdb_id=1, title="Severance", parts=[part])
    page = ComingUpResponse(downloading=[card], not_out=NOTHING)
    assert ComingUpResponse.model_validate_json(page.model_dump_json()) == page


def test_the_new_names_are_exported() -> None:
    assert {"AttentionItem", "AttentionKind", "ComingUpResponse"} <= set(medialab_contracts.__all__)
    assert AttentionKind("stuck_download") is AttentionKind.STUCK_DOWNLOAD


def test_every_action_has_a_label() -> None:
    labels = [attention_label(action) for action in AttentionAction]
    assert all(labels) and len(set(labels)) == len(labels)


def test_the_only_admin_is_asked_by_name() -> None:
    assert attention_label(AttentionAction.ASK_ADMIN, "Sam") == "Ask Sam"
    assert attention_label(AttentionAction.ASK_ADMIN) == "Ask an admin"


def test_an_item_survives_the_wire() -> None:
    item = AttentionItem(
        id="person-1",
        kind=AttentionKind.NEW_PERSON,
        text='"alex" wants to use medialab.',
        actions=[AttentionAction.APPROVE],
        title="alex",
    )
    page = AttentionResponse(items=[item])
    assert AttentionResponse.model_validate_json(page.model_dump_json()) == page


def test_choices_are_actions_that_ask_something_first() -> None:
    assert {AttentionAction.CHOOSE_VERSION, AttentionAction.DELETE} == ATTENTION_CHOICES


def test_every_reason_has_a_label() -> None:
    assert set(STUCK_LABELS) == set(StuckReason)


def test_a_card_from_before_the_counts_still_reads() -> None:
    card = ComingUpCard(media_type=MediaType.SHOW, tmdb_id=1, title="Severance")
    assert (card.counts.asked, card.counts.ready, card.not_found, card.groups) == (None, 0, [], [])
