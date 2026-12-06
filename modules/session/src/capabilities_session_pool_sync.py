"""Session-pool sync capability (capabilities layer).

Mirrors discovered Brave master profiles into the session pool and drops
pool entries that are not Brave masters. Never raises: a failed sync
returns a :class:`SyncReport` with ``error`` set.

AES201: capability layer imports contracts, taxonomy, and utilities only.
"""

from __future__ import annotations

from modules.session.src.contract_session_protocol import (
    ISessionBraveDiscoveryProtocol,
    ISessionManagerProtocol,
    ISessionPoolSyncProtocol,
)
from modules.session.src.taxonomy_session_vo import SyncReport
from modules.shared.src.utility_logger_factory import get_logger

log = get_logger("session_pool_sync")


# ─── Block 1: Module Declaration ───
class SessionPoolSync(ISessionPoolSyncProtocol):
    """Mirror Brave profiles into the pool, dropping non-Brave entries."""

    # ─── Block 2: Module Contract ───
    def __init__(
        self,
        manager: ISessionManagerProtocol,
        discovery: ISessionBraveDiscoveryProtocol,
    ) -> None:
        self._manager = manager
        self._discovery = discovery

    def sync(self) -> SyncReport:
        """Mirror discovered Brave profiles into the pool and report the outcome.

        Never raises: on failure returns a :class:`SyncReport` with ``error``
        set and ``added``/``removed`` left at 0.
        """
        try:
            prune = self._manager.remove_non_brave_entries()
            added = 0
            for profile in self._discovery.discover():
                if not profile.is_regular_browser:
                    continue
                self._manager.register_brave_profile(profile)
                added += 1
            total = len(self._manager.load_pool().sessions)
            return SyncReport(
                added=added,
                removed=prune.dropped,
                total=total,
                message=f"sync complete: {added} added, {prune.dropped} removed, {total} total",
            )
        except Exception as exc:
            log.warning("session_sync_failed", error=str(exc))
            return SyncReport(message=f"sync failed: {exc}", error=str(exc))


# ─── Block 3: Module Helpers ───
__all__ = ["SessionPoolSync"]
