"""UI smoke test: builds the window, renders a PNG, exits.

    python tools/ui_smoke.py out.png            # offscreen (no system fonts)
    python tools/ui_smoke.py out.png --real     # real Windows QPA, hidden
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
REAL = "--real" in sys.argv

os.environ.setdefault("QUIDDRE_DEBUG_DEMO", "1")
if not REAL:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from app.ui.main_window import MainWindow  # noqa: E402
from app.ui.theme import QSS  # noqa: E402


def main() -> int:
    target = ARGS[0] if ARGS else "ui_smoke.png"
    app = QApplication(sys.argv[:1])
    app.setStyleSheet(QSS)

    window = MainWindow()
    window.resize(1180, 760)
    if REAL:
        window.setAttribute(Qt.WA_DontShowOnScreen, True)
    window.show()

    def capture() -> None:
        pixmap = window.grab()
        ok = pixmap.save(target)
        print("saved=%s ok=%s size=%dx%d" % (target, ok, pixmap.width(), pixmap.height()))
        window.scanner.stop()
        window.scanner.wait(2000)
        app.quit()

    QTimer.singleShot(3000, capture)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
