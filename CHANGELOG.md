# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.25.0] - 2027-01-01

### Added

- One answer for everything that is stuck for the same reason (MickMarch/medialab#286): `StuckGroup.actions`, `GroupAnswerRequest`, `GroupRun` on `ComingUpCard.run`, `shared_actions`, `GROUP_ACTIONS` and `GROUP_ITEMS_MAX`, and `ComingUpResponse.other_runs` for titles without a card.
- A search for other copies with lower quality or fewer sharers (MickMarch/medialab#286): `OptionsSearchRequest`, `AcceptFoundRequest`, `SearchOption`, and `OptionsSearch` with `FoundCopy` on `ComingUpCard.search` and `AttentionResponse.search`.

## [2.24.0] - 2027-01-01

### Added

- `QuickAddResult`: what adding with one tap answers (MickMarch/medialab#298).
- `EpisodeState.is_asked`: added by itself and still looked for (MickMarch/medialab#298).
- `Notification.parts` with `NotificationPart`, and `PendingNotice.replaces`: the episodes of a season in one notification (MickMarch/medialab#299).

## [2.23.0] - 2027-01-01

### Added

- `LibraryTitlesResponse.outdated_since`: from when the list is, while Jellyfin does not answer (MickMarch/medialab#295).

## [2.22.0] - 2027-01-01

### Added

- For the status of a title (MickMarch/medialab#286): `needs_you` on `ComingUpResponse`; `counts`, `not_found` and `groups` on `ComingUpCard`, with `TitleCounts`, `MissedPart`, `StuckGroup`, `StuckReason` and `STUCK_LABELS`; `PartState.SLOW`; `idle_seconds` on `JobProgress`; `progress` and `reason` on `AttentionItem`; `added_by` on `FollowedTitle`.
- `MissReason` and `NoCandidateResponse`: why a search for a copy took none (MickMarch/medialab#286).

## [2.21.0] - 2026-12-31

### Added

- `seeders`, `availability` and `idle_seconds` on `TransferInfo` (MickMarch/medialab#280).
- `AttentionCause.NOBODY_SHARES` and `AttentionAction.KEEP_WAITING`, for a download that nobody shares (MickMarch/medialab#280).

## [2.20.0] - 2026-12-31

### Added

- `country` on results, suggestions, titles and Coming Up entries, for a show that shares its name with another (MickMarch/medialab#274).

## [2.19.0] - 2026-12-31

### Added

- `ShowOrigin`: the countries and original language of a show, and whether another show has the same name (MickMarch/medialab#274).
- `AttentionCause.MAY_BE_WRONG`, `AttentionAction.RIGHT_SHOW` and `AttentionAction.WRONG_SHOW`, for a download that may be for another show (MickMarch/medialab#274).

## [2.18.0] - 2026-12-31

### Added

- `AttentionResponse`, `AttentionAction`, `AttentionResult` and `attention_label`: one list of what needs somebody, with its text and what can be done about each item. New kinds for a title somebody is done with and for a new person (MickMarch/medialab#263).
- `PendingNotice.show_attention`, for a message that leads to that list (MickMarch/medialab#263).

### Changed

- `AttentionItem.media_type` and `tmdb_id` can be left out, and `ComingUpResponse.people_waiting` is not filled anymore: new people are items (MickMarch/medialab#263).
- `PersonName` is one line without control characters (MickMarch/medialab#263).

## [2.17.0] - 2026-12-30

### Added

- Household people: roles, signing in with a Jellyfin account, who added a title or download, and `PERSON_HEADER`, which says who a call is for (MickMarch/medialab#262).
- `AccessCode`, why a call for a person was refused (MickMarch/medialab#262).
- `AttentionKind.OVER_LIMIT` with `LimitReason` and `OverLimitDecision`, `CancelResult`, and on Coming Up the people who wait to be let in (MickMarch/medialab#262).

## [2.16.0] - 2026-12-30

### Added

- `ComingUpResponse` with its cards, their parts and what needs attention, for the Coming Up page (MickMarch/medialab#261).

## [2.15.0] - 2026-12-30

### Added

- `FollowStartMode.SEASONS` with `FollowStart.seasons`, to add only some seasons of a show, and `FollowOptions.new_episodes`, which says whether later episodes are added too (MickMarch/medialab#260).

## [2.14.0] - 2026-12-30

### Added

- `LibraryTitle` carries genres, people, rating, length, whether a show is over and whether it was watched, filled on request (MickMarch/medialab#256).
- `LibraryPlansRequest` and `LibraryPlansResponse`, to delete several titles together (MickMarch/medialab#255).
- `Notification` and its requests, for the notification centre (MickMarch/medialab#258).

## [2.13.0] - 2026-12-25

### Added

- `TitleDetail.imdb_id` (MickMarch/medialab#252).

## [2.12.0] - 2026-12-25

### Added

- `UpcomingResponse.in_cinemas` with `MovieInCinemas`, and `UndatedTitle`, which says what a title without a date waits for (MickMarch/medialab#247).

## [2.11.0] - 2026-12-25

### Added

- Following: `FollowLevel`, `level` on both follow requests, `follow_level` on
  titles, `MovieReleaseState` (also on `MovieFollowState.release`), and the release dates ahead: `ReleaseKind`,
  `FollowedTitle`, `UpcomingRelease`, `UpcomingResponse`, and for what was
  cancelled or has ended `TitleEnding`, `EndedTitle` and
  `MovieAvailability.is_cancelled` (MickMarch/medialab#242).

## [2.10.0] - 2026-12-25

### Added

- `DiscoverList`: the Discover lists that are not genres, and `GenresResponse.lists`
  with the ones on offer today (MickMarch/medialab#241).

## [2.9.0] - 2026-12-23

### Added

- Suggestions while typing: `SuggestKind`, `Suggestion`, `SuggestionsResponse`, `SUGGEST_QUERY_MIN_LENGTH`, `SUGGEST_QUERY_MAX_LENGTH` and `SUGGESTIONS_MAX`; `BotPerson.messages_on` (MickMarch/medialab#237).

## [2.8.0] - 2026-12-23

### Added

- Who may use the Discord bot: `BotPerson`, `BotPersonState`, `BotPersonSeenRequest` and `BotPeopleResponse`; `PendingNotice.show_menu` (MickMarch/medialab#213).

## [2.7.0] - 2026-12-22

### Added

- Movies that download automatically: `MovieFollowRequest`, `MovieFollowState` on `WatchlistItem.movie`, `MovieQuality`, `MovieStage` and `MovieAvailability` (MickMarch/medialab#205).
- One-tap download: `BestDownloadRequest`, `BestDownloadResult` (with `not_out_yet`), `DownloadOffer`, `ReleaseQuality`, and `ExistingCopy` for a movie that is in the library already (MickMarch/medialab#215).

## [2.6.0] - 2026-12-22

### Added

- `Leftover` with its list, removal request and result: files and torrents that belong to nothing anymore (MickMarch/medialab#219).

## [2.5.0] - 2026-12-22

### Added

- `PlayState` with its response, restore request and result, to carry play positions across a rename (MickMarch/medialab#216).
- `TidyPreview` and `TidyRun` with their parts: what renaming the library to Jellyfin's documented names would do, and a run of it; `LibraryListingResponse` lists every title with its files (MickMarch/medialab#216).

## [2.4.0] - 2026-12-22

### Added

- Library page: `LibraryTitle`, `LibraryFile`, `LibrarySelection`, `LibraryDeletionPlan` and the delete request and result (MickMarch/medialab#187).

## [2.3.0] - 2026-12-22

### Added

- Media-ready messages: `NoticeDetail`, `NoticeState`, `NoticeOutcome`, `NoticeWarning` and
  the pending, result and history models (MickMarch/medialab#206).

## [2.2.0] - 2026-12-21

### Added

- `PersonCredit.guest`: a TV acting credit of a few episodes and nothing else
  (MickMarch/medialab#195).

## [2.1.0] - 2026-12-21

### Added

- `people` models for title and person pages (MickMarch/medialab#191):
  `TitleDetail` with `CastMember` and `CrewMember`, `PersonDetail`,
  `PersonCredit` (with watchlist and library flags), `PersonCreditsPage` (both on a shared `PersonSummary`), `PersonHit`, `PeopleSearchResponse`,
  `CreditSort`, `CreditKind`, `PEOPLE_PAGE_SIZES` (10, 20, 50),
  `DEFAULT_CREDITS_PAGE_SIZE`, `ImageSize` and `image_url`.

## [2.0.0] - 2026-11-20

### Removed

- Breaking: the Discover placeholder module (`placeholders.py`):
  `PlaceholderState`, `placeholder_title`, `JellyfinRequestEvent`,
  `FavoriteScope`, `PlaceholderWrite`, `PlaceholderInfo`,
  `PlaceholdersResponse`, `DISCOVER_LIBRARY_NAMES`, the clip and title
  constants and `JELLYFIN_ITEM_TYPES`. The Jellyfin Discover libraries are
  gone (MickMarch/medialab#168).

## [1.7.0] - 2026-11-05

### Added

- Episode numbering: `NumberingMode`, `EpisodeNumber`, `ShowNumbering` (the
  map from TMDB default numbering to release-season and absolute numbers),
  `EpisodeGroupInfo` and `EpisodeGroupsResponse` (MickMarch/medialab#162).
- `FollowOptions`, shared by `FollowRequest` and `FollowState`: `numbering`,
  `episode_group_id` (required exactly for `group`) and `prefer_multi_audio`.
- `EpisodeState.release_season` and `release_episode`.

## [1.6.1] - 2026-11-03

### Fixed

- A CHOICE setting returns the declared spelling of the matched choice, so
  a choice with capitals (`4K`) can be set (MickMarch/medialab#153).

## [1.6.0] - 2026-11-03

### Added

- `PICK_RESOLUTIONS`, the resolutions an automatic pick can target, best
  first (MickMarch/medialab#153).

## [1.5.0] - 2026-11-01

### Added

- `PlaceholderWrite`, `PlaceholderInfo`, `PlaceholdersResponse` and
  `FavoriteScope`: the medialab-jellyfin Discover endpoint shapes, moved here
  now that the orchestrator calls them (MickMarch/medialab#142).

## [1.4.0] - 2026-10-30

### Added

- Discover placeholder contracts for requesting titles from inside Jellyfin
  clients (MickMarch/medialab#142): `PlaceholderState`,
  `PLACEHOLDER_TITLE_SUFFIXES` and `placeholder_title`, the
  `JellyfinRequestEvent` favorite event (coerces Webhook plugin string values
  and Jellyfin `Movie` / `Series` item types), and the Discover layout
  constants `DISCOVER_LIBRARY_NAMES`, `DISCOVER_CLIP_SUBDIR`,
  `DISCOVER_CLIP_FILENAME`, `JELLYFIN_ITEM_TYPES`.

## [1.3.0] - 2026-10-07

### Added

- Credential health models: `CredentialStatus`, `CredentialState` and the
  credential name constants (`CREDENTIAL_TMDB_API_KEY`, `CREDENTIAL_QB_API_KEY`,
  `CREDENTIAL_JELLYFIN_API_KEY`, `CREDENTIAL_DISCORD_TOKEN`, `CREDENTIAL_NAMES`),
  the per-credential state a worker reports on its health response
  (MickMarch/medialab#136).

## [1.2.0] - 2026-10-05

### Added

- `TorrentSearchProgress` and `SearchProgressState`: the state of a torrent
  search in flight (patterns done out of total, results so far, elapsed and
  timeout), with `fraction` blending finished patterns and elapsed time.

## [1.1.0] - 2026-10-02

### Added

- `SeasonFollowMode`, `SeasonFollowState` and `SeasonDecisionRequest`: the
  per-season state of a followed show and the user's choice when a season
  pack is not found (MickMarch/medialab#104).

## [1.0.0] - 2026-09-27

### Added

- Watchlist models: `WatchlistKind`, `FollowStartMode`, `FollowStart`,
  `FollowRequest`, `FollowState`, `SubmissionState`, `WatchlistItem`,
  `WatchlistAddRequest`, `WatchlistResponse`, `DEFAULT_FOLLOW_RESOLUTION`.
- `watchlist_kind` on `DiscoverItem` and `ShowBrowseResponse`; `submitted` and
  `wanted` on `EpisodeState`.

### Removed

- `WishlistItem`, `WishlistAddRequest`, `WishlistResponse` (breaking): use the
  watchlist models.

### Changed

- `on_wishlist` is renamed `on_watchlist` on `DiscoverItem` and
  `ShowBrowseResponse` (breaking).

## [0.12.0] - 2026-09-27

### Added

- Trailer models: `Video`, `VideoType`, `VideosResponse`, and
  `youtube_embed_url` with `YOUTUBE_EMBED_BASE_URL`.

## [0.11.0] - 2026-09-27

### Added

- Show browsing models: `Episode`, `Season`, `EpisodeKey`, `EpisodeState`,
  `SeriesEpisodesResponse`, `LibraryEpisodesResponse`, `ShowBrowseResponse`,
  and `still_url` with `STILL_SIZE`.

## [0.10.0] - 2026-09-27

### Added

- `JobProgress` and `ETA_UNKNOWN_SECONDS` for live download progress on jobs.

## [0.9.0] - 2026-09-27

### Added

- `WishlistAddRequest`, the body of the orchestrator's wishlist PUT route.

## [0.8.0] - 2026-09-27

### Added

- Discover models (`DiscoverItem`, `DiscoverResponse`, `Genre`,
  `GenresResponse`), wishlist models (`WishlistItem`, `WishlistResponse`),
  `LibraryTmdbIdsResponse`, and the TMDB poster URL helper with `PosterSize`.

## [0.7.0] - 2026-09-26

### Added

- Runtime settings models: `SettingSpec` (with `coerce`), `SettingView`,
  `SettingUpdate`, `SettingsResponse`, `SuiteSettingsResponse`, `SettingType`,
  `SettingSource`.

## [0.6.0] - 2026-09-26

### Added

- `STAGING_SUBDIR` (`_incoming`): where downloads land under the media root
  before the orchestrator places them into the library subdirectories.

## [0.5.0] - 2026-09-25

### Added

- `TransferInfo.content_path`: qBittorrent's absolute path of the torrent's
  root file or folder (default empty). Its basename is the on-disk name a
  consumer renames from; the display `name` is not.

## [0.4.0] - 2026-09-19

### Added

- Wire constants shared by every service: `API_PREFIX`, `API_KEY_HEADER`,
  `HEALTH_PATH`, and `MEDIA_TYPE_SUBDIRS` (the media-root subdirectory per
  `MediaType`, previously declared separately in torrent-downloader and the
  orchestrator).

### Changed

- CI calls the workspace's shared reusable workflow (`MickMarch/medialab`
  `python-ci.yml`) instead of carrying its own copy of the quality gate.
- Releases publish automatically from the CHANGELOG section matching the
  pushed tag (shared `release.yml`).
- Dependabot updates arrive grouped, one PR per ecosystem.

## [0.3.0] - 2026-07-02

### Added

- `TorrentSearchScope` model - targets a torrent search at a whole title, a
  season, or a single episode. Validates that movies carry no season/episode,
  an episode requires a season, and season/episode are >= 1. Owned by
  torrent-downloader, consumed by the orchestrator gateway.

## [0.2.0] - 2026-06-26

### Changed

- `TransferHashInfo.tmdb_id` is now a required `int` (was optional). The id is
  always captured at download submission, so the cached metadata always carries
  it. Breaking for any consumer that relied on the optional field.

## [0.1.0] - 2026-06-26

### Added

- Initial shared models for the medialab service suite:
  - `MediaType` enum (`movie`, `show`) - the canonical media classification.
  - `ErrorResponse` model - the structured-error shape used by every service.
  - `CommonErrorCode` enum - the six error codes shared by all HTTP services.
  - `TransferInfo` and `TransferHashInfo` transfer DTOs (the latter carries an
    optional `tmdb_id` for v1.2 onward).
- Engineering standards from the first commit: ruff lint + format, mypy with
  the pydantic plugin, pre-commit hooks, dependabot, and a CI gate running
  lint, format check, mypy, tests, and a dependency audit.
