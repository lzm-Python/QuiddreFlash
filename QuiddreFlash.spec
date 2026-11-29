# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec with a deliberate payload trim.

Qt ships a lot we never touch: the software OpenGL fallback, the TLS stack that
only QtNetwork needs, and image format plugins for jpeg / tiff / webp / gif.
We render widgets, load one PNG and one ICO, and nothing else, so those are
dropped after analysis.
"""

import os

EXCLUDES = [
    "PySide6.QtQml",
    "PySide6.QtQuick",
    "PySide6.QtQuickWidgets",
    "PySide6.QtNetwork",
    "PySide6.QtSql",
    "PySide6.QtTest",
    "PySide6.QtDBus",
    "PySide6.QtMultimedia",
    "PIL",
    "numpy",
    "tkinter",
    "unittest",
    "pydoc",
    "setuptools",
    "pkg_resources",
]

DROP_FILES = {
    "opengl32sw.dll",
    "libcrypto-3-x64.dll",
    "libssl-3-x64.dll",
    "qtiff.dll",
    "qjpeg.dll",
    "qwebp.dll",
    "qgif.dll",
    "qt6svg.dll",
    "qt6network.dll",
}

a = Analysis(
    ["run.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("assets/app.ico", "assets"),
        ("assets/app_256.png", "assets"),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,
)


def _name(entry):
    return os.path.basename(str(entry[0])).lower()


a.binaries = [item for item in a.binaries if _name(item) not in DROP_FILES]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="QuiddreFlash",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=["assets/app.ico"],
)
