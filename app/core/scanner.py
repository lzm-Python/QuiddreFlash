"""Background polling thread: re-enumerates USB and pushes deltas to the UI."""

from __future__ import annotations

import os

from PySide6.QtCore import QThread, Signal

from .devices import Device, classify, demo_devices
from .usbenum import list_usb_nodes


class Scanner(QThread):
    devicesChanged = Signal(list)
    scanFailed = Signal(str)

    def __init__(self, parent=None, interval: float = 1.5) -> None:
        super().__init__(parent)
        self._interval = max(0.5, float(interval))
        self._running = True
        self._demo = os.environ.get("QUIDDRE_DEBUG_DEMO") == "1"

    def stop(self) -> None:
        self._running = False

    def signature(self, devices: list[Device]) -> list[tuple]:
        return [
            (d.key, d.mode, d.description, d.location, d.name) for d in devices
        ]

    def run(self) -> None:
        last: list[tuple] | None = None
        while self._running:
            try:
                devices = demo_devices() if self._demo else classify(list_usb_nodes())
                current = self.signature(devices)
                if current != last:
                    last = current
                    self.devicesChanged.emit(devices)
            except Exception as exc:  # keep the thread alive on driver hiccups
                self.scanFailed.emit(str(exc))
            elapsed = 0.0
            while self._running and elapsed < self._interval:
                self.msleep(100)
                elapsed += 0.1
