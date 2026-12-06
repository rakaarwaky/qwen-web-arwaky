"""Regression tests for the session sync/status verdicts.

The legacy ``login`` verb and its headed-browser lifecycle tests were
removed with the Brave-only migration: ``sync`` mirrors discovered Brave
profiles into the pool and ``status`` reports per-session cookie presence,
neither of which launches a browser. The browser capability's own
``check_session`` contract (accept the chat UI, reject login URLs) stays
covered here.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

from modules.session.src.agent_session_orchestrator import SessionOrchestrator
from modules.session.src.taxonomy_session_vo import (
    SessionInfo,
    SessionPool,
    SessionRequest,
    SessionStatus,
    SyncReport,
)
from modules.shared.src.utility_browser_session_check import check_session


def _orchestrator_with_sync(report: SyncReport) -> SessionOrchestrator:
    """An orchestrator whose ``session_pool_sync`` seam returns *report*."""
    sync = MagicMock()
    sync.sync.return_value = report
    return SessionOrchestrator(
        browser=MagicMock(),
        observability=MagicMock(),
        sessions=MagicMock(),
        session_pool_sync=sync,
    )


def _orchestrator_with_pool(sessions: list[SessionInfo]) -> SessionOrchestrator:
    """An orchestrator whose pool read path returns *sessions*."""
    manager = MagicMock()
    manager.load_pool.return_value = SessionPool(sessions=sessions)
    manager.check_cookie_presence.side_effect = lambda s: {
        "has_refresh_token": True,
        "has_auth_session": False,
    }
    return SessionOrchestrator(
        browser=MagicMock(),
        observability=MagicMock(),
        sessions=manager,
    )


def test_sync_verdict_reports_sync_report(tmp_path: Path) -> None:
    """The ``sync`` verb surfaces the SyncReport and marks the response valid."""
    report = SyncReport(added=2, removed=1, total=3, message="sync complete")
    orchestrator = _orchestrator_with_sync(report)

    response = orchestrator.execute(SessionRequest(verb="sync"))

    assert response.error is None
    assert response.valid is True
    assert response.sync_report is not None
    assert response.sync_report.added == 2
    assert response.sync_report.removed == 1
    assert response.sync_report.total == 3


def test_status_verdict_reports_cookie_presence(tmp_path: Path) -> None:
    """The ``status`` verb returns the per-session cookie-presence map."""
    session = SessionInfo(
        session_id="session_1",
        name="alpha",
        path=tmp_path / "alpha",
        status=SessionStatus.ACTIVE,
    )
    orchestrator = _orchestrator_with_pool([session])

    response = orchestrator.execute(SessionRequest(verb="status"))

    assert response.valid is True
    assert response.cookie_presence is not None
    assert response.cookie_presence["session_1"] == {
        "has_refresh_token": True,
        "has_auth_session": False,
    }


def test_browser_check_session_requires_authenticated_chat_ui() -> None:
    """The browser capability accepts the chat UI and rejects login URLs."""
    page = MagicMock()
    page.url = "https://chat.qwen.ai/"
    page.evaluate.return_value = "complete"
    page.query_selector.return_value = MagicMock()
    page.locator.return_value.count.return_value = 0
    page.locator.return_value.first.is_visible.return_value = False
    assert check_session(page) is True

    page.url = "https://chat.qwen.ai/login"
    assert check_session(page) is False
