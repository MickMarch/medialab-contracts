"""Title detail, person and people search models (MickMarch/medialab#191)."""

import pytest
from pydantic import ValidationError

from medialab_contracts import (
    DEFAULT_CREDITS_PAGE_SIZE,
    PEOPLE_PAGE_SIZES,
    TMDB_IMAGE_BASE_URL,
    CastMember,
    CreditKind,
    CreditSort,
    CrewMember,
    ImageSize,
    MediaType,
    PeopleSearchResponse,
    PersonCredit,
    PersonCreditsPage,
    PersonDetail,
    PersonHit,
    TitleDetail,
    WatchlistKind,
    image_url,
)


def _title() -> TitleDetail:
    return TitleDetail(
        media_type=MediaType.MOVIE,
        tmdb_id=693134,
        title="Dune: Part Two",
        year="2024",
        key_crew=[CrewMember(person_id=137427, name="Denis Villeneuve", job="Director")],
        cast=[CastMember(person_id=1190668, name="Timothee Chalamet", character="Paul", order=0)],
    )


def test_title_detail_round_trips() -> None:
    title = _title()
    assert TitleDetail.model_validate_json(title.model_dump_json()) == title


def test_title_detail_defaults_are_empty_not_missing() -> None:
    title = _title()
    assert title.crew == []
    assert title.genres == []
    assert title.in_library is False
    assert title.on_watchlist is False


def test_person_credit_and_page_round_trip() -> None:
    credit = PersonCredit(
        media_type=MediaType.SHOW, tmdb_id=1, title="Band of Brothers", roles="Executive Producer"
    )
    page = PersonCreditsPage(
        person_id=31,
        name="Tom Hanks",
        credits=[credit],
        total=1,
        page=1,
        page_size=DEFAULT_CREDITS_PAGE_SIZE,
        sort=CreditSort.POPULAR,
        kind=CreditKind.ALL,
    )
    assert PersonCreditsPage.model_validate_json(page.model_dump_json()) == page
    detail = PersonDetail(person_id=31, name="Tom Hanks", credits=[credit])
    assert PersonDetail.model_validate_json(detail.model_dump_json()) == detail


def test_people_search_round_trips() -> None:
    hits = PeopleSearchResponse(
        results=[PersonHit(person_id=31, name="Tom Hanks", known_for=["Forrest Gump"])],
        page=1,
        total_pages=1,
        total_results=1,
    )
    assert PeopleSearchResponse.model_validate_json(hits.model_dump_json()) == hits


def test_page_sizes_are_the_three_offered() -> None:
    assert PEOPLE_PAGE_SIZES == (10, 20, 50)
    assert DEFAULT_CREDITS_PAGE_SIZE in PEOPLE_PAGE_SIZES


def test_wire_values() -> None:
    assert [s.value for s in CreditSort] == ["popular", "newest"]
    assert [k.value for k in CreditKind] == ["all", "movie", "show"]


def test_image_url() -> None:
    assert image_url("/a.jpg", ImageSize.PROFILE) == f"{TMDB_IMAGE_BASE_URL}/w185/a.jpg"
    assert image_url(None, ImageSize.BACKDROP) is None


def test_unknown_sort_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PersonCreditsPage(
            person_id=1, name="x", total=0, page=1, page_size=10, sort="best", kind="all"
        )


def test_person_credit_carries_watchlist_state() -> None:
    credit = PersonCredit(
        media_type=MediaType.MOVIE,
        tmdb_id=13,
        title="Forrest Gump",
        on_watchlist=True,
        watchlist_kind=WatchlistKind.SAVED,
    )
    assert PersonCredit.model_validate_json(credit.model_dump_json()) == credit


def test_person_credit_guest_defaults_false() -> None:
    credit = PersonCredit(media_type=MediaType.SHOW, tmdb_id=456, title="The Simpsons")
    assert credit.guest is False
    assert PersonCredit.model_validate({**credit.model_dump(), "guest": True}).guest is True
