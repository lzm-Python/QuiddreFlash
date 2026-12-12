"""Main window: brand header, device list, detail panel, status bar."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from ..core.devices import (
    MODE_DFU,
    MODE_DOWNLOAD,
    MODE_NORMAL,
    MODE_RECOVERY,
    Device,
)
from ..core.scanner import Scanner
from ..paths import asset
from .vector_icons import PlatformBadge


class DeviceCard(QFrame):
    activated = Signal(str)

    def __init__(self, device: Device, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.device = device
        self.setObjectName("Card")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(80)
        self.setProperty("selected", False)

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 10, 12, 10)
        row.setSpacing(12)

        badge = PlatformBadge(device.platform)
        row.addWidget(badge, 0, Qt.AlignVCenter)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        text_col.setContentsMargins(0, 0, 0, 0)

        self.name_label = QLabel(device.name)
        self.name_label.setObjectName("CardName")
        self.desc_label = QLabel(device.serial or device.description or "—")
        self.desc_label.setObjectName("CardDesc")
        self.desc_label.setMaximumWidth(190)
        text_col.addWidget(self.name_label)
        text_col.addWidget(self.desc_label)
        row.addLayout(text_col, 1)

        self.pill = QLabel(device.mode_label)
        self.pill.setObjectName("ModePill")
        self.pill.setAlignment(Qt.AlignCenter)
        self.pill.setProperty("level", _pill_level(device.mode))
        row.addWidget(self.pill, 0, Qt.AlignVCenter)

    def set_selected(self, value: bool) -> None:
        self.setProperty("selected", bool(value))
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.LeftButton:
            self.activated.emit(self.device.key)
        super().mousePressEvent(event)


class Field(QWidget):
    def __init__(self, label: str, value: str, mono: bool = False, parent=None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(16)

        key = QLabel(label)
        key.setObjectName("FieldLabel")
        key.setFixedWidth(104)
        key.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        val = QLabel(value or "—")
        val.setObjectName("ValueMono" if mono else "FieldValue")
        val.setWordWrap(True)
        val.setTextInteractionFlags(Qt.TextSelectableByMouse)

        row.addWidget(key, 0, Qt.AlignTop)
        row.addWidget(val, 1)


class DetailPanel(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("DetailPanel")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(24, 22, 24, 22)
        self.content_layout.setSpacing(10)

        self.scroll.setWidget(self.content)
        outer.addWidget(self.scroll)

        self.show_empty()

    def _clear(self) -> None:
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _section(self, title: str) -> None:
        label = QLabel(title)
        label.setObjectName("SectionTitle")
        self.content_layout.addSpacing(10)
        self.content_layout.addWidget(label)

    def _hairline(self) -> None:
        line = QFrame()
        line.setObjectName("Hairline")
        line.setFixedHeight(1)
        self.content_layout.addWidget(line)

    def show_empty(self) -> None:
        self._clear()
        self.content_layout.addStretch(1)
        title = QLabel("未检测到设备")
        title.setObjectName("EmptyTitle")
        title.setAlignment(Qt.AlignCenter)
        hint = QLabel(
            "用数据线连接 iPhone 或 Galaxy 设备后会自动出现。\n"
            "DFU / 恢复模式 / Download 模式同样可以识别。"
        )
        hint.setObjectName("EmptyHint")
        hint.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(title)
        self.content_layout.addWidget(hint)
        self.content_layout.addStretch(2)

    def show_device(self, device: Device) -> None:
        self._clear()

        header = QLabel(device.name)
        header.setObjectName("DetailName")
        sub = QLabel(device.description or "—")
        sub.setObjectName("DetailDesc")
        sub.setWordWrap(True)
        self.content_layout.addWidget(header)
        self.content_layout.addWidget(sub)

        self._section("基本信息")
        self._hairline()
        self.content_layout.addWidget(Field("平台", device.platform))
        self.content_layout.addWidget(
            Field("设备名称", device.name, mono=False)
        )
        if device.model:
            self.content_layout.addWidget(Field("型号标识", device.model, mono=True))
        self.content_layout.addWidget(Field("当前模式", device.mode_label))
        self.content_layout.addWidget(
            Field("序列号", device.serial or "未暴露", mono=True)
        )

        self._section("连接信息")
        self._hairline()
        self.content_layout.addWidget(
            Field("VID / PID", "%04X / %04X" % (device.vendor_id, device.product_id), mono=True)
        )
        self.content_layout.addWidget(
            Field("设备描述", device.description or "—")
        )
        self.content_layout.addWidget(
            Field("端口位置", device.location or "—", mono=True)
        )
        self.content_layout.addWidget(Field("连接方式", "USB"))

        self._section("当前可执行操作")
        self._hairline()
        caps = "、".join(device.capabilities)
        self.content_layout.addWidget(Field("能力", caps))

        if device.mode == MODE_DFU:
            note = "设备处于 DFU，屏幕无显示，属正常状态。"
        elif device.mode == MODE_RECOVERY:
            note = "设备处于恢复模式，可按组合键退出或进入刷机流程。"
        elif device.mode == MODE_DOWNLOAD:
            note = "设备处于 Download 模式，可直接进入固件刷写流程。"
        else:
            note = "正常模式仅可读取信息，刷机需先进入低层模式。"
        tip = QLabel(note)
        tip.setObjectName("EmptyHint")
        tip.setWordWrap(True)
        self.content_layout.addSpacing(6)
        self.content_layout.addWidget(tip)
        self.content_layout.addStretch(1)


def _pill_level(mode: str) -> str:
    if mode in (MODE_DFU, MODE_RECOVERY, MODE_DOWNLOAD):
        return "ok"
    if mode == MODE_NORMAL:
        return "info"
    return "muted"


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Quiddre Flash")
        self.resize(1180, 760)
        self.setMinimumSize(1000, 640)

        self._cards: dict[str, DeviceCard] = {}
        self._devices: dict[str, Device] = {}
        self._selected_key: str | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_header())
        root.addWidget(self._build_body(), 1)
        root.addWidget(self._build_copybar())
        root.addWidget(self._build_footer())

        self.scanner = Scanner(self)
        self.scanner.devicesChanged.connect(self._on_devices)
        self.scanner.scanFailed.connect(self._on_scan_failed)
        self.scanner.start()

    def _build_header(self) -> QWidget:
        header = QFrame()
        header.setObjectName("Header")
        header.setFixedHeight(86)

        row = QHBoxLayout(header)
        row.setContentsMargins(24, 14, 24, 14)
        row.setSpacing(14)

        logo = QLabel()
        pixmap = QPixmap(asset("app_256.png"))
        if not pixmap.isNull():
            logo.setPixmap(
                pixmap.scaled(46, 46, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
        logo.setFixedSize(46, 46)
        row.addWidget(logo, 0, Qt.AlignVCenter)

        titles = QVBoxLayout()
        titles.setSpacing(1)
        title = QLabel("Quiddre Flash")
        title.setObjectName("BrandTitle")
        sub = QLabel("iOS & Samsung 设备工具")
        sub.setObjectName("BrandSub")
        titles.addWidget(title)
        titles.addWidget(sub)
        row.addLayout(titles)
        row.addStretch(1)

        self.count_label = QLabel("扫描中")
        self.count_label.setObjectName("BrandSub")
        row.addWidget(self.count_label, 0, Qt.AlignVCenter)

        self.rescan_button = QPushButton("重新扫描")
        self.rescan_button.setObjectName("GhostButton")
        self.rescan_button.setCursor(Qt.PointingHandCursor)
        self.rescan_button.clicked.connect(self._force_rescan)
        row.addWidget(self.rescan_button, 0, Qt.AlignVCenter)

        return header

    def _build_body(self) -> QWidget:
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.setHandleWidth(12)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(20, 16, 0, 16)
        left_layout.setSpacing(10)

        self.list_title = QLabel("已连接设备")
        self.list_title.setObjectName("SectionTitle")
        left_layout.addWidget(self.list_title)

        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list_host = QWidget()
        self.list_layout = QVBoxLayout(self.list_host)
        self.list_layout.setContentsMargins(0, 0, 4, 0)
        self.list_layout.setSpacing(10)
        self.list_layout.addStretch(1)
        area.setWidget(self.list_host)
        left_layout.addWidget(area, 1)
        left.setMinimumWidth(320)

        self.detail = DetailPanel()
        self.detail.setMinimumWidth(420)

        splitter.addWidget(left)
        splitter.addWidget(self.detail)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([360, 800])

        wrapper = QWidget()
        wrapper_layout = QHBoxLayout(wrapper)
        wrapper_layout.setContentsMargins(0, 0, 0, 0)
        wrapper_layout.addWidget(splitter)
        return wrapper

    def _build_copybar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("StatusBar")
        lay = QVBoxLayout(bar)
        lay.setContentsMargins(24, 6, 24, 8)
        lay.setSpacing(0)
        lab = QLabel("© 2026 Quiddre (LZM). All Rights Reserved.\n本软件为 Quiddre 生态系统的一部分，遵循开源协议，30年不闭源。")
        lab.setObjectName("StatusBar")
        lab.setStyleSheet("font-size:10px;")
        lay.addWidget(lab)
        return bar

    def _build_footer(self) -> QWidget:
        footer = QFrame()
        footer.setObjectName("StatusBar")
        footer.setFixedHeight(32)

        row = QHBoxLayout(footer)
        row.setContentsMargins(24, 0, 24, 0)
        row.setSpacing(8)

        self.status_label = QLabel("USB 枚举就绪")
        self.status_label.setObjectName("StatusBar")
        row.addWidget(self.status_label)
        row.addStretch(1)

        version = QLabel("Quiddre Flash 1.0.0")
        version.setObjectName("StatusBar")
        row.addWidget(version)
        return footer

    def _force_rescan(self) -> None:
        self.scanner.stop()
        self.scanner.wait(2000)
        self.scanner = Scanner(self)
        self.scanner.devicesChanged.connect(self._on_devices)
        self.scanner.scanFailed.connect(self._on_scan_failed)
        self.scanner.start()

    def _on_scan_failed(self, message: str) -> None:
        self.status_label.setText("USB 枚举异常：%s" % message)

    def _on_devices(self, devices: list[Device]) -> None:
        self._devices = {d.key: d for d in devices}

        if self._selected_key not in self._devices:
            self._selected_key = devices[0].key if devices else None

        self._rebuild_list(devices)
        self._refresh_detail()
        self.count_label.setText(
            "%d 台设备在线" % len(devices) if devices else "未检测到设备"
        )
        modes = sorted({d.mode_label for d in devices})
        self.status_label.setText(
            "USB 枚举就绪 · %s" % (" · ".join(modes) if modes else "等待设备接入")
        )

    def _rebuild_list(self, devices: list[Device]) -> None:
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._cards.clear()

        for device in devices:
            card = DeviceCard(device)
            card.activated.connect(self._select)
            card.set_selected(device.key == self._selected_key)
            self.list_layout.addWidget(card)
            self._cards[device.key] = card

        self.list_layout.addStretch(1)
        self.list_title.setText("已连接设备　%d" % len(devices))

    def _select(self, key: str) -> None:
        self._selected_key = key
        for card_key, card in self._cards.items():
            card.set_selected(card_key == key)
        self._refresh_detail()

    def _refresh_detail(self) -> None:
        device = self._devices.get(self._selected_key or "")
        if device is None:
            self.detail.show_empty()
        else:
            self.detail.show_device(device)

    def closeEvent(self, event) -> None:  # noqa: N802
        self.scanner.stop()
        self.scanner.wait(2000)
        super().closeEvent(event)
