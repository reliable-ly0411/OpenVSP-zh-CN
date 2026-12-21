# OpenVSP 3.57.1 简体中文版

> 非官方简体中文本地化，保留 OpenVSP 原作者、版权和 [NOSA 1.3](LICENSE) 许可。第三方库、字体和整机模型的来源见[第三方说明](THIRD_PARTY_NOTICES.md)。

- 当前软件版本：OpenVSP 3.57.1
- 当前汉化版本：`3.57.1-zh-CN.rc.2`（待验，尚未发布） · [上一预发布 rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.1)
- 官方基线为 [OpenVSP_3.57.1](https://github.com/OpenVSP/OpenVSP/tree/OpenVSP_3.57.1)，提交 [db456f703b28991c9fe269a393a297ef12c030aa](https://github.com/OpenVSP/OpenVSP/commit/db456f703b28991c9fe269a393a297ef12c030aa)。
- [汉化仓库](https://github.com/reliable-ly0411/OpenVSP-zh-CN) · [上游 3.57.1 版本说明全文](docs/upstream-release-notes/3.57.1.md) · [官方下载记录](https://openvsp.org/download_old.php)

## 3.57.1-zh-CN.rc.2

Windows x64、Ubuntu 24.04 AMD64 和 ARM64、macOS 15 Apple Silicon 和 Intel · **未发布候选，完整验收尚未通过**

本版由 reliable-ly0411/OpenVSP-zh-CN 维护者基于官方 OpenVSP 3.57.1 和[本族 rc.1](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/c10979bed3199af6c06f55f6e0cdc1f76935ec73) 修改（Modification）。上游软件版本、Python API、参数 ID 和文件格式保持不变。请在工程副本上测试。

**本地变化与验证范围**

- 平面切片（Slice）结果查看器补译 14 条内置字段说明，曲线列表和“选择结果”窗口使用同一份摘要，分别标明 X、Y 变量并显示中文运行范围。变量名、工况名和用户别名保留原文。
- Ubuntu 24.04 AMD64 上，同版原版与本地增量版 `8b07946` 使用 TR1208 机翼、X 轴和自动边界进行一次切片。“全部”和“最新”两种选择下，10 个点、坐标轴和图例的绘图区分别与原版一致。别名 `Wing` 保持原样。
- 本版补译组合几何（CompGeom）的 29 条内置字段说明、拟合目标的 U/W 约束和 CFD 远场位置，统一默认吊舱名称，保留用户参数原名。沿用 rc.1 中对平均弦长、设计变量加载、蒙皮约束和内置集合的处理。
- Windows 交互终端的中文帮助、重定向的 UTF-8 输出和五平台打包工具适配均待本版实测。

**下载与校验**

| 平台 | 计划提供的 ZIP | 可选 Python API |
|---|---|---|
| Windows x64 | `OpenVSP-3.57.1-zh-CN.rc.2-win64-Python3.11.zip` | 3.11 x64 |
| Ubuntu 24.04 AMD64 | `OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_amd64.zip` | 3.12 |
| Ubuntu 24.04 ARM64 | `OpenVSP-3.57.1-zh-CN.rc.2-Ubuntu-24.04_arm64-Python3.12.zip` | 3.12 |
| macOS 15 Apple Silicon | `OpenVSP-3.57.1-zh-CN.rc.2-macos-15-ARM64-Python3.11.zip` | 3.11 ARM64 |
| macOS 15 Intel | `OpenVSP-3.57.1-zh-CN.rc.2-macos-15-intel-X64-Python3.11.zip` | 3.11 x64 |

发布后请下载对应平台的 ZIP 和同版 `SHA256SUMS.txt`。在 PowerShell 用 `Get-FileHash -Algorithm SHA256 <文件名>`，Ubuntu 用 `sha256sum <文件名>`，macOS 用 `shasum -a 256 <文件名>`。将结果与清单中同名文件的摘要逐字核对，一致后再解压。五包齐全时可在 Ubuntu 用 `sha256sum -c SHA256SUMS.txt` 一次核对全部文件。

**依赖与安装**

- 完整解压并保留目录结构。Windows 在根目录运行 `vsp.exe`，在 PowerShell 用 `.\vsp.exe -help` 查看用法。若系统提示缺少 MSVC 运行库，请安装 Microsoft Visual C++ x64 可再发行组件。
- Ubuntu 需要图形桌面、OpenGL 和中文字体。macOS 请按处理器选择包，保留随附依赖和许可目录。签名与公证状态待核实，如系统阻止启动，请保留系统保护并记录提示。两平台均可在根目录运行 `./vsp -help` 或 `./vsp`。
- GUI 可独立使用。可选 Python API 使用上表所列架构和解释器，依赖 NumPy 1.26.4。下方提供 Ubuntu 示例和模型打开步骤。

**已知问题与未验范围**

- Ubuntu 同版原版与 rc.1 在上述切片操作中均提示合并一个开放网格，均为 1 个部件、1 个网格和 4,424 个三角形。此项通过汉化回归，记为上游共同提示。rc.1 中曲线摘要和字段说明的漏译已在本地增量版复核。
- 切片仅抽查单次运行，尚未覆盖多次运行筛选、矩阵模式和跨工况组合。下方 rc.1 记录及本地增量对照各自限于实测程序，五平台候选原包仍待验收。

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

### Ubuntu 24.04 AMD64 示例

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

本地 CPack 的目录名以 `Linux-x86_64` 结尾，公开包以 `Ubuntu-24.04_amd64` 结尾。本地构建的哈希取决于工具链及构建配置，请单独记录校验值。
