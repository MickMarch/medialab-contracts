import pytest
from pydantic import ValidationError

from medialab_contracts import (
    LIBRARY_PLANS_MAX,
    LibraryPlansRequest,
    LibrarySelection,
    LibraryTitle,
    MediaType,
)

ITEM_ID = "2acf7eacc78dac510e9e5ca427c66784"


@pytest.mark.parametrize("item_id", ["", "../System", ITEM_ID + "/x", ITEM_ID.upper()])
def test_an_id_that_could_change_a_url_is_refused(item_id):
    with pytest.raises(ValidationError):
        LibrarySelection(item_id=item_id)


def test_an_episode_needs_its_season():
    with pytest.raises(ValidationError):
        LibrarySelection(item_id=ITEM_ID, episode=1)
    assert LibrarySelection(item_id=ITEM_ID, season=0, episode=1).season == 0


@pytest.mark.parametrize("count", [0, LIBRARY_PLANS_MAX + 1])
def test_no_titles_or_too_many_cannot_be_planned(count: int) -> None:
    with pytest.raises(ValidationError):
        LibraryPlansRequest(item_ids=["a" * 32] * count)


def test_a_title_without_details_says_nothing_about_them() -> None:
    title = LibraryTitle(item_id="x", media_type=MediaType.MOVIE, title="Dune", path="p")
    assert (title.genres, title.is_watched, title.is_ended) == ([], None, None)
