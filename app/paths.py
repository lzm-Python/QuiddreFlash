"""Resource path helper that works both in source runs and in the frozen exe."""

from __future__ import annotations

import os
import sys


def app_root() -> str:
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def asset(name: str) -> str:
    return os.path.join(app_root(), "assets", name)
