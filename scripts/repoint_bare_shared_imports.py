#!/usr/bin/env python3
"""Re-point remaining bare `from modules.shared.src.<feature> import <name>`
imports to `from modules.shared.src import <name>`, and rewrite docstring or
comment references to old subfolder paths to the flat layout."""

from __future__ import annotations

import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
FEATURES = (
    "browser",
    "common",
    "config",
    "jobs",
    "logging",
    "prompt",
    "prompt_runtime",
    "session",
    "swarm",
    "update",
)
_FEATURES_ALT = "|".join(re.escape(f) for f in FEATURES)

# `from modules.shared.src.<feature> import <names>` — the import names stay
# the same; only the module path loses the <feature> segment.
_BARE_FROM = re.compile(
    r"from\s+modules\.shared\.src\.(?:" + _FEATURES_ALT + r")\s+import\s+"
)

# Docstring/comment path references: `modules/shared/src/<feature>/` → `modules/shared/src/`
# and `modules/shared/src/<feature>` (without trailing slash) → `modules/shared/src/`
_DOCREF = re.compile(
    r"modules/shared/src/(?:" + _FEATURES_ALT + r")/?"
)

_SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "dist", "build"}


def _should_recheck(path: Path) -> bool:
    parts = path.parts
    if any(p in _SKIP_DIRS for p in parts):
        return False
    return path.suffix == ".py"


def _fix_text(text: str) -> str:
    # Pass 1: bare `from modules.shared.src.<feature> import ...`
    text = re.sub(
        r"from\s+modules\.shared\.src\.(?:" + _FEATURES_ALT + r")\s+import\s",
        "from modules.shared.src import ",
        text,
    )
    # Pass 2: docstring/comment path refs
    text = re.sub(
        r"modules/shared/src/(?:" + _FEATURES_ALT + r")/",
        "modules/shared/src/",
        text,
    )
    # Standalone refs without trailing slash (e.g. `shared/src/common` in prose)
    text = re.sub(
        r"modules/shared/src/(?:" + _FEATURES_ALT + r")(?![/\w])",
        "modules/shared/src",
        text,
    )
    return text


def main() -> None:
    changed: list[str] = []
    for path in REPO_ROOT.rglob("*.py"):
        if not _should_recheck(path):
            continue
        text = path.read_text(encoding="utf-8")
        new_text = _fix_text(text)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            changed.append(str(path.relative_to(REPO_ROOT)))

    if not changed:
        print("No files needed re-pointing.")
        return

    print(f"Re-pointed {len(changed)} file(s):")
    for rel in sorted(changed):
        print(f"  {rel}")


if __name__ == "__main__":
    main()
