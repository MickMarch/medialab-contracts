import pytest
from pydantic import ValidationError

from medialab_contracts import NoticeOutcome, NoticeResult, PendingNotice

LARGEST_SAFE_JS_INTEGER = 2**53 - 1


@pytest.mark.parametrize("outcome", [NoticeOutcome.FAILED, NoticeOutcome.RETRY])
def test_a_message_that_was_not_sent_says_why(outcome: NoticeOutcome) -> None:
    with pytest.raises(ValidationError):
        NoticeResult(id=1, outcome=outcome)
    assert NoticeResult(id=1, outcome=outcome, error="blocked").error == "blocked"


def test_a_sent_message_needs_no_error() -> None:
    assert NoticeResult(id=1, outcome=NoticeOutcome.SENT, message_id="9").error == ""


def test_a_discord_id_survives_the_wire() -> None:
    recipient = str(LARGEST_SAFE_JS_INTEGER * 1000 + 7)
    notice = PendingNotice(id=1, recipient_id=recipient, content="x", nonce="n")
    assert PendingNotice.model_validate_json(notice.model_dump_json()).recipient_id == recipient
