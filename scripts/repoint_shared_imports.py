#!/usr/bin/env python3
"""Re-point shared/src/<feature> module imports to the flat shared/src root."""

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

_PATTERN = re.compile(
    r"\bmodules\.shared\.src\.(?P<feature>"
    + "|".join(re.escape(f) for f in FEATURES)
    + r")\.(?P<module>\w+)"
)

_SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "dist", "build"}


def _should_recheck(path: Path) -> bool:
    parts = path.parts
    if any(p in _SKIP_DIRS for p in parts):
        return False
    return path.suffix == ".py"


def main() -> None:
    changed: list[str] = []
    for path in REPO_ROOT.rglob("*.py"):
        if not _should_recheck(path):
            continue
        text = path.read_text(encoding="utf-8")
        new_text = _PATTERN.sub(
            lambda m: f"modules.shared.src.{m.group('module')}", text
        )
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
