"""Tests for the one-tap download models."""

import pytest
from pydantic import ValidationError

from medialab_contracts import BestDownloadRequest, BestDownloadResult, ExistingCopy


def test_the_user_is_asked_about_an_existing_copy_by_default() -> None:
    request = BestDownloadRequest(media_type="movie", tmdb_id=1, title="Heat")
    assert request.existing is ExistingCopy.ASK


def test_a_title_is_needed() -> None:
    with pytest.raises(ValidationError):
        BestDownloadRequest(media_type="movie", tmdb_id=1, title="")


def test_nothing_found_has_neither_job_nor_offer() -> None:
    result = BestDownloadResult(resolution="1080p")
    assert result.job_id is None and result.offer is None
