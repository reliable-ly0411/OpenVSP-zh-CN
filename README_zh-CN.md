# OpenVSP 简体中文版

> **非官方简体中文本地化。** OpenVSP 原软件、算法及英文源码的版权和作者归属不变，
> 仍属于 NASA/OpenVSP 原作者与贡献者，并遵循 NOSA 1.3。
> 随包第三方库与社区模型另按各自许可处理，见 [第三方内容说明](THIRD_PARTY_NOTICES.md)。

- 当前软件版本：OpenVSP 3.57.1
- 当前汉化版本：`3.57.1-zh-CN.rc.2`（[五平台测试预发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.2)） · [上一预发布 rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.1)
- [官方上游](https://github.com/OpenVSP/OpenVSP) · [官方网站](https://openvsp.org/)
- 官方基线为 [OpenVSP_3.57.1](https://github.com/OpenVSP/OpenVSP/tree/OpenVSP_3.57.1)，提交 [db456f703b28991c9fe269a393a297ef12c030aa](https://github.com/OpenVSP/OpenVSP/commit/db456f703b28991c9fe269a393a297ef12c030aa)。
- [汉化仓库](https://github.com/reliable-ly0411/OpenVSP-zh-CN) · [上游 3.57.1 版本说明全文](docs/upstream-release-notes/3.57.1.md) · [官方下载记录](https://openvsp.org/download_old.php)

## 当前发布索引（2026-12-21 核对）

下表为各版本族的公开测试预发布。请按标签分目录保存下载件，用同一行的清单校验。
本页下方保留 [本版预发布说明](#3571-zh-cnrc2)、[安装与使用](#安装与使用)及[源码构建](#从源码构建)说明。

| 版本 | 预发布与下载 | 校验清单 |
|---|---|---|
| 3.57.1 | [3.57.1-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.2) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/SHA256SUMS.txt) |
| 3.57.0 | [3.57.0-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.2) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/SHA256SUMS.txt) |
| 3.56.0 | [3.56.0-zh-CN.rc.43](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.43) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.43/SHA256SUMS.txt) |
| 3.55.0 | [3.55.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.3) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.55.0-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.54.0 | [3.54.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.3) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.54.0-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.53.0 | [3.53.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-zh-CN.rc.3) | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.53.0-zh-CN.rc.3/SHA256SUMS.txt) |

[3.56.0 rc.41 的完整变更记录](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/1bdee8d612f790f82fe41f8326fad1f79b3856ef/README_zh-CN.md#3560-zh-cnrc41)保留在原提交中。

## 上游提交差异

[![领先上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.ahead_by&label=%E9%A2%86%E5%85%88%E4%B8%8A%E6%B8%B8&color=blue&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/upstream-main...main)
[![落后上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.behind_by&label=%E8%90%BD%E5%90%8E%E4%B8%8A%E6%B8%B8&color=orange&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/main...upstream-main)

徽章以 `upstream-main` 为基准，分别显示仅汉化 `main` 拥有和仅上游镜像拥有的提交数。
镜像按[维护工作流](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/workflows/upstream-watch.yml)每日或手动同步，徽章缓存 5 分钟。
同步延迟会影响计数，版本基线和验收范围请查对应标签。

## 上游更新与发布

汉化 `main` 是唯一集成主线。按官方标签 3.56.0 → 3.57.0 → 3.57.1 接续。分版分支供阶段性整改和复核，保留已有分支、标签和原包。
现有上游准备流程仍从 `develop/3.57.1-zh-CN` 生成轻量检查候选，不能替代主线集成。3.57.1 完成交付后再另行审查和追平官方 `main`。

本版须等 3.57.0 按新流程完成交付和公开回读。核实上一版实交源码、本版官方标签和本族最新公开修订的继承关系后，
先合入汉化 `main` 并冻结候选，再用同一提交的工具和源码完成五平台验收、原包目视审阅及晋级。
新标签精确对应实交源码，历史测试包不能代替上一版的新交付。详见[主线接续核验](docs/RELEASING.zh-CN.md#主线接续核验)和[两阶段发布](docs/RELEASING.zh-CN.md#两阶段发布)。

## 未发布

当前源码沿用上方汉化版本标识。以下变化尚未发布，不包含在已有下载包中。

- 本版合并内容已通过 Linux 本地 467 项脚本测试和 14 项本地化回归。五平台原包尚未验收。
- 概览页显示起始迎角、侧滑角、马赫数和 ReCref。寄生阻力文档将 Vinf 的默认说明显示为“来流速度”，保留自定义说明。
- 按官方 3.57.1 标签接续 3.56.0 和 3.57.0 的汉化修复。历史下载保持原状，3.56.0 Linux 连续运行异常仍待确认。
- 属性树按对象区分内置分组与同名用户内容。恢复铰链轴类型、椭球参数说明、辅助几何体窄标签、螺旋桨 AF 和参考量控件的中文显示。保留用户名称、原缩写与数值。
- 保留主线的控制台、结构列表和寄生阻力表显示修复。沿用 3.57.0 的新版图例和中文帮助，保留本版官方帮助图片依赖更新。

- 修复手动 CMake 诊断矩阵的 Linux 图形依赖和制品归集。保留 CPack 文件名中的完整版本与平台信息，
  macOS 同时检查 ZIP 和 DMG。诊断使用 Python 3.11 或 3.12、NumPy 1.26.4 和 CMake 3.31.6。
  已完成离线回归，尚未运行远端矩阵。诊断制品不参与原生发布或晋级。

- 3.56.0、3.57.0 和 3.57.1 的原生构建在打包前核对 CMake 实测的 NumPy 1.26.4，
  解包后比对随包两份 requirements 与源码。归集和晋级时分别检查构建与安装版本、包内依赖声明和源码工作树状态。
  本次仅完成离线回归，五平台实包仍待验收。

- 统一候选版本、五平台下载名和原包校验规则，保留历史下载及校验链接。当前分支仅暂存本版改动，须等 3.57.0 实际交付并回读后，才能在汉化主线冻结 3.57.1 候选。
- 补齐克隆体依赖提示、多选占位、铰链方向、螺旋桨预设和截面别名，缩短窄位的理想 CL 标签。曲面导出仅翻译固定原因和匹配的进度行，路径与计数保留原文。
- 堆叠预设按钮改为“应用”。三维背景列表按方向显示中文，保留背景名称。
- 属性树的类型列与搜索、新增菜单共用中文类型名称。仅在属性组显示中文计数，文本值和枚举值不变。
- 机翼等几何体和组变换的材质菜单显示中文内置预设，保留自定义材质名和选择索引。
- 修正点云投影、机身和堆叠体端盖、Cobra 指数、预设更新、模式集合、参数链接表头及属性和结果类型的显示。保留用户名称和参数键。
- 组合几何、平面切片的窗口报告显示中文标题和计数，并在英文表头前附中文列说明。保留警告、模型名、数据行与原始导出文件。
- 退化几何导出进度、整机备注开关和集合编辑器的内置集合改用中文。保留导出路径及同名用户集合的原文。
- 修正材料不透明度、人体姿态预设、曲线类型和截面高宽比等标签，区分“应用”“计算”等操作与集合、起始值。
- 修复 Windows 非 UTF-8 系统区域设置下的中文 STL 导出路径与目录匹配。保存模型时按字面保留名称中的 `&`、`<` 等字符。文件格式、脚本接口和依赖保持不变。
- 校验截图时扣除窗口底部伸缩区，离线帮助检查覆盖全部 32 个中文页（含结果查看器和 VSPAERO 结果页）。
- 已在 Linux 本地分阶段检查命令行帮助、中文路径 STL、XML 名称往返、报告与导出、截图清单、同名用户集合及克隆提示，并运行脚本和 C++ 回归。尚未验证本轮 Windows 非 UTF-8 环境、五平台原包或发布。

## 3.57.1-zh-CN.rc.2

Windows x64、Ubuntu 24.04 AMD64 和 ARM64、macOS 15 Apple Silicon 和 Intel · **测试预发布**

本版由 reliable-ly0411/OpenVSP-zh-CN 维护者基于官方 OpenVSP 3.57.1 和[本族 rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/c10979bed3199af6c06f55f6e0cdc1f76935ec73) 修改（Modification）。上游软件版本、Python API、参数 ID 和文件格式保持不变。请在工程副本上测试。

[预发布与校验清单](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.2) · [对应标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.57.1-zh-CN.rc.2) · [源码 ZIP](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.57.1-zh-CN.rc.2.zip) · [tar.gz](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.57.1-zh-CN.rc.2.tar.gz)

**上游重点**

官方 3.57.1 修正 Windows 内嵌窗口被三维视图遮挡的问题，改进大型模型的 CFDMesh 和 CompGeom 性能，并修正人体表面模式下点质量重复计入的问题。详见[官方 3.57.1 版本说明全文](docs/upstream-release-notes/3.57.1.md)。

**本地变化**

- 相较 [rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.1)，平面切片（Slice）补译 14 条内置字段说明。曲线列表和“选择结果”窗口分别标明 X、Y 变量及运行范围。选中记录显示“已选”，可用“全部勾选”和“取消全部勾选”批量操作。
- 组合几何（CompGeom）补译 29 条内置字段说明。同名字段按结果类型区分，例如 `Num_Meshes` 在组合几何中显示“部件数”，在切片中显示“初始网格数”。不改写结果值、变量标识、工况名、用户别名和导出内容。
- 模型拟合目标点按 U、W 各自的约束显示“固定”或“自由”。CFD 远场位置的 Man 显示“手动”，默认 PodGeom 显示“吊舱几何体”，用户自建参数保留原名。沿用 rc.1 对“平均弦长”“加载”“设定”的语境区分。集合菜单继续区分默认项和同名用户项。
- 调整 Windows 交互终端中文帮助的输出方式，管道和文件输出仍使用 UTF-8。打包工具按五个平台区分文件名和 Python 版本。

**下载与校验**

| 平台 | 预发布 ZIP | 可选 Python API |
|---|---|---|
| Windows x64 | [OpenVSP-3.57.1-zh-CN.rc.2-win64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/OpenVSP-3.57.1-zh-CN.rc.2-win64-Python3.11.zip) | 3.11 x64 |
| Ubuntu 24.04 AMD64 | [OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_amd64.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_amd64.zip) | 3.12 |
| Ubuntu 24.04 ARM64 | [OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_arm64-Python3.12.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_arm64-Python3.12.zip) | 3.12 |
| macOS 15 Apple Silicon | [OpenVSP-3.57.1-zh-CN.rc.2-macos-15-ARM64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/OpenVSP-3.57.1-zh-CN.rc.2-macos-15-ARM64-Python3.11.zip) | 3.11 ARM64 |
| macOS 15 Intel | [OpenVSP-3.57.1-zh-CN.rc.2-macos-15-intel-X64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/OpenVSP-3.57.1-zh-CN.rc.2-macos-15-intel-X64-Python3.11.zip) | 3.11 x64 |

请下载对应平台的 ZIP 和同版 [`SHA256SUMS.txt`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/SHA256SUMS.txt)。在 PowerShell 用 `Get-FileHash -Algorithm SHA256 <文件名>`，Ubuntu 用 `sha256sum <文件名>`，macOS 用 `shasum -a 256 <文件名>`。将结果与清单中同名文件的摘要逐字核对，一致后再解压。五包齐全时可在 Ubuntu 用 `sha256sum -c SHA256SUMS.txt` 一次核对全部文件。

**依赖与安装**

- 完整解压并保留目录结构。Windows 在根目录运行 `vsp.exe`，在 PowerShell 用 `.\vsp.exe -help` 查看用法。若系统提示缺少 MSVC 运行库，请安装 Microsoft Visual C++ x64 可再发行组件。
- Ubuntu 需要图形桌面、OpenGL 和中文字体。macOS 请按处理器选择包，保留随附依赖和许可目录。如系统阻止启动，请保留系统保护并记录提示。两平台均可在根目录运行 `./vsp -help` 或 `./vsp`。
- GUI 可独立使用。可选 Python API 使用上表所列架构和解释器，依赖 NumPy 1.26.4。创建并激活独立虚拟环境，在包内 `python/` 执行 `python -m pip install -r requirements.txt`。
- 先打开 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3`，另存到可写目录再重开。[五份整机示例及许可](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.57.1-zh-CN.rc.2/examples/Complete_Aircraft)随包提供。需要英文界面时请另行启动同版原版。

**验证范围**

- Ubuntu 24.04 AMD64 使用[汉化构建源码 `c31c1cc3`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/c31c1cc31e1942fa4a4f0ba365b0805f5054bb2c) 与同版官方原版对照。核对了中文 `vsp -help`、125 份示例目录文件和 45 页离线帮助的打包情况。“关于”显示 OpenVSP 3.57.1、`3.57.1-zh-CN.rc.2` 和汉化仓库地址。
- 通过文件菜单另存并重开 TR1208，再从原始副本添加机身、切换蒙皮页。两版重开后的机翼画布、新增机身及切换蒙皮后的可见画布分别逐像素一致。另存文件的摘要不同，未判定文件字节相同。本次核对 44 组画面及汉化“关于”。TR1208 单次切片的别名 `Wing` 保持原样，“全部”和“最新”绘图区分别与原版一致。组合几何输出 1 个部件、2 个网格和 4,424 个三角形，CSV、TXT 分别与原版一致。
- 常规及退化集合菜单保留四个与内置项同名的用户集合。用户参数 `Design / Length` 和 `Wing / Span` 分别显示 10.000 和 21.500。核对了设计变量加载、平均弦长、CFD 远场手动设置，以及 138 个拟合目标点中可见行的两种 U/W 约束组合。未运行拟合优化或 CFD 求解。
- TR1208 沿 X 轴使用自动边界，先切 10 点，再切 12 点。核对最新记录、前一条记录和“选择结果”窗口。变量及数据源名称保留原文。第二次切片的异常输出见下方已知问题。
- `vspscript` 打开、另存并重开 TR1208、prop、RV-12、N2A、六座倾转翼、X-57 和 eCRM-002。七份模型的几何体数量、名称和顺序均与原版一致。此项只核对模型树。本次包逐个运行，原版沿用同机同输入和相同脚本的记录。
- Python 3.12.3 与 NumPy 1.26.4 使用独立虚拟环境。原版和汉化版分别全新安装。两侧 `pip check` 通过，安装清单一致，离开源码目录后可导入普通和图形模块。图形模块仅核对导入和版本。普通 API 另存并重开吊舱后名称仍为 `Wing`，长度为 12.5。对同一吊舱副本做组合几何，两侧均为 1 个部件、1 个网格、272 个三角形，CSV 和 TXT 分别逐字节相同。

- Windows 10 x64 的两个独立测试副本均加入相同的 Mesa 26.3.2。实际 GUI 新建吊舱、把长度从 10 改为 12.5、另存、新建空模型和重新打开均通过。树中显示“吊舱几何体”，保存的名称仍是 `PodGeom`，长细比为 15。重开时两侧画布一致。“关于”显示本版标签和仓库地址。
- 对同一份吊舱执行组合几何，原版和汉化版均为 1 个部件、1 个网格、272 个三角形。面积 46.756496，体积 14.935861，CSV 和 TXT 各自逐字节一致。两边在 1920 × 1080 下均有路径栏、报告名称列和几何浏览器底部按钮显示不全的情况。Mesa 未随包分发，未据此验证虚拟机原始图形环境。

- 五个平台均验证了汉化包的命令行帮助和模型读写。四个非本机平台保留了[首轮同机原版与汉化对照](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50707300652)。[修订包](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50708622999)单独复核了 TR1208 机翼的打开、另存和重开，输入摘要及模型树与前一轮一致。
- 五包均完成独立 Python 安装、`pip check`、普通和图形模块导入、版本核对及吊舱保存重开。Ubuntu 使用 Python 3.12.3，Windows Server 2022 和两种 macOS 使用 3.11.9。只有 Ubuntu AMD64 另做了同机原版 Python 对照。两种 macOS 包使用临时签名，未经 Developer ID 签名或公证。
- 本次通过五平台测试预发布所列检查。Ubuntu ARM64 和两种 macOS 未做同等桌面核对，Windows 交互终端显示未单独验收。发布包仅同步两份 README 和发布规则，程序及资源沿用对应实测包。

**已知问题与未验范围**

- **重复切片的面积全为零。** Ubuntu AMD64 上按上述步骤第二次切片，两版均报告 1 个部件、1 个网格、4,424 个三角形。12 行坐标从 −10¹² 到 +10¹²，各行面积均为零，输出文件逐字节一致。原版与汉化版表现一致，此项通过汉化回归。该上游已知问题影响数值，请勿使用此次结果。
- 同一环境下，原版和汉化版的文件对话框均只显示较长路径的末段。本次两版在平面切片和组合几何中均提示合并一个开放网格。以上共同现象仅限所述输入和操作。
- 部分离线帮助与分析报告原文仍为英文。OpenAxis 已关闭，未验证 Rotatrix 轨迹球。切片未覆盖矩阵模式及跨工况组合，未验证所有分析和求解器。

## 3.57.1-zh-CN.rc.1

2026-12-20 · 仅限 Ubuntu 24.04 AMD64 的测试预发布 · 尚未通过完整验收

本版由 reliable-ly0411/OpenVSP-zh-CN 维护者在官方 3.57.1 源码上修改（Modification）。本版本族从首个公开候选号起算，内部试编不占用公开号。

**界面与兼容性**

- 保留 3.57.1 官方对窗口层叠、渲染、网格及质量计算的改动。上游报告修复了 Windows 内嵌窗口问题，汉化包尚未在 Windows 验证。
- 补译线框的 I/J 采样步长、保存集合窗口和流动条件起始值。集合下拉框只翻译默认内置项，保留用户命名。按所在页面区分设计变量的“加载”和气动“载荷”、背景图宽度和纹理 W 向缩放。VSPAERO 的 Cave 表示平均弦长。
- 在新版工具栏、停靠标题、共用端盖、参数信息和结果列表中接入中文显示。菜单按路径逐段处理，文件对话框的固定标题与用户文件名分开显示。
- VSPAERO 结果中的 Sweep 显示为“工况扫描”，机翼的 Sweep 保留“后掠”。载荷分布页的“时间步”表示序号。补译绘图提示和固定轴标题。
- 沿用航空工程术语，保留公式、物理单位、参数 ID 和 DATCOM 关键字。未修改官方几何、求解器及 XML 读写实现。
- 离线帮助共 45 页，其中 32 页为中文（含目录），其余 13 页保留上游英文。兼容新版帮助压缩包，保留上游标题锚点和图片尺寸。
- 保留上游示例文件、DATCOM 数据、Python 转换脚本和 VnV 新目录。125 份示例目录文件包含 118 份官方文件、5 份额外整机和 2 份说明。
- 修订打包校验和发布工具，使用本族的官方基线、平台名、模型哈希和可选组件许可清单。上游软件及 Python API 版本保持 3.57.1。

[旧开发分支的待审清单](docs/openvsp-3.57.1-pending-gui-catalog.json)保留当时的术语和来源，包含缩写、公式与重叠条目，不能直接作为当前漏译数量。

**验证范围**

- Ubuntu 24.04 AMD64 原版与汉化版采用相同编译选项。对照主窗口、菜单、坐标轴勾选与显示、机翼页、打开和另存为、保存集合、VSPAERO 参考弦长、结果及绘图提示。两版均通过 GUI 另存并重开 TR1208，重开后的模型画布抽查区域一致。
- 两版用 `vspscript` 分别打开、另存并重开 TR1208、prop 和五份整机，七份模型的几何体数量、名称及顺序一致。此项只核对模型树。
- 核对 Ubuntu ZIP、示例、帮助和文档在内的 613 项资源，验证中文 `vsp -help` 及包内 `_vsp`、`_vsp_g` 在既有 Python 3.12 与 NumPy 1.26.4 环境中的导入和版本。单独核对 45 页帮助的 1,328 处本地引用和 726 处锚点引用。公开包保留实测程序及权限，更新顶层目录与两份 README。

**已知问题与限制**

- 为保持原版与汉化版配置一致，两版均按官方选项关闭 OpenAxis，未验证 Rotatrix 轨迹球。
- 文件对话框的长路径只显示末段，机翼数值框右侧可见裁切。两版在相同环境与操作下均可见，列为已知上游显示问题。
- 未完成全套功能验收、非空结果曲线和部分动态组合实图核对，未完成同一候选的 Windows、Ubuntu ARM64 和 macOS 原包验收。
- 3.56.0 早期汉化候选另有一次未排除的崩溃，见 [3.56.0-zh-CN.rc.42 的风险说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.42)。本版没有沿用该故障的判定。

## 安装与使用

### Ubuntu 24.04 AMD64 示例（3.57.1-zh-CN.rc.2）

准备 `unzip` 和中文字体（如 `fonts-noto-cjk`）。按上方步骤校验后，在下载目录执行以下命令。

```bash
pkg=OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_amd64
unzip "$pkg.zip"
cd "$pkg"
./vsp -help
./vsp
```

使用“文件 → 打开”选择 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3` 或 `Official_Examples/vspaero_ex/Isolated_Rotor/prop.vsp3`。用“另存为”写入副本，再打开副本核对模型。需要英文界面时请另行启动同版原版。原生文件选择器的按钮语言由桌面环境决定。

### Python API（可选）

以下以 Ubuntu 的 Python 3.12 为例，从解压根目录创建独立环境。Windows 和 macOS 请使用表中相应的 Python 3.11。随包依赖固定 NumPy 1.26.4，子包的运行约束为 `>=1.26.4,<2`。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
cd python
python -m pip install -r requirements.txt
python -m pip check
python -c 'import numpy; from openvsp import _vsp; print(numpy.__version__, _vsp.GetVSPVersion())'
python -c 'import numpy; from openvsp import _vsp_g; print(numpy.__version__, _vsp_g.GetVSPVersion())'
```

两次预期输出均为 `1.26.4 OpenVSP 3.57.1`。

## 示例和许可

`Official_Examples/README_zh-CN.md` 提供随包索引。RV-12、N2A、六座倾转翼、X-57 和 eCRM-002 的来源记录均标注 CC0。具体作者、链接与 SHA-256 见 `Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`。图形版附带的 DejaVu 字体许可位于 `licenses/dejavu/LICENSE`。

## 从源码构建

原始依赖及各平台说明见 [README.md](README.md)。下面的 Ubuntu 示例使用 Ninja、Python 3.12、NumPy 1.26.4 和系统 libxml2、GLM、GLEW，保留随附的 CMINPACK。两阶段须使用相同的 OpenAxis 开关。并行度可按机器可用内存调整，示例为 4。

```bash
cmake -S Libraries -B buildlibs -DCMAKE_BUILD_TYPE=Release \
  -DVSP_USE_SYSTEM_LIBXML2=ON -DVSP_USE_SYSTEM_GLM=ON -DVSP_USE_SYSTEM_GLEW=ON -DVSP_ENABLE_OPENAXIS=OFF
cmake --build buildlibs --parallel 4
cmake -G Ninja -S src -B build -DCMAKE_BUILD_TYPE=Release \
  -DVSP_LIBRARY_PATH="$PWD/buildlibs" -DVSP_ENABLE_OPENAXIS=OFF -DVSP_NO_PYDOC=ON -DVSP_CPACK_GEN=ZIP
cmake --build build --target package --parallel 4
```

本地 CPack 的目录名以 `Linux-x86_64` 结尾，上述 rc.2 公开包以 `Ubuntu-24.04_amd64` 结尾。本地构建的哈希取决于工具链及构建配置，请单独记录校验值。
