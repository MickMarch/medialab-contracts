"""People, roles and signing in."""

import pytest
from pydantic import ValidationError

from medialab_contracts import (
    PERSON_NAME_MAX_LENGTH,
    ApproveRequest,
    JellyfinAccount,
    PersonUpdate,
    Role,
    SignInRequest,
)

SECRET = "correct horse"


def test_the_password_is_sent_but_never_shown():
    request = SignInRequest(account_name="alex", password=SECRET)
    assert SECRET not in repr(request) and SECRET not in str(request.model_dump())
    assert request.model_dump(mode="json")["password"] == SECRET
    assert SignInRequest.model_validate_json(request.model_dump_json()) == request


def test_an_empty_password_is_refused():
    with pytest.raises(ValidationError):
        SignInRequest(account_name="alex", password="")


def test_a_new_person_is_a_general_user():
    assert ApproveRequest().role is Role.GENERAL


@pytest.mark.parametrize(
    "name", ["", "   ", "Al\nex", "Al\u2028ex", "x" * (PERSON_NAME_MAX_LENGTH + 1)]
)
def test_a_name_that_cannot_be_shown_is_refused(name):
    with pytest.raises(ValidationError):
        PersonUpdate(name=name)


def test_a_name_is_trimmed():
    assert PersonUpdate(name="  Alex ").name == "Alex"


@pytest.mark.parametrize("account_id", ["", "../Users", "A" * 32, "a" * 31])
def test_an_account_id_is_safe_in_an_address(account_id):
    with pytest.raises(ValidationError):
        JellyfinAccount(id=account_id, name="alex")
