"""Windows USB enumeration through SetupAPI.

No external binaries and no third-party packages: everything is raw ctypes so a
scan can run every couple of seconds without spawning processes.

We enumerate the "USB" enumerator with DIGCF_ALLCLASSES rather than the
USB_DEVICE interface class, because phones expose several child interfaces and
interface-class enumeration only finds part of them. Enumerating device nodes
gives one entry per physical device, parents included, and keeps working even
when the vendor driver is not installed (which is the normal state for a phone
sitting in DFU or Download mode).
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass

_setupapi = ctypes.WinDLL("setupapi", use_last_error=True)

DIGCF_PRESENT = 0x00000002
DIGCF_ALLCLASSES = 0x00000004

SPDRP_DEVICEDESC = 0x00000000
SPDRP_SERVICE = 0x00000004
SPDRP_MFG = 0x0000000B
SPDRP_FRIENDLYNAME = 0x0000000C
SPDRP_LOCATION_INFORMATION = 0x0000000D

INVALID_HANDLE = ctypes.c_void_p(-1).value


class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class SP_DEVINFO_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("ClassGuid", GUID),
        ("DevInst", wintypes.DWORD),
        ("Reserved", ctypes.c_void_p),
    ]


_setupapi.SetupDiGetClassDevsW.restype = wintypes.HANDLE
_setupapi.SetupDiGetClassDevsW.argtypes = [
    ctypes.c_void_p,
    wintypes.LPCWSTR,
    wintypes.HWND,
    wintypes.DWORD,
]
_setupapi.SetupDiEnumDeviceInfo.restype = wintypes.BOOL
_setupapi.SetupDiEnumDeviceInfo.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    ctypes.POINTER(SP_DEVINFO_DATA),
]
_setupapi.SetupDiGetDeviceInstanceIdW.restype = wintypes.BOOL
_setupapi.SetupDiGetDeviceInstanceIdW.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(SP_DEVINFO_DATA),
    wintypes.LPWSTR,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
]
_setupapi.SetupDiGetDeviceRegistryPropertyW.restype = wintypes.BOOL
_setupapi.SetupDiGetDeviceRegistryPropertyW.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(SP_DEVINFO_DATA),
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    ctypes.c_void_p,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
]
_setupapi.SetupDiDestroyDeviceInfoList.argtypes = [wintypes.HANDLE]


@dataclass
class UsbNode:
    """One present USB device node."""

    instance_id: str
    vid: int
    pid: int
    desc: str
    friendly_name: str
    manufacturer: str
    location: str
    service: str

    @property
    def serial(self) -> str:
        parts = self.instance_id.split("\\")
        return parts[2] if len(parts) >= 3 else ""

    @property
    def is_child_interface(self) -> bool:
        return "&MI_" in self.instance_id.split("\\")[1].upper()

    @property
    def label(self) -> str:
        return self.friendly_name or self.desc


def _read_prop(handle, did, prop: int, size: int = 1024) -> str:
    buf = ctypes.create_unicode_buffer(size)
    reg_type = wintypes.DWORD(0)
    needed = wintypes.DWORD(0)
    ok = _setupapi.SetupDiGetDeviceRegistryPropertyW(
        handle,
        ctypes.byref(did),
        prop,
        ctypes.byref(reg_type),
        ctypes.addressof(buf),
        ctypes.sizeof(buf),
        ctypes.byref(needed),
    )
    return buf.value if ok else ""


def _instance_id(handle, did) -> str:
    required = wintypes.DWORD(0)
    _setupapi.SetupDiGetDeviceInstanceIdW(
        handle, ctypes.byref(did), None, 0, ctypes.byref(required)
    )
    if required.value <= 0:
        return ""
    buf = ctypes.create_unicode_buffer(required.value + 1)
    if not _setupapi.SetupDiGetDeviceInstanceIdW(
        handle, ctypes.byref(did), buf, ctypes.sizeof(buf), None
    ):
        return ""
    return buf.value


def _parse_instance(instance: str) -> tuple[int, int]:
    blocks = instance.split("\\")
    if len(blocks) < 2:
        return 0, 0
    hardware = blocks[1].upper()
    vid = pid = 0
    for chunk in hardware.split("&"):
        if chunk.startswith("VID_"):
            try:
                vid = int(chunk[4:8], 16)
            except ValueError:
                vid = 0
        elif chunk.startswith("PID_"):
            try:
                pid = int(chunk[4:8], 16)
            except ValueError:
                pid = 0
    return vid, pid


def list_usb_nodes() -> list[UsbNode]:
    """Enumerate every USB device node currently attached."""

    handle = _setupapi.SetupDiGetClassDevsW(
        None, "USB", None, DIGCF_PRESENT | DIGCF_ALLCLASSES
    )
    if not handle or handle == INVALID_HANDLE:
        return []

    nodes: list[UsbNode] = []
    try:
        index = 0
        while True:
            did = SP_DEVINFO_DATA()
            did.cbSize = ctypes.sizeof(did)
            if not _setupapi.SetupDiEnumDeviceInfo(handle, index, ctypes.byref(did)):
                break
            index += 1

            instance = _instance_id(handle, did)
            vid, pid = _parse_instance(instance)
            if vid <= 0 or pid <= 0:
                continue

            nodes.append(
                UsbNode(
                    instance_id=instance,
                    vid=vid,
                    pid=pid,
                    desc=_read_prop(handle, did, SPDRP_DEVICEDESC),
                    friendly_name=_read_prop(handle, did, SPDRP_FRIENDLYNAME),
                    manufacturer=_read_prop(handle, did, SPDRP_MFG),
                    location=_read_prop(handle, did, SPDRP_LOCATION_INFORMATION),
                    service=_read_prop(handle, did, SPDRP_SERVICE),
                )
            )
    finally:
        _setupapi.SetupDiDestroyDeviceInfoList(handle)

    return nodes
