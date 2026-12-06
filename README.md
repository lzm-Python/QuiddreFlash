# Quiddre Flash

iOS 与 Samsung 设备识别工具，Windows 桌面端。当前版本只做识别：连上手机就能看到它在什么模式、暴露了什么身份信息、现在能做什么，不写盘、不碰固件。

## 功能

- 实时监听 USB 插拔，设备接入或切模式后列表自动刷新，无需手动点刷新
- Apple 设备按三种引导层区分：正常模式、恢复模式、DFU 模式
- Samsung 设备区分正常模式、Download（Odin）模式、Recovery 模式
- 每台设备独立卡片：机型名、序列号、当前模式徽章
- 详情面板分组展示基本信息、连接信息（VID/PID、端口位置）、当前可执行操作
- 无设备时给空状态引导，识别异常时在状态栏给出原因分类
- 深色界面，平台徽章用 QPainter 矢量绘制，任意 DPI 下都清晰

## 识别原理

核心路径完全不走外部工具，也不依赖厂商驱动：

1. 用 `SetupAPI` 的 `SetupDiGetClassDevs` 以 `USB` 枚举器 + `DIGCF_ALLCLASSES | DIGCF_PRESENT` 遍历当前在线的 USB 设备节点。之所以不用 USB 设备接口类枚举，是因为手机是复合设备，接口类枚举只能看到一部分子接口；按枚举器遍历能拿到父设备节点，而且设备在 DFU / Download 模式下即使没装驱动也仍然可见。
2. 从设备实例 ID 里解出 VID / PID 与序列号，复合设备的 `&MI_xx` 子接口归并到父设备。
3. 先用 PID 表判定模式，PID 表未命中时退回描述关键字（`DFU` / `Recovery` / `Download` / `MTP`），所以新机型也不会直接掉进未知。

## 图标策略

- 界面内的平台徽章不用位图，由 `app/ui/vector_icons.py` 用 QPainter 直接画路径：Apple 是带刘海的圆角机身，Samsung 是带居中打孔的圆角机身，随窗口缩放不糊。
- 应用图标（EXE 图标与标题栏）仍是位图，按 Windows 图标规范需要 ico 多尺寸。`tools/make_assets.py` 优先从 `assets/*.b64` 还原，缺失时调用 `tools/make_icon.py` 按几何参数重画。

## 构建

需要 Python 3.11+。

```powershell
pwsh -File build.ps1
```

产物在 `dist\QuiddreFlash.exe`，单文件、无控制台。

## 体积

37.6 MB → 24.7 MB。裁剪集中在 `QuiddreFlash.spec`，不靠命令行堆参数：

- `--optimize 2` 剥掉字节码里的文档字符串；只打包 `app.ico` 与 `app_256.png`，不再整目录带入
- 分析阶段后按文件名过滤二进制：`opengl32sw.dll`（软件 OpenGL 兼容层，我们走系统原生 GL）19.7 MB、`libcrypto-3-x64.dll` + `libssl-3-x64.dll`（只被 QtNetwork 用）约 8 MB、`qt6network.dll`、`qt6svg.dll`，以及 `qtiff / qjpeg / qwebp / qgif` 四个用不到的图片插件
- 保留 `qpng` 与 `qico`：界面 logo 走 PNG，窗口图标走 ICO
- `upx=False`：UPX 对本例只多几十 KB，反而容易被杀软误报

## 目录

```
app/
  main.py           入口，装主题与图标
  paths.py          源码运行 / 冻结运行统一的资源路径
  core/
    usbenum.py      SetupAPI USB 节点枚举（ctypes，零依赖）
    devices.py      VID/PID 分类、模式判定、能力推导
    scanner.py      后台轮询线程，只推变化
  ui/
    theme.py        深色 QSS
    vector_icons.py 平台徽章矢量绘制
    main_window.py  头部、设备卡片、详情面板、状态栏
assets/             应用图标（构建时还原或重绘）
tools/
  make_assets.py    图标还原
  make_icon.py      图标几何重绘
```

## 已知限制

- EXE 未做代码签名，首次运行会有 SmartScreen 提示。
- 只覆盖 USB 有线连接；Wi-Fi 连接下的设备不会出现在列表里。
- 1.0 版本只识别，不包含刷机、备份、文件传输的实现。

## 许可

本项目代码采用 MIT 许可，全文见 [LICENSE](LICENSE)。可自由使用、修改、商用与闭源分发，只需保留版权与许可声明；作者不对使用后果承担责任。

第三方组件不适用上述许可：PySide6 / Qt 6 采用 LGPLv3，本项目以动态链接方式使用，打包成 exe 后如要对外分发，需自行满足 LGPL 的替换库与声明要求；PyInstaller 采用 GPL 加分发例外条款。
