import medialab_contracts
from medialab_contracts import (
    AttentionKind,
    ComingUpCard,
    ComingUpPart,
    ComingUpResponse,
    MediaType,
    PartState,
    UpcomingResponse,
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
