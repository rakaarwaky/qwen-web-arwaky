"""Regression test for the SYNC SESSIONS button wiring.

The full-width "↻ SYNC SESSIONS" button on the Sessions tab must run the
session-pool sync worker (``_run_session_sync``) — the same flow the ``a`` /
``session_sync`` binding uses. The legacy ``AddSessionModal`` name-dialog +
headed browser login flow has been removed entirely.
"""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock, patch

import pytest

from modules.tui.src.surface_tui_app_screen import QwenTuiApp


def _make_app() -> QwenTuiApp:
    return QwenTuiApp(
        workspace=MagicMock(),
        prompt=MagicMock(),
        slot_config=MagicMock(),
        session=MagicMock(),
        jobs=MagicMock(),
        updater=MagicMock(),
        job_storage=MagicMock(),
    )


class _ButtonEvent:
    """Minimal stand-in for ``Button.Pressed`` carrying only the id."""

    def __init__(self, button_id: str) -> None:
        self.button = _Button(button_id)


class _Button:
    def __init__(self, button_id: str) -> None:
        self.id = button_id
        self.name = None


class TestSyncSessionsButtonWiring:
    """The SYNC SESSIONS button routes to the session-pool sync worker."""

    def test_sync_button_runs_the_session_sync(self) -> None:
        """Pressing ``btn-session-add`` calls ``_run_session_sync``."""

        async def _run() -> None:
            app = _make_app()
            async with app.run_test(size=(150, 44)):
                with patch.object(app, "_run_session_sync") as mock_sync:
                    app.on_button_pressed(_ButtonEvent("btn-session-add"))
                    mock_sync.assert_called_once()

        asyncio.run(_run())

    def test_action_session_sync_runs_the_worker(self) -> None:
        """The ``a`` session_sync binding routes to the sync worker too."""

        async def _run() -> None:
            app = _make_app()
            async with app.run_test(size=(150, 44)):
                with patch.object(app, "_run_session_sync") as mock_sync:
                    app.action_session_sync()
                    mock_sync.assert_called_once()

        asyncio.run(_run())

    def test_add_session_modal_is_removed(self) -> None:
        """``AddSessionModal`` no longer exists in the component module."""
        import importlib

        component = importlib.import_module("modules.tui.src.surface_tui_component")
        assert not hasattr(component, "AddSessionModal")

    def test_legacy_session_setup_screen_is_removed(self) -> None:
        """``SessionSetupScreen`` and its module are gone for good."""
        import importlib

        with pytest.raises(ModuleNotFoundError):
            importlib.import_module("modules.tui.src.surface_tui_session_setup")
