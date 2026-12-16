# BACKLOG — Session Feature

FRD: [FRD.md](FRD.md)
Architecture: [ARCHITECTURE.md](../../ARCHITECTURE.md)
State: values from root [ROADMAP.md](../../ROADMAP.md).
Last Updated: 2026-12-16

## Progress Overview

The session feature is Done. `uv run python -m pytest modules/session/tests/ -v` → 180 passed (2026-12-16) covers pool keep/rotate, authentication, rate-limit detection, rotation, renewal, profile preparation, cookie-presence reads, and Brave profile discovery/import/sync. No row is in progress or blocked; every backlog entry is Done.

## Backlog Status

### FR-Session-001

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/unit_capabilities_session_manager.py -v` → 24 passed (2026-10-25, commit `e4f5341`). A backup write failure refuses the deletion and leaves the master profile in place. |
| In Progress | None |
| Risk | None |
| Updated | 2026-10-25 |

### FR-Session-002

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/ -v` → 147 passed (2026-10-25, commit `03d72dc`). Authentication verifies a live auth session before the pipeline runs. |
| In Progress | None |
| Risk | None |
| Updated | 2026-10-25 |

### FR-Session-003

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/unit_capabilities_session_rotator.py -v` covers the throttle path; every pooled session rate-limited reports the throttle. Evidence `uv run python -m pytest modules/session/tests/ -v` → 147 passed (this commit). |
| In Progress | None |
| Risk | None |
| Updated | 2026-10-25 |

### FR-Session-004

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/unit_agent_session_orchestrator.py -v` covers rotation: the rotator selects the next healthy session, skipping already-tried and rate-limited ones; an exhausted pool returns the reasoned `no_eligible_session` outcome. Evidence `uv run python -m pytest modules/session/tests/ -v` → 147 passed. |
| In Progress | None |
| Risk | None |
| Updated | 2026-10-25 |

### FR-Session-005

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/ -v` → 180 passed (2026-12-16). A stale auth session is renewed transparently via the refresh-token flow; renewal failure raises `AuthRequiredError` directing the operator to re-authenticate in Brave and run `qwa session sync`. |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### FR-Session-006

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/ -v` → 147 passed (2026-10-25). The profile preparer owns the mode→clone decision: login mode yields the master path, every other mode yields an ephemeral clone so concurrent browser processes never hit a SingletonLock conflict. |
| In Progress | None |
| Risk | None |
| Updated | 2026-10-25 |

### FR-Session-007: Brave session sourcing

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/ -v` → 180 passed (2026-12-16). `find_brave_profiles()` scans Flatpak and system Brave roots (including `~/.config/BraveSoftware/Brave-Origin` and `Brave-Origin-headless`), reads display names from `Local State`, and discovery never raises on missing roots. `SessionManager.register_brave_profile` records the Brave master as `AUTH_REQUIRED`; the profile preparer clones Brave masters ephemerally even in login mode; renewal against a Brave master raises `AuthRequiredError` directing to `qwa session sync`. The orchestrator exposes `brave_list`, `brave_import`, and `sync`. Evidence commits: `f04388c`, `b5cd01c`, `dc0cecf`. |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### FR-Session-008: Cookie-presence read

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `uv run python -m pytest modules/session/tests/ -v` → 180 passed (2026-12-16). `cookie_presence_for_profile` reports `has_refresh_token`/`has_auth_session` (presence only, expiry ignored) and `SessionManager.check_cookie_presence` delegates to it. The `status` verb builds a per-session presence map and returns it in `SessionResponse.cookie_presence`, and `qwa session status` renders the map for the operator. |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
