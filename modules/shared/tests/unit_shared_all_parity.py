"""CI parity gate for the shared kernel's public import surface.

After the PR #802 flatten, ``modules.shared.src`` re-exports the surviving
flat root modules (``taxonomy_core_*``, ``utility_core_*``) directly. ``__all__``
is the ``from modules.shared.src import *`` symbol surface, and every name in
it must actually be resolvable as an attribute on the package. A stale entry in
``__all__`` would silently break ``from modules.shared.src import <name>``
consumers, so this test locks the invariant the deep-review QA-003 proposed:
``python -c "import modules.shared.src; assert all(hasattr(modules.shared.src, m)
for m in modules.shared.src.__all__)"``.

The reverse direction (every importable module attribute listed in ``__all__``)
is intentionally NOT asserted: the flat module re-exports (e.g.
``taxonomy_core_constant``, ``utility_response_normalizer``) are exposed as
package attributes for ``from modules.shared.src import <module>`` but are not
members of the ``__all__`` symbol surface. That asymmetry is by design.
"""

from __future__ import annotations

import modules.shared.src as shared


def test_every_all_entry_is_importable():
    """Every name in ``__all__`` must be an attribute on the package."""
    missing = [name for name in shared.__all__ if not hasattr(shared, name)]
    assert not missing, (
        f"modules.shared.src.__all__ lists names that are not importable attributes on the package: {missing}"
    )
