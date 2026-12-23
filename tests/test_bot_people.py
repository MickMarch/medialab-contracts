import pytest
from pydantic import ValidationError

from medialab_contracts import (
    BOT_NAME_MAX_LENGTH,
    BotPerson,
    BotPersonSeenRequest,
    BotPersonState,
    PendingNotice,
)


@pytest.mark.parametrize("name", ["", "x" * (BOT_NAME_MAX_LENGTH + 1)])
def test_a_name_has_a_sensible_length(name: str) -> None:
    with pytest.raises(ValidationError):
        BotPersonSeenRequest(username=name, display_name="Mick")
    with pytest.raises(ValidationError):
        BotPersonSeenRequest(username="mick", display_name=name)


def test_a_person_survives_the_wire() -> None:
    person = BotPerson(
        discord_user_id="900719925474099100",
        username="mick",
        display_name="Mick",
        state=BotPersonState.WAITING,
    )
    assert BotPerson.model_validate_json(person.model_dump_json()) == person


def test_a_message_shows_the_menu_only_when_asked_to() -> None:
    assert PendingNotice(id=1, recipient_id="1", content="x", nonce="n").show_menu is False
