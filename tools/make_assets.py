"""Restore binary icon assets.

Preferred path: decode assets/icon.ico.b64 and assets/icon_256.png.b64, which are
byte-identical to the icons shipped in the release build.

Fallback: when those sources are absent, redraw the mark from geometry with
tools/make_icon.py so a fresh clone can still build. Run before packaging
(build.ps1 already does).
"""

from __future__ import annotations

import base64
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAIRS = [
    ("icon.ico.b64", "app.ico"),
    ("icon_256.png.b64", "app_256.png"),
]


def _decode_sources() -> bool:
    decoded = False
    for source, target in PAIRS:
        src_path = os.path.join(ASSETS, source)
        dst_path = os.path.join(ASSETS, target)
        if not os.path.exists(src_path):
            continue
        with open(src_path, "r", encoding="ascii") as handle:
            payload = base64.b64decode(handle.read().strip())
        with open(dst_path, "wb") as handle:
            handle.write(payload)
        print("%s -> %s (%d bytes)" % (source, target, len(payload)))
        decoded = True
    return decoded


def main() -> int:
    if _decode_sources():
        return 0

    print("base64 icon sources missing, redrawing from geometry")
    import make_icon

    return make_icon.main()


if __name__ == "__main__":
    raise SystemExit(main())
