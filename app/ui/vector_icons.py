"""Vector platform marks, drawn with QPainter instead of bitmap assets.

Apple: rounded device body with a notch. Samsung: rounded device body with a
centred punch hole. Both are pure geometry, so they stay sharp at any DPI.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

TINT = {
    "Apple": "#A78BFA",
    "Samsung": "#22D3EE",
}

FALLBACK_TINT = "#A78BFA"


class PlatformBadge(QWidget):
    """44 px square badge: vector glyph on the QSS rounded background."""

    def __init__(self, platform: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.platform = platform
        self.setObjectName("Badge")
        self.setFixedSize(44, 44)
        self.setAttribute(Qt.WA_StyledBackground, True)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        tint = QColor(TINT.get(self.platform, FALLBACK_TINT))
        pen = QPen(tint)
        pen.setWidthF(1.6)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(QRectF(12.5, 5.5, 19.0, 33.0), 5.5, 5.5)

        painter.setPen(Qt.NoPen)
        painter.setBrush(tint)
        if self.platform == "Apple":
            painter.drawRoundedRect(QRectF(18.0, 4.6, 8.0, 3.4), 1.7, 1.7)
        else:
            painter.drawEllipse(QPointF(22.0, 9.6), 1.5, 1.5)

        painter.end()
