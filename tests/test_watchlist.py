"""Tests for the watchlist models."""

from datetime import UTC, date, datetime

import pytest
from pydantic import ValidationError

from medialab_contracts import (
    DEFAULT_FOLLOW_RESOLUTION,
    PICK_RESOLUTIONS,
    DiscoverItem,
    FollowLevel,
    FollowRequest,
    FollowStart,
    FollowStartMode,
    FollowState,
    MediaType,
    MovieFollowRequest,
    MovieFollowState,
    MovieQuality,
    MovieReleaseState,
    MovieStage,
    ReleaseKind,
    SeasonDecisionRequest,
    SeasonFollowMode,
    SeasonFollowState,
    SubmissionState,
    UpcomingRelease,
    UpcomingResponse,
    WatchlistAddRequest,
    WatchlistItem,
    WatchlistKind,
    WatchlistResponse,
)

NOW = datetime(2026, 9, 27, tzinfo=UTC)


class TestFollowStart:
    def test_from_needs_season_and_episode(self) -> None:
        start = FollowStart(mode="from", season=2, episode=3)
        assert start.mode is FollowStartMode.FROM
        with pytest.raises(ValidationError):
            FollowStart(mode="from", season=2)

    @pytest.mark.parametrize("mode", ["new_only", "beginning"])
    def test_other_modes_reject_scope(self, mode: str) -> None:
        assert FollowStart(mode=mode).season is None
        with pytest.raises(ValidationError):
            FollowStart(mode=mode, season=1, episode=1)


class TestChosenSeasons:
    def test_they_are_put_in_order_once(self) -> None:
        start = FollowStart(mode=FollowStartMode.SEASONS, seasons=[3, 1, 3])
        assert start.seasons == [1, 3]

    @pytest.mark.parametrize(
        "start",
        [
            {"mode": "seasons"},
            {"mode": "seasons", "seasons": [0]},
            {"mode": "beginning", "seasons": [1]},
        ],
    )
    def test_only_that_start_names_seasons_and_never_specials(self, start: dict) -> None:
        with pytest.raises(ValidationError):
            FollowStart.model_validate(start)

    def test_new_episodes_come_along_unless_left_out(self) -> None:
        start = FollowStart(mode=FollowStartMode.BEGINNING)
        assert FollowRequest(start=start).new_episodes
        assert not FollowRequest(start=start, new_episodes=False).new_episodes

    def test_a_follow_that_wants_nothing_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            FollowRequest(start=FollowStart(mode=FollowStartMode.NEW_ONLY), new_episodes=False)


class TestFollowRequest:
    def test_defaults_resolution(self) -> None:
        request = FollowRequest(start=FollowStart(mode="new_only"))
        assert request.resolution == DEFAULT_FOLLOW_RESOLUTION


class TestWatchlistItem:
    def test_saved_item_has_no_follow(self) -> None:
        item = WatchlistItem(tmdb_id=1, media_type="movie", title="Dune", added_at=NOW)
        assert item.kind is WatchlistKind.SAVED
        assert item.follow is None
        assert item.in_library is False

    def test_following_item_round_trips(self) -> None:
        item = WatchlistItem(
            tmdb_id=100088,
            media_type=MediaType.SHOW,
            kind=WatchlistKind.FOLLOWING,
            title="The Last of Us",
            added_at=NOW,
            follow=FollowState(
                start=FollowStart(mode="from", season=2, episode=1),
                followed_at=NOW,
                last_submitted="S02E05",
            ),
        )
        response = WatchlistResponse(items=[item])
        assert WatchlistResponse.model_validate_json(response.model_dump_json()) == response

    def test_add_request_needs_only_a_title(self) -> None:
        assert WatchlistAddRequest(title="Dune").overview == ""


class TestFlagsOnOtherModels:
    def test_discover_item_carries_watchlist_kind(self) -> None:
        item = DiscoverItem(tmdb_id=1, media_type="movie", title="Dune")
        assert item.on_watchlist is False
        assert item.watchlist_kind is None
        flagged = item.model_copy(
            update={"on_watchlist": True, "watchlist_kind": WatchlistKind.FOLLOWING}
        )
        assert flagged.watchlist_kind is WatchlistKind.FOLLOWING

    def test_submission_state_wire_values(self) -> None:
        assert SubmissionState.SUBMITTED.value == "submitted"
        assert SubmissionState.IGNORED.value == "ignored"


class TestSeasonFollow:
    def test_modes_are_stable_wire_values(self) -> None:
        assert [m.value for m in SeasonFollowMode] == [
            "pack",
            "pack_not_found",
            "pack_retry_timeout",
            "pack_retry_seeders",
            "episodes",
        ]

    def test_state_round_trips(self) -> None:
        state = SeasonFollowState(season=3, mode="pack_not_found", attempts=2, last_tried_at=NOW)
        again = SeasonFollowState.model_validate_json(state.model_dump_json())
        assert again == state and again.job_id is None

    def test_decision_accepts_every_mode_a_user_may_choose(self) -> None:
        for mode in (
            SeasonFollowMode.PACK,
            SeasonFollowMode.PACK_RETRY_TIMEOUT,
            SeasonFollowMode.PACK_RETRY_SEEDERS,
            SeasonFollowMode.EPISODES,
        ):
            assert SeasonDecisionRequest(mode=mode).mode is mode

    def test_decision_rejects_not_found(self) -> None:
        with pytest.raises(ValidationError):
            SeasonDecisionRequest(mode=SeasonFollowMode.PACK_NOT_FOUND)


class TestPickResolutions:
    def test_best_first(self):
        assert PICK_RESOLUTIONS == ("4K", "1080p", "720p")

    def test_contains_the_follow_default(self):
        assert DEFAULT_FOLLOW_RESOLUTION in PICK_RESOLUTIONS


class TestMovieFollow:
    def test_defaults_wait_for_the_home_release(self) -> None:
        request = MovieFollowRequest()
        assert request.quality is MovieQuality.HOME
        assert request.resolution == DEFAULT_FOLLOW_RESOLUTION

    def test_an_item_stored_before_movies_still_parses(self) -> None:
        old = {"tmdb_id": 1, "media_type": "movie", "title": "Heat", "added_at": NOW}
        assert WatchlistItem.model_validate(old).movie is None

    def test_state_starts_waiting(self) -> None:
        state = MovieFollowState(followed_at=NOW)
        assert state.stage is MovieStage.WAITING
        assert state.availability.home_date is None


class TestFollowLevel:
    @pytest.mark.parametrize(
        ("paused", "level"), [(True, FollowLevel.UPDATES), (False, FollowLevel.DOWNLOAD)]
    )
    def test_a_paused_follow_only_reports(self, paused: bool, level: FollowLevel) -> None:
        assert FollowLevel.of(paused) is level

    def test_a_request_without_a_level_keeps_the_one_there_is(self) -> None:
        start = FollowStart(mode=FollowStartMode.NEW_ONLY)
        assert MovieFollowRequest().level is None and FollowRequest(start=start).level is None


class TestUpcoming:
    BASE = {"tmdb_id": 1, "media_type": "show", "title": "Silo", "day": date(2027, 1, 2)}

    @pytest.mark.parametrize(
        ("kind", "numbers"),
        [
            (ReleaseKind.CINEMA, {}),
            (ReleaseKind.HOME, {}),
            (ReleaseKind.SEASON_START, {"season": 4}),
            (ReleaseKind.EPISODE, {"season": 4, "episode": 2}),
        ],
    )
    def test_each_kind_has_its_numbers(self, kind: ReleaseKind, numbers: dict[str, int]) -> None:
        assert UpcomingRelease(kind=kind, **self.BASE, **numbers).kind is kind

    @pytest.mark.parametrize(
        ("kind", "numbers"),
        [
            (ReleaseKind.HOME, {"season": 1}),
            (ReleaseKind.SEASON_START, {}),
            (ReleaseKind.SEASON_START, {"season": 4, "episode": 1}),
            (ReleaseKind.EPISODE, {"season": 4}),
        ],
    )
    def test_wrong_numbers_are_refused(self, kind: ReleaseKind, numbers: dict[str, int]) -> None:
        with pytest.raises(ValidationError):
            UpcomingRelease(kind=kind, **self.BASE, **numbers)

    def test_an_older_gateway_names_no_ended_shows(self) -> None:
        assert UpcomingResponse.model_validate({"releases": [], "undated": []}).ended == []

    def test_a_movie_is_not_out_until_someone_says_so(self) -> None:
        assert not MovieReleaseState().out_at_home and not MovieReleaseState().in_cinemas
