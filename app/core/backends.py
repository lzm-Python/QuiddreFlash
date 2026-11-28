"""Optional enrichment backends.

The scan itself never depends on these. When adb or libimobiledevice happen to
be on PATH we can read a few extra fields; otherwise the device is still
identified correctly from the USB layer alone.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class BackendStatus:
    adb: str = ""
    ideviceinfo: str = ""

    @property
    def any_available(self) -> bool:
        return bool(self.adb or self.ideviceinfo)

    @property
    def summary(self) -> str:
        parts = []
        parts.append("adb 就绪" if self.adb else "adb 未安装")
        parts.append("ideviceinfo 就绪" if self.ideviceinfo else "ideviceinfo 未安装")
        return " · ".join(parts)


def probe_backends() -> BackendStatus:
    return BackendStatus(
        adb=shutil.which("adb") or "",
        ideviceinfo=shutil.which("ideviceinfo") or "",
    )


def _run(cmd: list[str], timeout: float = 2.0) -> str:
    try:
        out = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return out.stdout.strip()
    except Exception:
        return ""


def adb_getprops(serial: str) -> dict[str, str]:
    """Read a handful of props from a Samsung handset in normal mode."""

    fields = {
        "ro.product.model": "model",
        "ro.build.version.release": "android",
        "ro.build.version.incremental": "build",
        "ro.csc.country_code": "region",
        "ro.csc.sales_code": "csc",
        "ro.boot.verifiedbootstate": "verified",
        "ro.boot.warranty_bit": "knox",
    }
    result: dict[str, str] = {}
    for prop, key in fields.items():
        value = _run(["adb", "-s", serial, "shell", "getprop", prop])
        if value:
            result[key] = value
    return result
