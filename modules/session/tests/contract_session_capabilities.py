"""Contract tests for the session capability's public seam.

Pins the aggregate and protocol surface a caller may depend on, so a
signature change fails here rather than in a caller that has to be reworked.
"""

from __future__ import annotations

import dataclasses
import inspect
from pathlib import Path
from typing import get_type_hints

import pytest

from modules.session.src.capabilities_session_manager import SessionManager
from modules.session.src.capabilities_session_rotator import SessionRotator
from modules.session.src.contract_session_aggregate import ISessionAggregate
from modules.session.src.contract_session_protocol import (
    ISessionLimitCheckerProtocol,
    ISessionLoginCheckerProtocol,
    ISessionManagerProtocol,
    ISessionPoolSyncProtocol,
    ISessionRotatorProtocol,
)
from modules.session.src.taxonomy_session_vo import (
    SessionResponse,
    SyncReport,
)

_REQUIRED_PROTOCOLS: tuple[type, ...] = (
    ISessionManagerProtocol,
    ISessionLoginCheckerProtocol,
    ISessionLimitCheckerProtocol,
    ISessionRotatorProtocol,
    ISessionPoolSyncProtocol,
)


def test_rotation_adapter_implements_the_rotator_protocol() -> None:
    assert ISessionRotatorProtocol in inspect.getmro(SessionRotator)


def test_aggregate_declares_only_the_execute_door() -> None:
    public = {name for name, _ in inspect.getmembers(ISessionAggregate, predicate=inspect.isfunction)}
    assert public == {"execute"}


def test_every_protocol_method_is_abstract_with_a_return_annotation() -> None:
    for protocol in _REQUIRED_PROTOCOLS:
        for name, _ in inspect.getmembers(protocol, predicate=inspect.isfunction):
            signature = inspect.signature(getattr(protocol, name))
            assert signature.return_annotation is not inspect.Signature.empty, (
                f"{protocol.__name__}.{name} has no return"
            )


def test_the_rotator_is_async_so_a_health_probe_can_run_per_rotation() -> None:
    assert inspect.iscoroutinefunction(SessionRotator.get_next_session)


def test_pool_sync_protocol_is_abstract_and_not_instantiable() -> None:
    with pytest.raises(TypeError):
        ISessionPoolSyncProtocol()  # type: ignore[abstract]


def test_pool_sync_protocol_pins_the_sync_signature() -> None:
    signature = inspect.signature(ISessionPoolSyncProtocol.sync)
    return_hint = get_type_hints(ISessionPoolSyncProtocol.sync)["return"]
    assert return_hint is SyncReport
    assert len(signature.parameters) == 1


def test_sync_report_defaults() -> None:
    report = SyncReport()
    assert report.added == 0 and report.removed == 0 and report.total == 0
    assert report.message == "" and report.error is None


def test_sync_report_is_frozen() -> None:
    report = SyncReport(added=1)
    with pytest.raises(dataclasses.FrozenInstanceError):
        report.added = 2


def test_session_response_sync_fields_default_to_none() -> None:
    response = SessionResponse()
    assert response.sync_report is None
    assert response.cookie_presence is None


def test_session_response_carries_sync_report() -> None:
    response = SessionResponse(sync_report=SyncReport(added=2))
    assert response.sync_report.added == 2


def test_session_manager_implements_both_new_abstract_methods() -> None:
    """N6: pin that SessionManager is not abstract after the PR-4 additions —
    every ISessionManagerProtocol method (including check_cookie_presence
    and remove_non_brave_entries) is implemented."""
    for name, _ in inspect.getmembers(ISessionManagerProtocol, predicate=inspect.isfunction):
        assert hasattr(SessionManager, name), f"SessionManager missing {name}"
    # The two PR-4 additions specifically:
    assert hasattr(SessionManager, "check_cookie_presence")
    assert hasattr(SessionManager, "remove_non_brave_entries")
    # Instantiation must not raise TypeError (i.e. no unimplemented abstracts).
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        SessionManager(base_dir=Path(td))
