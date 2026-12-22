import pytest
from pydantic import ValidationError

from medialab_contracts import LibrarySelection

ITEM_ID = "2acf7eacc78dac510e9e5ca427c66784"


@pytest.mark.parametrize("item_id", ["", "../System", ITEM_ID + "/x", ITEM_ID.upper()])
def test_an_id_that_could_change_a_url_is_refused(item_id):
    with pytest.raises(ValidationError):
        LibrarySelection(item_id=item_id)


def test_an_episode_needs_its_season():
    with pytest.raises(ValidationError):
        LibrarySelection(item_id=ITEM_ID, episode=1)
    assert LibrarySelection(item_id=ITEM_ID, season=0, episode=1).season == 0
