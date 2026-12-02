"""qwen-web-arwaky browser feature — Playwright adapter, session check, model policy.

Flat package: agent, capabilities, contracts, and utilities all live at this
level. Public import surface: ``from modules.browser.src import <name>``.
"""

from . import (
    agent_browser_orchestrator as agent_browser_orchestrator,
)
from . import (
    capabilities_browser_diagnostics as capabilities_browser_diagnostics,
)
from . import (
    capabilities_browser_lifecycle as capabilities_browser_lifecycle,
)
from . import (
    capabilities_browser_model_policy as capabilities_browser_model_policy,
)
from . import (
    capabilities_browser_navigation as capabilities_browser_navigation,
)
from . import (
    contract_browser_aggregate as contract_browser_aggregate,
)
from . import (
    contract_browser_protocol as contract_browser_protocol,
)
from . import (
    utility_browser_async_loop as utility_browser_async_loop,
)
from . import (
    utility_browser_model_target as utility_browser_model_target,
)
from . import (
    utility_update_browser_binary as utility_update_browser_binary,
)
