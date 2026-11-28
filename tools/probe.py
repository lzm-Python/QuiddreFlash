"""Headless probe: print what the USB layer sees, without starting Qt.

Usage:
    python tools/probe.py
    python tools/probe.py --demo
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.devices import classify, demo_devices  # noqa: E402
from app.core.usbenum import list_usb_nodes  # noqa: E402


def main() -> int:
    demo = "--demo" in sys.argv
    nodes = list_usb_nodes()
    print("USB device nodes present: %d" % len(nodes))
    for node in nodes:
        print(
            "  %04X:%04X  %-34s  %s"
            % (node.vid, node.pid, node.instance_id, node.label)
        )

    devices = demo_devices() if demo else classify(nodes)
    print("\nRecognised devices: %d" % len(devices))
    for device in devices:
        print(
            "  [%s] %s | %s | model=%s | serial=%s | %s"
            % (
                device.platform,
                device.name,
                device.mode_label,
                device.model or "-",
                device.serial or "-",
                device.location or "-",
            )
        )
    if not devices:
        print("  (none) — connect a phone, or run with --demo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
