# OpenVSP 简体中文版

> **非官方简体中文本地化。** OpenVSP 原软件、算法及英文源码的版权和作者归属不变，
> 仍属于 NASA/OpenVSP 原作者与贡献者，并遵循 [NOSA 1.3](LICENSE)。
> 随包第三方库与社区模型另按各自许可处理，见 [第三方内容说明](THIRD_PARTY_NOTICES.md)。

- 当前软件版本：OpenVSP 3.57.1
- 当前汉化版本：`3.57.1-zh-CN.rc.3`（五平台预发布，2026-12-24）
- [汉化仓库](https://github.com/reliable-ly0411/OpenVSP-zh-CN) · [官方上游](https://github.com/OpenVSP/OpenVSP) · [官方网站](https://openvsp.org/)
- [下载与运行](#下载与运行) · [安装与使用](#安装与使用) · [从源码构建](#从源码构建) · [3.57.1 RC 3 变化与验收范围](#3571-zh-cnrc3) · [历史发布索引](#历史发布索引)

本仓库保留历次汉化和官方上游的提交记录。维护架构与规则见 [`AGENTS.md`](AGENTS.md)。

## 汉化范围与兼容性

中文版翻译主菜单、窗口、参数页、动态列表、提示信息和命令行帮助。离线帮助中已有 32 篇中文页面，其余沿用上游原文。CFD 网格、FEA、VSPAERO 和寄生阻力等专业界面的静态标签有回归检查，动态文字和布局只做了部分抽查。

固定标签在显示时翻译一次。寄生阻力主表中的几何体名称、逐项附加阻力的条目名称和用户参数“调整”页的分组名称保留原文。其他页面中与固定标签重名的用户输入尚未逐一核对。名称往返以官方接口接受的值为准，例如 `SetGeomName` 会移除 `/`。

文件格式、参数 ID、脚本变量、AngelScript 和 Python 接口、物理单位及通用行业缩写保持不变。写入 XML 时，名称和路径中的 `&`、`<` 等字符按文本转义。Windows 的普通及多实体 STL 导出和目录匹配使用 UTF-8 路径，尚未在非 UTF-8 系统区域设置下核实全部操作。

## 下载与运行

从 [3.57.1-zh-CN.rc.3 预发布页](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.3) 选择系统和处理器对应的一个 ZIP，另存同一页的 [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/SHA256SUMS.txt)。只使用图形界面时可跳过 Python API 配置。使用前请备份工程。

[全部发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases)同时列出预发布版和稳定版。GitHub 的 [Latest](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/latest) 指向稳定版，当前为 [3.53.0 历史稳定版](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-Codex-AI-zh-CN)。

| 目标平台 | ZIP 文件名 | Python |
|---|---|---|
| Ubuntu 24.04 AMD64 | [`OpenVSP-3.57.1-Ubuntu-24.04_amd64-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/OpenVSP-3.57.1-Ubuntu-24.04_amd64-zh-CN.zip) | 3.12 |
| Ubuntu 24.04 ARM64 | [`OpenVSP-3.57.1-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/OpenVSP-3.57.1-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip) | 3.12 |
| Windows x64 | [`OpenVSP-3.57.1-win64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/OpenVSP-3.57.1-win64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Apple Silicon | [`OpenVSP-3.57.1-macos-15-ARM64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/OpenVSP-3.57.1-macos-15-ARM64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Intel | [`OpenVSP-3.57.1-macos-15-intel-X64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/OpenVSP-3.57.1-macos-15-intel-X64-Python3.11-zh-CN.zip) | 3.11 |

同一软件版本的不同汉化修订可能使用相同文件名。请按标签分目录保存，使用同一批清单，旧包内的说明只反映打包时的状态。Windows 同版原包与汉化包对照时均未生成界面图，macOS 部分小字仍有粘连。各平台实测范围见 [3.57.1 RC 3 验证记录](#3571-zh-cnrc3)。

## 安装与使用

**校验下载文件**

在下载目录中按系统和处理器选用一条命令，把结果与 `SHA256SUMS.txt` 中同名 ZIP 的 SHA-256 逐位核对。校验不一致时请先检查下载是否完整、清单和包是否属于同一标签。若五包已全部下载，可在 Ubuntu 中执行 `sha256sum -c SHA256SUMS.txt`，确认五行均为 `OK`。

| 系统和处理器 | 单包校验命令 |
|---|---|
| Ubuntu AMD64 | `sha256sum OpenVSP-3.57.1-Ubuntu-24.04_amd64-zh-CN.zip` |
| Ubuntu ARM64 | `sha256sum OpenVSP-3.57.1-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip` |
| Windows x64（PowerShell） | `Get-FileHash -Algorithm SHA256 .\OpenVSP-3.57.1-win64-Python3.11-zh-CN.zip` |
| macOS Apple Silicon | `shasum -a 256 OpenVSP-3.57.1-macos-15-ARM64-Python3.11-zh-CN.zip` |
| macOS Intel | `shasum -a 256 OpenVSP-3.57.1-macos-15-intel-X64-Python3.11-zh-CN.zip` |

校验一致后完整解压，保留可执行文件旁的资源目录。3.57.1 RC 3 的解压目录名和 ZIP 去掉 `.zip` 后相同。

<a id="ubuntu-2404-amd64-示例本版预发布后"></a>

**Ubuntu 24.04 AMD64 和 ARM64**

准备 `unzip` 和中文字体（如 `fonts-noto-cjk`）。Wayland 桌面需要 XWayland。以下命令适用于 AMD64，ARM64 请将首行改为 `pkg=OpenVSP-3.57.1-Ubuntu-24.04_arm64-Python3.12-zh-CN`。

```bash
pkg=OpenVSP-3.57.1-Ubuntu-24.04_amd64-zh-CN
unzip "$pkg.zip"
cd "$pkg"
./vsp -help
./vsp
```

**Windows x64**

解压后打开 `OpenVSP-3.57.1-win64-Python3.11-zh-CN` 文件夹，双击 `vsp.exe`。也可在此文件夹的 PowerShell 中运行 `.\vsp.exe -help` 查看中文命令行帮助。

**macOS 15 Apple Silicon 和 Intel**

在“关于本机”中查看芯片或处理器。Apple Silicon 选用 ARM64 包，Intel 选用 `intel-X64` 包。在解压目录打开终端，运行 `./vsp`。两个包均使用本地 ad-hoc 签名，尚未公证，系统可能阻止启动。

<a id="python-api可选"></a>

**Python API（可选）**

以下以 Ubuntu 的 Python 3.12 为例，从解压根目录创建独立环境。Windows 和 macOS 请使用 Python 3.11。Windows 的 PowerShell 激活命令为 `.\.venv\Scripts\Activate.ps1`。随包依赖固定 NumPy 1.26.4，子包的运行约束为 `>=1.26.4,<2`。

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

<a id="示例和许可"></a>

## 示例与随包文档

使用“文件 → 打开”选择 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3` 或 `Official_Examples/vspaero_ex/Isolated_Rotor/prop.vsp3`。用“另存为”写入副本，再打开副本核对模型。需要英文界面时请另行启动同版原版。原生文件选择器的按钮语言由桌面环境决定。

`Official_Examples/README_zh-CN.md` 提供随包索引。RV-12、N2A、六座倾转翼、X-57 和 eCRM-002 的来源记录均标注 CC0。具体作者、链接与 SHA-256 见 `Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`。图形版附带的 DejaVu 字体许可位于 `licenses/dejavu/LICENSE`。

程序按上游相对路径保留示例资源。可从“帮助”菜单查看离线文档。解压目录中也有中文说明、[维护规则](AGENTS.md)和[第三方内容说明](THIRD_PARTY_NOTICES.md)。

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

本例在两阶段均关闭 OpenAxis，不能使用 Rotatrix 轨迹球。3.57.1 RC 3 的五个发行包启用 OpenAxis。本地 CPack 在 Linux x86_64 上生成的目录名以 `Linux-x86_64` 结尾，公开包使用 `Ubuntu-24.04_amd64-zh-CN`。本地构建受工具链和配置影响，应单独记录校验值。

## 上游更新与发布

汉化 `main` 按官方标签顺序接续 3.56.0、3.57.0 和 3.57.1，保留前版有效的汉化改动。各版上游变化见[官方版本说明全文索引](docs/upstream-release-notes/README.md)和[官方下载记录](https://openvsp.org/download_old.php)。

1. 每日任务检查官方 `main`。上游未变时仅检查触发时的汉化主线提交。上游有新提交时，从同一主线提交准备独立的双父候选并做轻量检查。遇代码冲突即停止，由维护者复核。此步骤不推进主线、不构建安装包、不发布。
2. 手动同步可以指定官方标签或提交。开发快照使用 `-zh-CN.dev.`，标签候选使用 `-zh-CN.candidate.`，后接上游提交号前 12 位。内部试编不占公开 RC 编号。
3. 预发布分为[五平台构建和原包晋级](docs/RELEASING.zh-CN.md#两阶段发布)。维护者核对源码、标签和上一版实交记录，逐平台检查原包，抽查界面后再核对五个原始 ZIP 和同批清单。公开前后逐件下载核验，保留旧标签和旧包。

各次验收范围以对应版本说明为准。自动检查成功不能替代界面实测。维护者可查阅[发布与分支规范](docs/RELEASING.zh-CN.md)、[3.51.2–3.55.0 历史验收流程](docs/native-prerelease-verification.md)和[原有维护流程说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/3606108cd8d09ca6e360746f6cb4c6758b56d9b0/README_zh-CN.md#上游更新与发布)。

## 上游提交差异

[![领先上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.ahead_by&label=%E9%A2%86%E5%85%88%E4%B8%8A%E6%B8%B8&color=blue&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/upstream-main...main)
[![落后上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.behind_by&label=%E8%90%BD%E5%90%8E%E4%B8%8A%E6%B8%B8&color=orange&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/main...upstream-main)

以纯上游镜像 `upstream-main` 为准，**领先**表示仅汉化 `main` 拥有的提交数，**落后**表示仅上游拥有的提交数。合并和维护提交也计入统计。两项可同时大于零，不能用来判断汉化完成度或发布状态。

[每日维护任务](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/workflows/upstream-watch.yml)计划于 03:17 UTC（北京时间 11:17）将镜像快进到官方 `main`，实际运行可能延迟。上游历史改写或分叉时停止。徽章读取 GitHub compare API，Shields 请求缓存 300 秒，GitHub 图片代理也可能暂存旧值。上游变化要到镜像成功更新后才计入。

## 未发布

- 修正上游同步仍检查旧版本分支的问题。上游未变时直接检查汉化主线的对应提交，已有安装包不变。
- 上游有新变化时，独立源码候选的汉化版本使用来源类型与上游提交号，避免沿用已发布的 RC 编号。
- 按系统和处理器整理中文下载、校验和运行步骤，分开列出当前预发布、历史版本与各版实测范围。已核对版本标记、文档链接和五个原包的下载信息。软件、依赖和已发布的安装包保持不变。
- 同一软件版本续发时，改为核对最近一次交付记录。发布说明中的“本地变化”取自本次原包中文说明中对应标签的章节。

## 3.57.1-zh-CN.rc.3

2026-12-24 · Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 15 Apple Silicon 和 Intel · **五平台预发布**

本版基于官方 [OpenVSP_3.57.1](https://github.com/OpenVSP/OpenVSP/tree/OpenVSP_3.57.1)（[db456f703](https://github.com/OpenVSP/OpenVSP/commit/db456f703b28991c9fe269a393a297ef12c030aa)），接续 [3.57.0 rc.3](#3570-zh-cnrc3) 与本族 [rc.1](#3571-zh-cnrc1)、[rc.2](#3571-zh-cnrc2)。
[官方版本说明](docs/upstream-release-notes/3.57.1.md)列出 Windows 内嵌窗口被三维视图遮挡的修正。本批原包未能验证该项交互效果。上游软件版本、作者归属和 NOSA 1.3 许可保持不变。
[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/40ca862a274b163a8a4f761f4b1e0143758d60ca) · [预发布、下载和完整说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.3) · [下载与校验](#下载与运行) · [安装与使用](#安装与使用)

**本地变化**

- 线框页补齐 I、J 两个方向的步长及起止跳过项，概览页统一显示“起始 ReCref”。
- “选择要保存的集合”、集合编辑器和模式页显示中文内置项，同名用户集合保留原文。
- 继承机翼“平面形”页顶部四行数值框的加宽、翼型和翼段别名、几何树静态导出及 macOS EPS 标签显示调整。原有显示精度、用户输入及文件格式保持不变。
- 保留随附 LibreSSL 的安装暂存方式，按本版上游设置查找 OpenAxis 依赖。原生构建默认启用 OpenAxis。

**下载与校验**

[打包时的说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/40ca862a274b163a8a4f761f4b1e0143758d60ca/README_zh-CN.md)仍写着“未发布”，并保留 rc.2 测试包入口。请按[本版下载表](#下载与运行)选择 rc.3 原包，使用 [rc.3 的 SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/SHA256SUMS.txt) 校验。清单本身的 SHA-256 为 `16c958a30be18b36782b7f58f4250b31172e3bc4c4c94c0286f8ae2aeaf0e3d2`。

**验证范围**

[构建 #67](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/51392070591) 首次运行完成五个平台的构建和归集，各平台均通过 15 项原生检查。经[原包审阅](docs/release-reviews/3.57.1-zh-CN.rc.3.json)和[晋级 #19](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/51419423686)，公开的五个 ZIP 及清单均已逐件下载，与原件一致。

TR1208 机翼“平面形”页在两种 Ubuntu 和两种 macOS 原包导出的 PNG 和 EPS 中，展长、投影展长、弦长和面积分别可读为 127.26000、127.26000、12.08720、1538.21707，MAC 为 12.66689。

- **Ubuntu 24.04 AMD64**　在独立 Xvfb 中运行原包，核对主窗口、几何树、机翼九页、“关于”和中文帮助。含中文、空格、& 和 % 的路径可保存重开，14 项名称及顺序、手填的翼型别名保持原值。一次从文件菜单退出，退出码为 0。默认窄树仍可能遮住长名称末尾，状态栏会截去超长路径前端，文件名可见。低分辨率 EPS 小字笔画较密，未验证中文输入法。
- **Ubuntu 24.04 ARM64**　核对启动画面及主窗口、几何树和机翼九页导出。14 项名称和别名标签可辨。部分线框超出画布，EPS 小字仍有粘连。未验证桌面交互、手填别名或保存重开。
- **Windows x64**　与同版官方包在同一作业中使用相同输入对照，普通路径下均按原顺序读回 14 项名称。主窗口和机翼导出双方均退出 3221226525，中文特殊路径下的几何树导出均退出 2。三项均无图，未见汉化加重，列为已知上游问题。无法核对实际布局、读数及官方内嵌窗口修正的效果。未验证交互或特殊目录写入。
- **macOS 15 Apple Silicon 和 Intel**　核对主窗口、几何树和机翼九页的 PNG、EPS。14 项名称、别名标签及五处按钮可辨。质量页三处白字“量”在 288 dpi 下仍有粘连，整句可区分。Apple Silicon 主窗口底栏的“文件名”左侧仍有裁切，路径和版本可读。Intel 底栏完整，主窗口 EPS 斜线略有锯齿。

两种 Mac 均未验证系统菜单、桌面停靠与复位、Restack、手填别名、另存或系统预览。静态图无法验证上游交互修正。未测试实体打印。

<a id="当前发布索引2026-12-24-核对"></a>

## 历史发布索引

以下列出部分已公开的预发布版。同版的不同修订请分目录保存，用同一行的清单校验。各版实际平台、变更和限制见对应记录。

[3.57.1 RC 3](#3571-zh-cnrc3) · [3.57.1 RC 2](#3571-zh-cnrc2) · [3.57.0 RC 3](#3570-zh-cnrc3) · [3.56.0 RC 44](#3560-zh-cnrc44) · [3.56.0 RC 43](#3560-zh-cnrc43) · [3.55.0 RC 3](#3550-zh-cnrc3) · [3.54.0 RC 1](#3540-zh-cnrc1)

| 版本 | 预发布与下载 | 平台 | 校验清单 |
|---|---|---|---|
| 3.57.1 | [3.57.1-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.3) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.57.1 | [3.57.1-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.2) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.2/SHA256SUMS.txt) |
| 3.57.0 | [3.57.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.3) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.57.0 | [3.57.0-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.2) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/SHA256SUMS.txt) |
| 3.56.0 | [3.56.0-zh-CN.rc.44](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.44) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/SHA256SUMS.txt) |
| 3.56.0 | [3.56.0-zh-CN.rc.43](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.43) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.43/SHA256SUMS.txt) |
| 3.56.0 | [3.56.0-zh-CN.rc.42](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.42) | 仅 Ubuntu 24.04 AMD64 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.42/SHA256SUMS.txt) |
| 3.56.0 | [3.56.0-zh-CN.rc.41](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.41) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.41/SHA256SUMS.txt) |
| 3.55.0 | [3.55.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.3) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.55.0-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.54.0 | [3.54.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.3) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.54.0-zh-CN.rc.3/SHA256SUMS.txt) |
| 3.54.0 | [3.54.0-zh-CN.rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.1) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.54.0-zh-CN.rc.1/SHA256SUMS.txt) |
| 3.53.0 | [3.53.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-zh-CN.rc.3) | 五平台 | [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.53.0-zh-CN.rc.3/SHA256SUMS.txt) |

其他版本族的历史测试预发布包括 [3.51.3 rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.3-zh-CN.rc.3) 和
[3.51.2 rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.2-zh-CN.rc.3)。
3.57.0 rc.2 和 3.57.1 rc.2 均为历史测试预发布，其验收范围以各自发布记录为准。

3.57.1 rc.3、3.57.0 rc.3、3.56.0 rc.41 和 rc.44 的 ZIP 以 `-zh-CN.zip` 结尾。3.56.0 rc.42 和 rc.43 的历史包名含完整汉化标签，下载时请以当次发布清单为准。
后续预发布的[标题、文件名和五平台原包核验规则](docs/RELEASING.zh-CN.md#两阶段发布)与历史交付记录分开。

早期预发布另见 [3.57.1 RC 1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.1) 和 [3.57.0 RC 1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.1)。上游 [3.56.0 更新说明全文](docs/upstream-release-notes/3.56.0.md) 单独收录。

## 3.57.1-zh-CN.rc.2

2026-12-21 · Windows x64、Ubuntu 24.04 AMD64 和 ARM64、macOS 15 Apple Silicon 和 Intel · **测试预发布**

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

[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/c10979bed3199af6c06f55f6e0cdc1f76935ec73) · [当次预发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.1) · [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.1-zh-CN.rc.1/SHA256SUMS.txt)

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

## 3.57.0-zh-CN.rc.3

2026-12-24 · Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 15 Apple Silicon 和 Intel · **五平台预发布**

本版基于官方 [OpenVSP_3.57.0](https://github.com/OpenVSP/OpenVSP/commit/fc634bd2a78fecacca834448ce028add1caad7ee)，接续 [3.56.0 rc.44](#3560-zh-cnrc44) 和本族 [rc.1](#3570-zh-cnrc1)、[rc.2](#3570-zh-cnrc2)。
[官方版本说明](docs/upstream-release-notes/3.57.0.md)介绍了几何体浏览器与编辑窗口整合进主窗口等变化。上游软件版本、作者归属和 NOSA 1.3 许可保持不变。下列汉化变化以本族 rc.2 为对照。
[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/a992b7e93a7005d22ea4733d0ae571ba8a269fd7) · [预发布、下载和完整说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.3)

**本地变化**

- 概览页显示起始迎角、侧滑角和马赫数的中文标签。寄生阻力文档将 Vinf 的默认说明显示为“来流速度”，保留自定义说明。
- 属性树按对象区分内置分组与同名用户内容。恢复铰链轴类型、椭球参数说明、辅助几何体窄标签、螺旋桨 AF 和参考量控件的中文显示。保留用户名称、原缩写与数值。
- 保留主线的控制台、结构列表和寄生阻力表显示修复。绘图窗口沿用 3.57.0 的新版图例。中文帮助按本版源文件重新生成。
- 调整手动 CMake 诊断矩阵的依赖和制品归集。诊断制品不参与发布。原生包核对构建与安装时的 NumPy 1.26.4 和两份随包依赖声明。
- 补齐克隆体依赖提示、多选占位、铰链方向、螺旋桨预设和截面别名，缩短窄位的理想 CL 标签。曲面导出仅翻译固定原因和匹配的进度行，路径与计数保留原文。
- 堆叠预设按钮改为“应用”。三维背景列表按方向显示中文，保留背景名称。
- 属性树的类型列与搜索、新增菜单共用中文类型名称。仅在属性组显示中文计数，文本值和枚举值不变。
- 机翼等几何体和组变换的材质菜单显示中文内置预设，保留自定义材质名和选择索引。
- 修正点云投影、机身和堆叠体端盖、Cobra 指数、预设更新、模式集合、参数链接表头及属性和结果类型的显示，修正背景图像宽度、前后位置和纹理不透明度。保留用户名称和参数键。
- 组合几何、平面切片的窗口报告显示中文标题和计数，并在英文表头前附中文列说明。保留警告、模型名、数据行与原始导出文件。
- 退化几何导出进度、整机备注开关和集合编辑器的内置集合改用中文。保留导出路径及同名用户集合的原文。
- 修正材料不透明度、人体姿态预设、曲线类型和截面高宽比等标签，区分“应用”“计算”等操作与集合、起始值。
- Windows 的中文 STL 导出和目录匹配改用 UTF-8 路径，减少对系统代码页的依赖。非 UTF-8 系统区域设置下的实际导出尚未全面核实。保存模型时按字面保留名称中的 `&`、`<` 等字符。文件格式、脚本接口和依赖保持不变。
- 校验截图时扣除窗口底部伸缩区，离线帮助检查覆盖全部 32 个中文页（含结果查看器和 VSPAERO 结果页）。
- 机翼的翼型页沿用短标签“别名”，过渡和修改页显示“翼型别名”。用户填写的名称保持原值。
- 加宽几何树静态导出区域，减少长名称与图标重叠。macOS 机翼 EPS 调整固定标签和五处按钮的字形。
- Linux 和 macOS 构建将 OpenAxis 随附的 LibreSSL 暂存目录与安装前缀分开，避免把构建机路径带入程序。保留默认启用的 OpenAxis 和原包路径检查。
- 预发布说明按对应源码和同次五平台原包记录实际验收范围与已知限制。
- 加宽机翼“平面形”页顶部四行的数值框，减少展长、投影展长和面积末位数字的裁切。保留原有单位和显示精度。

**下载与校验**

| 目标平台 | ZIP 文件名 | Python |
|---|---|---|
| Ubuntu 24.04 AMD64 | [`OpenVSP-3.57.0-Ubuntu-24.04_amd64-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/OpenVSP-3.57.0-Ubuntu-24.04_amd64-zh-CN.zip) | 3.12 |
| Ubuntu 24.04 ARM64 | [`OpenVSP-3.57.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/OpenVSP-3.57.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip) | 3.12 |
| Windows x64 | [`OpenVSP-3.57.0-win64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/OpenVSP-3.57.0-win64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Apple Silicon | [`OpenVSP-3.57.0-macos-15-ARM64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/OpenVSP-3.57.0-macos-15-ARM64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Intel | [`OpenVSP-3.57.0-macos-15-intel-X64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/OpenVSP-3.57.0-macos-15-intel-X64-Python3.11-zh-CN.zip) | 3.11 |

原包内的说明保留了冻结时的候选状态和 rc.2 测试包入口。上表直接指向 rc.3 的五个 ZIP，沿用官方平台拼写并加 `-zh-CN` 后缀。请按汉化标签分目录保存，只用同一发布的 [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.3/SHA256SUMS.txt) 校验。下载全部五包后运行 `sha256sum -c SHA256SUMS.txt`。仅下载一包时，计算该包的 SHA-256 并与清单同名行核对。

清单本身的 SHA-256 为 `836d400d0ad8150b982375c2bc9d6cf110224391b156c825f91ef9a151c8adcf`。

**验证范围**

[构建 #66](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/51327362094) 的五个平台各通过 15 项原生检查。同一次运行中，Apple Silicon 前两次未分配到运行器，第三次完成构建和归集，其余四个平台沿用首次构建的原包。经[原包审阅](docs/release-reviews/3.57.0-zh-CN.rc.3.json)和[晋级 #18](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/51382824159)，公开的五个 ZIP 及清单均已逐件下载，与原件一致。

TR1208 机翼“平面形”页的展长、投影展长、弦长和面积，在两种 Ubuntu 和两种 macOS 原包导出的 PNG、EPS 中均能完整读到 127.26000、127.26000、12.08720 和 1538.21707。

- **Ubuntu 24.04 AMD64**　在独立 Xvfb 中核对了上述四行读数、主窗口、几何树、常用机翼页、“关于”和中文帮助。含中文、空格、& 和 % 的路径可保存重开，14 个名称保留原值和顺序，手填的翼型别名也能保留。默认窄树仍可能遮住长名称末尾，部分线框会越界，EPS 小字号中文笔画较密。
- **Ubuntu 24.04 ARM64**　核对了启动画面、主窗口、几何树和机翼页导出。14 个名称及别名标签可辨，EPS 小字号中文仍有粘连。
- **Windows x64**　与同版官方包同机对照，普通路径下读回的 14 个名称原值、次数和顺序一致。双方导出主窗口、机翼页和中文特殊路径下的几何树均失败，未见汉化加重。这三项列为已知上游问题。未取得窗口图，无法核对实际布局和读数，未对照特殊目录写入。
- **macOS 15 Apple Silicon 和 Intel**　14 个名称、别名标签及机翼页五处按钮可辨。EPS 三条白字标题中的“量”仍有粘连，整句可区分。Apple Silicon 主窗口底栏的“文件名”标签左端仍有裁切，实际路径、文件名和版本可读。Intel 主窗口 EPS 边缘略显锯齿。

Ubuntu ARM64 和两种 macOS 均未验证桌面交互。Mac 仅核对程序内部导出，未测试停靠操作、手填别名或系统预览。未测试实体打印。

[构建 #64](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50992214202) 的非 Windows 包未通过构建路径检查，[构建 #65](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/51009276295) 在 Ubuntu AMD64 导出的机翼“平面形”页 PNG 中，汉化版数值末位比同机原版裁切更多。两批均未发布。详见[构建期间的验证记录](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/a992b7e93a7005d22ea4733d0ae571ba8a269fd7/README_zh-CN.md#3570-zh-cnrc3)。

## 3.57.0-zh-CN.rc.2

2026-12-21 · Windows x64、Ubuntu 24.04 AMD64 和 ARM64、macOS 15 Apple Silicon 和 Intel · **测试预发布**

本版由 reliable-ly0411/OpenVSP-zh-CN 维护者基于官方 OpenVSP 3.57.0 和[本族 rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/2e805b472c56eebf9cd6e10ee6e9357190d73ca0) 修改（Modification）。上游软件版本、Python API、参数 ID 和文件格式保持不变。请在工程副本上测试。

[预发布与校验清单](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.2) · [对应标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.57.0-zh-CN.rc.2) · [源码 ZIP](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.57.0-zh-CN.rc.2.zip) · [tar.gz](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.57.0-zh-CN.rc.2.tar.gz)

**上游重点**

官方 3.57.0 将几何体浏览器和编辑窗口整合进主窗口，并增加多种三维旋转、缩放和平移方式。详见[官方 3.57.0 版本说明全文](docs/upstream-release-notes/3.57.0.md)。

**本地变化**

- 相较 [rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.1)，平面切片（Slice）补译 14 条内置字段说明。曲线列表和“选择结果”窗口分别标明 X、Y 变量及运行范围。选中记录显示“已选”，可用“全部勾选”和“取消全部勾选”批量操作。
- 组合几何（CompGeom）补译 29 条内置字段说明。同名字段按结果类型区分，例如 `Num_Meshes` 在组合几何中显示“部件数”，在切片中显示“初始网格数”。不改写结果值、变量标识、工况名、用户别名和导出内容。
- 模型拟合目标点按 U、W 各自的约束显示“固定”或“自由”。CFD 远场位置的 Man 显示“手动”，默认 PodGeom 显示“吊舱几何体”，用户自建参数保留原名。更正 VSPAERO 的“平均弦长”、设计变量的“加载”和机身蒙皮的“设定”。集合菜单区分默认项和同名用户项。
- 调整 Windows 交互终端中文帮助的输出方式，管道和文件输出仍使用 UTF-8。打包工具按五个平台区分文件名和 Python 版本。

**下载与校验**

| 平台 | 预发布 ZIP | 可选 Python API |
|---|---|---|
| Windows x64 | [OpenVSP-3.57.0-zh-CN.rc.2-win64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/OpenVSP-3.57.0-zh-CN.rc.2-win64-Python3.11.zip) | 3.11 x64 |
| Ubuntu 24.04 AMD64 | [OpenVSP-3.57.0-zh-CN.rc.2-Ubuntu-24.04_amd64.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/OpenVSP-3.57.0-zh-CN.rc.2-Ubuntu-24.04_amd64.zip) | 3.12 |
| Ubuntu 24.04 ARM64 | [OpenVSP-3.57.0-zh-CN.rc.2-Ubuntu-24.04_arm64-Python3.12.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/OpenVSP-3.57.0-zh-CN.rc.2-Ubuntu-24.04_arm64-Python3.12.zip) | 3.12 |
| macOS 15 Apple Silicon | [OpenVSP-3.57.0-zh-CN.rc.2-macos-15-ARM64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/OpenVSP-3.57.0-zh-CN.rc.2-macos-15-ARM64-Python3.11.zip) | 3.11 ARM64 |
| macOS 15 Intel | [OpenVSP-3.57.0-zh-CN.rc.2-macos-15-intel-X64-Python3.11.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/OpenVSP-3.57.0-zh-CN.rc.2-macos-15-intel-X64-Python3.11.zip) | 3.11 x64 |

请下载对应平台的 ZIP 和同版 [`SHA256SUMS.txt`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.2/SHA256SUMS.txt)。在 PowerShell 用 `Get-FileHash -Algorithm SHA256 <文件名>`，Ubuntu 用 `sha256sum <文件名>`，macOS 用 `shasum -a 256 <文件名>`。将结果与清单中同名文件的摘要逐字核对，一致后再解压。五包齐全时可在 Ubuntu 用 `sha256sum -c SHA256SUMS.txt` 一次核对全部文件。

**依赖与安装**

- 完整解压并保留目录结构。Windows 在根目录运行 `vsp.exe`，在 PowerShell 用 `.\vsp.exe -help` 查看用法。若系统提示缺少 MSVC 运行库，请安装 Microsoft Visual C++ x64 可再发行组件。
- Ubuntu 需要图形桌面、OpenGL 和中文字体。macOS 请按处理器选择包，保留随附依赖和许可目录。如系统阻止启动，请保留系统保护并记录提示。两平台均可在根目录运行 `./vsp -help` 或 `./vsp`。
- GUI 可独立使用。可选 Python API 使用上表所列架构和解释器，依赖 NumPy 1.26.4。创建并激活独立虚拟环境，在包内 `python/` 执行 `python -m pip install -r requirements.txt`。
- 先打开 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3`，另存到可写目录再重开。[五份整机示例及许可](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.57.0-zh-CN.rc.2/examples/Complete_Aircraft)随包提供。需要英文界面时请另行启动同版原版。

**验证范围**

- Ubuntu 24.04 AMD64 使用[汉化构建源码 `0da9d8a8`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/0da9d8a822e610fd86b567170b8d0d99d4595676) 与同版官方原版对照。核对了中文 `vsp -help`、125 份示例目录文件和 45 页离线帮助的打包情况。“关于”显示 OpenVSP 3.57.0、`3.57.0-zh-CN.rc.2` 和汉化仓库地址。
- 通过文件菜单另存并重开 TR1208，再从原始副本添加机身、切换蒙皮页。两版重开后的机翼画布、新增机身及切换蒙皮后的可见画布分别逐像素一致。另存文件的摘要不同，未判定文件字节相同。修订包核对 10 组画面及汉化“关于”。前一构建另有 44 组对照，覆盖单次切片、组合几何、集合、用户参数和模型拟合。这些旧画面只对应前一构建。
- TR1208 沿 X 轴使用自动边界，先切 10 点，再切 12 点。核对最新记录、前一条记录和“选择结果”窗口。变量及数据源名称保留原文。第二次切片的异常输出见下方已知问题。
- `vspscript` 打开、另存并重开 TR1208、prop、RV-12、N2A、六座倾转翼、X-57 和 eCRM-002。七份模型的几何体数量、名称和顺序均与原版一致。此项只核对模型树。本次包的脚本程序和示例与前一构建逐字节一致，沿用同版对照。
- Python 3.12.3 与 NumPy 1.26.4 使用独立虚拟环境。新包重新安装，原版沿用同机、同环境的安装记录。两侧 `pip check` 通过，安装清单一致，离开源码目录后可导入普通和图形模块。图形模块仅核对导入和版本。普通 API 另存并重开吊舱后名称仍为 `Wing`，长度为 12.5。对同一吊舱副本做组合几何，两侧均为 1 个部件、1 个网格、272 个三角形，CSV 和 TXT 分别逐字节相同。

- Windows 10 x64 的两个独立测试副本均加入相同的 Mesa 26.3.2。实际 GUI 新建吊舱、把长度从 10 改为 12.5、另存、新建空模型和重新打开均通过。树中显示“吊舱几何体”，保存的名称仍是 `PodGeom`，长细比为 15。重开时两侧画布一致。“关于”显示本版标签和仓库地址。
- 对同一份吊舱执行组合几何，原版和汉化版均为 1 个部件、1 个网格、272 个三角形。面积 46.756496，体积 14.935861，CSV 和 TXT 各自逐字节一致。两边在 1920 × 1080 下均有路径栏、报告名称列和几何浏览器底部按钮显示不全的情况。Mesa 未随包分发，未据此验证虚拟机原始图形环境。

- 五个平台均验证了汉化包的命令行帮助和模型读写。四个非本机平台保留了[首轮同机原版与汉化对照](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50706921283)。[修订包](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50708458210)单独复核了 TR1208 机翼的打开、另存和重开，输入摘要及模型树与前一轮一致。
- 五包均完成独立 Python 安装、`pip check`、普通和图形模块导入、版本核对及吊舱保存重开。Ubuntu 使用 Python 3.12.3，Windows Server 2022 和两种 macOS 使用 3.11.9。只有 Ubuntu AMD64 另做了同机原版 Python 对照。两种 macOS 包使用临时签名，未经 Developer ID 签名或公证。
- 本次通过五平台测试预发布所列检查。Ubuntu ARM64 和两种 macOS 未做同等桌面核对，Windows 交互终端显示未单独验收。发布包仅同步两份 README 和发布规则，程序及资源沿用对应实测包。

**已知问题与未验范围**

- **重复切片的面积全为零。** Ubuntu AMD64 上按上述步骤第二次切片，两版均报告 1 个部件、1 个网格、4,424 个三角形。12 行坐标从 −10¹² 到 +10¹²，各行面积均为零，输出文件逐字节一致。原版与汉化版表现一致，此项通过汉化回归。该上游已知问题影响数值，请勿使用此次结果。
- 同一环境下，原版和汉化版的文件对话框均只显示较长路径的末段。此前同版对照中，平面切片和组合几何均提示合并一个开放网格。以上共同现象仅限所述输入和操作。
- 部分离线帮助与分析报告原文仍为英文。OpenAxis 已关闭，未验证 Rotatrix 轨迹球。切片未覆盖矩阵模式及跨工况组合，未验证所有分析和求解器。

## 3.57.0-zh-CN.rc.1

2026-12-20 · 仅限 Ubuntu 24.04 AMD64 的测试预发布 · 尚未通过完整验收

[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/2e805b472c56eebf9cd6e10ee6e9357190d73ca0) · [当次预发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.1) · [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.57.0-zh-CN.rc.1/SHA256SUMS.txt)

本版由 reliable-ly0411/OpenVSP-zh-CN 维护者在官方 3.57.0 源码上修改（Modification）。本版本族从首个公开候选号起算，内部试编不占用公开号。

**界面与兼容性**

- 在新版工具栏、停靠标题、共用端盖、参数信息和结果列表中接入中文显示。菜单按路径逐段处理，文件对话框的固定标题与用户文件名分开显示。
- VSPAERO 结果中的 Sweep 显示为“工况扫描”，机翼的 Sweep 保留“后掠”。载荷分布页的“时间步”表示序号。补译绘图提示和固定轴标题。
- 沿用航空工程术语，保留公式、物理单位、参数 ID 和 DATCOM 关键字。未修改官方几何、求解器及 XML 读写实现。
- 离线帮助共 45 页，其中 32 页为中文（含目录），其余 13 页保留上游英文。兼容新版帮助压缩包，保留上游标题锚点和图片尺寸。
- 保留上游示例文件、DATCOM 数据、Python 转换脚本和 VnV 新目录。125 份示例目录文件包含 118 份官方文件、5 份额外整机和 2 份说明。
- 修订打包校验和发布工具，使用本族的官方基线、平台名、模型哈希和可选组件许可清单。上游软件及 Python API 版本保持 3.57.0。

**验证范围**

- Ubuntu 24.04 AMD64 原版与汉化版采用相同编译选项。对照主窗口、菜单、坐标轴勾选与显示、机翼页、打开和另存为、结果及绘图提示。两版均通过 GUI 另存并重开 TR1208，重开后的模型画布抽查区域一致。
- 两版用 `vspscript` 分别打开、另存并重开 TR1208、prop 和五份整机，七份模型的几何体数量、名称及顺序一致。此项只核对模型树。
- 核对 Ubuntu ZIP、示例、帮助和文档在内的 611 项资源，验证中文 `vsp -help` 及包内 `_vsp`、`_vsp_g` 在既有 Python 3.12 与 NumPy 1.26.4 环境中的导入和版本。单独核对 45 页帮助的 1,328 处本地引用和 726 处锚点引用。公开包保留实测程序及权限，更新顶层目录与两份 README。

**已知问题与限制**

- 本地 CMake 3.28.3 配置可选 OpenAxis 时提示无法识别 `pkg_check_modules`。原版和汉化版均按官方选项关闭该组件，未验证 Rotatrix 轨迹球。需要此功能时请使用启用 OpenAxis 的构建。
- 文件对话框的长路径只显示末段，机翼数值框右侧可见裁切。两版在相同环境与操作下均可见，列为已知上游显示问题。
- 未完成全套功能验收、非空结果曲线和部分动态组合实图核对，未完成同一候选的 Windows、Ubuntu ARM64 和 macOS 原包验收。
- 3.56.0 早期汉化候选另有一次未排除的崩溃，见 [3.56.0-zh-CN.rc.42 的风险说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.42)。本版没有沿用该故障的判定。

## 3.56.0-zh-CN.rc.44

2026-12-22 · Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 15 Apple Silicon 和 Intel · **五平台预发布**

本版基于官方 [OpenVSP_3.56.0](https://github.com/OpenVSP/OpenVSP/commit/ca4958f2cf98d5e787a2a3fa37efb497e4903902)，接续 [3.55.0 rc.3](#3550-zh-cnrc3) 和本族历史。首次五平台预发布为 [rc.41](#3560-zh-cnrc41)，[rc.42](#3560-zh-cnrc42) 仅提供 Ubuntu AMD64 测试包，[rc.43](#3560-zh-cnrc43) 为五平台测试预发布。保留原作者归属和 [NOSA 1.3](LICENSE) 许可。
[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/50a86dac0ce9985038f6c8c0da4a7166113ff51e) · [预发布、下载和完整说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.44)

**本地变化与验证范围**

- 恢复机翼“翼型”“过渡”“修改”页的“翼型别名”标签。Ubuntu AMD64 本地增量实测中，
  在别名框填写 `Airfoil Alias`，保存并重开后，三页输入框均保留英文原值。
- 几何体浏览器导出 PNG 和 EPS 时将窗口宽度至少扩至 360 个逻辑像素，减少名称与右侧图标重叠。
  Ubuntu AMD64 本地增量导出的两个长名称样本均可完整读出。交互窗口仍可手动拉宽，超长名称仍可能被遮挡。
- 调整 macOS 机翼窗口导出 EPS 时的部分中文标签字重。本次将质量页的“质量/面积”和“质量”、
  常规页的 U、W 向数量及剖面页的 U 向数量共五处按钮改用原字号的 Times（12 点）。
  普通窗口、PNG、用户名称和参数值保持原样。两种 Mac 的原包实图均已核对，限制见下文。
- 调整 macOS 15 Intel 原生包的构建依赖，使用随附的中文 HTML 帮助，不再额外安装 Doxygen、Graphviz 和 Pandoc。
  保留 Python 3.11、LLVM 16、OpenMP 及原包验收要求。
- 后续五平台构建在各自的原生环境中核对最终 ZIP 和验收报告，用包内程序检查脚本帮助与版本，
  从含中文、空格、百分号和与号的路径重开模型，导出主窗口、几何体浏览器和机翼九页的 PNG 与 EPS。
  图像、清单和退出结果单独留在构建记录中。窗口导出不覆盖实际桌面交互。
- Ubuntu 24.04 ARM64 原包验收增加同机对照，使用本版官方源码编译的 vsp 和汉化原包导出机翼页，
  核对平面形页展长、投影展长和面积的左端显示。本批已核对两侧导出图。
- 后续 Windows 候选包与同版官方包同机对照主窗、机翼页和几何树。两侧使用相同的机翼和翼型文件，
  以及当轮核验的含 14 个名称的模型。名称按原值和出现次数核对，顺序变化另列。文件读取失败和中文提示退回英文分别记录。
  零错误、零警告摘要不影响判定。即使正常退出且名称或图片齐全，额外的读取错误仍须复核。
  同类失败且汉化未加重时，仅该项记为上游共同问题。未取得图像时不作窗口布局结论。
- 属性浏览器按对象归属显示内置属性集合和分组的中文名称，保留同名几何体、用户属性和属性值原文。在 Ubuntu 24.04 AMD64 上核对了机身和机翼分段、子曲面、测量与变量预设等显示，以及同名属性另存后重读。
- 恢复等宽中文字体、曲线类型、绘图图例、部分结构类型和控制台固定进度的中文显示。寄生阻力表使用窄栏标题，原始日志、图例数值和自定义名称不变。结构和装配窗口沿用本版官方 CalculiX 保存筛选条件。
- 保留 XML 字面文本写入、NumPy 1.26.4 构建与安装约束，以及独立复制帮助时创建目标目录的处理。默认安装五份已核对的 CC0 整机模型。

- 修复手动 CMake 诊断矩阵的 Linux 图形依赖和制品归集。保留 CPack 文件名中的完整版本与平台信息，
  macOS 同时检查 ZIP 和 DMG。诊断使用 Python 3.11 或 3.12、NumPy 1.26.4 和 CMake 3.31.6。
  已完成离线回归，尚未运行远端矩阵。诊断制品不参与原生发布或晋级。

- 3.56.0、3.57.0 和 3.57.1 的原生构建在打包前核对 CMake 实测的 NumPy 1.26.4，
  解包后比对随包两份 requirements 与源码。归集和晋级时分别检查构建与安装版本、包内依赖声明和源码工作树状态。

- 新增主线源码、前版实际交付、官方标签提交及本族最新公开修订的继承检查。旧测试包和原分支保留，不能替代新交付。
- 后续预发布沿用 rc.41 的标题和下载名，核对官方来源、五份整机模型与原始包。晋级保留原包及原始待审状态，另行记录实际审阅结果。
- 恢复英文 README 的主分支对比徽章和官方网站链接。公开包及下方历史验证记录保持原样。
- 恢复 Windows 下普通和多实体 STL 的 UTF-8 路径处理及目录匹配，避免中文文件名受系统代码页影响。Linux 增量构建通过了模型名称和 XML 特殊字符往返测试，三份 STL 各含 272 个三角面。Windows 非 UTF-8 环境仍待实测。
- 退化几何窗口显示中文计算进度、导出数量与文件打开失败提示。按已选输出路径匹配，保留文件名和未知消息原文，不改导出文件。
- 组合几何和平面切片窗口补回报告标题、计数与列说明的中文显示。支持切片标题前的警告行，保留警告、英文原始列名、模型名称和数值。Ubuntu 24.04 AMD64 下用同一吊舱对照原版，三处窗口的五份导出文件逐字节一致。
- 辅助几何体的超锥体默认说明改为四行中文。Ubuntu 24.04 AMD64 下核对了修正四位数和修正五位数系列，两个窄控件均能完整显示「理想 CL」。
- VSPAERO 的「概览」和「高级」页补回八个中文标签，悬停可查看原缩写和说明。「ReCref 起点」保留参考量符号，`Npts` 显示不变。已在 Ubuntu 24.04 AMD64 的空白工程中逐项核对显示，未运行求解器。
- 螺旋桨设计页用「桨叶面积因子 AF」说明 Activity Factor。已在 Ubuntu 24.04 AMD64 核对，点击后仍打开 `AF` 的参数信息，说明原文与数值不变。
- 椭球体的 B 半径参数在信息页显示中文默认说明。已在 Ubuntu 24.04 AMD64 核对参数名 `B_Radius` 和组名 `Design` 保持原文，改写过的说明不参与翻译。
- 铰链「定向 → 向量 → 轴 → 类型」补齐五项中文说明。Ubuntu 24.04 AMD64 下逐项核对了六个选项，原缩写和顺序不变。
- 修正参数信息页反向链接列表的表头。集合与模式编辑器按位置和原名识别内置集合，保留同名用户集合。参考机翼、网格、修剪曲面和纹理选择器按原文显示模型名称。
- 区分材质不透明度与迎角、点云投影与工程、背景图宽度与纹理 W 向缩放、机身端盖与翼尖处理。修正预设应用、标记更新、备注开关、曲线类型、投影与波阻计算按钮，缩短窄控件内的理想升力系数标签。参数 ID、脚本、快照文件名和模型格式不变，无新增依赖。
- 补回结果查看器的数据类型、几何体多选提示、自定义窗口标题、克隆体操作弹窗与 Cobra 指数说明。修剪曲面窗口和拆分导出提示只翻译已识别的进度与原因，保留数据键、原始名称、路径及未知消息。
- 几何体和组变换的内置材质菜单显示中文，属性浏览器补译类型、数据标题和属性组计数。在 Ubuntu 24.04 AMD64 实测选择材质及查看同名数据，用户材质、属性名和文本值保持原文，选择索引和文件格式不变。
- Ubuntu 24.04 AMD64 本地增量版已核对中文帮助、集合名称、结果类型和界面截图。TR1208 切片的合并警告和原名保留，导出文本与同版原版一致。上述检查未覆盖 Windows、macOS、ARM64 或新发布包。

**下载与校验**

| 目标平台 | ZIP 文件名 | Python |
|---|---|---|
| Ubuntu 24.04 AMD64 | [`OpenVSP-3.56.0-Ubuntu-24.04_amd64-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/OpenVSP-3.56.0-Ubuntu-24.04_amd64-zh-CN.zip) | 3.12 |
| Ubuntu 24.04 ARM64 | [`OpenVSP-3.56.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/OpenVSP-3.56.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip) | 3.12 |
| Windows x64 | [`OpenVSP-3.56.0-win64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/OpenVSP-3.56.0-win64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Apple Silicon | [`OpenVSP-3.56.0-macos-15-ARM64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/OpenVSP-3.56.0-macos-15-ARM64-Python3.11-zh-CN.zip) | 3.11 |
| macOS 15 Intel | [`OpenVSP-3.56.0-macos-15-intel-X64-Python3.11-zh-CN.zip`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/OpenVSP-3.56.0-macos-15-intel-X64-Python3.11-zh-CN.zip) | 3.11 |

[打包时的说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/50a86dac0ce9985038f6c8c0da4a7166113ff51e/README_zh-CN.md#3560-zh-cnrc44)保留了发布前的候选状态和 rc.43 测试包入口。上表均为 rc.44 最终公开的构建 #63 原包。
包名沿用 rc.41 的格式。不同修订可能同名，请按构建批次分目录保存，只用同次构建的 [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.44/SHA256SUMS.txt) 校验。
清单的 SHA-256 为 `6900ef2d663100d7035d945a7e7cfac89b82cf9f49ddc7013a16fb8ebf0c6ac8`。
请完整解压并保留运行资源。Python API 需在独立环境中按随包 requirements 安装依赖，使用 NumPy 1.26.4。
Linux 需要中文字体。macOS 包采用本地签名，未公证。

**本批验收与限制**

[构建 #63](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50969345089) 的五份原包各通过 15 项原生检查，详见[原包审阅记录](docs/release-reviews/3.56.0-zh-CN.rc.44.json)和[前 232 项对照记录](docs/release-reviews/3.56.0-zh-CN.rc.44.prefix.json)。[原包晋级 #17](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50986207690) 后，公开下载的五个 ZIP 和校验清单均与原件逐字节一致。

- Ubuntu AMD64 在独立 Xvfb 中抽查主窗、几何树、常用机翼页、关于、中文帮助及特殊字符路径保存重开。14 个名称及手填翼型别名保留。窄树中的长名称可能与图标重叠，可拉宽查看。构建 #63 的汉化原包与同机同条件的官方 3.56.0 记录均按原顺序连续通过前 232 项 Python 用例，均退出 0，无跳过。早期汉化候选在第 232 项的中断本次未复现，原因未明，后续用例未验。
- Ubuntu ARM64 同机对照中，两版平面形页的展长、投影展长和面积均有左端裁切，汉化未加重。面积首位不宜从窄框抄录。
- Windows 两版的 14 个名称原值、次数和顺序一致。主窗、机翼和中文特殊路径几何树导出均出现同类失败，汉化未加重。未验窗口布局和特殊目录写入。
- 两种 Mac 的机翼 EPS 五处按钮均可辨，灰显 U 偏淡。三条白字标题中的“量”仍局部粘连，未见加重。Apple Silicon 主窗底栏和部分列表末行仍有裁切。Ubuntu ARM64 和两种 Mac 仅核对内部窗口导出，未验真实桌面交互和打印。

**此前构建记录**

当时为[五平台构建 #60](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50823971176)的 Ubuntu ARM64、Windows x64 和两种 macOS 原包新增了手动复核入口，可核对中文命令帮助、版本、模型名称和特殊字符路径，并尝试导出主窗口、几何树和机翼页。
该入口不能证明四个平台都已取得可供目视检查的图像。该批原包早于翼型别名、几何树导出和机翼 EPS 修复。

构建 #60 已通过五平台原生检查。该次 Ubuntu AMD64 原包与同版官方源码构建在相同环境下按原顺序连续运行前 232 项，双方均通过。该次未复现早期异常，原因仍未确定。#60 仅供历史对照，不能用于本次交付。

[构建 #61 原包清单](docs/native-candidate.zh-CN.md)列出五份 ZIP、结果和未验项。对照工具从仓库的
`scripts/pair/pins.json` 读取该批来源和步骤名称，解压前核对官网包大小与完整摘要，运行后回读。
Windows x64、macOS ARM64 与 Intel 各自在同一台运行器上用相同的模型和翼型文件对照官方版与汉化版，保留原图和退出记录。
Windows 另检查普通路径另存重开、中文特殊路径读取及几何体名称。

[构建 #61](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884) 已生成五份原包。Windows 窗口导出补验失败，五包未归集，完整验收未通过。
[同机原包对照](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50881011143)中，Windows 两版在普通路径导出主窗、机翼和几何树，以及在特殊路径导出机翼模型的几何树时均失败。
Windows 原包的 14 个名称读写通过，同机对照时官方程序生成的样本未保留全部原值，未取得名称树对照图。
普通路径另存重开和中文特殊路径读取成功，特殊目录写入及窗口目视仍未验证。
在 macOS Intel 和 ARM64 上，两版的主窗和部分数值框均有裁切。汉化版机翼 EPS 的部分中文标签还出现额外的笔画粘连。
构建 #61 的 Ubuntu AMD64 原包和同版官方对照均连续通过前 232 项。该次结果仅适用于当时的原件，不能替代本次修复后的验收。

[构建 #62](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50954167006) 的五份原包已归集，各通过 15 项原生检查，未晋级。
macOS 15 Apple Silicon 和 Intel 的机翼 EPS 中，五处按钮和三处分组标题共 7 种标签、8 处“量”笔画粘连。
三条白字标题仍能区分“基于体积”“基于外形面 (OML)”和“指定”的含义。小样中改用 Times 12 点后白字触及下边框，
因此这三条保留原样，列为汉化 EPS 的已知限制。
Windows 同机对照中，两版均完整读回 14 个名称，原值、次数和顺序一致。主窗、机翼和中文特殊路径下的几何树导出均出现同类失败，未见汉化加重。未取得窗口图，未核实文字布局或特殊目录写入。
Ubuntu ARM64 的平面形页仍有数值左端裁切，缺同条件官方 ARM64 图，尚不能判定为共同问题。
Ubuntu AMD64 原包已抽查主窗、几何树、机翼页、关于、中文帮助和特殊路径保存重开。与同环境官方记录对照，双方均按原顺序连续通过前 232 项，退出 0。本次未复现早期中断，未覆盖后续用例，不能据此认定早期问题已修复。

以上三批均未晋级。构建 #63 重新核对了同次构建的五份原包，包括两种 Mac 的机翼 EPS、Ubuntu AMD64 的界面、名称、特殊路径往返及连续用例。早期 Linux 异常仍保留在案。
[3.57.0 rc.3](#3570-zh-cnrc3) 从本版实交源码接续，交付后再接续 [3.57.1 rc.3](#3571-zh-cnrc3)。
详见[上游 3.56.0 更新说明全文](docs/upstream-release-notes/3.56.0.md)。

## 3.56.0-zh-CN.rc.43

2026-12-21 · Windows x64、Ubuntu 24.04 AMD64 和 ARM64、macOS 15 Apple Silicon 和 Intel · **测试预发布，完整验收尚未通过**

本版基于官方 OpenVSP 3.56.0 和同版本的汉化 rc.42，保留原作者归属和 [NOSA 1.3](LICENSE) 许可。早期 Linux 汉化候选的额外崩溃仍未排除，建议在工程副本上试用。

[预发布与校验清单](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.43) · [对应标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.56.0-zh-CN.rc.43) · [源码 ZIP](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.56.0-zh-CN.rc.43.zip)

**本地变化与验证范围**

- 修正“用户参数 → 调整”和“模型拟合 → 变量树”把用户参数名当作内置术语翻译的问题。在 Ubuntu 24.04 AMD64 中，原版与修订版均显示用户输入的 `Design / Length` 和 `Wing / Span`，数值分别为 10.000 和 21.500。内置参数的显示翻译保持原有规则。
- 本轮分批核对了 Ubuntu 的机翼坐标轴和边框开关、旋翼另存重开与两种文件选择器。常规及退化几何集合下拉框中的四个同名用户集合均保持原文。用户参数与集合名称的修正只影响画面显示，未改变模型数据、参数 ID、脚本或文件格式。
- 修复 Windows 10 交互终端中文帮助的乱码。修订后向 Windows 交互控制台直接写入 Unicode，文件和管道保持 UTF-8，不改变终端代码页、选项或退出状态。
- 集合选择器按内置集合的位置和原名显示“全部”“已显示”“未显示”“无”，保留同名用户集合。几何树中的默认 PodGeom 统一显示为“吊舱几何体”，模型名称和结果字段仍保留原值。
- 两版在同一 Windows 10 环境打开同一旋翼样例，均提示丢弃 6 项未使用的默认 FEA 属性并回到命令提示符。该共同现象只适用于此入口。直接从原始解压目录无参启动，两侧都未见可操作窗口或明确错误提示，仍待确认。
- Ubuntu 24.04 AMD64 增量构建通过，6 项命令行用例、词典和工程术语检查通过。帮助重定向内容不变。组合几何的两个默认选择显示“已显示”和“无”，同一吊舱生成的 CSV 与原版相同。Windows 修订包在原来的 PowerShell 窗口中已能正确显示中文帮助。管道输出也通过 UTF-8 检查。
- 结果查看器补译了 CompGeom 的 29 条内置字段说明。模型拟合的目标点列表按 U、W 各自的约束显示“固定”或“自由”，与对应按钮一致。字段名、数据类型、用户命名、计算结果、文件格式和脚本接口保持不变，无新增运行依赖。
- 更正 VSPAERO 参考值区的“平均弦长”、设计变量文件的“加载”、CFD 远场位置的“手动”和机身蒙皮左右约束的“设定”。其他位置的载荷和几何集合仍按原义显示。
- 在 Ubuntu 24.04 AMD64 用同一吊舱对照原版、rc.42 与本地增量版。组合几何 CSV 一致，检查了 29 条说明、138 个目标点的总数及 U、W 两种约束组合的可见行。没有运行拟合求解。
- 参数说明的回归检查现覆盖吊舱对象、长度参数和内置说明原文三个条件，防止误译用户说明。
- 五平台预发布计划已按实际公开的 rc.42 校正基线。每版独立核对标签和附件，试编不占用公开号。旧测试包、标签和链接保持不变。
- 来自同一汉化源码 [`7590678`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/7590678c7ad3888547e41ef911e319db4b352bd3) 的五份原生 ZIP 均已核对版本、摘要、安装入口、123 份示例文件和其中五份整机模型。五个独立 Python 环境均通过安装、依赖检查、普通和图形模块导入，以及普通 API 的吊舱另存重开。Ubuntu AMD64 同机原版与汉化版的参数读数、组合几何 CSV 和 TXT 均一致。
- 在下述 Windows 10 兼容环境中，原版与汉化版均能添加吊舱、把长度改为 12.5、另存、新建并重开。两版用同一份模型运行组合几何，均有 1 个部件、1 个网格、272 个三角形，CSV 和 TXT 分别逐字节相同。“帮助 → 关于简体中文汉化”显示上游版本、汉化版本和仓库地址。
- 本次复用经过核对的原生程序和资源，只同步随包发布文档。rc.42 的公开附件保持原样。

**下载与校验**

| 平台 | 预发布 ZIP | 可选 Python API |
|---|---|---|
| Windows x64 | `OpenVSP-3.56.0-zh-CN.rc.43-win64-Python3.11.zip` | 3.11 x64 |
| Ubuntu 24.04 AMD64 | `OpenVSP-3.56.0-zh-CN.rc.43-Ubuntu-24.04_amd64.zip` | 3.12 |
| Ubuntu 24.04 ARM64 | `OpenVSP-3.56.0-zh-CN.rc.43-Ubuntu-24.04_arm64-Python3.12.zip` | 3.12 |
| macOS 15 Apple Silicon | `OpenVSP-3.56.0-zh-CN.rc.43-macos-15-ARM64-Python3.11.zip` | 3.11 ARM64 |
| macOS 15 Intel | `OpenVSP-3.56.0-zh-CN.rc.43-macos-15-intel-X64-Python3.11.zip` | 3.11 x64 |

下载对应平台的 ZIP 及同版 [`SHA256SUMS.txt`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.56.0-zh-CN.rc.43/SHA256SUMS.txt)。单包用 Windows PowerShell 的 `Get-FileHash -Algorithm SHA256 <文件名>`、Ubuntu 的 `sha256sum <文件名>` 或 macOS 的 `shasum -a 256 <文件名>`，逐字核对同名行。仅当五包和清单在同一目录时才直接运行 `sha256sum -c SHA256SUMS.txt`。不得混用上一版清单。

**依赖与安装**

- 保持完整解压目录，使用与处理器匹配的包。Windows 从根目录启动 `vsp.exe`，在 PowerShell 用 `.\vsp.exe -help` 查看用法。若 Windows 提示缺少 MSVC 运行库，请从 Microsoft 安装 Visual C++ x64 可再发行组件。
- Ubuntu 需图形桌面、OpenGL 和中文字体（如 `fonts-noto-cjk`）。macOS 使用对应架构的包，保留随附依赖和许可目录。macOS 构建仅作本机临时签名，未经 Developer ID 签名或公证。如系统阻止运行，保留系统保护并记录提示。两平台均在包根目录执行 `./vsp -help` 或 `./vsp`。
- GUI 可独立使用。可选 Python API 需要表中匹配的解释器。创建并激活独立虚拟环境，进入包内的 `python/`，执行 `python -m pip install -r requirements.txt`，随包要求 NumPy 1.26.4。下方示例的 Python 3.12 命令适用于 Ubuntu。
- 先打开 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3`，另存到可写目录再重开。五份整机模型的作者、许可及校验值见 `Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`。使用工程副本进行测试。

**已知问题与未验范围**

- 早期 Linux 汉化额外崩溃仍独立阻塞完整验收和正式发布。公开 rc.42 与同版原版在相同环境下补测原序最后三项，均为 3/3。此短序列无法证明连续 232 项时的异常已经排除。
- Ubuntu 上两版结果列表均会截断较长字段名。原版和汉化版同条件出现的链接提示、相交计算、Capsule、VSPAERO、DLB/TRI 及显示限制见下方首次记录。每项只判定对应汉化回归。
- Windows 10 原始解压目录的无参启动待确认。加入同一套 Mesa 26.3.2 的两个独立测试副本完成了窗口操作。该运行库仅用于兼容环境对照，未加入分发包。两版在默认窗口大小下均出现底部版本栏裁切，完整版本可在标题栏查看。
- Windows 的 Python 安装环境为 Windows Server 2022。除 Ubuntu AMD64 外，其余四个平台的 Python 安装结论仅覆盖候选包。旧测试包和早期单项成绩按各自来源保留。

## 3.56.0-zh-CN.rc.42

2026-12-20 · Ubuntu 24.04 AMD64 · 测试预发布

本版为 [reliable-ly0411/OpenVSP-zh-CN](https://github.com/reliable-ly0411/OpenVSP-zh-CN) 维护者基于官方 3.56.0 制作的非官方修改版（Modification）。变更包括显示翻译、XML 特殊字符文本写入、离线帮助、示例和打包调整。原作者、版权与 [NOSA 1.3](LICENSE) 保持不变。

[对应标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/tree/3.56.0-zh-CN.rc.42) · [源码 ZIP](https://github.com/reliable-ly0411/OpenVSP-zh-CN/archive/refs/tags/3.56.0-zh-CN.rc.42.zip) · [预发布与校验清单](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.42)

**版本与本地变化**

- 公开序列接续本族 rc.41。上游软件及 Python API 版本仍为 3.56.0。
- 参数链接的内置属性根集合显示“属性”。补译辅助几何提示、起落架收放状态和 CompGeom 结果说明。铰链方向类型保留 VECTOR3D 标识。用户自定名称和结果标识保持原样。
- 吊舱“常规”和参数信息页的内置属性集合显示“属性”，参数树的固定分组显示“参数”。长度说明显示“吊舱长度”，参数名 `Length` 和组名 `Design` 保持原样。
- “窗口”菜单直接列出“显示坐标轴”“显示边框”，勾选表示相应元素可见。补译“矢量截图...”和机翼、螺旋桨“常规”页的“颜色：”。
- Linux x86_64 增量编译后，使用同版原版、同一虚拟显示配置及相同机翼和旋翼示例对照。四种开关组合和恢复初始状态的勾选与画面一致，矢量截图窗口能正常打开，两页颜色标签已显示中文。三项显示与词典回归通过。
- 参数链接的选择器补译“容器”“组”“参数”，约束显示“下限”“上限”。转向架的 `Pitch` 译为“纵向轮距”，铰链限位的 `Set` 译为“取值”。复核了三个页面的标签。铰链原版对照来自同版本留存截图，未测试限位动作。参数 ID、用户命名、通用“集合”和螺旋桨“桨距”的译法不变。
- 修正 Python 环境模板的空版本号，按构建解释器生成主次版本。八个声明 NumPy 依赖的子包及 Conda 运行配方统一约束为 `>=1.26.4,<2`。macOS 的 Python 模块清单纳入随附库和许可文件，仍待原生安装验证。
- 本版 Ubuntu AMD64 二进制包为 `OpenVSP-3.56.0-zh-CN.rc.42-Ubuntu-24.04_amd64.zip`。解压目录与去掉 .zip 后的文件名一致。旧版附件及链接保持不变。
- 发布说明按版本列出适用的启动方式、界面变化和未验范围，源码链接指向对应提交。
- 本地和原生包校验按五份整机模型的文件名及 SHA-256 检查，保留上游示例、运行资源及 Python 示例原有路径。历史包按各自源码核对。
- 3.56.0 的五平台发布工具现按 rc.41 的精确提交和本族最新版本核查历史，两个 macOS 目标均为 15。发布说明按本族的五份模型和上游 3.56.0 原文生成。离线用例验证了平台矩阵、文件名、来源、校验清单与旧版兼容性。

**本轮验证范围**

- Ubuntu 24.04 x86_64 上以相同的 3.56.0 示例和操作核对界面。补验了参数链接属性树、起落架、辅助几何和铰链方向类型。CompGeom 结果说明已做词典检查，当前 GUI 中的数据行仍待复核。
- 前序内部构建对照过五份整机的可见画面，每份都与同环境原版一致。内部试编以提交和 SHA-256 区分，不作为公开发布记录。
- Windows 10 虚拟机中用同一份机翼示例启动早期原版和汉化版。两次桌面截图均未见模型窗口或明确报错。启动结果待确认，打开、另存和重开尚未验证。这两份旧包不含本轮全部修改。

**已知问题与未验范围**

- 发布 rc.42 时，该修订与已发布 rc.41 的共同祖先是官方 3.56.0，当时尚未继承 rc.41 的提交历史。Windows 中文路径及专业页面等历史改动仍待核对。Linux 汉化候选额外崩溃仍是未解决的验收阻塞。此次仅例外提供 Ubuntu 24.04 AMD64 测试包，未完成同一候选五平台原包验收。
- 已知上游问题及共同显示限制见下方首次对照记录。共同项仅通过对应的汉化回归，原始成绩保留在各自构建下。

<a id="3560-早期构建记录仅供追溯"></a>

**3.56.0 早期构建记录（仅供追溯）**

**本地变化**

- 以官方标签重新接入显示层。区分旋翼挥舞与襟翼，补充端盖、轮胎接地方式、翼段驱动参数及属性表头等译文。截图文件名沿用原始页签名。
- 保持 OpenVSP API、脚本、参数 ID、用户名称及文件格式。修正含 `&` 的模型名称保存重读问题。Windows 界面按上游顺序引入标准库和翻译声明，避免 MSVC 的 `byte` 名称冲突。
- 早期构建按源码提交和 SHA-256 区分。其内嵌试编号不代表已发布的汉化版本。
- 35 页离线帮助中有 30 页为中文（含目录）。Wing、Propeller、XSecCurves、Auxiliary、Custom 仍为英文。补齐[上游 3.56.0 说明全文](docs/upstream-release-notes/3.56.0.md)及[来源索引](docs/upstream-release-notes/README.md)，更新本候选的安装路径、模型清单和验收范围。

**验证范围**

下表对应的首份 NumPy 1.26.4 本地包的 SHA-256 为 `b6efe5b921a00f9f04989a2b096642563be823bd99fc3178596f1f24b99f622b`（100,478,275 字节）。同名早期构建使用不同的 Python 依赖。

| 对象 | 已核对的结果 |
|---|---|
| 早期 Linux 对照构建 | 原版与汉化版的 C++ 和 AngelScript 各 19/19，汉化回归 14/14。各生成 237 对 PNG/EPS，截图清单一致。10 组脚本对照中原版通过 9 组，汉化版早期包通过 10 组。原版重读时丢失 `Wing&Body_1`。 |
| Linux Python 分批记录 | 每版各有 1,753 项记录。原版通过 1,744 项，汉化版通过 1,743 项。两版各有 4 项失败、3 项跳过、2 项预期失败。汉化版另有 1 次崩溃。下方单项补测不改写首次结果。 |
| 早期 Linux x86_64 候选包 | 比对基准为汉化提交 `580051c78a6e27b29da71dc177423762eef52893`。核对了程序、运行资源、文档、123 个示例目录文件及本机动态依赖。全新 Python 3.12 虚拟环境按包内依赖安装后，两个扩展均报告 NumPy 1.26.4 和 OpenVSP 3.56.0。 |
| 早期 GUI 抽查 | Ubuntu 24.04、X11 虚拟显示、1920 × 1200。核对主窗口、几何体树、七个主菜单、首选项、机翼、螺旋桨、矢量截图及汉化“关于”。默认选择器已打开、另存并重开机翼和旋翼示例，系统原生选择器已完成机翼示例往返。 |
| 尚未完成 | 早期构建的成绩仅属对应构建。此次未完成五平台同一候选的原包验收，不据 Linux 抽查推断 Windows、macOS、ARM64、原生 Wayland 或其他缩放设置的 GUI 表现。 |

**已知问题**

- **已修正的界面问题**　窗口菜单曾多出一级子菜单，开关含义不清晰，矢量截图和颜色标签曾有漏译。修正后的 Linux 界面对照见上方记录。额外崩溃仍单独列为未解决的验收阻塞。
- **已知上游问题，相关项通过汉化回归**　默认参数链接中对同一组件点击“全部链接”，两版均提示组件相同。相交立方体两种排列均得到约 0.25，测试期望 0.3125。读取几何树时均找不到 Capsule。VSPAERO 反对称操纵面测试均得到 ΔCMxtot 0.010186，参考值为 0.010860。两版 `dba_test` 的 DLB、TRI 参考值均不匹配。原始失败仍按实际结果记录。
- **两版共同的显示限制，相关项通过汉化回归**　默认文件选择器和状态栏仅显示长路径的一部分。机翼“平面形”页的展长和面积数值框会裁掉左侧数字。在本机中文环境下，两版原生文件对话框的按钮仍显示 `Open`、`Save`、`Cancel`。这些现象未见汉化版加重。
- **环境与选项**　两版在补齐随附的 Cone 资源、提供逗号小数语言环境、启用可选整网格测试后，对应单项均通过。macOS 专用检查在 Linux 上跳过。

## 3.56.0-zh-CN.rc.41

[OpenVSP 3.56.0 简体中文版（RC 41）](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.41)
于 2026-11-29（UTC）公开，源码提交为 [`1bdee8d61`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/1bdee8d612f790f82fe41f8326fad1f79b3856ef)。
这是本族首次公开预发布。五个 ZIP 覆盖 Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 15 Apple Silicon 和 Intel。
当时保留官方 Python 依赖，含五份 CC0 整机模型及 Windows 中文 STL 路径修复。请按该版随包说明安装。
rc.42 从同一官方标签重新移植，rc.43 继承 rc.42。两者均未继承 rc.41 的 Git 提交历史，各版的验证范围以各自记录为准。

[rc.41 当时的完整变更记录及早期内部试编说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/1bdee8d612f790f82fe41f8326fad1f79b3856ef/README_zh-CN.md#3560-zh-cnrc41)保留在原提交中。未公开的试编记录仅供追溯。

## 已公开 rc.42 测试包的安装与使用

<a id="ubuntu-2404-x86_64"></a>

**Ubuntu 24.04 x86_64**

本次二进制包只用于 Ubuntu 24.04 x86_64。解压前确认有中文字体（`fonts-noto-cjk`）、`unzip` 和可用的图形会话。
将本次预发布 ZIP 和同一页面的 `SHA256SUMS.txt` 放在独立空目录中。确认下列 ZIP 的校验结果为成功后再解压。
此清单只对应本次 Ubuntu AMD64 二进制包。旧版清单和其他构建的清单不能混用。

```bash
pkg=OpenVSP-3.56.0-zh-CN.rc.42-Ubuntu-24.04_amd64
sha256sum -c SHA256SUMS.txt
```

```bash
unzip "$pkg.zip"
cd "$pkg"
./vsp -help
./vsp
```

保留完整目录。用“文件 → 打开”选择 `Official_Examples/vspaero_ex/Swept_Wing_API/TR1208.vsp3`
或 `Official_Examples/vspaero_ex/Isolated_Rotor/prop.vsp3`。用“文件 → 另存为”写入新文件，重开核对模型。
视图未显示完整模型时，按 `f` 使模型适合当前视图。

**界面语言**　此版本没有程序内语言切换入口。在 `zh_CN.UTF-8` 和 `en_US.UTF-8` 下原版主菜单均为英文，汉化版均为中文。
需要英文界面时请单独启动同版本原版。“文件 → 首选项 → 文件选择器”仅在“OpenVSP 默认”和“系统原生”之间切换。
“帮助 → 关于简体中文汉化...”可查看软件版本、汉化版本与仓库地址。

<a id="可选的-python-api"></a>

**可选的 Python API**

仅运行 GUI 可跳过此步。使用 Python 3.12 及其 `venv` 模块，在可写的解压根目录执行下列命令。
`requirements.txt` 包含相对路径，安装前须进入 `python/`。两次导入分别在独立进程中执行。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
cd python
python -m pip install -r requirements.txt
python -c 'import numpy; from openvsp import _vsp; print(numpy.__version__, _vsp.GetVSPVersion())'
python -c 'import numpy; from openvsp import _vsp_g; print(numpy.__version__, _vsp_g.GetVSPVersion())'
```

两次预期均为 `1.26.4 OpenVSP 3.56.0`。随包依赖锁定 NumPy 1.26.4，相关子包限制为 `<2`。
修订后的 `python/environment.yml` 已生成 `python=3.12` 和 `numpy=1.26.4`。尚未实测 Conda 安装。

**3.56.0 RC 42 随包示例与文档**

`Official_Examples/` 包含 116 个上游文件、5 份 VSP Airshow 整机模型和 2 份说明。
上游示例也按原相对路径安装在程序目录，供脚本和模型查找资源。中文索引为 `Official_Examples/README_zh-CN.md`。
附加模型的来源记录标注为 CC0，作者、原始链接和逐文件哈希见
`Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`（源码中位于 `examples/Complete_Aircraft/`）。
本候选未收录旧包中的 F/A-18C、Joby S4 和 Kitty Hawk Heaviside，详见[第三方内容说明](THIRD_PARTY_NOTICES.md)。

## 3.56.0 历史构建说明

构建前请在独立 Python 环境中运行 `python -m pip install numpy==1.26.4`。随包 requirements 锁定同一版本，子包限制 NumPy 主版本小于 2。

完整依赖和通用构建说明以根目录 [`README.md`](README.md) 中保留的官方英文文档为准。
本汉化版使用 CMake 两阶段构建，并关闭不随 ZIP 分发的 Python API 文档生成；Python API
扩展仍参与构建。以下示例用于本地构建，本地构建生成的 ZIP 请另行计算校验值。
Ubuntu 示例使用系统 libxml2、GLM 和 GLEW 的开发包，CMINPACK 使用内置静态库。

<a id="ubuntu-2404"></a>

**Ubuntu 24.04**

```bash
cmake -S Libraries -B buildlibs -DCMAKE_BUILD_TYPE=Release \
  -DVSP_USE_SYSTEM_LIBXML2=ON -DVSP_USE_SYSTEM_GLM=ON -DVSP_USE_SYSTEM_GLEW=ON
cmake --build buildlibs --parallel 2
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release \
  -DVSP_CPACK_GEN=ZIP -DVSP_NO_PYDOC=ON \
  -DVSP_LIBRARY_PATH="$PWD/buildlibs"
cmake --build build --target package --parallel 2
```

<a id="windowsvisual-studio-2022-x64构建示例"></a>

**Windows（Visual Studio 2022 x64，构建示例）**

```powershell
cmake -S Libraries -B buildlibs -A x64 -DCMAKE_BUILD_TYPE=Release
cmake --build buildlibs --config Release --parallel 2
cmake -S src -B build -A x64 -DCMAKE_BUILD_TYPE=Release `
  -DVSP_NO_PYDOC=ON "-DVSP_LIBRARY_PATH=$PWD\buildlibs"
cmake --build build --target package --config Release --parallel 2
```

## 历史下载与验收（五个版本族的 rc.2）

以下发布状态核对于 **2026-10-20**；`main`、开发分支和公开 Release 分别追踪，不能把
分支上的文档或测试结果当成某个已下载包的验收结果。

五个版本族的 rc.2 均已公开为预发布，采用各自已核验的原始构建包，没有重新构建。
25 个公开 ZIP 与 5 份清单已在发布后完整下载并逐个校验。Linux x86_64 有限 GUI 验收
使用 Debian 13 云桌面运行 Ubuntu 24.04 构建包；Windows、macOS、ARM64 GUI 仍未作同范围验收。

下表仅记录当时的发布情况。Latest 为动态链接，选择历史包时请核对标签。

| 使用目的 | 下载入口 | 已知范围 |
|---|---|---|
| 需要保留既有稳定发布线 | [Latest：3.53.0 历史稳定版](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/latest) | 当时 Latest 指向 `3.53.0-Codex-AI-zh-CN`，未包含新 rc 的全部修复。其历史清单、资源布局和 Python 依赖限制仍适用，不能据 Latest 标记推导新门禁已通过。 |
| 需要新修复并接受预发布性质 | [3.55.0-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.2) | 五个平台均完成原生包检查；Linux AMD64 主界面、机翼页和名称/路径有有限 GUI 抽查。仍为预发布，其他平台 GUI 未作同范围验收。 |
| 需要旧软件版本的新本地化修复 | [3.54.0 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.2)、[3.53.0 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-zh-CN.rc.2)、[3.51.3 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.3-zh-CN.rc.2)、[3.51.2 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.2-zh-CN.rc.2) | 各族分别构建、核验和发布；不要在不同标签之间混用 ZIP 与校验清单。 |

其他修订请在[发布列表](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases)按精确标签查阅。以下历史报告只适用于对应构建。
[五版本族验收报告](docs/five-family-rc2-acceptance-20261020.md)列出精确源码、25 个原生包、
清单哈希和 GUI 边界；[逐页汉化状态](docs/localization-status.md)列出尚未目视验收的页面。

## 历史安装示例（3.55.0-zh-CN.rc.2）

以下示例针对 **3.55.0-zh-CN.rc.2**，不是旧 auto 包。先从同一个 Release 下载所需 ZIP
和 `SHA256SUMS.txt`；同一软件版本不同 rc 的 ZIP 名可能相同，建议每个标签使用独立目录。

| 系统/架构 | 3.55.0 rc.2 的实际 ZIP 文件名 |
|---|---|
| Ubuntu 24.04 AMD64 | `OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip` |
| Ubuntu 24.04 ARM64 | `OpenVSP-3.55.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip` |
| Windows x64 | `OpenVSP-3.55.0-win64-Python3.11-zh-CN.zip` |
| macOS 14 ARM64 | `OpenVSP-3.55.0-macos-14-ARM64-Python3.11-zh-CN.zip` |
| macOS 15 Intel | `OpenVSP-3.55.0-macos-15-intel-X64-Python3.11-zh-CN.zip` |

<a id="校验后解压"></a>

**校验后解压**

下载全部五个 ZIP 时，在该目录执行 `sha256sum -c SHA256SUMS.txt`，五行都必须为 `OK`。
只下载一个包时，计算该文件的 SHA-256，与清单中**同名的一行**逐字比对；不能把缺失
其他四个文件的报错当成已验全部平台。macOS 可用 `shasum -a 256 文件名.zip`，Windows
可用 `Get-FileHash 文件名.zip -Algorithm SHA256`。校验失败则停止解压使用，重新核对标签
和下载完整性。

旧 `3.55.0-Codex-AI-zh-CN-auto.5240ef210f41` 与部分历史 Release 的清单保留旧名且可能
不覆盖后来补包。旧文件没有被本轮修复或替换；具体例外、逐包比对方法和新 rc 替代关系见
[清单与路径扫描说明](docs/release-verification-policy.md)。不要对旧清单宣称五包完整校验通过。

<a id="ubuntu"></a>

**Ubuntu**

```bash
sudo apt-get install fonts-noto-cjk
sha256sum OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip
# 与同一 rc.2 的 SHA256SUMS.txt 中该文件一行比对一致后继续
unzip OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip
cd OpenVSP-3.55.0-Linux
./vsp
```

ARM64 使用上表对应 ZIP。3.51.2/3.51.3 的 Linux 新 rc 包应使用随包 `./vsp-zh-CN`
中文启动器，并安装 `fontconfig`、`fonts-noto-cjk`；直接运行旧族 `vsp` 可能缺中文字形。
图形构建采用 FLTK X11 后端，Wayland 会话需要 XWayland。包未意外依赖系统
`libcminpack.so`；其他运行库仍须满足对应平台的依赖要求。

<a id="windows"></a>

**Windows**

校验后完整解压 Windows ZIP，运行 `OpenVSP-3.55.0-win64` 中的 `vsp.exe`，不要只拷贝
单个可执行文件。Python API 目标为 Python 3.11；需要使用 API 时按随包 requirements
在新建虚拟环境安装，NumPy 为 1.26.4，未声明 NumPy 2 兼容。

<a id="macos"></a>

**macOS**

选择 CPU 架构对应的 ZIP，校验后解压，在 `OpenVSP-3.55.0-MacOS` 中运行 `./vsp`。
这批包是终端可执行文件布局。ARM64 的所查 Mach-O 最低要求最大值为 14.0、实测主机
14.8.9；Intel 为 15.0、实测主机 15.7.9，不据此推断更低系统兼容性。
包仅使用 ad-hoc 签名，未做 Developer ID 签名或 notarization；不保证 Gatekeeper
直接接受。macOS 包已有公开下载和原生运行检查，但尚无同范围实际 GUI 操作验收。

## 2026-10-20 rc.2 验收与发布

- 追加[五族 rc.2 原包验收记录](docs/five-family-rc2-acceptance-20261020.md)：25 个 ZIP 与原始清单重新校验一致；五族原始 Linux AMD64 包均完成主界面、机翼、名称和特殊字符文件名的 GUI 保存重开有限验收，保留 51 张实际窗口截图及合成模型。3.55.0 原证据恢复与其余四族新操作分别标记；Windows、macOS、ARM64 GUI 未作同范围验收。五族均已公开预发布，30 个公开文件的独立完整下载哈希全部一致；历史标签、附件和 Latest 未变。

## 3.56.0-zh-CN.dev.ca4958f2cf98

- 合并官方 OpenVSP 3.56.0 源码：`5240ef210f41` → `ca4958f2cf98`。
  [上游变更](https://github.com/OpenVSP/OpenVSP/compare/5240ef210f41c5d6aeed0ba7687f6fab0ca0cafb...ca4958f2cf98d5e787a2a3fa37efb497e4903902)；
  上游来源：main；开发快照，未核验上游正式发布状态。
  保留现有汉化，新增界面可能仍含英文；仅轻量源代码验证，不构建安装包或自动公开 Release。

- 解决 9 个帮助文件与 `src/vsp/common.cpp` 的上游合并冲突。保留新增截图参数的解析、
  目录创建及错误检查，为 `-snap`、`-snapgeom`、`-snapdir`、`-snapscale` 补充中文帮助与诊断。
- 修复 `-snap` 同一批次中中文标签转成相同 ASCII 文件名后覆盖前一页的问题。保留首个
  上游文件名，后续冲突追加编号，同时检测 Windows 大小写差异及已有编号；PNG/EPS
  共用同一名称，写入失败仍保留占位。不同批次仍沿用上游替换旧截图的行为。
  15 项专项回归编译真实命名代码及写入方法，使用最小图像/窗口替身与标记文件验证
  文件和清单；旧方法在相同用例中复现覆盖。这些源码测试不是原生 GUI 截图实测。
- 按上游新版重译堆叠几何预设，保留 17 种预设及新的截面顺序/发动机表示说明。中文帮助
  增加返回目录及英文锚点兼容；目录完整列出新增组件文档，并明确其中 29 篇暂为英文。
- 中文 HTML 仅从显式列出的 6 篇已本地化 Markdown 生成；新增英文帮助沿用上游 Pandoc
  HTML，保留公式、图像及内容。生成器检查、全局跨页锚点和命令行解析加入回归测试。
- 补充 45 个新增界面精确词条，覆盖旋翼桨叶运动、网格选项及矢量截图；PDF/SVG 保持格式名。
  将旋翼挥舞与襟翼分开翻译，保留全部参数 ID、工程符号与用户文件名。新预设确认框和
  矢量导出错误提示接入显示翻译，文件名仍作为原始数据拼接。
- 2026-11-05 源码验证：377 项 Python 回归、58 项旧版打包维护回归、13 项本地化 CTest
  全部通过且无跳过；帮助生成器自测、6 篇中文 HTML 重建一致性、35 页本地链接/资源与
  精确版本身份守卫通过。29 篇英文 Markdown 及其 HTML 与上游逐字节一致。
- 该源码快照未运行完整 OpenVSP 原生构建、GUI 或安装包验收；不据源码检查宣称可发布。
  原有 5 个版本族分支、历史标签和 Release 均不受本分支修改。

- 每日同步上游 main 开发快照，策略 push 仅做轻量检查；手动源码同步与原生构建/晋级独立。
  版本标签不证明正式发布，未验证发布适配器前自动原生构建及发布保持关闭；不回放历史。
  候选按精确双源和完整树去重，复用后仍跑轻量验证；保留可信维护策略及五版本族隔离。
- 发布正文生成器增加 rc.3 的三处动态名称修复说明；保留 rc.1/rc.2 旧正文生成行为和完整上游原文。

## 3.55.0-zh-CN.rc.3

2026-10-20 · Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 14 Apple Silicon 和 macOS 15 Intel · **五平台预发布**

本版基于官方 [OpenVSP_3.55.0](https://github.com/OpenVSP/OpenVSP/commit/5240ef210f41c5d6aeed0ba7687f6fab0ca0cafb)，接续本族 [rc.1](#3550-zh-cnrc1) 和 [rc.2](#3550-zh-cnrc2)。
[官方版本说明全文](docs/upstream-release-notes/3.55.0.md) · [标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/c3792211f02f0d25620b3ca72ab1a8c8ef60da89) · [预发布与下载](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.3) · [SHA256SUMS.txt](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/download/3.55.0-zh-CN.rc.3/SHA256SUMS.txt)

**本地变化**

寄生阻力主表中的几何体名称、逐项附加阻力的条目名称和用户参数“调整”（Adjust）页的分组名称按原文显示。例如自定义的 `Wing` 不再显示为“机翼”。这三处只调整显示入口，固定标题仍由公共控件翻译，模型数据、参数 ID 和接口保持不变。

**下载与校验**

2026-11-11 的发布说明已勘误。[标签中的说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/c3792211f02f0d25620b3ca72ab1a8c8ef60da89/README_zh-CN.md#3550-zh-cnrc3)保留构建时的候选状态和 rc.2 下载入口。请从上方 rc.3 预发布页下载，并用同一标签的清单校验。两版同名 ZIP 请分目录保存。

**安装、兼容性与限制**

Linux 使用 Python 3.12，Windows 和 macOS 使用 Python 3.11，随包依赖为 NumPy 1.26.4。此版保留八份整机示例，其中三份社区模型标注 CC BY-SA，具体许可版本尚未核实。再分发前请查阅[本版第三方内容说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/c3792211f02f0d25620b3ca72ab1a8c8ef60da89/THIRD_PARTY_NOTICES.md)。

**验证范围**

五个平台均完成原生构建及命令行、模型读写、分析、Python 导入、依赖和校验检查。Ubuntu AMD64 原包另经人工抽查主窗口、机翼页、模型名称和路径。Ubuntu ARM64、Windows 及两种 macOS 均未作同范围界面验收。

**发布前独立候选记录**

以下保留发布前的源码和独立候选检查记录。当时的“五平台验收尚未完成”只描述该次检查。

- 修复寄生阻力组件表将用户几何体名称误当界面文字翻译的问题，保留原有展开标记、
  上游名称处理及模型数据；固定列标题仍正常汉化。
- 修复寄生阻力附加阻力条目名称在汇总表被翻译的问题，名称与原文编辑器保持一致。
- 修复用户参数 Adjust 页将自定义分组名（如 `Wing`）翻译为中文的问题；预定义分组和
  其他固定分隔标题继续汉化，不修改参数名、描述或持久化值。
- 新增实际 `GroupLayout` 按钮/分隔框方法的轻量 C++ 回归及调用点源码契约，覆盖中文、
  英文词典碰撞、空白、特殊字符和静态标签。测试使用记录标签的控件替身，不代替原生 GUI。
- 本次源码检查与轻量回归通过；3.55.0 Linux AMD64 的独立 `vsp` 原生候选已完成三处名称
  显示、固定中文标题和合成模型保存的实际 GUI 抽查。六张截图、模型读回和二进制来源见
  [本族回归记录](docs/opaque-layout-label-regression-20261020.md)，同时保留原始包复现证据。
  此候选不是发布包，未构建 VSPAERO、Python/API 包装层及帮助资源；五平台验收尚未完成。
  已发布 rc.2 包未改动，不将有限的本地候选验证称为新包验收。

## 3.55.0-zh-CN.rc.2

[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/85a1a1a2029d0ab35e1a5f685a117061fe89aa21) · [预发布与下载](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.2) · [当次验收记录](docs/five-family-rc2-acceptance-20261020.md)

- 新增 [发布与分支规范](docs/RELEASING.zh-CN.md) 及 AGENTS 入口，明确五族开发线、SemVer、官方风格包名、完整上游说明和原包验收顺序。

2026-10-20 已公开为预发布。本节描述相对本族已发布 rc.1 的变化；原包字节与原始构建一致。

- 新构建将 `THIRD_PARTY_NOTICES.md` 和 `docs/` 一并随包安装，安装/原生验包均按对应
  源码字节核对；旧源标签没有新增通知时沿用原校验范围。全部示例继续保留，包括许可版本
  待核实的三份社区模型。已完成离线打包与正反例测试；实际新包以对应发布验收为准。
  发布守卫同时核对当前汉化版本标识、该标签更新说明和关于窗口版本，防止旧标识混入新 rc。
- 补齐打开、另存为、运行脚本、导入、导出和专业分析中的文件选择窗口标题；标题与
  过滤器分开处理，扩展名、过滤规则和文件路径保持原样。
- 参数窗口和属性浏览器只翻译固定标题前缀，用户参数名、属性附着对象名称及可编辑的
  用户参数描述保持原样；内置固定参数描述仍按已有规则显示。
- 分割与缝合导出失败提示使用中文固定格式模板，错误详情及目标路径按原内容插入。
- 完成 [Issue #19](https://github.com/reliable-ly0411/OpenVSP-zh-CN/issues/19) 所列七项的源码上下文审校：保持公式名 Covert；统一“退化几何”及相关显示；材料类型采用“横观各向同性”；机翼 Plan 页签改为“平面形”；仅对根梢/首尾端盖使用“平头端盖 / 圆头端盖”，保留轮胎和翼型前后缘的各自含义；To FEM 按实际输出栏译为“FEM 单位值”。Activity Factor 撤掉“活度因子”，因尚无可核实中文定名来源而有意保留英文。逐项依据、决定与局限见 [术语审校报告](docs/issue-19-engineering-terminology-review.md)。
- 术语与显示修改不改变算法、枚举、参数/API、公式、单位、文件格式和用户原始数据，
  不增加运行依赖。补充版本选择、精确包名、校验步骤、逐页状态及第三方许可说明；
  保留全部八个整机示例，三份 CC BY-SA 模型的具体许可版本仍未确认。
- 本族整合候选已实测：11/11 轻量 CTest 通过（该次未启用 XML 专项）；927 条译表案例及 256 条保护项通过；
  9 项显示调用链源码契约通过；8 项工程术语控件源码契约通过。
  `check_localization_release.py --expected-tag 3.55.0-zh-CN.rc.2` 验证本族版本与说明一致。
  上述结果包括真实 C++ 翻译函数、名称/路径/格式/过滤器边界及源码检查；不代表完整
  OpenVSP 全功能或全部新增界面的 GUI 目视验收。后续五平台原包与有限 Linux GUI 的独立
  结果已补入[rc.2 原包验收报告](docs/five-family-rc2-acceptance-20261020.md)；
  rc.1 的既有验收记录没有转作 rc.2 通过证明。

<a id="共同维护流程与文档"></a>

**共同维护流程与文档**

- 仓库级 Release immutability 当前关闭；已锁定的 3.55.0 rc.1 保持锁定。新预发布按实际
  平台状态记录，不再把 `immutable=true` 当作验收条件；标签保护及原包一致性门禁保持。
- 发布正文生成器保存五个官方标签的完整 CHANGELOG 版本章节及来源、许可、字节哈希，
  自动补充本族变化、五平台精确下载名、校验步骤和已知边界；缺失或改写上游原文时停止。
  公开说明明确区分官方 `.deb` 与本仓便携 ZIP，以及实际 macOS ARM64 系统目标。
  原包构建不受正文修订影响，晋级仍要求原始构建、哈希绑定 GUI 验收和远程逐字节复核。
- 新构建将 `THIRD_PARTY_NOTICES.md` 和 `docs/` 一并随包安装，安装/原生验包均按对应
  源码字节核对；旧源标签没有新增通知时沿用原校验范围。全部示例继续保留，包括许可版本
  待核实的三份社区模型。已完成离线打包与正反例测试；实际新包以对应发布验收为准。
  发布守卫同时核对当前汉化版本标识、该标签更新说明和关于窗口版本，防止旧标识混入新 rc。
- 2026-10-20：补齐旧构建只读权限及所有外部 action 的提交固定；上游维护工具与合并代码
  隔离、令牌仅临时用于独立推送。新增默认关闭的去重失败 Issue 和仅已合入候选回收开关，
  新增 GUI 字符串审阅清单，源码干净检查覆盖未跟踪文件，案例索引改用当前基线链接。
  负向回归覆盖策略冲突、错误状态、未合入/近期/有 PR 候选、并发 ref 更新及意外源码文件。
- 2026-10-20：明确 Latest 与新 rc 的选择、五平台包名及运行边界，新增逐页汉化状态、
  历史校验清单/路径扫描例外与第三方许可说明。仅整理文档，不把历史包重新标记为已修复。

## 3.55.0-zh-CN.rc.1

[标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/55a89b4d73223951a5d9cb692bcef7b050641fb3) · [预发布与下载](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.1)

2026-10-19 已公开。五族共 25 个原生包、5 份清单和 30 项公开资产的核验结果，以及
Linux AMD64 有限 GUI 操作范围，见[五版本族 rc.1 验收报告](docs/five-family-rc1-acceptance-20261019.md)。
该报告对应 rc.1 当时的源码和原包。后续 [rc.2](#3550-zh-cnrc2) 与 [rc.3](#3550-zh-cnrc3) 分别保留各自的验收范围。

## 历史维护记录（rc.1 发布前）

以下为开发阶段原记录，其中“待验证”“未完成”等描述保留当时状态；不应用于推断
rc.1 最终验收，也不代表旧 auto 包后来获得全部新修复。最终结论以上述报告为准。

<details>
<summary>展开历史构建、诊断与维护记录</summary>

- 2026-10-19：五版本族 `zh-CN.rc.1` 已从各自开发分支完成预发布。精确源码、原生构建、
  原包 GUI 验收、全部公开下载校验与已知边界见
  [五版本族 rc.1 技术验收报告](docs/five-family-rc1-acceptance-20261019.md)。
  以下开发阶段记录保留当时的验证范围；本轮最终状态以上述报告为准。

- Windows 同目录含真实中文 STL 时，VSPAERO 清理通配符文件可能在转为系统代码页时
  抛出异常；文件匹配现对目录输入及文件名使用 UTF-8，保留原匹配规则及原生删除路径。
  原生诊断 run 39300736539 已通过 CRT 路径探针、中文模型和三类 STL，功能脚本在
  CompGeom 后退出，尚未生成求解器输入；其完整生产门禁未执行，不能算整体验收通过。
  该调用链与 MSVC 转换实现吻合，新增直接编译固定原版及修正版匹配函数的微型回归，
  要求 Windows 实测原版异常、修正版只匹配目标 tag 且不改变中文 STL；Windows 重跑待完成。
  诊断补丁扩为三个源码文件，继续绑定精确 SHA-256。另仅保留限量白名单合成 STL、CSV
  及求解历史的原字节与哈希，检测到机器路径即拒绝保存，不改写字节或冒充原始证据。
  本地 C++ 微型探针、167 项离线回归及现有 Linux 包的功能/API/独立 CLI 证据链已过；
  从所保存原字节重新验证三角形、CompGeom 与升力结果成功，不代表新的 Windows 包通过。

- Windows CRT 诊断即使进程异常退出或输出无效 JSON，也保存具体测试项、退出码、真实
  限长输出和后续测试结果，再以失败退出；C++ 异常另记录阶段、类别与错误码，不视为通过。
  UTF-8 文件打开兼容 MSVC 转换错误的 `std::system_error` 类型，非法 UTF-8 必须返回空
  指针与 `EILSEQ`。首轮诊断未保留失败测试项，不能据此确认其具体原因；修正依据为
  [Microsoft STL 转换错误处理](https://github.com/microsoft/STL/blob/vs-2022-17.14/stl/inc/chrono#L46-L51)。
  本地离线回归与 Linux 独立探针已验证，Windows 原生重跑仍待完成。

- 功能脚本成功而落盘验证失败时，CI 的标记与输出长度现从实际捕获输出计算，
  不再用拼接的 PASS 标记代替；仍只报告固定错误类别，不公开进程输出中的值。
  定向诊断的源码补丁固定为 LF 字节，避免 Windows 自动换行转换改变校验哈希。

- 新增独立 Windows 2022 路径诊断：仅固定 3.55.0 原源码包与最小 STL 修补包作对照，
  记录合成测试文件的精确目录项、UTF-8/UTF-16 字节、ACP/OEM、真实进程输出及错误码；
  本机目录会替换为占位符。只有原包的代码页错名证据成立、修补包中文 STL/多实体 STL、
  中文子目录、14 个模型名称、CompGeom/VSPAERO API 与 CLI 全部通过才算诊断成功。
  修补源码仅在诊断机器生成临时子提交，再执行完整生产门禁，包括全新 Python venv、
  隐私检查与最终 ZIP 校验；该临时提交和 ZIP 不上传、不发布，不改变冻结源码和现有
  五平台发布门禁，也不代表五平台验收通过。

- Windows 单实体与多实体 STL 导出通过 UTF-8 路径转换后调用宽字符文件接口，
  避免中文文件名被系统 ANSI 代码页解释；其他平台仍使用原文件接口，模型 XML
  读写仍由原 libxml2 处理。保留空格、百分号和中文精确文件名验收；原生验证待完成。

- 第二轮 3.55.0、3.54.0 的 macOS 14 ARM64 原生作业已完成 requirements 安装和
  `pip check`，随后在全新 venv 的导入路径判定停止。现对实际模块文件及 venv 根目录
  严格解析符号链接后再核对包含关系，避免同一临时目录的不同路径别名被误拒绝；实际
  越界、缺失目标及指向外部的符号链接仍失败。真实临时目录回归已复现旧判定的别名误报，
  但原作业未输出模块路径，尚不能确认其是否由 `/var` 与 `/private/var` 别名引起。
  此修复仅限验收工具，仍待原生重跑，不能视为 macOS 或 GUI 已通过；证据边界见
  [路径检查说明](docs/native-prerelease-verification.md#fresh-venv-path-containment)。
- 第二轮五版本族的 Windows 原生作业均在编译前安装依赖时停止：Chocolatey 查询
  Pandoc 的 V2 feed 返回 HTTP 499，SWIG 4.4.1 已安装。Windows 构建现在只安装必需的
  SWIG，保留安装失败检测、关闭 Python 文档生成和不可用的 Pandoc 路径配置；五族帮助
  CMake 均使用已有的中文 HTML，随包帮助与源码字节核对及全部原生验收门禁保持不变。
  此修复只移除未使用依赖，离线回归不代表 Windows 编译、原包或 GUI 已通过。
- 预发布晋级核对同一次原生构建的全部作业尝试：只重跑失败平台后，保留其他平台原有成功
  记录，同时要求每个必需作业的最新尝试成功；不能用旧成功掩盖较新的失败或取消。原包、
  源码、清单及 GUI 审阅哈希约束不变，所选作业编号和尝试次数仅记录在 CI。
- 新五平台 rc 的公开 ZIP 名称采用官方命名格式并在扩展名前加 `-zh-CN`，明确保留实际
  系统、架构和 Python ABI。例如 Windows 为 `OpenVSP-3.55.0-win64-Python3.11-zh-CN.zip`，
  Mac ARM 为 `OpenVSP-3.55.0-macos-14-ARM64-Python3.11-zh-CN.zip`，Intel Mac 为
  `OpenVSP-3.55.0-macos-15-intel-X64-Python3.11-zh-CN.zip`。Ubuntu AMD64 与 ARM64 分别为
  `OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip` 和
  `OpenVSP-3.55.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip`。
  本轮仍为 ZIP，Mac ARM 仍以 macOS 14 为目标；Ubuntu ARM64 是本项目自建目标。
  与官方当前预编译包的系统、格式差异及来源见[技术映射](docs/native-prerelease-verification.md#public-archive-name-mapping)。
  旧标签、旧附件、历史补包名称和旧记录不变；新流程不兼容旧 Windows/Mac 名称。
  离线回归覆盖五版本族共 25 个精确名称及清单、报告、GUI 哈希绑定，不代表原生构建或 GUI 已通过。

- 原生门禁补齐实际 STL 导出、CompGeom、VSPAERO API 求解及独立单 CPU CLI 求解，不再仅以命令行帮助和
  模型读写代表功能验收。固定工作流脚本检查用户名称和 API 错误；Python 独立核对实际中文
  STL 文件名、非空合法三角形及有限坐标、两个正有限面积、非空有限升力历史和末值非零。
  直接 CLI 在另一个新目录只复制三项输入，单独检查退出码和新 history，旧 API 结果不能代替。
  非零退出、超时、缺任一通过标记、任何失败标记或输出缺失均停止。仅旧 3.55 Linux 基线
  已实际跑通此新增脚本及包装器；新候选、其他版本及平台仍须各自实跑，不宣称气动数值精度。
- 首轮原生构建在模型边界脚本返回非零时缺少有效诊断；新验收包装器保留退出码、
  通过/失败标记、编译行列及固定错误类别（含六种白名单模型边界原因），仅上传不含原始输出或路径的 CI 诊断。
  非零退出、超时或缺少通过标记仍失败，不放宽实际模型边界验收。
- 模型边界门禁纠正含斜杠名称的预期：上游 `SetName` 默认先移除 `/`，验证其实际接受值
  `Wing  Fuselage: Export_100%` 保存重开不变；不修改官方命名规则，其他 13 项名称继续精确核对。
- 共享 API 基线脚本改为来自固定工作流源码，修复旧版本族缺少该脚本导致的验收中断；
  族边界与资源检查仍使用精确版本源码中的脚本，任何必需脚本缺失仍失败。
- 本轮 macOS 原生构建统一使用 LLVM 16；安装前要求对应系统/CPU 的官方瓶装包，安装后
  核对瓶装收据及实际 C/C++ 编译器版本、架构和哈希，技术证据仅存 CI。macOS 14 目标不变，
  依赖最低系统版本仍须通过检查；离线回归不替代实际原生验证。runner 退役安排见技术文档。
- 原生边界验收增加独立 Python 磁盘交叉检查，核对实际中文文件名和保存的 14 个实际接受名称，防止同一错误代码页写读造成假通过；新增只读/乱码文件名/XML/名称改写回归。此为验收覆盖增强，不预先断言任何平台存在该故障。

- 新增精确源码/新 SemVer rc 标签的五平台原生构建与独立原产物晋级流程；公开前绑定
  原 run、完整 manifest、实际 Linux GUI 目视包哈希，并下载全部资产校验，不重编译替换。
- 历史发布及标签不再由旧维护流程写入；上游巡检仍自动识别新官方版本并创建候选，
  开发快照单独标记，保留修复→开发→预发布完整历史。实际目标构建和 GUI 状态以证据为准。
- 历史补包工作流的 PR 事件只跑离线回归，矩阵规划与原生构建均要求手动触发；
  保留 pilot、legacy-linux、all 三种手动范围及只读发布权限，避免 PR 意外启动重复重构建。
- macOS 非系统动态库闭包放入 Python 模块内，保留相对链接、去调试符号后 ad-hoc 签名
  及许可证，避免 pip 安装移动扩展后丢失依赖。Linux 原生架构检查同时覆盖 AMD64/ARM64。


- Mac 第二轮验证确认残留的是 runner 路径，单独移除调试符号未解决。源码核查发现
  内置 libxml2 默认把其 CI 安装前缀编入 XML/SGML catalog 查找常量；补充构建现在仅
  为采用 CMake 的该 ExternalProject（3.53.0 及后续三线）设置标准 /etc 查找目录，
  并检查实际生成配置；旧两线 autotools 不套用此配置，待其自身实际扫描，不修改历史源码
  或二进制字节。完整包路径扫描仍为硬门槛，修复效果等待实际构建证实。
- 若路径扫描仍失败，只上传无原始匹配值的诊断 JSON：匹配类别/次数、Mach-O 区段及
  符号类别计数、构建参数是否启用。被拒二进制不上传，原始路径和命令输出不进入诊断。

- Linux ARM64 候选包验证后，可在 Xvfb 中载入已验证的两几何体模型并截取主界面与
  几何体树，截图仅存 Actions 独立证据附件。此步骤非阻断，截图须实际目视判读；
  失败或未判读不算 GUI 验收，不替代真实桌面及机翼页面检查，不写入发布包。

- 原生补充构建先导在 macOS ARM64 完成编译、动态库与运行冒烟后，严格路径扫描
  在 vspscript 上触发路径/凭据扫描，候选包未上传。针对可能残留的调试映射路径，
  Mac 打包新增签名前移除调试符号（保留运行时导出），并区分不回显敏感值的失败类别；
  仍执行原有扫描和全部运行检查，不放宽门槛。根因及修复效果待新一轮 Actions 证实。

- 新增独立的历史版本原生补充构建：先验证 3.53.0 的 macOS 14 ARM64、macOS 15
  Intel 与 Ubuntu 24.04 ARM64，再扩展到固定提交的五条历史发布线。PR 只跑先导三项，
  手动全量运行需提供同一构建工具版本的成功先导运行 ID；最多三个平台任务并发。
- 仅输出 Actions 候选 ZIP 与逐包验证报告，无 Release 写权限；不移动原标签、不改
  原软件版本、不替换已有附件或 SHA256SUMS.txt。正式补发另行审阅后，在 Release
  正文追加新附件的 SHA-256 与验证限制。包名使用 OpenVSP、真实目标平台和 zh-CN。
- macOS 使用 Python 3.11，Ubuntu 使用发行版 Python 3.12；不扩展 Python 版本矩阵。
  Mac 包递归收集非系统动态库并改为包内相对路径，记录每个 Mach-O 的架构与最低系统
  版本并汇总其中最高值；若超过所命名平台或实际测试主机则失败，不承诺支持低于该值
  的系统。非系统 framework 暂不自动打包，遇到时停止。Linux 逐个核对 ARM64 ELF、
  RPATH 和发行版运行依赖，保留内置静态 CMINPACK。
  不宣称支持 macOS 11，也不宣称经过 Developer ID 签名、公证或 Gatekeeper 验收。
- 构建后检查中文帮助、模型冒烟、_vsp 与 _vsp_g 在独立进程中的导入及软件版本，
  记录实际解释器 SOABI；案例、HTML、帮助图片等源资源逐字节一致性、
  ZIP 完整性与路径/凭据扫描。3.51.2/3.51.3 没有后续新增的 C++ 翻译测试套件，使用
  独立跨版本模型及验包检查；3.51.2 包内补入其原历史提交中的 AGENTS.md。全线强制
  使用源码内预生成 HTML，防止旧帮助构建改写已审核文件。当前仅做脚本静态及单元测试；
  实际三平台编译、依赖闭包、
  字体与 GUI 验收以对应运行和人工复核为准，不能把候选产物视为已发布成品。

- 统一后续发布附件名为 `OpenVSP-<版本>-win64-zh-CN.zip` 和
  `OpenVSP-<版本>-Ubuntu-24.04_amd64-zh-CN.zip`，保留真实 ZIP 格式；标签、程序版本和包内内容不变。
  下载链接与 SHA-256 清单使用相同名称；草稿恢复兼容旧名与新名并校验原始包字节。
  本次仅验证发布脚本单元测试，不代表重新完成双平台构建或 GUI 验收。


</details>

## 3.55.0-Codex-AI-zh-CN-auto.5240ef210f41

- 自动同步官方 OpenVSP 3.55.0：`db6c6fe8f4ec` → `5240ef210f41`。
  [上游变更](https://github.com/OpenVSP/OpenVSP/compare/db6c6fe8f4eca27d7517f4ae0b2078abdd3fd927...5240ef210f41c5d6aeed0ba7687f6fab0ca0cafb)；
  保留现有汉化，新增界面可能仍含英文；双平台验证以本次 Actions 结果为准，GUI 未人工验收。

- 修复上游同步回归测试的临时 Git 仓库清理竞争：普通仓库和模拟远端裸仓库的自动维护
  同步完成后再清理，避免后台进程继续写入 `pack` 目录导致偶发失败；保留并发更新拒绝
  覆盖的断言，并让该测试文件的修改触发自动同步验证。本地 21 项 Python 回归和
  20 次并发推送专项重复验证通过，双平台构建与打包结果以对应 Actions 为准。

- 发布维护：`Finalize Verified Release Draft` 可收尾因取消/重试遗留的未公开预发布草稿。
  必须提供原标签提交、成功的双平台构建、实际桌面验收包 SHA-256 及验证说明；先备份草稿
  和附件 30 天，仅快进未公开标签，重新下载核对全部附件后才允许公开。已公开 Release
  始终拒绝修改，稳定版 Latest 不变。

## 3.54.0-zh-CN.rc.1

[五平台预发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.1) · [标签源码](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/6215cd8d1513cb0fffd062b1b75b1073e1379b4b) · [原版中文说明](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/6215cd8d1513cb0fffd062b1b75b1073e1379b4b/README_zh-CN.md#3540-zh-cnrc1) · [当次验收记录](docs/five-family-rc1-acceptance-20261019.md)

本次发布的五个 ZIP 分别适用于 Ubuntu 24.04 AMD64 和 ARM64、Windows x64、macOS 14 Apple Silicon 与 macOS 15 Intel。原包及同批清单均已下载核对。下方名称含 `-r1` 和 `-auto.` 的旧版另有独立记录。

## 3.54.0-Codex-AI-zh-CN-r1

- 补译 3.54.0 几何体浏览器的 Clone（克隆）按钮、克隆名称后缀窗口和克隆参数页；
  删除/剪切原始几何体时的克隆处置对话框也使用中文，保留原有操作语义。
  首轮 Linux GUI 抽查后补齐该页的 Joint（关节）和 Rng（范围）控件。
- 仅修改显示文本，保留用户名称、默认 `_Clone` 后缀、模型参数 ID、API 及保存格式；
  回归检查覆盖中文按钮、计数格式占位符和名称边界。
- 自动与手动发布共用六段式说明和标题生成器，正确区分版本、rN 修订和自动预发布；
  手动发布可从精确提交创建新标签，并在资产下载校验后保留草稿供双平台桌面验收。
- 本地已通过 17 项 Python 回归及 C++ 翻译边界检查；新增克隆模型冒烟覆盖默认与中文
  自定义后缀、原始几何体关联和保存重开。
- 本修订继续作为预发布，不替换已有标签/附件或 3.53.0 的稳定版 Latest。双平台构建、
  CLI、模型与打包检查以本标签对应的 Actions 为准，实际 GUI 抽查结果记录在 Release 页。


## 3.54.0-Codex-AI-zh-CN-auto.db6c6fe8f4ec

- 发布任务按 Git 的 Windows 检出规则复核 Windows 包，兼容文本文件 CRLF；`.vsp3`
  和二进制仍按 Git 属性逐字节校验。已用实际 Windows 构建包复核，并通过 4 项回归测试。

- 补齐自动同步后的 Releases 发布环节：双平台构建通过并同步主分支后，以预发布方式
  公开 Linux/Windows ZIP、SHA-256 和本节更新说明；没有新上游提交时也会补发缺失版本。
- 本地同步/发布回归共 10 项、自动版本守卫与 actionlint 检查通过；远端编译、打包与
  下载校验以本标签对应的 Actions 记录为准。
- 预发布标签与官方基线固定绑定，发布资产先上传草稿、下载校验后再公开；不替换已有
  标签或资产，不将自动构建标成已通过 GUI 人工验收的稳定版。

- 首次同步 3.54.0 时人工解决几何体名称显示冲突，保留中文显示及上游克隆自动名称的
  编辑限制。新上游功能尚未逐页补译，自动构建不作为 GUI 验收结论。
- 自动同步逻辑已通过 5 项真实 Git 集成测试及 actionlint 校验，覆盖双父历史、工作流策略
  保留、重复运行、代码冲突停止和主分支并发更新保护。

- 自动同步官方 OpenVSP 3.54.0：`fbf9afc31d3b` → `db6c6fe8f4ec`。
  [上游变更](https://github.com/OpenVSP/OpenVSP/compare/fbf9afc31d3bf337a75253e403423cb8c8dd86dc...db6c6fe8f4eca27d7517f4ae0b2078abdd3fd927)；
  保留现有汉化，新增界面可能仍含英文；双平台验证以本次 Actions 结果为准，GUI 未人工验收。

- 上游检查改为自动合并、双平台构建通过后同步主分支，沿用每周一计划并支持手动运行。
  同步与构建在同一工作流内衔接，保留 Git 历史、已有标签和构建失败时的候选分支。
- 自动同步只更新当前版本字段并追加上游差异链接，历史发布记录保留；构建产物从 Actions
  下载，正式 Release 使用原有不可变标签流程。

- 修正 README 首页遗漏的当前基线版本号为 3.53.0；发布工作流改用不绑定版本的标签格式
  提示，检查脚本按源码版本生成标签示例。
- 发布守卫新增 README 首页、中文说明与维护规则的当前版本一致性检查；本地检查及
  旧版本文案拒绝验证通过。历史版本记录保留原版本号。

## 3.53.0-Codex-AI-zh-CN

- 修复 Linux 中文字体方框：界面显式使用 Noto CJK 字体，运行前安装 `fonts-noto-cjk`。
  图标初始化延后到 GUI 路径，带图标的发布包也可在无 DISPLAY 环境输出中文帮助。

- 汉化基线迁移到官方 `OpenVSP_3.53.0`，固定提交
  `fbf9afc31d3bf337a75253e403423cb8c8dd86dc`；保留旧汉化与新上游的双父继承关系。
- 补译独立蒙皮脊线、曲线角度基准、切向量/曲率向量、机翼过渡向量、机身转堆叠几何体、
  FitModel 撤销/距离排序及其列表表头，补齐绕过通用控件的确认框、子页与参数说明显示。
- 沿用显示时翻译；API、内部参数 ID、模型数据及用户输入名称不作翻译。中文帮助从源文档
  重新生成，默认使用随源码审核的 HTML，避免本机构建工具改写源文件。
- 包含上游 3.52.x 的 FitModel/导入改进、ID 重映射、质量惯量、FEA、CompGeom 和 VSPAERO
  修复。3.53.0 调整蒙皮算法，旧模型曲面可能有微小变化；不同脊线约束可能生成周向六阶
  曲面，需按项目精度要求复核分析和下游导出，不承诺与 3.51.3 数值逐位一致。
- 跟随新版 STEPCode 0.8.1、libxml2 2.15.4、GLEW 2.3.1 与 Code-Eli 更新，支持 CMake 4，
  采用 FindPython3。Linux 发布仍选用 Ubuntu 系统 libxml2/GLEW；Windows 使用内置库。
  保留 FLTK X11、静态 CMINPACK 和 Windows UTF-8 编译配置。
- 发布流程增加 PR 双平台构建、翻译边界回归、模型保存重开/机身转换冒烟测试和完整案例
  打包校验。已有 Release 一律拒绝覆盖；新版先上传为草稿、下载校验 SHA-256 后公开。
- 已完成：静态冲突处理、本地化发布守卫、独立翻译回归测试；新脊线列表仅翻译默认名称，
  自定义脊线名按原文显示。
- Linux 功能验证：模型冒烟测试通过，包含中文名称保持、机身转换、脊线和保存重开；
  上游 6 组相关 Python 回归共 89 项通过（机身转换、蒙皮往返、ID 重映射、Stack 首截面、
  截面复制与身份保持）。
- Linux 本地验收：GCC 13 Release 编译/ZIP 打包、无 DISPLAY 中文帮助、动态库检查、
  126 个案例文件与六页中文帮助的逐字节打包校验通过。实际 GUI 已抽查主菜单、几何体树、
  关于窗口、机翼平面/过渡、机身蒙皮/脊线、机身转换确认框和 FitModel 排序/撤销入口。
  另补齐抽查发现的机翼、蒙皮和拟合页面混合英文标签。
- Windows 自动编译、CLI、模型冒烟及打包结论以本标签的 GitHub Actions 和 Release 记录为准；
  Windows GUI 未人工验收。Linux GUI 仅完成上述显示抽查，不代表全部求解器、CFD/FEA、
  VSPAERO 或 FitModel 优化流程均已通过功能验收。

## 3.51.3-Codex-AI-zh-CN-r2

- 将五份重复说明合并为三份：`README.md` 保留官方英文说明和汉化入口，本文统一用户说明
  与版本变化，`AGENTS.md` 统一维护架构和强制规则。
- “关于 Codex AI 汉化”窗口增加运行时 OpenVSP 版本、当前汉化版本及汉化仓库地址，并
  保留原软件版权与汉化归属声明。
- 发布守卫、打包清单和 Release 更新说明提取已改为使用本文，避免依赖已合并删除的文档。
- 验证：本地化发布守卫、三份说明的本地链接、Actions YAML、GCC 13 Release 编译与 ZIP
  打包、中文命令行、动态库依赖、压缩包完整性与随包说明均已通过；关于信息已编译并嵌入
  实际二进制。

## 3.51.3-Codex-AI-zh-CN

- 汉化层迁移到官方 OpenVSP 3.51.3，继承官方提交
  `51bdec01d9a50fa4bdbc960b0def21dcd6330f72` 及其完整 Git 历史。
- 清理旧仓库导入造成的 7,454 项纯文件权限差异，只保留汉化、帮助、图标、案例、构建和
  发布自动化所必需的修改。
- 重新生成与 3.51.3 Markdown 源一致的六个中文离线帮助页和帮助首页。
- 上游同步改为生成同时继承上一汉化提交和新官方提交的审查提交。
- 发布构建跳过不随 ZIP 分发的 Python API 开发文档；Python API 扩展保持不变。
- 修正四处中文确认对话框的 FLTK 格式字符串调用，避免 `%` 被误解释。
- 验证：发布守卫、Git 父系与差异审计、工作流 YAML、Ubuntu 24.04 Release 构建及中文
  命令行输出。

## 3.51.2-Codex-AI-zh-CN-r7

- 修复 Ubuntu 包错误依赖系统 `libcminpack.so.1`，改用仓库内置静态 CMINPACK。
- Linux 发布新增未解析动态库及意外 `libcminpack.so` 依赖守卫。
- 发布流程强制读取目标标签的更新说明，并随 Linux/Windows ZIP 发布 SHA-256。
- 新增仓库级 Agent 规则，要求后续修改和发布同步维护更新说明。
- 验证：本地发布守卫、工作流语法、静态 CMINPACK 配置和 GitHub 托管双平台构建。



GUI evidence uses a fresh fixed `/tmp/openvsp-ui-evidence` model directory because OpenVSP expands the model path in its status bar. Earlier Actions-only screenshots exposed the public runner workspace path in pixels and must not be republished. Screenshots remain subject to manual visual review.


<a id="旧版-linux-运行验证"></a>

**旧版 Linux 运行验证**

3.51.2/3.51.3 在处理命令行参数前初始化 X11 图标。无显示的帮助检查只有在退出码为 1 且完整输出匹配 FLTK 显示不可用错误时，才在 Xvfb 下重试；重试仍须退出 0 并输出中文用法，其他错误保持失败。

PR 自动检查仅覆盖固定的两项 legacy-linux 目标，不代表现代 Mac 回归。手动流程默认三平台 pilot；all 模式继续要求成功且工具一致的 pilot。已发布标签和附件保持不变。

旧版 3.51.2/3.51.3 Ubuntu ARM 包附带 `vsp-zh-CN` 中文 GUI 启动器及应用专用 Fontconfig 配置。请安装 `fontconfig`、`fonts-noto-cjk` 后使用该启动器；直接运行原 `vsp` 仍可能显示中文方框。启动器仅设置自身进程的字体配置，包含系统字体目录与缓存，不修改系统/用户设置或历史二进制。包内说明和验收报告列出补充文件的 SHA-256/权限；GUI 截图通过同一包内启动器生成，字形仍需实际目视审核。
