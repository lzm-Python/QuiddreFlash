# Quiddre Flash

iOS 与 Samsung 设备识别工具，Windows 桌面端。当前版本只做识别：连上手机就能看到它在什么模式、暴露了什么身份信息、现在能做什么，不写盘、不碰固件。

## 功能

- 实时监听 USB 插拔，设备接入或切模式后列表自动刷新，无需手动点刷新
- Apple 设备按三种引导层区分：正常模式、恢复模式、DFU 模式
- Samsung 设备区分正常模式、Download（Odin）模式、Recovery 模式
- 每台设备独立卡片：机型名、序列号、当前模式徽章
- 详情面板分组展示基本信息、连接信息（VID/PID、端口位置）、当前可执行操作
- 无设备时给空状态引导，识别异常时在状态栏给出原因分类
- 深色界面，跟随图标配色

## 识别原理

核心路径完全不走外部工具，也不依赖厂商驱动：

1. 用 `SetupAPI` 的 `SetupDiGetClassDevs` 以 `USB` 枚举器 + `DIGCF_ALLCLASSES | DIGCF_PRESENT` 遍历当前在线的 USB 设备节点。之所以不用 USB 设备接口类枚举，是因为手机是复合设备，接口类枚举只能看到一部分子接口；按枚举器遍历能拿到父设备节点，而且设备在 DFU / Download 模式下即使没装驱动也仍然可见。
2. 从设备实例 ID 里解出 VID / PID 与序列号，复合设备的 `&MI_xx` 子接口归并到父设备。
3. 先用 PID 表判定模式，PID 表未命中时退回描述关键字（`DFU` / `Recovery` / `Download` / `MTP`），所以新机型也不会直接掉进未知。
4. `adb`、`ideviceinfo` 只作为可选增强：装了就多读几个字段，没装不影响识别。

## 构建

需要 Python 3.11+。

```powershell
pwsh -File build.ps1
```

产物在 `dist\QuiddreFlash.exe`，单文件、无控制台。

构建脚本先调用 `tools/make_assets.py`，再跑 PyInstaller。

## 图标

仓库不携带二进制图标。`tools/make_assets.py` 的处理顺序是：

1. 若存在 `assets/icon.ico.b64`、`assets/icon_256.png.b64`，解码还原成 `app.ico` 与 `app_256.png`，与发行版图标逐字节一致。
2. 若没有，则调用 `tools/make_icon.py` 按几何参数重画一枚同源图标（紫色渐变底 + 白色 Q 环 + 折出环外的闪电尾）。

所以克隆下来可以直接构建，但默认得到的是脚本重绘版；发行版用的是设计定稿导出的二进制。

## 目录

```
app/
  main.py           入口，装主题与图标
  paths.py          源码运行 / 冻结运行统一的资源路径
  core/
    usbenum.py      SetupAPI USB 节点枚举（ctypes，零依赖）
    devices.py      VID/PID 分类、模式判定、能力推导
    scanner.py      后台轮询线程，只推变化
    backends.py     adb / ideviceinfo 可选增强
  ui/
    theme.py        深色 QSS
    main_window.py  头部、设备卡片、详情面板、状态栏
assets/             图标（构建时还原或重绘）
tools/              无头探针、离屏渲染、窗口抓图、资源还原、图标重绘
```

## 调试

```powershell
python tools\probe.py              # 打印当前 USB 节点与识别结果
python tools\probe.py --demo       # 用三台合成设备跑分类逻辑
$env:QUIDDRE_DEBUG_DEMO="1"; python run.py    # 无真机时用合成设备看界面
python tools\ui_smoke.py out.png --real        # 真实平台离屏渲染一张界面图
python tools\capture_window.py "Quiddre Flash" out.png   # 抓取运行中的窗口
```

## 已知限制

- EXE 未做代码签名，首次运行会有 SmartScreen 提示。
- 只覆盖 USB 有线连接；Wi-Fi 连接下的设备不会出现在列表里。
- 1.0 版本只识别，不包含刷机、备份、文件传输的实现。
