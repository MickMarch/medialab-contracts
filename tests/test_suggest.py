from medialab_contracts import (
    BotPerson,
    BotPersonState,
    MediaType,
    Suggestion,
    SuggestionsResponse,
)


def test_a_suggestion_without_a_media_type_is_a_person():
    body = {
        "suggestions": [
            {"media_type": "movie", "tmdb_id": 95, "name": "Armageddon", "year": "1998"},
            {"tmdb_id": 505710, "name": "Zendaya"},
        ]
    }
    title, person = SuggestionsResponse.model_validate(body).suggestions
    assert title.media_type is MediaType.MOVIE
    assert person == Suggestion(tmdb_id=505710, name="Zendaya")
    assert person.media_type is None


def test_a_gateway_that_does_not_say_whether_messages_are_on():
    person = BotPerson(
        discord_user_id="1", username="mick", display_name="Mick", state=BotPersonState.APPROVED
    )
    assert person.messages_on is None
