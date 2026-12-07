"""UI utility helpers for the Qwen TUI application.

Surface layer (surface_cli): Mixin providing stateless-ish helpers used by
compose, handlers, and workers — table management, metrics refresh, slot
status update, log messaging, and the log-handler guard.
Imported by :class:`~modules.tui.src.surface_tui_app_screen.QwenTuiApp`.
"""

from __future__ import annotations

import contextlib
import logging
import os
import time
from typing import TYPE_CHECKING, Any, Literal, cast

from rich.markup import escape
from rich.text import Text
from textual.containers import Horizontal, Vertical
from textual.content import Content
from textual.css.query import NoMatches
from textual.widgets import Button, Label, TabbedContent

from modules.shared.src.taxonomy_core_constant import STATUS_GLYPHS
from modules.swarm.src.taxonomy_swarm_vo import SwarmRequest
from modules.tui.src.surface_tui_component import QwenTuiLogHandler, QwenTuiRichLog
from modules.tui.src.surface_tui_css_view import _COLORS, THEME

# UX-5-001: one shared empty-state string for the session list, consumed by
# the compose tree and both dynamic repaint paths so the pane never shows two
# different wordings for the same state.
SESSION_EMPTY_HINT = "No sessions yet — press A or click ↻ SYNC SESSIONS to discover browser profiles"

# UX-3-002: the canonical failure glyph (✗, U+2717) is declared once in the
# shared Taxonomy layer (modules/shared/src/taxonomy_core_constant.py)
# so the CLI's result markers and the TUI's FAILED badge/table/event labels
# and slot tab titles all read the same object. The TUI module may not import
# from the CLI surface (import matrix), so the constant lives in shared and
# the CLI surface re-exports it from there.
_CANONICAL_FAIL_GLYPH = STATUS_GLYPHS["fail"]

if TYPE_CHECKING:
    pass

# C1/V1: single source of truth for slot status — one value, one formatter.
SlotStatus = Literal["IDLE", "RUNNING", "SUCCESS", "FAILED", "CANCELLED", "CANCELLING"]

_STATUS_BADGE: dict[str, str] = {
    "IDLE": "● READY",
    "RUNNING": "▶ RUNNING",
    "SUCCESS": "✓ SUCCESS",
    "FAILED": f"{_CANONICAL_FAIL_GLYPH} FAILED",
    "CANCELLED": "■ CANCELLED",
    "CANCELLING": "⚠ CANCELLING…",
}
_STATUS_TABLE: dict[str, str] = {
    "IDLE": "IDLE ●",
    "RUNNING": "RUNNING ▶",
    "SUCCESS": "DONE ✓",
    "FAILED": f"FAILED {_CANONICAL_FAIL_GLYPH}",
    "CANCELLED": "CANCELLED ■",
    "CANCELLING": "CANCELLING ⚠",
}

# Legacy status color alias: old hardcoded hexes from the pre-redesign
# palette. These are kept here only for the handler's compatibility; they
# are never used in the layout itself. The actual status colour is derived
# from the new token map to keep a single source of truth.
_STATUS_COLORS_ALIASES: dict[str, str] = {
    "#56e5a9": _COLORS["status_ok"],
    "#ffb4ab": _COLORS["status_err"],
    "#c0c1ff": _COLORS["status_warn"],
    "#87929a": _COLORS["status_muted"],
    "#0f131c": _COLORS["bg_base"],
}

# Event-level status: monospace glyphs + short label per pipeline event so the
# slot badge/table can show the actual phase (thinking / streaming / prompting)
# instead of only RUNNING. The key is the canonical QwenEventType name with
# the leading "EVENT_" stripped.
_EVENT_BADGE: dict[str, str] = {
    "NETWORK_RECONNECTING": "⚠ RECONNECTING",
    "WEB_LOADED": "◌ LOADING",
    "FILE_UPLOADED": "⇪ UPLOADING",
    "PROMPT_INJECTED": "✎ PROMPTING",
    "DOCUMENT_PARSED": "⊞ PARSING",
    "SEND_CLICKED": "→ SENDING",
    "DISPATCH_ACKNOWLEDGED": "✓ SENT",
    "THINKING_STARTED": "◔ THINKING",
    "STREAMING_GENERATION": "≡ STREAMING",
    "GENERATION_FINISHED": "✓ FINISHED",
    "OUTPUT_COPIED": "✓ SAVED",
    "LOGIN_VERIFIED": "✓ LOGGED IN",
    "MODEL_VERIFIED": "✓ MODEL",
    "SESSION_EXPIRED": "⚠ SESSION EXPIRED",
    "FAILED": f"{_CANONICAL_FAIL_GLYPH} FAILED",
}


def format_event_label(event_name: str) -> str:
    """Return a monospace badge for a lifecycle event name.

    Accepts either the full ``QwenEventType`` name (e.g. ``EVENT_THINKING_STARTED``)
    or the stripped form (``THINKING_STARTED``). Falls back to RUNNING when the
    event is unknown.
    """
    key = event_name.removeprefix("EVENT_")
    if key in _EVENT_BADGE:
        return _EVENT_BADGE[key]
    return _STATUS_BADGE["RUNNING"]


# Redesign v6.5.2: thread-state labels used by the Overview Threads Matrix.
# The mockup names each cell's state in one short word (Streaming / Ready /
# Done / Active / Idle) rather than the pipeline event name, so the table
# stays scannable at a glance. Colours now read from the token map so the
# palette stays the single source of truth (problem 2, req A).
_THREAD_STATE: dict[str, tuple[str, str]] = {
    "IDLE": ("Ready", THEME["muted"]),
    "RUNNING": ("Streaming", THEME["accent"]),
    "SUCCESS": ("Done", THEME["ok"]),
    "FAILED": ("Failed", THEME["err"]),
    "CANCELLED": ("Cancelled", THEME["muted"]),
    "CANCELLING": ("Stopping", THEME["warn"]),
}

# The row's three per-account actions carry a preferred wide glyph and an
# ASCII fallback. A terminal without a Nerd Font (or one forced to
# monochrome) renders the fallback instead of a tofu box. The label is what
# the button shows; the Button.name keeps its machine key so routing is
# unaffected.
_GLYPHS: dict[str, tuple[str, str]] = {
    "refresh": ("↻", "r"),
    "health": ("☐", "h"),
    "delete": ("×", "x"),
    # Unified glyph set for all UI icons (monochrome, no wide/emoji)
    "overview": ("■", "O"),
    "chat": ("□", "C"),
    "swarm": ("◆", "S"),
    "settings": ("⚙", "S"),
    "add": ("+", "a"),
    "active": ("●", "*"),
    "model": ("M", "M"),
    "swarm_icon": ("◆", "S"),
    "chat_icon": ("□", "C"),
    "live": ("●", "*"),
    "stream": ("►", ">"),
    "slot": ("#", "#"),
}
_WIDE_GLYPHS = frozenset(
    {
        "↻",
        "☐",
        "×",
        "■",
        "○",
        "□",
        "◆",
        "⚙",
        "●",
        "►",
    }
)


def _thread_state(status: str) -> tuple[str, str]:
    """Return the (label, rich-style) pair a THREADS MATRIX cell shows for *status*.

    The two headline labels mirror the mockup's sample cells ("Ready" for an
    idle slot, "Streaming" for one that is producing output); the terminal
    states keep the explicit wording the mockup never has to render.
    """
    return _THREAD_STATE.get(status, _THREAD_STATE["IDLE"])


def _template_label(role: str) -> str:
    """Return a human label for a template role: ``backend-engineer`` -> ``Backend Engineer``.

    The manifest title comes from a template's first ``##`` heading, and every
    shipped template opens with ``## Summary`` — so the titles all read
    "Summary" and the quick-select row was four identical pills. The role is
    the identity the Select already uses, so the chips show that instead.
    """
    return role.replace("-", " ").title()


def _format_thread_duration(seconds: float) -> str:
    """Format a thread duration the way the mockup does (4m12s, 0.0s, 1h 2m)."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    if seconds < 3600:
        return f"{int(seconds // 60)}m{int(seconds % 60):02d}s"
    return f"{int(seconds // 3600)}h {int((seconds % 3600) // 60):02d}m"


def _cluster_bar_markup(n_slots: int, stats: dict[int, dict[str, Any]], width: int = 0) -> str:
    """Render the Overview cluster segment bar as Rich markup.

    The mockups draw a 10-cell bar under the Swarm and Chat cards that spans
    the whole card, each cell tinted by that slot's state. A terminal cannot
    tint individual cells from a single Label, so each cell is emitted as a
    run of spaces carrying the state colour as a Rich background, separated
    by a one-column gap the way the mockup spaces its segments. *width* is the
    bar's rendered width in columns; below 2 columns, or when the layout has
    not measured the bar yet (compose time), the markup falls back to one
    block glyph per slot so a first paint never renders an empty strip. The
    compose tree is built before any slot state exists, so ``stats`` may be
    empty, which renders every cell as idle.
    """
    colors = [
        _THREAD_STATE.get(str(stats.get(slot, {}).get("status", "IDLE")), _THREAD_STATE["IDLE"])[1]
        for slot in range(1, n_slots + 1)
    ]
    if width < 2 * n_slots:
        return "".join(f"[{color}]█[/]" for color in colors)
    gap = 1
    segment = max(1, (width - gap * (n_slots - 1)) // n_slots)
    # The remainder columns go to the trailing segments so the strip reaches
    # the card's right edge instead of stopping a few columns short.
    remainder = width - (segment * n_slots + gap * (n_slots - 1))
    return (" " * gap).join(
        f"[on {color}]{' ' * (segment + (1 if index >= n_slots - remainder else 0))}[/on]"
        for index, color in enumerate(colors)
    )


def _empty_cluster_bar_markup(n_slots: int) -> str:
    """Render the all-idle cluster bar used as the compose-time placeholder."""
    return _cluster_bar_markup(n_slots, {})


class _TuiUtilsMixin:
    """Mixin for UI utility helpers: table, metrics, status badges, logging."""

    # ── Glyph helpers (AES406: keep module CF <= 50) ────────────────────

    @staticmethod
    def _unicode_ok() -> bool:
        """Whether the terminal can paint the wide action glyphs.

        A forced-ascii locale disables the wide set so the ASCII fallback
        renders instead of a missing-glyph box.

        UX-3-003: ``NO_COLOR`` is a *colour* preference and must not affect
        iconography — it is deliberately not consulted here. A monochrome
        terminal still renders the wide (monochrome-friendly) glyphs; only
        the locale gate applies.

        The gate matches the ``C`` / ``POSIX`` locale names exactly (they
        carry no ``ascii`` substring) and any locale whose name contains
        ``ascii`` (case-insensitive), so ``C``, ``POSIX``, and ``en_US.ASCII``
        all fall back while ``en_US.UTF-8`` keeps the wide set.
        """
        locale = os.environ.get("LC_ALL") or os.environ.get("LANG", "")
        if locale in {"C", "POSIX"}:
            return False
        return "ascii" not in locale.lower()

    @staticmethod
    def _glyph(key: str) -> str:
        """Return the button label for an action key: wide glyph or ASCII fallback."""
        wide, fallback = _GLYPHS[key]
        return wide if _TuiUtilsMixin._unicode_ok() and wide in _WIDE_GLYPHS else fallback

    # Class-level annotations for attributes set by QwenTuiApp.__init__.
    _NUM_SLOTS: int
    _slot_stats: dict[int, dict[str, Any]]
    _metrics_pending: bool
    _metric_active: Any
    _metric_model: Any
    _metric_swarm_ring: Any
    _metric_swarm_detail: Any
    _metric_swarm_uptime: Any
    _metric_threads_ring: Any
    _metric_threads_detail: Any
    _metric_swarm_bar: Any
    _metric_threads_bar: Any
    _log_handler: logging.Handler
    _log_views: dict[int, QwenTuiRichLog]
    _slot_log_times: dict[int, Label]
    _swarm_id: str | None
    _swarm: Any
    _swarm_started_perf: float | None

    # Stubs for methods/attrs provided by other mixins / App at runtime.
    query: Any
    query_one: Any
    screen: Any
    set_timer: Any
    _get_active_slot_id: Any
    _ensure_sessions_loaded: Any
    _session_manager: Any

    # ── Metrics bar ──────────────────────────────────────────────────────

    def _refresh_metrics(self) -> None:
        if self._metrics_pending:
            return
        self._metrics_pending = True
        self.set_timer(0.25, self._flush_metrics)

    def _flush_metrics(self) -> None:
        self._metrics_pending = False
        stats = getattr(self, "_slot_stats", {})
        n_slots = getattr(self, "_NUM_SLOTS", 0)
        active = sum(1 for s in stats.values() if s.get("status") == "RUNNING")
        idle = sum(1 for s in stats.values() if s.get("status") == "IDLE")

        with contextlib.suppress(NoMatches):
            if self._metric_active is not None:
                self._metric_active.update(f"{self._active_account_count()}")
        with contextlib.suppress(NoMatches):
            swarm_ring = getattr(self, "_metric_swarm_ring", None)
            if swarm_ring is not None:
                swarm_active, swarm_total, _ = self._swarm_engine_state()
                swarm_ring.update(f"{swarm_active}/{swarm_total}")
        with contextlib.suppress(NoMatches):
            threads_ring = getattr(self, "_metric_threads_ring", None)
            if threads_ring is not None:
                threads_ring.update(f"{active}/{n_slots}")
        with contextlib.suppress(NoMatches):
            swarm_detail = getattr(self, "_metric_swarm_detail", None)
            if swarm_detail is not None:
                swarm_active, _swarm_total, _uptime = self._swarm_engine_state()
                swarm_detail.update(f"{swarm_active} Running" if swarm_active else "Idle")
        with contextlib.suppress(NoMatches):
            swarm_uptime = getattr(self, "_metric_swarm_uptime", None)
            if swarm_uptime is not None:
                _swarm_active, _swarm_total, uptime = self._swarm_engine_state()
                # Idle keeps the pinned single-line caption; a live run stacks
                # the value under it the way the mockup's right-hand block does.
                swarm_uptime.update(
                    f"Uptime Elapsed\n{_format_thread_duration(uptime)}" if uptime > 0 else "Uptime Elapsed —"
                )
        with contextlib.suppress(NoMatches):
            threads_detail = getattr(self, "_metric_threads_detail", None)
            if threads_detail is not None:
                threads_detail.update(f"{active} Running · {idle} Idle")
        with contextlib.suppress(NoMatches):
            swarm_bar = getattr(self, "_metric_swarm_bar", None)
            if swarm_bar is not None:
                swarm_bar.update(_cluster_bar_markup(n_slots, stats, swarm_bar.region.width))
        with contextlib.suppress(NoMatches):
            threads_bar = getattr(self, "_metric_threads_bar", None)
            if threads_bar is not None:
                threads_bar.update(_cluster_bar_markup(n_slots, stats, threads_bar.region.width))

    # ── Swarm engine readout ─────────────────────────────────────────────

    def _active_account_count(self) -> int:
        """Number of usable session accounts in the pool.

        The Overview's ACTIVE ACCOUNTS tile tracks the session pool, which is
        a different resource from the per-slot job threads tracked by the Chat
        Status card. Unknown (untested) sessions count as usable — the pool
        marks them limited only after a real rate-limit hit — so a fresh app
        run with profiles on disk reports them all. A forced reload happens
        when the login flow just registered a new profile.
        """
        self._ensure_sessions_loaded()
        manager = self._session_manager
        if manager is None:
            return 0
        pool = manager.load_pool()
        limited = sum(1 for s in pool.sessions if s.is_limited)
        return int(pool.total_count - limited)

    def _swarm_engine_state(self) -> tuple[int, int, float]:
        """Return (active_agents, total_agents, uptime_seconds) for the Swarm card.

        The Overview's Swarm Status card tracks the adaptive swarm, which is a
        different resource from the per-slot job threads tracked by the Chat
        Status card. Before a swarm starts there are no agents, so the card
        reads 0/0 and Idle rather than borrowing the slot counters.
        """
        snapshot_id = getattr(self, "_swarm_id", None)
        if snapshot_id is None:
            return 0, 0, 0.0
        swarm = getattr(self, "_swarm", None)
        if swarm is None:
            return 0, 0, 0.0
        try:
            snapshot = swarm.execute(SwarmRequest(verb="snapshot", swarm_id=snapshot_id)).snapshot
        except Exception:
            return 0, 0, 0.0
        if snapshot is None:
            return 0, 0, 0.0
        agents = list(snapshot.agents)
        running = sum(1 for a in agents if str(a.status) == "running")
        started = getattr(self, "_swarm_started_perf", None)
        uptime = (time.perf_counter() - started) if started else 0.0
        return running, len(agents), uptime

    # ── Slot status / tab title ──────────────────────────────────────────

    def _format_status(self, status: SlotStatus, target: str) -> str:
        """C1/V1: one status value, one formatter — badge/table never diverge.

        For RUNNING slots an optional event-level status can be shown via the
        ``event_status`` parameter, which renders the current pipeline event
        (thinking / streaming / prompting) instead of a generic RUNNING label.
        """
        table = _STATUS_BADGE if target == "badge" else _STATUS_TABLE
        return table.get(status, status)

    def _format_event_status(self, status: str | None, target: str) -> str:
        """Render an event-level status for a RUNNING slot.

        ``status`` is either a canonical ``QwenEventType`` name (with or
        without the ``EVENT_`` prefix) or one of the base slot statuses.
        A ``None`` value falls back to a plain RUNNING label. The result is
        a monospace glyph + label suitable for a badge or a table cell.
        """
        if status is None:
            return self._format_status("RUNNING", target)
        if status in _STATUS_BADGE:
            base: SlotStatus = cast(SlotStatus, status)
            return self._format_status(base, target)
        label = format_event_label(status)
        if target == "badge":
            return label
        # Table cells keep the leading RUNNING marker for scanability.
        return f"{_STATUS_TABLE['RUNNING']} · {label}"

    def _set_slot_tab_title(self, slot_id: int, title: str) -> None:
        with contextlib.suppress(LookupError, NoMatches):
            tabs = self.query_one(TabbedContent)
            tab = tabs.get_tab(f"tab-slot-{slot_id}")
            tab.label = Content.from_text(title)

    # UX-5-003: the Swarm screen's primary CTA carries the run state in its
    # label (▶ START cold, ↻ RESTART once a run registered). The worker sets
    # it through this helper instead of inlining a DOM query in the thread.
    def _set_swarm_start_label(self, label: str) -> None:
        with contextlib.suppress(NoMatches):
            self.query_one("#btn-swarm-start", Button).label = label

    # Columns a slot pill needs: the "● SLOT 07" label, its border, and the
    # one-column gap the mockup puts between pills.
    _CHIP_COLUMNS = 12

    # UX-2-002: the minimal tier drops the word and the beacon — one bare
    # number per chip. 4 = the bare 2-digit number plus the chip's 1-column
    # borders on a side.
    _MINIMAL_CHIP_COLUMNS = 4

    def _refresh_slot_chips(self) -> None:
        """Fit every slot carousel to the terminal width.

        The ten pills share the row instead of scrolling, so the label has to
        give way when the row is narrow: below the width a full "● SLOT 07"
        needs, the pill keeps its status dot and number and drops the word, so
        all ten slots stay readable at any size. Below the ~NUM_SLOTS * 4
        column floor the minimal tier renders one bare number per chip.

        The width comes from the screen, not the carousel's region: a pane
        that is not on screen has no region yet, and its pills still need the
        right label for when the user switches to it.
        """
        screen_width = self.screen.size.width
        # .chat-screen pads 2 a side and .slot-carousel pads 1 a side.
        usable = screen_width - 6
        compact = usable < self._NUM_SLOTS * self._CHIP_COLUMNS
        minimal = usable < self._NUM_SLOTS * self._MINIMAL_CHIP_COLUMNS
        for chip in self.query(".slot-chip"):
            index = str(chip.id).rsplit("-", 1)[-1]
            try:
                number = f"{int(index):02d}"
            except ValueError:
                continue
            if minimal:
                chip.label = number
            elif compact:
                chip.label = f"● {number}"
            else:
                chip.label = f"● SLOT {number}"

    def _update_slot_status(self, slot_id: int, status_text: str) -> None:
        with contextlib.suppress(NoMatches):
            badge = self.query_one(f"#status-badge-{slot_id}", Label)
            badge.update(status_text)

    @staticmethod
    def _truncate_name(name: str, limit: int = 12) -> str:
        """L3: truncate with an ellipsis instead of a hard cut."""
        return name if len(name) <= limit else name[: limit - 1] + "…"

    # ── Logging helpers ──────────────────────────────────────────────────

    def _ensure_log_handler(self) -> None:
        root = logging.getLogger()
        if hasattr(self, "_log_handler") and not any(isinstance(h, QwenTuiLogHandler) for h in root.handlers):
            root.addHandler(self._log_handler)

    def _log_msg(self, msg: str | Text, slot_id: int | None = None) -> None:
        # Truncate plain strings to prevent RichLog horizontal overflow.
        if isinstance(msg, str) and len(msg) > 200:
            msg = msg[:197] + "…"
        views = getattr(self, "_log_views", {})
        if slot_id is not None:
            view = views.get(slot_id)
            if view is not None:
                view.write(msg)
            self._stamp_slot_log(slot_id)
            return
        overview = views.get(0)
        if overview is not None:
            overview.write(msg)
        active = self._get_active_slot_id()
        active_view = views.get(active)
        if active_view is not None:
            active_view.write(msg)
        self._stamp_slot_log(active)

    def _log_swarm_msg(self, msg: str | Text) -> None:
        """Write one line to the Swarm console's own log panel.

        ``_log_msg`` fans unscoped records out to the Overview and the active
        chat console's log panel. The swarm worker's progress belongs in the
        panel the operator is watching, which the mockup gives a single log.
        """
        view = getattr(self, "_log_views", {}).get(-1)
        if view is not None:
            view.write(msg)

    def _stamp_slot_log(self, slot_id: int) -> None:
        """Advance the chat console's trailing log clock (mockup's 09:46:31)."""
        label = getattr(self, "_slot_log_times", {}).get(slot_id)
        if label is not None:
            label.update(time.strftime("%H:%M:%S"))

    # ── Sessions: mockup account cards ───────────────────────────────────

    @staticmethod
    def _session_status_badges(session: Any) -> tuple[tuple[str, str], tuple[str, str]]:
        """Return (login, limit) badge tuples ``(text, css_class)`` for one row.

        Each of the two status chips maps one pool-check verdict to a chip.
        ``text`` is the human label and ``css_class`` carries the state colour
        (``state-active`` when the probe passed, otherwise the failure class).
        An unprobed session renders as pending for both chips.
        """
        verdicts: dict[str, Any] = {}
        for hr in getattr(session, "health_results", None) or []:
            key = getattr(hr, "session_id", None)
            if isinstance(key, str):
                verdicts[key] = hr

        login_text, login_class = "—", ""
        limit_text, limit_class = "—", ""
        for hr in verdicts.values():
            verdict_status = getattr(hr, "status", None)
            status_value = getattr(verdict_status, "value", None) or str(verdict_status or "")
            if status_value == "active":
                limit_text, limit_class = "OK", "state-active"
            elif status_value == "limited":
                limit_text, limit_class = "LIMITED", "state-limited"
            elif status_value == "auth_required":
                login_text, login_class = "EXPIRED", "state-expired"
            else:
                status_str = status_value.lower()
                if status_str.startswith("login"):
                    login_text, login_class = "EXPIRED", "state-expired"
                elif status_str.startswith("limit"):
                    limit_text, limit_class = "LIMITED", "state-limited"

        if login_text == "—":
            if session.is_healthy:
                login_text, login_class = "OK", "state-active"
            elif session.is_auth_required:
                login_text, login_class = "EXPIRED", "state-expired"
        if limit_text == "—":
            if session.is_limited:
                limit_text, limit_class = "LIMITED", "state-limited"
            elif session.is_healthy:
                limit_text, limit_class = "OK", "state-active"
        return (login_text, login_class), (limit_text, limit_class)

    @staticmethod
    def _account_card(session: Any, position: int) -> Any:
        """Build one table row for a stored session record.

        The row matches the pane's column head: the account name, two status
        chips (LOGIN for the login check, LIMIT for the rate-limit check),
        then the three per-row actions. The actions ride on
        ``Button.name`` rather than ``id`` so a repaint can rebuild the whole
        list without ever registering a duplicate id. The method keeps its
        historical name because callers, tests, and the worker all address it.
        """
        name = str(getattr(session, "name", "") or getattr(session, "session_id", "") or f"session-{position}")
        (login_text, login_class), (limit_text, limit_class) = _TuiUtilsMixin._session_status_badges(session)
        glyph = _TuiUtilsMixin._glyph
        return Horizontal(
            Label(escape(name), classes="session-cell session-cell-name"),
            Label(login_text, classes="session-cell session-cell-status session-cell-login " + login_class),
            Label(limit_text, classes="session-cell session-cell-status session-cell-limit " + limit_class),
            Horizontal(
                Button(
                    glyph("refresh"),
                    name=f"account-refresh-{position}",
                    classes="account-btn account-btn-refresh",
                    tooltip=f"Refresh pool entry '{name}'",
                ),
                Button(
                    glyph("health"),
                    name=f"account-health-{position}",
                    classes="account-btn account-btn-health",
                    tooltip=f"Run a health check on '{name}'",
                ),
                Button(
                    glyph("delete"),
                    name=f"account-delete-{position}",
                    classes="account-btn account-btn-delete",
                    tooltip=f"Delete session '{name}' (asks confirmation first)",
                ),
                classes="session-cell session-cell-actions",
            ),
            classes="session-row",
        )

    def _render_account_cards(self, sessions: list[Any]) -> None:
        """Replace the Sessions pane's row list with one row per session.

        The list is rebuilt rather than diffed: a token re-check rewrites the
        health state of every account at once, so incremental updates would
        have to reconcile states that all change together anyway.
        """
        with contextlib.suppress(NoMatches):
            container = self.query_one("#session-rows", Vertical)
            container.remove_children()
            if not sessions:
                # UX-5-001: the shared empty-state string, same widget the
                # compose tree and the store's repaint mount.
                container.mount(Label(SESSION_EMPTY_HINT, classes="session-empty"))
                return
            # The row actions are addressed by position, so the handler
            # resolves them against exactly the list on screen.
            self._sessions_cache = list(sessions)
            for position, session in enumerate(sessions, start=1):
                container.mount(self._account_card(session, position))


__all__ = ["_TuiUtilsMixin", "SlotStatus", "format_event_label"]
