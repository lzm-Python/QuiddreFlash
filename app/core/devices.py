"""Device classification: map raw USB nodes onto Apple / Samsung models.

Mode is decided first by product id, then by description keywords, so unknown
future hardware still lands on something sensible.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .usbenum import UsbNode

VID_APPLE = 0x05AC
VID_SAMSUNG = 0x04E8

MODE_NORMAL = "normal"
MODE_RECOVERY = "recovery"
MODE_DFU = "dfu"
MODE_DOWNLOAD = "download"
MODE_UNKNOWN = "unknown"

APPLE_PIDS = {
    0x1227: MODE_DFU,
    0x1222: MODE_DFU,
    0x1280: MODE_RECOVERY,
    0x1281: MODE_RECOVERY,
    0x1282: MODE_RECOVERY,
    0x1283: MODE_RECOVERY,
    0x12A0: MODE_NORMAL,
    0x12A1: MODE_NORMAL,
    0x12A2: MODE_NORMAL,
    0x12A3: MODE_NORMAL,
    0x12A8: MODE_NORMAL,
    0x12AB: MODE_NORMAL,
    0x12AC: MODE_NORMAL,
    0x1338: MODE_NORMAL,
}

SAMSUNG_PIDS = {
    0x685D: MODE_DOWNLOAD,
    0x685B: MODE_DOWNLOAD,
    0x685C: MODE_DOWNLOAD,
    0x6860: MODE_NORMAL,
    0x6861: MODE_NORMAL,
    0x6862: MODE_NORMAL,
    0x6865: MODE_NORMAL,
    0x6866: MODE_NORMAL,
    0x681C: MODE_NORMAL,
    0x681D: MODE_NORMAL,
}

MODE_LABELS = {
    (VID_APPLE, MODE_NORMAL): "正常模式",
    (VID_APPLE, MODE_RECOVERY): "恢复模式",
    (VID_APPLE, MODE_DFU): "DFU 模式",
    (VID_SAMSUNG, MODE_NORMAL): "正常模式",
    (VID_SAMSUNG, MODE_DOWNLOAD): "Download 模式",
    (VID_SAMSUNG, MODE_RECOVERY): "Recovery 模式",
}

PLATFORM_LABELS = {VID_APPLE: "Apple", VID_SAMSUNG: "Samsung"}


@dataclass
class Device:
    platform: str
    vendor_id: int
    product_id: int
    mode: str
    name: str
    description: str
    serial: str
    location: str
    model: str = ""
    backends: list[str] = field(default_factory=list)

    @property
    def key(self) -> str:
        return "%04x:%04x:%s" % (self.vendor_id, self.product_id, self.serial)

    @property
    def mode_label(self) -> str:
        return MODE_LABELS.get((self.vendor_id, self.mode), "未知模式")

    @property
    def flashable(self) -> bool:
        return self.mode in (MODE_DFU, MODE_RECOVERY, MODE_DOWNLOAD)

    @property
    def capabilities(self) -> list[str]:
        if self.mode == MODE_DFU:
            return ["刷机", "退出 DFU"]
        if self.mode == MODE_RECOVERY:
            return ["刷机", "退出恢复模式"]
        if self.mode == MODE_DOWNLOAD:
            return ["刷机", "读取分区表"]
        if self.mode == MODE_NORMAL and self.vendor_id == VID_APPLE:
            return ["读取信息", "整机备份", "刷机（需联网签名）"]
        if self.mode == MODE_NORMAL and self.vendor_id == VID_SAMSUNG:
            return ["读取信息", "文件传输", "备份"]
        return ["读取信息"]


_SM_RE = re.compile(r"SM-[A-Z0-9]{3,6}", re.IGNORECASE)


def _model_from_text(*texts: str) -> str:
    for text in texts:
        if not text:
            continue
        match = _SM_RE.search(text)
        if match:
            return match.group(0).upper()
    return ""


def _clean_serial(serial: str) -> str:
    """Windows composite ids like 6&43A2A7A&1&0000 are not real serials."""

    if not serial:
        return ""
    head = serial.split("&")[0]
    if "&" in serial and not any(c.isalpha() for c in head):
        return ""
    return serial


def _apple_mode(node: UsbNode) -> str:
    if node.pid in APPLE_PIDS:
        return APPLE_PIDS[node.pid]
    text = (node.desc + node.friendly_name).lower()
    if "dfu" in text:
        return MODE_DFU
    if "recovery" in text:
        return MODE_RECOVERY
    if any(family in text for family in ("iphone", "ipad", "ipod")):
        return MODE_NORMAL
    return MODE_UNKNOWN


def _samsung_mode(node: UsbNode) -> str:
    if node.pid in SAMSUNG_PIDS:
        return SAMSUNG_PIDS[node.pid]
    text = (node.desc + node.friendly_name).lower()
    if "download" in text or "odin" in text:
        return MODE_DOWNLOAD
    if "recovery" in text:
        return MODE_RECOVERY
    if any(word in text for word in ("mtp", "modem", "composite")):
        return MODE_NORMAL
    return MODE_UNKNOWN


def _apple_name(node: UsbNode) -> str:
    text = (node.friendly_name + " " + node.desc).lower()
    for family, label in (("iphone", "iPhone"), ("ipad", "iPad"), ("ipod", "iPod")):
        if family in text:
            return label
    return "Apple 设备"


def _samsung_name(node: UsbNode, model: str) -> str:
    if model:
        return model
    label = node.label
    if label.upper().startswith("SM-"):
        return label.upper()
    return "Samsung 设备"


def _representatives(nodes: list[UsbNode]) -> list[UsbNode]:
    """Keep parent nodes; fall back to a child interface when no parent exists."""

    parents: list[UsbNode] = []
    orphans: dict[tuple[int, int], UsbNode] = {}

    for node in nodes:
        if node.vid not in (VID_APPLE, VID_SAMSUNG):
            continue
        if node.is_child_interface:
            orphans.setdefault((node.vid, node.pid), node)
        else:
            parents.append(node)

    covered = {(node.vid, node.pid) for node in parents}
    for key, node in orphans.items():
        if key not in covered:
            parents.append(node)
    return parents


def classify(nodes: list[UsbNode]) -> list[Device]:
    """Collapse USB nodes into one Device per physical handset."""

    seen: dict[tuple[int, int, str], UsbNode] = {}
    for node in _representatives(nodes):
        serial = _clean_serial(node.serial) or node.instance_id
        seen.setdefault((node.vid, node.pid, serial), node)

    devices: list[Device] = []
    for (vid, pid, _key_serial), node in seen.items():
        serial = _clean_serial(node.serial)
        if vid == VID_APPLE:
            mode = _apple_mode(node)
            model = ""
            name = _apple_name(node)
        else:
            mode = _samsung_mode(node)
            model = _model_from_text(node.friendly_name, node.desc, node.manufacturer)
            name = _samsung_name(node, model)

        devices.append(
            Device(
                platform=PLATFORM_LABELS[vid],
                vendor_id=vid,
                product_id=pid,
                mode=mode,
                name=name,
                description=node.label,
                serial=serial or "未暴露",
                location=node.location,
                model=model,
            )
        )

    order = {VID_APPLE: 0, VID_SAMSUNG: 1}
    devices.sort(key=lambda d: (order.get(d.vendor_id, 9), d.serial))
    return devices


def demo_devices() -> list[Device]:
    """Synthetic devices used by QUIDDRE_DEBUG_DEMO=1 for UI work."""

    return [
        Device(
            platform="Apple",
            vendor_id=VID_APPLE,
            product_id=0x12A8,
            mode=MODE_NORMAL,
            name="iPhone",
            description="Apple iPhone",
            serial="00008120-000A1B2C3D4E5F6G",
            location="Port_#0001.Hub_#0003",
        ),
        Device(
            platform="Apple",
            vendor_id=VID_APPLE,
            product_id=0x1281,
            mode=MODE_RECOVERY,
            name="Apple 设备",
            description="Apple Mobile Device (Recovery Mode)",
            serial="CPID:8015 CPRV:11 BDID:0E ECID:0A1B2C3D4E",
            location="Port_#0001.Hub_#0003",
        ),
        Device(
            platform="Samsung",
            vendor_id=VID_SAMSUNG,
            product_id=0x685D,
            mode=MODE_DOWNLOAD,
            name="SM-S928B",
            description="SAMSUNG Mobile USB Download Mode",
            serial="R58W12ABCDE",
            location="Port_#0004.Hub_#0002",
            model="SM-S928B",
        ),
    ]
