# BACKLOG — Textual TUI Surface

Feature prefix: `TUI-`. Last Updated: 2026-12-16.

DESIGN: [DESIGN.md](DESIGN.md)
Architecture: [ARCHITECTURE.md](../../ARCHITECTURE.md)
State: values from root [ROADMAP.md](../../ROADMAP.md).

## Progress Overview

The TUI surface is Done. `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16) covers the dashboard screens, session actions, chat/worker flows, and modal/keybinding behavior. No row is in progress or blocked; every entry is Done.

## Backlog Status

### DS-TUI-001

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | The theme is read through `THEME` in `modules/tui/src/surface_tui_css_view.py` (`_COLORS` / `THEME` / `SEMANTIC_ALIASES`); no raw hex lives in a widget. Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-002

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Root type stops projected onto terminal attributes (weight, case, width, emphasis): `headline-*` → `.app-brand-title`, `.card-title`; `body-*` → `QwenTuiRichLog` stream; `label-*` → `.session-cell-login`, `.session-cell-limit`, metric tile labels (JetBrains Mono). Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-003

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Layout regions implemented: brand row, `TabbedContent` panes (Overview, Sessions, Slot 1…N Chat, Swarm, Settings), and docked nav dock. Sessions rows render `NAME | LOGIN | LIMIT | ACTIONS` and a `↻ SYNC SESSIONS` action. Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-004

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Session-row actions render `↻` / `☐` / `×` with ASCII fallbacks `r` / `h` / `x` under the `_unicode_ok` gate; shipped labels come from `_GLYPHS` in `surface_tui_utils_component.py`; `NO_COLOR=1` never gates iconography (UX-2-001). Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-005

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Cards render screen-card headlines, metric tiles, body rows with LOGIN/LIMIT state chips, trailing action clusters, and muted empty-state placeholders. Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-006

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | `notify()` toasts anchor above the nav dock, never block input, clicks guarded; modal screens (`FilePickerModal`, `TemplatePickerModal`, `ConfirmModal`, `HelpScreen`) ship. Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-007

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Global bindings from `QwenTuiApp.BINDINGS` (`alt+0..9`, `ctrl+alt+s`, `ctrl+comma`, `enter`/`ctrl+r`, `ctrl+x`/`ctrl+c`, `ctrl+i`, `ctrl+q`/`escape`, `?`, `a`/`r`/`e`/`d`); one focused widget at a time, focus ring is `accent`, modals capture and restore focus. Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

### DS-TUI-008

| Aspect | Detail |
| --- | --- |
| State | Done |
| Done | Empty/error states: `session-empty` placeholder row, idle-slot `● READY` badge, swarm `swarm-file-name` reads "No file attached", `danger` FAILED envelope, and EXPIRED on the LOGIN chip (`.state-expired`). Verified `uv run python -m pytest modules/tui/tests/ -v` → 179 passed (2026-12-16). |
| In Progress | None |
| Risk | None |
| Updated | 2026-12-16 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| DESIGN | Surface specification | [DESIGN.md](DESIGN.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
| Root Design | Obsidian Terminal theme (palette, type, spacing) | [DESIGN.md](../../DESIGN.md) |
