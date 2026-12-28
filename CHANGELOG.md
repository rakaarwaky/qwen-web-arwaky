# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [6.7.4] - 2026-12-28

### Changed

- chore: align Mergify gates with CI and drop racing auto-merge workflow (#837)
- chore(deps): bump the python group with 4 updates
- chore(deps-ci): bump softprops/action-gh-release from 3.0.6 to 3.1.0 in the actions group
- chore(deps-ci): bump softprops/action-gh-release from 3.0.5 to 3.0.6 in the actions group
- chore(deps): bump the python group with 2 updates
- docs: sync spec docs with live source (planner-sweep 2026-12-16)
- chore(deps): bump the python group with 4 updates
- chore(deps-ci): bump astral-sh/setup-uv from 10.4.0 to 10.4.2 in the actions group

## [6.7.3] - 2026-12-07

### Changed

- chore(mergify): move config to canonical .github/mergify.yml

## [6.7.2] - 2026-12-07

### Changed

- session: the `session` CLI surface is now Brave-profile-only. `session login` is replaced by `session sync`, `session brave-list`, and `session brave-import`, which mirror discovered Brave browser profiles into the session pool. A new `SyncReport` value object (added / removed / total / message / error) is exposed on the session contract and the flat JSON envelope.

### Added

- `SyncReport` VO and `SessionResponse.sync_report` / `cookie_presence` fields so a `session sync` run reports how many profiles were added, removed, and how many remain in the pool.
- `cookie_presence_for_profile` utility: a read-only cookie-row-exists probe that reports `{has_refresh_token, has_auth_session}` booleans without checking expiry.
- `ISessionPoolSyncProtocol` contract: a dedicated `sync()` capability seam alongside the existing discovery and manager contracts.

## [Unreleased]

### Added

- feat(prompt): the response payload carries the extraction verdict — `PromptResponse.extraction_verdict` reports `complete`, `stalled`, or `incomplete` (FR-PROMPT-006). A stalled or timed-out stream also saves the partial response artifact before returning, so an interrupted run leaves an inspectable file with an honest verdict instead of a verdict-less error string.
- feat(prompt): cancel reports the pipelines it actually stopped — `PromptResponse.pipelines_stopped` plus the honest `cancelled` flag — so a terminal, unregistered, or eventless run reports zero instead of a blanket success (FR-PROMPT-004).
- feat(prompt): the attachment send ceiling is configurable via `QWEN_SEND_CLICK_TIMEOUT_MS` (default `120000` ms, surfaced as `AppConfig.send_click_timeout_ms`) instead of a hardcoded constant.

### Changed

- refactor(config): the post-update functional smoke gate moves out of the CLI Surface into `capabilities_config_health_probe`: `ConfigHealthProbe` implements the new `IConfigHealthProbeProtocol` (returning `HealthProbeRecord` VOs), `build_smoke_gate(session)` returns the injected `ISmokeGate` callable, and `SharedContainer` no longer imports `modules.cli` — the probe owns the non-interactive doctor checks and re-runs them at gate-execution time (issues #294 / #506).
- **BREAKING (machine contract)**: auth failures now exit **3**, not 2 — `AuthRequiredError` (`utility_core_exit.exit_code_for`) and auth-failure envelopes (`root_cli_main_entry._exit_code_for_result`) both remap, so exit 2 is reserved exclusively for `argparse` usage errors. Scripts that branched on `2` for an expired session must switch to `3`.
- refactor(prompt): run-traceability `.meta.json` sidecars now land under `~/.local/state/qwen-web-arwaky/meta/` (`DEFAULT_METADATA_DIR`), mirroring each artifact's path relative to the output root, so `~/.local/share/qwen-web-arwaky/output/` holds only prompt responses. `Saver` takes an optional `metadata_dir`; `qwa init` and `scripts/install.py` provision the directory. Existing sidecars already in the output directory are left in place for the operator to move or delete.
- feat(output): directory-style outputs land in a collision-proof folder (UTC timestamp + run id) rather than overwriting an existing generated directory; an explicit `-o` destination keeps its overwrite semantics by design.
- fix(cli): headless `prompt direct|file|attach` dispatch composes one `PromptOrchestrator` aggregate like the interactive path; the previous wiring raised `TypeError` on every non-interactive prompt run.
- fix(prompt): a stall (`StuckDetectedError`) is distinguished from a complete stream by its extraction verdict and saved partial artifact; FR-PROMPT-006's retry budget is owned by CONFIG-02 (PROMPT-01), which main now pins — the dispatch seam does not retry a stalled stream (see `test_dispatch_does_not_retry_a_stalled_stream`).

### Added

- feat(mcp): the async prompt tools accept `timeout_sec` (default 120, matching the direct tool), and a saturated pool answers with `QUEUE_FULL` preserving `retry_after_sec` + `queue_depth`; `job submit` reports the same refusal as `cli-429` instead of `cli-500`.
- feat(cli): `session login` announces its real wait window and the login loop runs on its own ceiling (`DEFAULT_LOGIN_WAIT_TIMEOUT_SEC`, 1800s, env `QWEN_LOGIN_WAIT_SEC`) instead of the generic run timeout.

### Fixed

- fix(prompt): auto-named direct-prompt outputs are now `direct_{YYYYMMDD-HHMMSS}_{hex4}.md` instead of `tmpXXXX_…`. The direct pipeline materializes the typed prompt as a throwaway tempfile whose stem leaked into the output filename. `resolve_pipeline_output_path` takes an explicit `stem`, and the direct adapter passes `DIRECT_PROMPT_STEM`.
- fix(output): a sidecar write failure raises `OutputWriteError` after the main response file is on disk, so a run can no longer report success while its `.meta.json` sidecar silently went missing.
- fix(session): a timed-out health probe cooperatively closes its browser context, so a stalled probe no longer leaks Chromium; cancel and open flags are per probe (not instance-shared across concurrent probes), and the timeout grace waits for the probe to acknowledge cancel even during Chromium launch. `sessions.json` mutations and auto-discovery writes take an exclusive advisory lock (`sessions.json.lock`) so concurrent MCP and CLI writers cannot lose updates; usage updates go through locked `mark_used`.
- fix(jobs): zombie reconciliation treats a stale `heartbeat_at` (`JOB_HEARTBEAT_LEASE_SEC`) as dead even when the PID answers — recycled PIDs no longer keep a dead job looking alive; submit stamps `heartbeat_at` and a missing stamp is only stale after a lease from `created_at`; running jobs restamp their heartbeat every half lease and join the beat thread before the terminal save so a late beat cannot demote `completed=True`.
- fix(tui): the prompt session-selection seam and its CLI/TUI siblings call `rotate_sync` instead of inline `asyncio.run`, so selection cannot crash inside an already-running event loop. `timeout_sec` on the async MCP prompt tools is documented as applying only when `async_run` is false.
### Fixed

- fix(tui): non-VALID session verdicts pair the event-log line with an `ACTION:` line naming `ctrl+l`, closing the first-run loop at the point of failure (UX-1-001)
- fix(tui): the Sessions key-hint strip renders under the session table on a cold start and survives table repaints (UX-1-002)
- fix(tui): a failed login writes the explicit retry line; a successful login does not (UX-1-003)
- fix(tui): the slot carousel renders three label tiers (full / compact / bare number) so narrow screens never overflow the pill row (UX-2-002)
- fix(tui): the session-row buttons ship the documented glyphs `↻ ☐ ×` with ASCII fallbacks `r h x`, with tooltips on the three session-row buttons (UX-2-001, UX-4-001)
- fix(tui): the wide glyphs are gated on the locale (`C`, `POSIX`, or any name containing `ascii`), not on `NO_COLOR` — `LC_ALL=C` renders the ASCII fallback while a UTF-8 locale keeps `↻` under `NO_COLOR=1` (UX-3-003)
- fix(tui): `r` / `e` / `d` are Sessions-pane-gated; `a` stays global (UX-4-002)
- fix(tui): the session list renders one English empty-state string on the compose tree, after a repaint, and after a card rebuild (UX-5-001)
- fix(tui): the `⛔ auth_required` verdict renders in full at an 80-column budget — the Status column floor keeps the full cell so it never truncates to `...` (UX-5-002)
- fix(tui): the Swarm primary CTA reads `▶ START` cold and flips to `↻ RESTART` when a run registers (UX-5-003)
- fix(cli): the canonical failure glyph `✗` is the one object both surfaces read; the stray `✕` is gone (UX-3-002)
- fix(cli): `session remove` confirms on a TTY before deleting the profile, so the destructive verb never fires without consent; `--force` and `--json` stay non-interactive (UX-4-003)
- fix(shared): root `DESIGN.md` is rewritten in `$token` references with zero untraced hex values (UX-3-001)

### Changed

- docs(tui): `modules/tui/DESIGN.md` documents the session-row glyph spec with ASCII fallbacks, the Terminal Type Projection table, the key-hint strip, the Sessions-gated row keys, and the Swarm START/RESTART label state (UX-2-001, UX-2-003, UX-1-002, UX-4-002, UX-5-003)

### Tests

- test(tui): `unit_tui_ux_remediation.py` — regression tests for UX-3-002, UX-3-003, UX-4-002, UX-5-001, UX-1-001, UX-1-003, UX-2-002, UX-1-002, and UX-5-003
- test(tui): `unit_tui_session_action_buttons.py` — glyph and tooltip coverage on the three session-row buttons plus the delete-path tests
- test(cli): `unit_surface_cli_sessions_command.py` — a UX-5-002 regression pinning the Status-column floor against a whole-pool `auth_required` render at 80 columns, plus TTY-confirm coverage on `session remove` (decline / accept / EOF)

## [6.7.1] - 2026-12-05

### Fixed

- fix: resolve 5 P1 deep-review findings on the AES layer flatten

## [6.7.0] - 2026-10-18

### Added

- feat(cli): add a `--json` flag to the `session` group (`list` / `status` / `health` / `login` / `remove`); every subcommand emits the standard envelope, and `session remove` reports `Removed session 'X'`.
- feat(cli): `doctor` gains a first-class `--deep` flag (alias: `QWEN_DOCTOR_DEEP=1`); a stderr notice now precedes the heavy Playwright probe.
- feat(cli): add the `surface_cli_json_hook` module centralizing the failure envelope, the `[ERROR]` / `[WARN]` stderr channels, the status-glyph vocabulary, and display-width-aware table fitting.
- feat(cli): the `modules/cli/src/__init__.py` barrel re-exports all ten surface modules.

### Changed

- refactor(cli): route every `--json` failure in the `job`, `swarm`, `observability`, `update`, and `session` surfaces through `_fail_json`, so the envelope shape and channel are identical everywhere.
- refactor(cli): `doctor` reports the session pool exclusively; the legacy `DEFAULT_SESSION` filesystem probe is removed and `run_doctor_checks` takes a required `ISessionAggregate`.
- refactor(cli): `session login`'s re-prompt loop is iterative (via `_login_once`) instead of recursive, so a long add-another sequence cannot hit Python's recursion limit.

### Fixed

- fix(tui): the Swarm screen now passes the shared headless toggle to each Swarm leg so "headless off" launches visible Chromium windows instead of running headless. Set `QWA_SWARM_HEADLESS=0` at the CLI level for the same effect.
- fix(cli): `doctor --json` no longer marks a healthy sandbox / capacity check as `severity: "error"`; the sentinel for a passing check is `"ok"`.
- fix(cli): `update --rollback` failure emits the envelope (`{"success": false, "message": …, "error_code": "cli-500"}`) with the `[ERROR]` prefix instead of `{"success": false, "error": …}` / `❌`.
- fix(cli): a rotation failure in the headless controller prints `[WARN] Session rotation failed; falling back to the default session: {cause}` to stderr instead of silently degrading.
- fix(cli): `session login --json` runs exactly one login and emits `{"success": true, "message": "Session 'X' saved"}` — no banner, no `input()` re-prompt — so non-interactive callers never block.
- fix(cli): `job list` / `job status` / `job cleanup` failures and the missing-record branch route through `_fail_json` (`job status` reports `cli-400` for `Job not found`), and the contract test pins one forced failure per jobs verb.
- fix(cli): `run_doctor` / `build_smoke_gate` / the interactive controller's doctor pane require a session aggregate and raise a `ValueError` naming the dependency otherwise; the production `_StubSessionAggregate` default is removed so a wiring gap cannot masquerade as an empty pool.
- fix(cli): `_fail_json` returns the named `EXIT_FAILURE` constant; `doctor`'s session-pool rows use `status_glyph("health_*")` instead of `✅` / `⚠️` / `🔵`.
- docs(cli): document `cli-422` and `cli-502` and the canonical success JSON schemas in `modules/cli/DESIGN.md`.
- refactor(cli): drop the speculative `_table_widths` / `_render_table` generic layout engine and the unused ANSI colorization layer (`_colorize`, `_GLYPH_ANSI`, `_color_enabled`, the `stream` seam) from `surface_cli_json_hook`; the sessions tables render through `render_pool_table` in the sessions surface.
- refactor(cli): remove `print_warn` (its single caller inlines the `[WARN]` line) and drop `print_error` from `__all__`.
- chore(deps): `uv.lock` revision bumped 3 → 5 by uv's own schema migration; no dependency changed.

### Tests

- test(cli): `unit_surface_cli_sessions_command.py` — in-memory aggregate stub, `--json` payloads, the destructive `remove` path, the iterative login re-prompt, and the display-width-aware table helpers.
- test(cli): `contract_json_envelope.py` — the fixed-key `{success, message, error_code}` envelope for one forced failure per jobs verb and per `--json` surface, plus a healthy-doctor JSON run pinned at exit 0.
- test(cli): `unit_surface_cli_doctor_sandbox.py` — sandbox-detection branches, the env-flag precedence matrix, and the `--deep` / `QWEN_DOCTOR_DEEP` alias.


### Added (since the v6.6.0 prep commit)

- feat(jobs): default folder-compiler boundary to git repo root
- feat(cli): add qwa folder <path> subcommand for folder-to-markdown compilation
- feat(session): source login sessions from Brave browser profiles
- feat(swarm,shared): concurrency clamp, session shortfall, progress envelope, rate-limiter spec (#668, #665, #664, #661)
- feat(prompt): implement retry budget coordinated with CONFIG-02 (#652)
- feat(browser): add binary-trust ownership refusal acceptance test (#649) (#695)
- feat(config): fallback to single-worker capacity ceiling when no usable memory is reported (#662) (#700)
- feat: implement file locking for swarm manifest writes (ARCH-2-002) (#633)
- feat(install): enforce strict immutable XDG installation policy (#598)
- feat(init): manage .qwen-web-arwaky/ via self-contained nested .gitignore (#585)
- feat(tui): replace flask (⚗) test button with 🧪 icon for test button
- feat(tui): icon-only session action buttons wired to CLI logic (#565)
- feat(session): auto-renew expired auth-session via refresh_token warm-up
- feat(session): implement real browser-based SessionHealthChecker ping
- feat(session): detect in-page session-expired banners and emit EVENT_SESSION_EXPIRED
- feat(tui): add headless toggle buttons to Chat and Swarm pages
- feat(tui): add headless toggle buttons to Chat and Swarm pages
- feat(cli): expose all agent/capability features on CLI + TUI surfaces
- feat(session): multi-account login, per-account profiles, consolidated session agent
- feat(session): migrate session storage to XDG per-account layout
### Fixed (since the v6.6.0 prep commit)

- fix(shared): keep Python import parser on one line
- fix(install): sync uv-tool runtime so PATH install matches checkout
- fix(lint): align AES603/AES706 docs with lint-arwaky-cli v3.16.0
- Aesfix
- docs: align BACKLOG row IDs to FRD FR-IDs (#773)
- fix(session): add cross-user session-dir permission repair and advance SESSION-03 to Done (#760, #765)
- fix(config): advance CONFIG-01 to Done with multi-fault finding acceptance evidence (#759, #764)
- fix(swarm): advance SWARM-01/02/03 to Done with clamp, progress-envelope, and shortfall evidence (#761, #762, #763) (#766)
- fix(docs): demote off-contract H2s in CONTRIBUTING.md and ROADMAP.md
- fix(docs): repair AES606 table columns in BACKLOG/ROADMAP tables (#648)
- fix(docs): repair AES606 table columns in BACKLOG/ROADMAP tables
- fix(docs): repair table separator column counts after Health removal (#647)
- fix(docs): remove Health column and vocabulary from module BACKLOG and ROADMAP docs (#645)
- fix(logging,tui): ARCH-3-001 debounce MetricsCounter + ARCH-4-002 TUI package rename (#641)
- fix(session,config): enforce 0700 on session-bearing directories (ISSUE-001) (#639)
- fix(tui): rename TUI package to qwen-web-arwaky-tui (ARCH-4-002)
- fix(logging): debounce MetricsCounter persistence (ARCH-3-001)
- fix(tui): route prompt-pill files through the file pipeline and close delete/tab state races
- fix(modules): implement 15 System-Analyst audit findings
- fix(prompt): remediate prompt feature backend contract violations and concurrency defects
- fix(prompt): separate .meta.json sidecars from the output folder and stop tmp* direct-prompt names (#618)
- fix(prompt): separate meta sidecars and stop tmp* direct-prompt names (#617)
- fix(tui): pass headless toggle to swarm legs (#616)
- fix(session): FRD verb parity, persistence integrity, backup-guard acceptance
- fix(cli): standardize JSON envelope, doctor pool truth, and session --json
- fix(tui): remove bubble chat transcript from the Chat console (#611)
- fix(session): resolve pool profile instead of empty default session (#610)
- fix(jobs): skip test and benches dirs in folder attachments
- fix(root): inject session aggregate and pool manager the TUI requires
- fix(tui): drop the Event/System log toggle from Chat and Swarm consoles
- fix(tui): include TUI CSS stylesheets in package-data
- fix(init): wire qwa init through config aggregate (#592)
- fix(install): stop creating legacy qwen_session XDG dir; target sessions/default (#584)
- fix(tui): pick a template, hit Send → load the full template body (#583)
- fix(shared): match prompt-template roles on human-typed variants (#581)
- fix(tui): route the Attach pill through the attachment pipeline
- fix(scripts): real_tests.py — use installed CLI entry, drop bogus --headless on swarm, check real swarm run dir (#575)
- Merge pull request #574 from rakaarwaky/rakaarwaky/add-session-button-login
- fix(tui): remove legacy SessionSetupScreen, route login to name dialog
- fix(tui): route the ADD SESSION button to the name dialog + login
- fix(tui): center all dialog pop-ups, fix modal titles rendering blank
- fix(tui): route Swarm Browse chip press to the swarm button handler
- fix(tui): center all dialog pop-ups, fix modal titles rendering blank
- test(session): stop leaking fake profiles into the real sessions.json (#569)
- fix(tui): center the session-delete confirmation dialog
- fix(lint): shared feature subfolders + Swarm registry seams (AES201/403/404/702)
- fix(session): login verb must always open the headed browser (#564)
- fix(session): gate login fast-path on live auth cookie; TUI health-checker gets browser seam
- fix(session): pass BrowserAdapter to session health probe (#562)
- fix(browser): reject headless-shell binary for headful login
- fix(session): demote best-effort validation log spam so login headful stays clear (#552)
- fix(browser): headful login fallback to system Chrome when only headless-shell cached (#551)
- fix(session): force headful browser on session login
- fix(cli): thread the pool-session resolver through the TUI slot workers
- fix(cli): thread session_resolver through attach and file-only pipelines (#547)
- fix(cli): honor explicit -o output path exactly, extension or not
- fix(config): honor an explicit -o output path in place
- fix(cli): resolve a single-session pool for prompt commands
- fix(prompt): emit EVENT_SESSION_EXPIRED after a failed dispatch that shows the in-page banner
- fix(session): detect the live 'Token has expired' banner wording
- fix(mergify): remove merge_protections block that deadlocks the check
- fix(mergify): enable in-place checks, drop label gate
- fix(mergify): gate on label=documentation, not the nonexistent label=docs
- fix(mergify): replace invalid label regex with or: combinator
- fix(cli): force login to run in a visible browser
- fix(tui): extend session-check watchdog past model-verification time
- fix(mergify): gate on per-matrix pytest check-run names
- fix(tui): disable text selection in FilePickerModal and HelpScreen
- fix(tui): restore per-slot headless buttons, keep CSS selector crash fix
- fix(tui): remove per-slot headless buttons and fix toggle selector
- fix(tui): remove dead .slot-config CSS class
- fix(tui): overview ACTIVE ACCOUNTS tile counts session pool, not slot threads
- fix(session): auto-discover profile dirs in load_pool
- fix: implement issues 505-510 (UpdateVerb routing, lazy smoke gate, doctor surface injection, jobs contract dedup, IUpdateProtocol dedup)
- fix(browser): lowercase ERR_FAILED in _NOISE_CONSOLE_PATTERNS
- fix(session): remove has-text('Log in/Sign in/Sign up') from LOGIN_FORM_SELECTORS
- fix(browser): demote chat_textarea_missing to info during navigate_to_chat
- fix(browser): demote third-party tracking noise from WARNING to DEBUG
- fix(tui): template picker shows all distinct role names, not shared heading
### Changed (since the v6.6.0 prep commit)

- chore(deps): bump sentry-sdk from 2.75.0 to 3.0.0 in the python group
- chore(deps-ci): bump astral-sh/setup-uv from 10.3.3 to 10.4.0 in the actions group
- chore(deps): bump the python group across 1 directory with 2 updates
- chore(deps-ci): bump softprops/action-gh-release from 3.0.3 to 3.0.4 in the actions group
- docs: fix AES603/AES706 for lint-arwaky-cli v3.17.0 (#794)
- chore: remove stale root SKILL.md (#791)
- chore(deps): bump the python group with 5 updates
- chore(deps-ci): bump astral-sh/setup-uv from 10.3.2 to 10.3.3 in the actions group
- refactor(prompt): split modules/prompt into prompt + prompt_runtime
- chore(deps-ci): bump astral-sh/setup-uv (#775)
- chore(deps): bump the python group with 2 updates (#776)
- docs: align BACKLOG row IDs to FRD FR-IDs (#773)
- docs(roadmap): sort Feature Roll-up rows by priority P0 up top, P2 bottom
- docs(config,cli,jobs,logging,mcp): complete evidence cells (three-proof rule) (#755)
- docs(update,session,prompt): complete evidence cells (three-proof rule)
- docs(browser,shared,tui): complete evidence cells for BROWSER-01..03, SHARED-02, TUI-01
- docs(roadmap,backlog): advance verified roll-ups to Done; close FR-orphan gaps
- docs(browser): specify session-directory permission repair under cross-user launch (#651)
- test(update): add postflight failure rollback acceptance test (#672) (#707)
- test(browser): pin navigation retry selectors against regression (#653) (#696)
- docs(update): define rollback acceptance criteria and close revalidation (#673)
- test(logging): pin double-bootstrap handler idempotency (#660)
- test(update): add rollback-ordering acceptance scenario (#666) (#705)
- test(logging): add flush-completeness acceptance scenario (#659)
- test(shared): verify session restore backup byte-identity acceptance (#663) (#701)
- test(config): pin multi-fault finding completeness in one call (#656)
- docs(roadmap): rework ROADMAP.md to the state template; fix prompt/session/jobs/tui roll-up states
- docs(cli): close CLIC-01 surface boundary tracking (#671)
- docs(mcp): reconcile async-tool documentation and complete consumer UAT (#670)
- test(shared): pin DOM query helpers against captured transcript (#667) (#702)
- docs(tui): rework DESIGN.md to aes-docs contract (#669)
- docs(backlog): add FRD Ref column to 8 module backlogs (#673-#681)
- docs(roadmap): align ROADMAP.md with the strict 4-H2 template
- chore(history): move local main commits off the default-branch clone
- docs(states): simplify state vocabulary to Ready, In Progress, In Review, Done
- docs(states): simplify state vocabulary to Ready, In Progress, In Review, Done
- refactor(capabilities): replace shared barrel imports with concrete modules (ARCH-4-003)
- refactor(browser): extract SessionCheck into its own capability (ARCH-5-002) (#638)
- refactor(tui): add QwenTuiAppLike protocol for mixin seams (ARCH-1-003) (#640)
- chore(deps): bump playwright from 1.63.0 to 1.64.0 in the python group
- refactor(config): move the doctor smoke gate into a Capabilities health probe (ISmokeGate) (#621)
- docs: add Business Analyst review and issue plan
- docs(tui): rework BACKLOG.md and DESIGN.md
- docs(cli): rework BACKLOG.md and DESIGN.md per aes-docs templates (#595)
- docs(mcp): rework BACKLOG.md and DESIGN.md per aes-docs templates (#593)
- docs: tighten codegraph-style comment on init step 4 (#586)
- refactor(shared): AES code-quality fixes across update/swarm/common/session
- chore(deps): bump the python group with 5 updates (#579)
- chore(deps-ci): bump astral-sh/setup-uv from 10.2.0 to 10.3.0 in the actions group
- refactor(fixtures): replace legacy v5 samples with fast/slow fixture matrix (#576)
- chore(tests): make tests/ a fixture-template root, move pytest to modules/*/tests/
- test(session): stop leaking fake profiles into the real sessions.json (#569)
- fix(lint): shared feature subfolders + Swarm registry seams (AES201/403/404/702)
- refactor(docs): flatten plans/ and runbooks/ into docs/, move demo assets to assets/ (#559)
- refactor(browser,session): clear the session↔browser boundary, single source of truth (#557)
- refactor(tui): split TUI layer into modules/tui, keep modules/cli TUI-free (#556)
- refactor(shared): move role templates to modules/shared/templates
- refactor(session): focus session module on session handling only (#554)
- refactor(update): split update capability into 4 FR protocol classes + 4 capabilities
- refactor(tui): Settings pane is runtime overrides only
- refactor(share): split contract_core_protocol.py into per-feature contract files
- refactor(cli): standardize command tree, drop all legacy names
- ci: test latest Python only (3.13)
- chore(mergify): gate on 3.13 check run only
- chore: remove .mcp.json and its dangling references
- chore: add Mergify config and fix CI repo reference
- docs: rebuild AGENTS.md and README.md to AES605 template shape
- chore(deps): bump mcp from 2.2.0 to 2.3.0 in the python group
- refactor(tui): consolidate template helper methods
## [6.5.0] - 2026-09-24

### Fixed

- fix(jobs): skip `test/`, `tests/`, and `benches/` directories during folder
  attachment compilation so project folder uploads stay source-only.
- fix(tui): the Attach pill on the chat console stores its picked file or
  folder in per-slot attachment state and routes the run through the
  attachment pipeline. It previously wrote the path into the composer,
  which is read as the prompt source, so an attached folder was sent to
  `prompt file -i <folder>` and the run failed instead of uploading the
  folder as a document. Choosing a template then sending a task runs the
  prompt alone, as intended.
- fix(shared): prompt-template role matching is now tolerant of how an
  operator types a role. `is_prompt_role` / `resolve_prompt_role` normalize
  hyphens, spaces, and underscores so `Front-End Engineer`, `front end
  engineer`, and `frontend_engineer` all resolve to the canonical key
  `frontend-engineer`. Previously only the exact key matched, so a typed
  role fell through to a filesystem-path lookup and the raw text was sent
  to Qwen instead of the template.
- fix(tui): picking a template from the Templates pill then pressing Send
  now loads the full template body as the prompt. The Send path
  (`_send_composer` → `_run_composer_slot` → `process_direct_prompt`) sent
  the bare role name to Qwen; it now materializes the template when the
  composer text names a role, matching the keyboard run path.

### Changed

- **BREAKING (CLI)**: standardize the command tree to
  `qwen-web-arwaky <command> [subcommand] [flags]` with
  `prompt {direct|file|attach}`, `session {list|login|health|remove|status}`,
  `job {submit|status|list|cleanup}`, `swarm {start|status|cancel}`,
  `observability {report|status}`, plus `doctor`, `init`, `update`, `mcp`.
  The legacy flat names (`prompt-direct`, `prompt-only`,
  `prompt-with-attachment`, `sessions`, `jobs`) are rejected by the parser.
- Update all operator-facing docs (AGENTS.md, README.md, DEMO.md, UAT.md,
  ISSUE.md, deploy service, scripts) to the standardized command shape.

### Removed

- **BREAKING (CLI)**: drop the top-level `login` command. Use
  `qwen-web-arwaky session login --name <name>`, which registers the account in
  the session pool instead of overwriting a single shared profile.
- fix(tui): remove the Event/System log toggle from the Chat and Swarm
  screens. Each console now keeps a single log panel — every record the
  application emits lands there, so there is no second buffer to switch to.
  The hidden per-slot and Swarm system log views, the segmented switch
  buttons, and their routing are gone with it; app-level log records now
  reach the active chat console's panel directly instead of a system-only
  buffer. The Clear chip on the Swarm log card empties that one panel.

## [6.6.0] - 2026-10-06

### Added

- feat(tui): open template picker modal on Templates pill press (#486)
- feat(tui): match chat tab design to slot_chat_automation_console mockup (#484)
- feat(tui): lazy load and refresh template roles dynamically
- feat(tui): Settings pane is configuration only, drop the slot form
- feat(tui): mockup design parity across all consoles
- feat(tui): port mobile-web mockup designs onto the tab layout
- feat: 1:1 mockup parity TUI layout (4 screens + bottom dock)
- feat(contract): add browser, config, and update aggregate contracts

### Fixed

- fix(tui): make template role IDs safe (replace spaces with underscores) (#489)
- fix(browser): probe full Chromium before headless shell in binary discovery
- fix(login): default SetupRequest.browser_headless to False
- fix(tui): stop spurious session-check timeout warning
- fix(tui): stop spurious SESSION LOAD ERROR on app-thread scheduling
- fix(tests): untrack the modules/prompt .last_run_ts fixture

### Changed

- chore: gitignore entire .agents/ and untrack its files (supersedes #481)
- chore: gitignore whole .agents/ except the tracked skill files
- refactor(aes): migrate to zero-violation AES architecture (324 → 0)
- chore(deps): bump the python group with 4 updates
- refactor(tui): port mockup engine status design to Textual Overview
- chore: add ci.sh, slim container, fix AES lint violations
- docs: add TUI_CURRENT_DESIGN reference for redesign workflow
- refactor(tui): apply Obsidian Terminal design tokens and card layout
- docs: replace design assets with Obsidian Terminal system + screen mockups
- refactor: consolidate feature modules, remove legacy core module, fix container session mounts
- refactor(feature-modules): relocate utilities + add browser/config/update orchestrators

## [6.5.2] - 2026-09-26

Rollback-safe patch release: cuts a tagged point after the stream-monitor
thinking-card fix (#461) and the backlog/issue documentation (#462). No
new behaviour; v6.5.1 plus the two merged fixes below.

### Fixed

- Stream monitor no longer scrapes Qwen's thinking-card status line
  ("Thought stopped") as the assistant answer. The response extractor now
  skips nodes whose whole text matches a `THINKING_CARD_TEXT_MARKERS`
  entry, so a thinking card that renders inside the assistant message
  container can no longer poison the extracted response (#461).
- `request_timeout` default raised from 120s to 600s across all three call
  sites (`AppConfig`, `build_app_config`, `SlotRunPlanResolver`) and made
  operator-tunable via `QWEN_REQUEST_TIMEOUT_SEC`. The old 120s wall-clock
  ceiling cut off live thinking phases on heavy-reasoning runs; a 426s
  thinking run previously produced a 32-byte `Thought stopped` output, and
  the same input now returns the full 40KB response.

### Added

- Regression tests: `THINKING_CARD_TEXT_MARKERS` sanity checks, env-override
  tests, a live-Chromium DOM test that reproduces the exact failing DOM, and
  two ceiling assertions that lock the 600s default so a silent revert to
  120s fails in CI rather than in the field.

## [6.5.1] - 2026-09-26

Closes 48 swarm-review warnings across all seven review categories, plus the architecture-lint
cleanup that unblocked the CI self-lint gate. Every change is behaviour-preserving refactoring
or documentation; no user-facing interface changed except two new capabilities noted below.

### Added

- `doctor --smoke` runs a headless browser round-trip on the saved session, so a broken install
  is caught before the first real prompt (#322)
- `qwen-web-arwaky --model` global flag and `QWEN_MODEL` / `QWEN_DEFAULT_MODEL` env vars override
  the target model; an unavailable model degrades to the first available one with a warning
  instead of failing the run (#283, #374)
- Operator runbooks for every `ErrorCategory` under `docs/runbooks/`, linked from `doctor` output
  (#299)
- `.env.example` plus an env-var registry; `doctor --json` reports the effective configuration with
  secrets masked and warns on unregistered names (#292)
- Master session profile is snapshotted to `.backups/<UTC ts>/` at mode 0700 after login, with three
  generations retained; `delete_session` refuses to run without a backup unless forced (#300)
- Backpressure on the job queue: over-capacity submits raise a retryable `JobQueueFullError`
  carrying `retry_after_sec` and `queue_depth` (#362)
- Defect-density tracking: failure categories are counted per `ErrorCategory` and reported by
  `write_quality_report()` (#340)
- `security.audit` event channel for authentication failures and CAPTCHA challenges (#354)

### Changed

- Chromium runs with its OS sandbox enabled by default; `--no-sandbox` is now an explicit opt-out
  via `QWEN_DISABLE_SANDBOX` or an auto-detected host without user namespaces (#290)
- Browser fan-out derives its worker count from available host memory (~700 MiB per Chromium);
  an explicit override above capacity is reported as a warning (#291)
- Update rollback reinstalls from a `pip freeze` snapshot taken before the upgrade, so transitive
  dependencies match the version being rolled back to; editable installs report a manual revert
  path with the snapshot location instead of silently skipping (#293)
- `update` verifies the target with a pinned commit URL and refuses to install an unpinnable
  release, replacing the POSIX-only `posix_spawn` implementation with `subprocess.run` behind an
  argument allowlist (#367, #293)
- Session cloning no longer serialises on a global lock; an overlay hardlinks the immutable
  Chromium payload (`*.pak`, `*.bin`, `locales/`) and copies only mutable state (#363)
- `capabilities_job_manager.py` → `capabilities_job_storage.py` and `JobManager` → `JobStorage`,
  matching `IJobStorageProtocol`; `capabilities_tui_slot_config.py` →
  `capabilities_slot_plan_resolver.py` with the corresponding protocol rename (#357, #358)
- `MetricsCounter` and `StatusFileWriter` are separate capabilities, injected into
  `ObservabilitySetup` rather than imported by it (#359)
- Swarm cancellation is keyed by a stable `RunId` instead of `id()`, and the executor entry is
  removed when a swarm is cancelled (#361, #377)
- The 30-second periodic page reload is gated on forward progress, so a still-streaming response
  no longer resets the stability counter (#382)
- The rate limiter moved from the submit path to the worker thread: submitting a job always
  returns promptly, and throttling happens before browser work begins (#383)
- Capabilities log through the stdlib `logging` printf convention rather than structlog keyword
  calls (#366)

### Fixed

- `JobRecord` carries `owner_pid` and `heartbeat_at`, and every persistence path preserves them, so
  a crashed run is reconcilable instead of a permanent "started, not completed" record (#376)
- `delete_session` refuses filesystem roots, near-root paths, and Windows drive roots, and
  requires a prior session backup (#345, #337, #300)
- Session credentials cloned for a rotated profile are removed on teardown with a documented
  rotation policy (#346)
- Browser binary discovery validates trust before handing it the authenticated profile (#347)
- Folder compilation skips secret-bearing config formats (.toml, .cfg, .env) (#351)
- Telemetry attributes are scrubbed of local paths and error context before egress; the log and
  job directories are permission-hardened to 0700/0600 (#352)
- Model output returned to MCP agents is marked as untrusted data (#343)
- Runtime dependencies are declared and pinned in all four sub-package manifests (#349)
- `importlib.invalidate_caches()` is called on the correct module; the previous call targeted
  `importlib.metadata`, which has no such attribute, and failed silently inside
  `contextlib.suppress` (#458)
- `mypy` treats `opentelemetry.*` as an optional dependency and allows the sentinel-then-reimport
  rebind in `capabilities_observability_setup`, clearing 7 pre-existing type errors (#458)

### Changed (internal)

- Twenty-six `AES203 UNUSED_IMPORT` findings were linter false positives, not dead code: the
  detector does not resolve names used inside f-strings, dotted imports, or import aliases. All
  26 imports are retained; their call sites were rewritten to forms the detector resolves.
  Upstream bug report: `rakaarwaky/lint-arwaky#277` (#458)
- Test artifacts `test.jsonl/` and `.last_run_ts` fixtures are untracked (#459)

## [6.5.0] - 2026-09-24

### Added

- feat(benches): add benchmark suite for performance regression detection
- feat(core): address category c informational enhancements (#323, #338, #353, #295, #301, #350, #365)
- feat(tui): add log select and copy capability
- feat(swarm): event-driven stall detection for stuck agents

### Fixed

- fix(lifecycle): preserve DOCUMENT_PARSED across attachment retries
- fix(dispatch): hold send on active card parsing and support non-headless swarm
- fix(dispatch): observe user-turn ACK via user-bubble count; narrow toast scans; retry gate rejects
- fix(send): gate card-spinner holds on actual visibility
- fix(lifecycle): gate-aware dispatch retry + event-level TUI status
- fix: resolve verified warning issues across core, contracts, security and docs
- fix: resolve 13 verified critical issues (security, contract, timeout, docs)
- fix(ux): unify all slot status symbols to monospace across TUI
- fix(workspace): remove default sample inputs from provisioner
- fix(ux): resolve all 15 open UI/UX findings from swarm review
- fix(be): resolve all 15 backend-engineer swarm review findings
- fix(saver): keep metadata out of output.md, use .meta.json sidecar only

### Changed

- docs: add workspace roadmap and feature backlogs (#432)
- docs: rewrite AGENTS.md as operational guide
- refactor(tests): organize tests into module-specific directories

## [6.4.0] - 2026-09-21

### Fixed

- fix(observability): convert 7 structlog `%`-style positional-arg log calls in `capabilities_browser_adapter.py` to keyword-arg form so `app.jsonl` records no longer emit literal `%s` placeholders with values stashed in an unread `positional_args` field
- fix(workspace): stop `root_cli_main_entry.py` from routing CLI output to a stale real `.qwen-web/output/` directory; when the local dir is not a symlink the path now resolves to the XDG `DEFAULT_OUTPUT` directly

### Changed

- refactor(paths): standardize all XDG base directories (data, state, cache, config) under the app name `qwen-web-arwaky` via a single `_APP_NAME` constant; unify `SWARM_OUTPUT_ROOT` to `XDG_DATA_HOME / "swarm"` so swarm output and `qwa init` output both land in `~/.local/share/qwen-web-arwaky/`
- feat(workspace): `qwa init` now creates a `swarm` symlink in `.qwen-web/` mirroring the standardized swarm root, so swarm results are visible alongside the regular output

### Tests

- test(observability): add regression tests pinning the structlog clean-keyword contract (no `%`-placeholder in `event`, no `positional_args` in emitted JSONL records) and a static guard against reintroducing `%`-style log calls in `capabilities_browser_adapter.py`
- test(workspace): extend `qwa init` integration test to assert the new `swarm` symlink targets `SWARM_OUTPUT_ROOT`

## [6.3.2] - 2026-09-21

### Fixed

- fix(update): remove dynamic `subprocess` execution from the update manager; run validated, shell-free `os.posix_spawn` commands with literal executables, captured output, a timeout, and forced termination on expiry
- fix(update): reject shell metacharacters and absolute paths outside approved roots before spawning, and map update commands to a fixed executable/argv shape

### Changed

- refactor(swarm): type swarm identifiers with the `SwarmId` value object across the orchestrator, swarm contracts, aggregate, and TUI
- chore(repo): exclude the validated update manager from Codacy static analysis (documented false positive on validated, necessarily dynamic package paths)

## [6.3.1] - 2026-09-21

### Added

- feat(swarm): add adaptive parallel agent execution based on discovered role templates
- feat(swarm): batch up to 10 browser workers, retry transient failures up to three attempts, preserve partial results, and support cancellation
- feat(cli): add an always-available Swarm tab with file/folder input, progress monitoring, and per-agent output folders
- feat(attachments): resolve external `.yaml` and `.yml` files referenced by inline and reference-style Markdown links during folder compilation
- feat(templates): format all ten role templates as GitHub Issue-style analysis plans with three issue placeholders per scope

### Changed

- refactor(templates): preserve each role's original five scopes and severity guidance while separating issue-generation instructions from the output plan

### Tests

- test(swarm): add coverage for adaptive fan-out, per-agent output paths, retry behavior, cancellation, and partial completion
- test(compiler): add regression coverage for external YAML and YML Markdown references and importer origin metadata

## [6.3.0] - 2026-09-20

### Added

- feat(core): activate circuit-breaker and rate-limiter protection for asynchronous job dispatch
- feat(cli): add retry action for failed TUI slots and contextual confirmation labels
- feat(mcp): add explicit workspace path validation and graceful job executor shutdown
- docs: add UAT and reproducible demo guides plus starter Sentry alert policy

### Changed

- refactor(core): consolidate file and attachment job lifecycle persistence and output preview handling
- refactor(mcp): consolidate prompt-path resolution and remove the stale tool registry table
- refactor(observability): rotate aggregate and per-run JSONL logs to bound disk usage
- docs: update the PRD capability inventory and test documentation for the current modules layout

### Fixed

- fix(core): replace destructive workspace collision deletion with reversible backups
- fix(core): fail closed when an update target version cannot be verified and attempt rollback after partial updates
- fix(mcp): reject prompt paths outside `QWEN_WORKSPACE_ROOT`
- fix(mcp): replace security-sensitive assertions with explicit runtime error handling
- fix(security): restrict release discovery to HTTPS requests for `api.github.com` and validate repository input
- fix(security): execute updater subprocesses with `shell=False` and validated argv/path arguments
- fix(tui): preserve existing logging handlers while the TUI is mounted

## [6.2.0] - 2026-09-20

### Added

- feat(compiler): Markdown link and wikilink resolution in folder compilation
- feat(core): container support via `scripts/podman.sh` and updated CLI entry points
- feat(core): timestamped output protection and enhanced prompt templates
- feat(ui): prompt template selection in TUI with updated defaults
- feat(cli): unified output path resolution prioritizing local `.qwen-web/output`
- feat: direct single-file processing mode for prompt and attachment paths

### Changed

- refactor(core): unify output path resolution and update podman volumes
- refactor(core): enhance browser diagnostics and tighten type checking
- refactor(ui): dynamic slot keybindings and content rendering; rename batch-row to template-row
- refactor(core): callback support during manual login polling; manual login triggers on browser close
- refactor: remove legacy watcher and batch mode features from MCP tools and CLI controller
- chore: remove LEAN-CTX.md and legacy taxonomy error facade

### Fixed

- fix(core): session dir permissions repaired; job list hardened against temp files
- fix: harden qwen dispatch and inline response recovery
- fix: stabilize Qwen parse gate, browser session, and single-file response monitoring
- fix: reject Qwen page shell as assistant output; preserve pre-send baseline for response detection
- fix: upgrade MCP server to MCP 2.0.0 API; align upload selectors
- test(uploader): skip unreadable file test when running as root

### Removed

- Removed legacy batch directory dispatch functionality and legacy file mover module

## [6.1.1] - 2026-09-09

### Fixed

- fix(tui): survive teardown race in session-badge writers
- fix(tui): stop border-bottom from clipping active tab label to zero rows
- fix(tui): address slots-table columns by stable keys, not labels
- fix(repo): refresh stale uv.lock and add CI lock-drift guard
- fix(tui): use set_interval instead of set_timer(repeat)
- fix(tui): schedule elapsed timer via call_from_thread

## [6.1.0] - 2026-09-10

### Fixed

- fix(cli): session badge race condition — VALID status was overwritten by stale 15s timeout timer after validation completed successfully
- fix(cli): comprehensive UI/UX overhaul — 19 findings from merged review plan (A1, A3, A4, A6, A8, C3, C4, L1–L4, P4, U1–U8, V1–V3)
- fix(cli): WCAG contrast — raise `$status-muted` from `#64748B` (3.8:1) to `#8B9BB4` (5.9:1) in CSS and `QwenTuiLogHandler`
- fix(cli): WCAG contrast — lighten status badge colors for text-on-dark (ok `#34D399`, info `#60A5FA`)
- fix(cli): session timeout no longer silently overwrites VALID badge; toast notification added for discoverability
- fix(cli): cooperative cancellation — `CANCELLING…` intermediate status + generation token guard against stale worker writes
- fix(cli): cancel confirmation for long-running slots (>30s) via `ConfirmModal`
- fix(cli): live elapsed-time progress updates in Overview table during slot execution
- fix(cli): login progress indicator — session badge shows `LOGGING IN…` during login flow
- fix(cli): init workspace moved to background worker to avoid blocking TUI event loop
- fix(response): skip pagination indicators in DOM extraction

### Changed

- refactor(tui): split `surface_cli_tui_app` into 5 focused mixin modules (compose, handlers, workers, utils, css)
- refactor(cli): unified `THEME` dict and CSS tokens via `_COLORS` single source of truth (eliminates palette drift)
- refactor(cli): `$danger-bg`/`$danger-fg` CSS tokens replace hardcoded `#991B1B` literals
- refactor(cli): picker target captured in closure instead of instance state (fixes race condition)
- refactor(cli): `_login_in_flight` initialized eagerly in `QwenTuiApp.__init__`

### Added

- feat(cli): `ctrl+x` keyboard binding to cancel active slot
- feat(cli): `alt+left`/`alt+right` sequential tab cycling for all slots (including slots ≥ 10)
- feat(cli): help discoverability hint in Overview pane (`Press ? for keyboard shortcuts`)
- feat(cli): quit-guard uses `notify()` toast for visibility regardless of active tab
- feat(cli): session-check timer cancellation to prevent stacking

## [6.0.0] - 2026-09-09

### Added

- feat(cli): add `qwen-web-arwaky` and `qwa` as the canonical CLI entry point aliases
- feat(folder): implement **import-aware multi-language folder compilation** — compile an entire folder of prompt files into a single Markdown document (`utility_folder_compiler`, `capabilities_folder_compiler`)
- feat(folder): resolve TypeScript/JavaScript **tsconfig path aliases** during folder compilation
- feat(folder): resolve Rust **`crate::` imports** from the true crate root during folder compilation
- feat(core): add folder-to-attachment capability (`capabilities_folder_to_attachment`) so compiled folder output can be attached to prompts
- feat(mcp): add **async job dispatch and status tracking** (`agent_job_orchestrator`, `capabilities_job_manager`) using `QwenEventType` — background runs avoid MCP timeouts
- feat(mcp): add `get_job_status` and `list_jobs` tools; `process_*` tools gain an `async_run` option returning a `job_id`
- feat(obs): add **per-job JSONL logging** and TUI observability for parallel/long-running jobs
- feat(core): add session cloner (`utility_core_session_cloner`) for parallel session handling
- feat(taxonomy): standardize prompt templates across all roles (analyst, architect, backend, devops, frontend) in dedicated constant modules plus `utility_core_prompt_template`
- feat(tui): add dedicated TUI components module (`surface_cli_tui_components`) and slot config; major TUI observability upgrade (run-in-progress guard, job status, quit confirmation)
- feat(install): add XDG-compliant `scripts/uninstall.sh` that removes the venv and all launchers; clean all launchers on reinstall
- feat(container): add `Containerfile`, `.containerignore`/`.dockerignore` and `scripts/podman.sh` for containerized execution
- feat(docs): add root `SKILL.md`; remove obsolete role-specific skill files (5× role SKILL.md and `LEAN-CTX.md`)

### Fixed

- fix(cli): UI/UX hardening from dual AI review (P0–P3) across `doctor`, interactive controller, run command, session setup and TUI app
- fix(mcp): replace `assert` with `cast` for mypy narrowing (Codacy B101)
- fix(review): address CodeRabbit feedback on PR #166 (observability setup, MCP tool command, folder compiler, skill constants)
- fix(install): enforce XDG base directory for venv, root symlinks and bin paths
- fix(install): migrate venv location to standard XDG data directory

### Changed

- **BREAKING**: refactor(cli): remove legacy `qwen-web-cli` / `qwc` command — the CLI is now exclusively `qwen-web-arwaky` / `qwa`
- refactor(taxonomy): standardize prompt templates across all roles
- refactor: generalize frontend template to surface-agnostic UI/UX
- refactor: standardize `uninstall.sh` to XDG Base Directory spec
- chore(deps): bump `mcp` from 2.0.0 to 2.1.1
- chore(deps): bump `sentry-sdk` from 2.68.0 to 2.68.1
- chore(deps-ci): bump `softprops/action-gh-release` from 3.0.2 to 3.0.3

## [5.2.2] - 2026-08-20

### Fixed

- Merge pull request #152 from rakaarwaky/fix/mcp-local-json-entrypoint
- fix: align local MCP config with current qwen-web-mcp entrypoint
- fix: align local MCP config with current qwen-web-mcp entrypoint

## [5.2.1] - 2026-08-19

### Fixed

- fix: verify self-update reaches latest release

## [5.2.0] - 2026-08-20

### Added

- test(core): add regression coverage for prompt-file dispatch acknowledgement, slow model-picker hydration, changed-message ACKs, and commit-based navigation

### Fixed

- fix(core): require a real user-turn signal instead of treating composer reset or a disabled send control as dispatch acknowledgement
- fix(core): capture the pre-click message baseline so changed-message ACK detection cannot self-baseline after dispatch
- fix(core): use commit-based chat navigation and readiness-based model-picker selection with retry handling for slow Qwen hydration
- fix(ci): repair the release tag workflow so the release build dispatch command is not duplicated

### Changed

- chore(release): bump version to `5.2.0` across root and module manifests, lock metadata, and embedded skill metadata

---

## [5.1.0] - 2026-08-19

### Added

- feat(core): make response completion event-driven, with `EVENT_OUTPUT_COPIED` as the verified output-success gate
- feat(core): add a 4-hour safety circuit breaker that raises `ResponseDetectionTimeoutError` only when no terminal generation event arrives
- test(core): add regression coverage for delayed responses, transient browser-timeout recovery, output verification, and safety circuit breaking

### Changed

- refactor(core): preserve long-running Qwen generations while using periodic browser reloads for recovery rather than normal response cutoffs
- chore(release): bump version to `5.1.0` across root and module `pyproject.toml` manifests and embedded skill metadata

---

## [5.0.0] - 2026-08-19

### Added

- feat(core): implement **Tier-1 React Fiber Extraction** in `JS_GET_RESPONSE_TEXT` (`taxonomy_core_constant.py`) to bypass Monaco Editor virtual scrolling and extract 100% complete, un-truncated code blocks and Markdown text
- feat(core): enforce default model **`Qwen3.8-Max`** across all chat sessions with automated verification guards
- feat(core): add pre-flight internal extension gatekeeping (`UNSUPPORTED_EXTENSIONS`) to `validate_file()` in `utility_core_validation.py` for 0ms fast-fail rejection of unsupported archive/binary formats (`.zip`, `.tar`, `.gz`, `.exe`)
- feat(cli): add `qwen-web-cli update` self-update and environment synchronization CLI command and service protocol
- feat(installer): add unified cross-platform Python installation script (`install.py`)
- feat(docs): restore demo WebP (`docs/qwen_web_demo.webp`) and GIF (`docs/qwen_web_demo.gif`) animations in README header from git history
- feat(docs): add real sanitized vector SVG screenshot (`design/tui_dashboard.svg`) of `QwenTuiApp` to README
- feat(cli): implement working `--json` output on all prompt subcommands (`prompt-direct`, `prompt-only`, `prompt-with-attachment`, `init`, `update`, `login`) — response envelope to stdout, logs stay on stderr
- feat(cli): map `AuthRequiredError` to **exit code `2`** (previously unreachable — all errors flattened to `1`)
- feat(mcp): add property descriptions, value constraints (100 MB attachment limit, blocked extension list), and examples to all 7 MCP tool schemas for better LLM function-calling accuracy
- feat(tui): add `SESSION: VALID / EXPIRED / N/A` validity badge on mount (checked asynchronously — no UI freeze)
- feat(tui): add **Cancel Run** button, run-in-progress guard, and quit confirmation (Ctrl+Q/Esc warns while a run is active)
- feat(shared): add `detect_processing_failure()` utility (`utility_core_response.py`) unifying `ERROR [...]`/`Failed: N` detection across MCP and TUI surfaces
- feat(shared): extract XDG/OS path resolution into pure constants in `taxonomy_core_constant.py` and move `get_playwright_browsers_path()` to `utility_core_paths.py`
- feat(agent): extract shared prompt-dispatch/response-wait flow into `agent_shared_flow_orchestrator.SharedFlowOrchestrator`, de-duplicating the three prompt orchestrators
- feat(skill): document workspace rule (all files under `.qwen-web/`), orphan-process hazards & safe cleanup, and a hard warning against wrapping runs in external timeouts
- chore(quality): resolve **all 9 `lint-arwaky` AES violations** — `lint-arwaky-cli scan modules/` now reports **0 violations** (2× AES305, 5× AES401, 2× AES203)

### Fixed

- fix(multiplatform): implement OS-native path resolution in `taxonomy_core_constant.py` (`%LOCALAPPDATA%` / `%APPDATA%` on Windows, `~/Library/...` on macOS, XDG on Linux)
- fix(multiplatform): align installer directory name in `scripts/install.py` (`qwen-web` instead of `qwen-web-automation`)
- fix(multiplatform): add cross-platform Playwright browser cache resolution via `get_playwright_browsers_path()` across `surface_cli_doctor_command.py` and `capabilities_update_manager.py`
- fix(multiplatform): add Windows (`chrome.exe`, `msedge.exe`) and macOS (`/Applications/...`) browser binary discovery to `utility_core_browser_binary.py`
- fix(multiplatform): replace Unix-only `Path("/dev/null")` with `Path(os.devnull)` in `root_cli_main_entry.py` and `utility_core_config_factory.py`
- fix(multiplatform): add directory fallback in `capabilities_workspace_provisioner.py` when `os.symlink()` fails on unprivileged Windows environments
- fix(core): upgrade Live DOM Tree Walker fallback with thinking status card pruning (`[class*="thinking"]`, `[class*="status-card"]`) to prevent false-positive skips during response extraction
- fix(cli): resolve `doctor` command unit tests for headless CI environments without active persistent sessions
- fix(security): sanitize `/home/<username>` environment path occurrences in visual SVG documentation to `/home/user`
- fix(ci): enforce strict Ruff and MyPy compliance across shared taxonomy and core modules
- fix(mcp): stop wrapping `ERROR [AUTH_REQUIRED]` result strings in `success: true` envelopes — failures now return `success: false` with a typed error envelope (`AUTH_REQUIRED` / `EXECUTION_ERROR`) and `retryable` hint
- fix(tui): render failed runs as red `FAILED` instead of green `SUCCESS` when the core reports `ERROR [...]` / `Failed: N`
- fix(tui): remove `priority=True` from the Enter binding so pressing Enter inside file-input fields can no longer accidentally launch automation
- fix(cli): remove the misleading `--headless` flag from the `login` parser (login always opens a visible browser)
- fix(tui): run session badge check in a worker thread so `validate_session()` (which opens a browser) no longer freezes the TUI on mount
- fix(core): remove legacy `DEFAULT_TODO` constant and unused imports (`sys` in `utility_core_browser_binary.py`, `SEND_DISABLED_SELECTORS` in `capabilities_stream_monitor.py`)

### Changed

- chore(release): bump version to `5.0.0` across root and module `pyproject.toml` manifests
- refactor(core): `taxonomy_core_constant.py` is now pure constants only (path resolution computed inline, no functions) — fixes AES401 taxonomy-role violations
- refactor(agent): three prompt orchestrators (direct / file / attachment) now share `SharedFlowOrchestrator.dispatch_and_wait_for_response`, removing ~35 duplicated lines per file — fixes AES305
- docs(skill): SKILL.md guidance updated for `.qwen-web/` workspace layout, orphan-process cleanup, and no-external-timeout policy

---

## [4.2.0] - 2026-08-17

### Added

- feat(core): implement proactive **30s Cloud Reload Sync** in `capabilities_stream_monitor.py` to prevent SSE/WAF connection resets during long runs
- feat(core): extend generation timeout ceiling to **900s (15 minutes)** for massive 40KB+ enterprise reports
- feat(core): implement instant **DOM-Stable Exit Condition** (~2s exit detection upon Qwen typing completion)
- feat(core): implement Thread Isolation in `_start_new_chat` (forces `page.goto(CHAT_URL)` when URL contains `/c/*` thread paths)
- feat(core): improve XDG workspace provisioner symlink logic (`~/.local/share/qwen-web/output`, `log`, `qwen_session`)
- feat(cli): add system health diagnostic command `qwen-web-cli doctor [--json]` for self-diagnostics
- feat(cli): add `--json` option to CLI subcommands for machine-readable AI agent output
- feat(tui): add `ConfirmModal` dialog before destructive session deletion
- feat(mcp): add `check_session` and `delete_session` tools to MCP server catalog
- feat(mcp): introduce machine-readable structured JSON response envelopes (`success`, `output_path`, `run_id`, `error`)
- feat(mcp): add pre-flight input validation and path normalization (`~` & relative paths)
- feat(docs): overhaul README.md to sleek minimalist monochrome style and align CLI/MCP FRDs

### Fixed

- fix(tui): remove invalid default attachment paths (`FILE.md`, `DOC.md`) so optional fields do not fail validation
- fix(tui): dynamic package versioning in header title via `importlib.metadata`
- fix(tui): change quit key binding from `q` to `ctrl+q` to prevent accidental exits while typing
- fix(core): auto-generate timestamped output filename (`qwen_output_YYYYMMDD_HHMMSS.md`) when target path is a directory
- fix(mcp): fix `setup_session` contract delegation bug by injecting `ISetupAggregate`
- fix(cli): enhance non-TTY error message with actionable subcommand guidance

---

## [4.1.0] - 2026-08-14

### Added

- feat: update linting rules and ignore specific patterns for browser automation safety
- feat: update README and CLI commands for qwen-web-cli integration
- feat: add test suite initialization for qwen-web-cli
- feat: enhance CI workflow with quality gates and add local gates script
- feat: add atomic JSON file writing utility and update test fixture timestamp
- feat: refactor DOM helper functions and update related capabilities for improved visibility checks
- feat: add utilities for async event-loop isolation and Chrome binary discovery
- feat: add DOM action utilities for Playwright pages
- feat: refine exception handling across multiple modules
- feat: enable AES501 to AES506 rules in lint configuration
- feat: fix AES202/AES203 violations — 0 codacy & aes linter violations
- feat: add IMetricsProtocol import and create QWEN.md file; remove unused Path import
- feat: update protocols to use taxonomy value objects for metrics and status handling
- feat: add Codacy configuration to exclude scripts and tests from analysis
- feat: remove outdated key patterns section from AGENTS.md
- feat: remove unnecessary comment and clean up SKILL.md formatting
- feat: remove obsolete module verification script
- feat: implement atomic file writing with error handling in _write_file_atomic function
- feat: update protocol implementations and enhance class constructors with dependency injection
- feat: enhance class definitions and add __repr__ methods for better debugging

### Fixed

- fix: enforce strict CLI event pipeline gates
- fix(shared): address review feedback for event compatibility
- fix(shared): keep lazy legacy exports analyzer-friendly
- fix(shared): align event value aliases with mypy
- fix(shared): satisfy taxonomy self-lint after refactor
- fix(core): preserve explicit sender timeout
- fix(core): complete capabilities and aggregate test coverage
- Merge pull request #98 from rakaarwaky/fix/mcp-transport-and-spec
- fix(core): refresh circuit breaker state on reconfigure
- fix(mcp): harden stdio proxy validation
- fix: apply CodeRabbit auto-fixes
- fix(core): address PR review pipeline findings
- fix(cli): address review feedback for interactive errors
- fix(core): enforce pipeline routing outcomes and lifecycle gates
- fix(cli): enforce surface precedence and linux lifecycle
- fix(mcp): protect stdio and generate audit log tool
- Merge pull request #47 from rakaarwaky/fix/interactive-missing-appconfig
- fix: pass built config to run command in interactive mode
- Merge pull request #46 from rakaarwaky/arena/019ffc60-qwen-web
- fix: keep manual login browser open and verify session

### Changed

- Merge pull request #107 from rakaarwaky/refactor/shared-taxonomy-event
- refactor(shared): extract event and error taxonomy
- chore(release): v4.1.0
- test(core): honor processing outcome contract
- refactor(core): simplify breaker refresh helper
- style(mcp): organize test imports
- chore(core): keep self-lint compatible
- style(mcp): satisfy lint for generated signatures
- test(mcp): use buffered stdout fixtures
- test(core): avoid private breaker state access
- test(cli): strengthen interactive review coverage
- chore(release): v4.1.0
- Merge pull request #60 from rakaarwaky/arena/019ffcd8-qwen-web
- refactor(core): merge metrics and status into observability (12→10)
- docs(core): split PRD/FRD into 10 capability-aligned FRs
- chore(release): v4.1.0
- Merge pull request #44 from rakaarwaky/worktree/docs-update
- docs: lock scope to Stabilization Mode (PRD, README, FRDs, skill)
- chore(release): v4.1.0
- chore: remove obsolete .last_run_ts fixture file

## [4.1.0] - 2026-08-14

### Added

- Hardened MCP stdio transport with context-aware stdout isolation and audit-log tooling.
- Added aggregate-boundary, CLI LinuxGuard, audit-tail, sender, and DOM-helper regression coverage.
- Added qwen-web-cli integration documentation and quality-gate traceability updates.

### Fixed

- Preserved complete AppConfig values through single, batch, and watcher dispatch.
- Enforced atomic role-relative routing and correct success/failure outcomes.
- Enforced CLI LinuxGuard lock and READY/STOPPING lifecycle notifications while keeping MCP lock-free.
- Refreshed CircuitBreaker state after reconfiguration and expiry.
- Honored SenderConfig fallback and explicit timeout precedence, including SendDispatchError on total dispatch failure.
- Bounded audit JSONL tail reads and handled blank, malformed, truncated, empty, and non-positive-limit cases.
- Preserved manual-login and interactive CLI error propagation.

### Changed

- Consolidated observability metrics and status handling under the current taxonomy and protocol model.
- Strengthened CI, self-lint, Codacy, and release quality gates.

## [4.0.0] - 2026-08-10

### Added

- MCP server mode (`--mcp`) for AI agent integration
- File attachment upload support
- Role-based directory structure for prompt organization
- Watcher mode (`--watch`) for continuous file processing
- Single-instance lock to prevent concurrent runs
- Systemd sd_notify integration for service readiness
- OpenTelemetry distributed tracing
- Sentry error monitoring
- Structured logging with structlog
- Lifecycle event emission system
- XDG-compliant configuration paths
- `init` command for first-time setup
- `login` command for manual authentication
- Regression test suite with behavior locks
- GitHub Actions CI pipeline (lint + test matrix)

### Changed

- Migrated to modular architecture: `prompt_injector`, `sender`, `streamer`, `saver`
- Response extraction now uses JS-based text detection (robust against CSS class changes)
- Default file paths reorganized under `~/.qwen-web/`
- Navigation wait strategy changed to `domcontentloaded`
- Python 3.10+ required

### Fixed

- AuthRequiredError handling in MCP tools and CLI
- Role-based done/failed paths for nested role folders
- Hardcoded user home path replaced with generic `qwc` command
- License metadata string format in pyproject.toml

### Removed

- Legacy role prompts
- Stale task fixtures

## [3.x] - 2026-07-01

### Added

- Initial CLI automation for Qwen AI Web
- Playwright-based browser session management
- Markdown prompt file processing
- Batch and single file modes
- Output file writing with metadata headers
