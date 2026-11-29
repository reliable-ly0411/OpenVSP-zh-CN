# OpenVSP 简体中文版

> **非官方简体中文本地化。** OpenVSP 原软件、算法及英文源码的版权和作者归属不变，
> 仍属于 NASA/OpenVSP 原作者与贡献者，并遵循 NOSA 1.3。
> 随包第三方库与社区模型另按各自许可处理，见 [第三方内容说明](THIRD_PARTY_NOTICES.md)。

- 当前软件版本：OpenVSP 3.57.1
- 汉化仓库：<https://github.com/reliable-ly0411/OpenVSP-zh-CN>
- 官方上游：<https://github.com/OpenVSP/OpenVSP>
- 官方网站：<https://openvsp.org/>

## 当前发布索引（2026-11-29 核对）

本分支跟进 [OpenVSP 官方 3.57.1](https://openvsp.org/download.php) 的源码；3.57.1 汉化包尚未发布。
上一版 3.56.0 RC41 已公开，提供五个原生包和校验清单。各版测试范围以对应发布说明为准。

| 软件版本族 | 最新公开汉化预发布 |
|---|---|
| 3.56.0 | [3.56.0-zh-CN.rc.41](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.41) |
| 3.55.0 | [3.55.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.3) |
| 3.54.0 | [3.54.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.3) |
| 3.53.0 | [3.53.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-zh-CN.rc.3) |
| 3.51.3 | [3.51.3-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.3-zh-CN.rc.3) |
| 3.51.2 | [3.51.2-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.2-zh-CN.rc.3) |

以上均为预发布，各含五个平台 ZIP 和同页校验清单。
历史稳定 Latest 仍为 `3.53.0-Codex-AI-zh-CN`。每个下载目录只使用同一标签的 ZIP 与
`SHA256SUMS.txt`，不要跨修订混用同名附件。

下文 rc.2 下载示例和验收报告保留为历史记录，不代表最新修订；rc.3 的对应源码、
新增名称显示修复和验证边界请查看上述精确发布链接。旧标签下的 README 属于该版本
不可变源码快照，本次不移动标签、不替换包内文档或既有附件。

## 先选版本（rc.2 历史记录）

以下发布状态核对于 **2026-10-20**；`main`、开发分支和公开 Release 分别追踪，不能把
分支上的文档或测试结果当成某个已下载包的验收结果。

五个版本族的 rc.2 均已公开为预发布，采用各自已核验的原始构建包，没有重新构建。
25 个公开 ZIP 与 5 份清单已在发布后完整下载并逐个校验。Linux x86_64 有限 GUI 验收
使用 Debian 13 云桌面运行 Ubuntu 24.04 构建包；Windows、macOS、ARM64 GUI 仍未作同范围验收。

下列历史下载入口仅保留原验收记录，不用于说明 3.57.1 开发分支的验证状态。

| 使用目的 | 下载入口 | 已知范围 |
|---|---|---|
| 需要保留既有稳定发布线 | [Latest：3.53.0 历史稳定版](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/latest) | Latest 仍指向 `3.53.0-Codex-AI-zh-CN`，未包含新 rc 的全部修复。其历史清单、资源布局和 Python 依赖限制仍适用，不能据 Latest 标记推导新门禁已通过。 |
| 需要新修复并接受预发布性质 | [3.55.0-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.2) | 五个平台均完成原生包检查；Linux AMD64 主界面、机翼页和名称/路径有有限 GUI 抽查。仍为预发布，其他平台 GUI 未作同范围验收。 |
| 需要旧软件版本的新本地化修复 | [3.54.0 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.54.0-zh-CN.rc.2)、[3.53.0 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.53.0-zh-CN.rc.2)、[3.51.3 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.3-zh-CN.rc.2)、[3.51.2 rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.51.2-zh-CN.rc.2) | 各族分别构建、核验和发布；不要在不同标签之间混用 ZIP 与校验清单。 |

选择当前公开预发布请使用上面的发布索引，并查阅对应 Release 的验收范围。下方 rc.2 验收报告仅供历史参考。建议先用模型副本验证自己的工作流。
需要稳定发布策略的用户可保留 Latest，但应先阅读其已知限制。
[五版本族验收报告](docs/five-family-rc2-acceptance-20261020.md)列出精确源码、25 个原生包、
清单哈希和 GUI 边界；[逐页汉化状态](docs/localization-status.md)列出尚未目视验收的页面。

## 上游提交差异

[![领先上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.ahead_by&label=%E9%A2%86%E5%85%88%E4%B8%8A%E6%B8%B8&color=blue&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/upstream-main...main)
[![落后上游提交](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.github.com%2Frepos%2Freliable-ly0411%2FOpenVSP-zh-CN%2Fcompare%2Fupstream-main...main&query=%24.behind_by&label=%E8%90%BD%E5%90%8E%E4%B8%8A%E6%B8%B8&color=orange&cacheSeconds=300)](https://github.com/reliable-ly0411/OpenVSP-zh-CN/compare/main...upstream-main)

以纯上游镜像 `upstream-main` 为基准比较汉化 `main`：**领先**是仅汉化主线拥有的提交数
（含汉化、维护与合并提交），**落后**是仅上游拥有、尚未合入汉化主线的提交数；分叉时
两者可同时大于 0。这是 Git 历史差异，不代表功能数量、汉化完成度或已发布版本；不用于
衡量 `develop/<版本>-zh-CN` 等历史维护线是否应追随最新上游。

[每日维护任务](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/workflows/upstream-watch.yml)
计划于 **03:17 UTC** 更新镜像（Actions 可能延迟，也可从 `main` 手动运行）。镜像精确指向
最近一次成功获取的官方 `OpenVSP/OpenVSP:main` 提交，仅允许快进；每次运行摘要记录
更新前后 SHA、核对时间和比较计数。上游历史重写或镜像分叉时停止，不强推。
此步骤独立于同步候选验证，不推进汉化分支，也不构建或发布安装包。

徽章直接读取 GitHub compare API 的 `ahead_by` / `behind_by`，请求 Shields 缓存 **300 秒**；
实际显示还可能受 GitHub 图片代理缓存影响。汉化 `main` 更新后按缓存刷新，上游变化在
镜像下一次成功同步后才计入；任务失败或停用时可能保留旧镜像，应核对上述运行记录。

## 汉化范围与兼容性

已有主菜单、窗口、标签、按钮、参数页、动态列表、提示信息和中文命令行帮助的本地化工作。
当前 `main` 开发源码包含 29 篇简体中文离线帮助主题和一个中文目录，不代表已有发行包包含本轮更新。
CFD 网格、FEA、VSPAERO、寄生阻力等专业界面有静态标签
回归，但不能据此宣称全部页面、动态文本、第三方控件或布局都已验收。

文件格式、参数 ID、脚本变量、AngelScript/OpenVSP API、物理单位及通用行业缩写保持
原有接口。显示翻译不应改写用户名称；名称往返检查以官方 API 接受后的值为准，例如
上游 `SetGeomName` 本身会移除 `/`。已测模型与平台及尚未完成的检查见上述验收报告。

## 下载与运行

以下示例针对 **3.55.0-zh-CN.rc.2**，不是旧 auto 包。先从同一个 Release 下载所需 ZIP
和 `SHA256SUMS.txt`；同一软件版本不同 rc 的 ZIP 名可能相同，建议每个标签使用独立目录。

| 系统/架构 | 3.55.0 rc.2 的实际 ZIP 文件名 |
|---|---|
| Ubuntu 24.04 AMD64 | `OpenVSP-3.55.0-Ubuntu-24.04_amd64-zh-CN.zip` |
| Ubuntu 24.04 ARM64 | `OpenVSP-3.55.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip` |
| Windows x64 | `OpenVSP-3.55.0-win64-Python3.11-zh-CN.zip` |
| macOS 14 ARM64 | `OpenVSP-3.55.0-macos-14-ARM64-Python3.11-zh-CN.zip` |
| macOS 15 Intel | `OpenVSP-3.55.0-macos-15-intel-X64-Python3.11-zh-CN.zip` |

### 校验后解压

下载全部五个 ZIP 时，在该目录执行 `sha256sum -c SHA256SUMS.txt`，五行都必须为 `OK`。
只下载一个包时，计算该文件的 SHA-256，与清单中**同名的一行**逐字比对；不能把缺失
其他四个文件的报错当成已验全部平台。macOS 可用 `shasum -a 256 文件名.zip`，Windows
可用 `Get-FileHash 文件名.zip -Algorithm SHA256`。校验失败则停止解压使用，重新核对标签
和下载完整性。

旧 `3.55.0-Codex-AI-zh-CN-auto.5240ef210f41` 与部分历史 Release 的清单保留旧名且可能
不覆盖后来补包。旧文件没有被本轮修复或替换；具体例外、逐包比对方法和新 rc 替代关系见
[清单与路径扫描说明](docs/release-verification-policy.md)。不要对旧清单宣称五包完整校验通过。

### Ubuntu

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

### Windows

校验后完整解压 Windows ZIP，运行 `OpenVSP-3.55.0-win64` 中的 `vsp.exe`，不要只拷贝
单个可执行文件。Python API 目标为 Python 3.11；需要使用 API 时按随包 requirements
在新建虚拟环境安装，NumPy 为 1.26.4，未声明 NumPy 2 兼容。

### macOS

选择 CPU 架构对应的 ZIP，校验后解压，在 `OpenVSP-3.55.0-MacOS` 中运行 `./vsp`。
这批包是终端可执行文件布局。ARM64 的所查 Mach-O 最低要求最大值为 14.0、实测主机
14.8.9；Intel 为 15.0、实测主机 15.7.9，不据此推断更低系统兼容性。
包仅使用 ad-hoc 签名，未做 Developer ID 签名或 notarization；不保证 Gatekeeper
直接接受。macOS 包已有公开下载和原生运行检查，但尚无同范围实际 GUI 操作验收。

## 示例与随包文档

官方示例在 `Official_Examples`，脚本、纹理和模型间相对路径保留；其中文索引便于查找。
`Complete_Aircraft` 是额外汇集的整机模型，不表示全部由 OpenVSP 官方创作或适用 NOSA。
包内来源清单位于 `Official_Examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`；
来源、作者、字节哈希和逐文件许可也可查阅以下固定源码记录：
[`examples/Complete_Aircraft/SOURCES_AND_LICENSES.md`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/87905bc6c0ef61ac3991154e7f80ae86fc32b714/examples/Complete_Aircraft/SOURCES_AND_LICENSES.md)。
其中 F/A-18C、Joby S4 和 Kitty Hawk Heaviside 的 CC BY-SA 具体版本尚未确认，不能以
本项目 NOSA 许可或现有包中的文件替代该授权证据。详见[第三方内容说明](THIRD_PARTY_NOTICES.md)。

## 从源码构建

本分支源码标识（不等于当前下载推荐）：

- 当前汉化版本：`3.57.1-zh-CN.candidate.db456f703b28`（开发候选，尚未发布）

完整依赖和通用构建说明以根目录 [`README.md`](README.md) 中保留的官方英文文档为准。
本汉化版使用 CMake 两阶段构建，并关闭不随 ZIP 分发的 Python API 文档生成；Python API
扩展本身不受影响。

Ubuntu 24.04：

```bash
cmake -S Libraries -B buildlibs -DCMAKE_BUILD_TYPE=Release
cmake --build buildlibs --parallel 2
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release \
  -DVSP_CPACK_GEN=ZIP -DVSP_NO_PYDOC=ON \
  -DVSP_LIBRARY_PATH="$PWD/buildlibs"
cmake --build build --target package --parallel 2
```

Windows（Visual Studio 2022 x64）：

```powershell
cmake -S Libraries -B buildlibs -A x64 -DCMAKE_BUILD_TYPE=Release
cmake --build buildlibs --config Release --parallel 2
cmake -S src -B build -A x64 -DCMAKE_BUILD_TYPE=Release `
  -DVSP_NO_PYDOC=ON "-DVSP_LIBRARY_PATH=$PWD\buildlibs"
cmake --build build --target package --config Release --parallel 2
```

## 上游更新与发布

1. `Prepare and validate OpenVSP upstream candidates` 每日北京时间 11:17（03:17 UTC）
   同步上游 `main` 开发快照（GitHub 定时任务可能延迟），保留双父历史并生成独立候选。
   发现真实代码冲突即停止。此阶段只输出候选分支与轻量源代码检查结果，并记录上游
   GUI 目录新增字符串的静态清单（含非界面标识符；不替代动态翻译与目视检查）。
2. 手动同步入口可独立填写上游 tag/commit；空值或 `main` 跟踪开发快照，版本带
   `-zh-CN.dev.<sha>`。版本标签候选带 `-zh-CN.candidate.<sha>`，元数据记为
   `version-tag`，不将标签存在冒称正式发布。日常及手动同步均只运行轻量检查，不构建安装包、
   不自动推进 main 或五条版本族开发线、不发布或替换资产。策略合并只触发轻量检查；
   完成补译及审阅后，通过保留历史的合并进入正确版本族，不能用最新 main 覆盖旧族。
3. 新预发布统一为 `<版本>-zh-CN.rc.<递增序号>`，例如 `3.55.0-zh-CN.rc.1`。
   `Build five-platform localized prerelease` 只需精确 40 位 `source_sha` 与 `new_tag`，
   从该版本族最新已发布修订的后继提交构建 Ubuntu 24.04 AMD64/ARM64、Windows x64、
   macOS 14 ARM64 与 macOS 15 Intel 五个原生平台。Linux Python 3.12，Windows/macOS
   Python 3.11，统一 NumPy 1.26.4。源码必须已有与新标签完全一致的更新说明。
   为维护旧版本族，手动预发布有意允许来自该版本族开发分支，而不要求先合入当前
   3.55.0 的 main；源码仍须继承该族历史发布、通过五平台验收并绑定精确 SHA。
4. 五平台分别验证中文 CLI、模型保存重开、用户名称及路径边界、空目录启动时的自定义
   几何体、动态依赖、包资源、全新 Python venv 安装及哈希。任一平台失败均不进入发布。
   截图只是待目视证据，至少逐族人工检查原始 Linux 包的主界面、机翼页和名称/路径回归。
5. 人工检查后运行 `Promote GUI-reviewed native prerelease`，填写原 `build_run_id`、
   `source_sha`、`new_tag`、原 `SHA256SUMS.txt` 的 SHA-256、目视通过的 Linux ZIP 的
   SHA-256 及真实审阅说明。它下载并校验原 run 的原始产物，不重新编译；创建新草稿、
   逐项下载复核后才公开预发布。其他平台未做的 GUI 验收会明确说明，不推断为已通过。
   这里的轻量门禁是独立手动派发和原包哈希确认，没有配置或声称 Environment 双人审批；
   自动上游作业不能触发晋级。只有有权派发该工作流的维护者能够执行此步骤。

截至 2026-10-20，官方 GitHub Releases API 返回空列表；版本标签和 CHANGELOG 不能单独
充当机器可核验的正式发布事件。本仓没有已验证的官网发布/下载适配器，因此自动原生构建及
自动发布保持关闭，目前不是“上游发布即自动发包”就绪状态。未来如增加正式来源识别，须另行
核验版本族与精确官方提交、下载产物身份、去重及初始化基线；不回放历史、不混入较新每日快照，
且不得绕过原包哈希和人工 GUI 审阅。手动同步、五平台构建、原包晋级保持三个独立入口。
旧 `CMake Build Matrix` 改为 `Manually build CMake matrix (no publication)`，只支持手动
Actions 运行，普通分支 push 不再触发该完整构建矩阵；此入口同样不发布。
Windows Unicode 诊断的 PR 保留独立 CRT 探针，旧基线和补丁包的完整原生构建仅手动运行。

候选按 downstream base SHA、上游 SHA 和来源 ref 去重；可信工具版本已包含于 base SHA。
已有候选必须与本次检查的完整源码树及双父顺序一致才可复用，仍重跑轻量检查，不把旧失败
误报为成功。新来源创建新分支，不强推、不重置持久分支；不符即停止等待审阅。
新的 `automation/upstream-source-*` 候选不纳入旧 run-attempt 分支的自动删除规则。

上游准备使用合并前 main 的可信维护工具副本；只保留显式列出的本仓库流程/维护策略，
产品脚本正常合并。checkout 不保存令牌，检查步骤没有写凭据，只有独立推送步骤临时使用
内置 GITHUB_TOKEN；候选构建始终只读。构建后的源码检查同时覆盖跟踪文件与未忽略的
未跟踪文件，构建输出目录遵循 .gitignore，测试构建放在源码目录之外。

上游运行始终生成只读候选保留报告。以下仓库 Actions variables 默认为空（关闭），只有
值精确为 `true` 才启用对应持续动作：

- `OPENVSP_NOTIFY_UPSTREAM_FAILURES`：准备或验证失败时，创建或更新同一个专用机器人
  Issue，并指派给仓库所有者；后续恢复时更新并关闭。失败信息只包含阶段结果和运行链接。
- `OPENVSP_CLEAN_MERGED_CANDIDATES`：仅删除 `automation/upstream-<run>-<attempt>` 中
  已合入 main、无未关闭 PR、来源运行已结束至少 7 天的候选分支；精确 SHA lease 防止并发
  更新被删除。未合入的候选保留，不删除标签或提交。分支名、恢复 SHA 与结果写入运行摘要
  和保留 90 天的 `candidate-cleanup-record`，对应提交也已包含于 main，可据 SHA 恢复分支。

请在 [Actions 运行列表](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/workflows/upstream-watch.yml)
检查最近一次定时运行；公开仓库连续 60 天无活动时 GitHub 可自动停用定时流程，此时需要
在该工作流页面重新启用。运行期间的失败通知不能替代这项定时状态检查。

新 Release 资产仅保留五个官方风格 ZIP 和完整 `SHA256SUMS.txt`，正文保留对应上游说明全文并补充本地成果与边界；
技术报告、截图及审阅说明放在 CI 或 [`docs/native-prerelease-verification.md`](docs/native-prerelease-verification.md)。
下载到同一目录后可用 `sha256sum -c SHA256SUMS.txt` 校验全部 ZIP，Windows 使用
`Get-FileHash 文件名.zip -Algorithm SHA256` 比对对应清单条目。

旧标签、旧公开资产及旧清单保持原样。草稿恢复仅补缺失资产，已存在的资产必须与原构建
逐字节相同；冲突时保留草稿并停止，改用新 rc 标签。汉化发布标签禁止改指向或删除，
仍允许新建。2026-10-20 核实的仓库设置为：未启用全局 Release immutability；已锁定的
`3.55.0-zh-CN.rc.1` 仍保持锁定，关闭该开关不会把它解锁。标签保护与本仓发布流程的
禁止覆盖/移动、原包哈希和远程读回守卫继续有效，不能据开关关闭而替换旧资产。
历史说明可通过[固定版本全文索引](docs/upstream-release-notes/README.md)的文档 PR 补充；
PR 合并不会自动改写旧 Release 页面。稳定版 Latest 不变。CI 原始产物保留 14 天，GUI 审阅记录
保留 30 天；过期后需要新构建、新验收与新标签。

## 2026-10-20 rc.2 验收与发布

- 追加[五族 rc.2 原包验收记录](docs/five-family-rc2-acceptance-20261020.md)：25 个 ZIP 与原始清单重新校验一致；五族原始 Linux AMD64 包均完成主界面、机翼、名称和特殊字符文件名的 GUI 保存重开有限验收，保留 51 张实际窗口截图及合成模型。3.55.0 原证据恢复与其余四族新操作分别标记；Windows、macOS、ARM64 GUI 未作同范围验收。五族均已公开预发布，30 个公开文件的独立完整下载哈希全部一致；历史标签、附件和 Latest 未变。

## 未发布

## 3.57.1-zh-CN.candidate.db456f703b28

- 同步官方 OpenVSP 3.57.1：`ca4958f2cf98` → `db456f703b28`。
  [上游变更](https://github.com/OpenVSP/OpenVSP/compare/ca4958f2cf98d5e787a2a3fa37efb497e4903902...db456f703b28991c9fe269a393a297ef12c030aa)；
  上游来源：[官方源码标签](https://github.com/OpenVSP/OpenVSP/tree/OpenVSP_3.57.1)；[官方原版](https://openvsp.org/download.php)已提供下载，本分支仅同步源码。
  以 3.56.0 RC41 为汉化基线，适配上游更新的窗口、结果和帮助；新增界面仍有英文。此分支不提供 3.57.1 汉化包。

- 本轮仅运行源码和定向回归，不构建 3.57.1 安装包，也不把旧版原包的目视验收算到此分支。
- 原有严格词表检查仍会报告 [3.57.1 新增词表待审项](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/develop/3.57.1-zh-CN/docs/openvsp-3.57.1-pending-gui-catalog.json)。
  其中 扫描到的 359 个标签在所列位置均来自上游，含公式和技术标识，不都是漏译；文件框标题和表头也单独列出。

## 3.56.0-zh-CN.rc.41

- 准备 Windows x64、Ubuntu 24.04 AMD64/ARM64、macOS 15 ARM64/Intel 五个平台候选；软件仍基于官方 3.56.0，不包含 3.57.1。
- 保留 rc.40 的界面翻译修复，更新关于窗口和发布标识。Windows 资源配置与 Python requirements 沿用官方 3.56.0；构建及独立环境中的 NumPy 实际版本由原生验收记录。
- 修复 Windows 非 UTF-8 系统区域下 STL 中文路径写错文件名，以及目录匹配遇到 Unicode 文件名时的转换异常；只恢复已验证的 UTF-8 文件打开和目录匹配兼容补丁，不改模型或计算算法。实际 CRT、文件名和实包导出检查分别保留。
- 原生检查继续覆盖模型读写、分析、STL 导出、VSPAERO、Python 导入和依赖闭包。含 XML 实体的两项名称边界不在本轮通过范围内，保留上游行为，不宣称所有特殊名称均已覆盖。
- rc.40 的 Ubuntu 窗口抽查仅作前序参考，不代替 rc.41 原包验收。五平台构建与新原包 GUI 复核通过后才能发布；本候选不标为稳定版。

## 3.56.0-zh-CN.rc.40

- Ubuntu 24.04 x64 汉化验收候选，尚未发布。
- 修正拟合模型、铰链、起落架、参数链接、吊舱、辅助几何和结果查看器中的固定界面文案；原模型、结果数据、接口与计算行为不变。

## 3.56.0-zh-CN.rc.39

- Ubuntu 24.04 x64 验收候选，尚未发布。修正预设属性树内置设置分组的识别，明确蒙皮约束设定和截面预览图像宽度；不修改工程数据或行为。

## 3.56.0-zh-CN.rc.38

- Ubuntu 24.04 x64 验收候选，尚未发布。明确纹理不透明度、2D 背景宽度、3D 背景相对于模型的位置，并汉化预设属性树的内置设置分组；不改工程数据或行为。

## 3.56.0-zh-CN.rc.37

- Ubuntu 24.04 x64 验收候选，尚未发布。明确 VSPAERO 的平均弦长参考选项和设计变量的文件加载按钮，不修改计算或保存数据。

## 3.56.0-zh-CN.rc.36

- Ubuntu 24.04 x64 验收候选，尚未发布。修正三个窄截面编辑窗口的理想升力系数标签并汉化超锥体的内置提示，不修改工程参数、用户内容或计算。

## 3.56.0-zh-CN.rc.31

- Ubuntu 24.04 x64 验收候选，尚未发布。缩短修型和楔形翼型七处中文参数标签，保留工程符号、原始参数、排版和计算。

## 3.56.0-zh-CN.rc.30

- Ubuntu 24.04 x64 验收候选，尚未发布。保存重开后仍按高级链接实际拥有的集合显示内建「属性」；不修改链接名称、已有项目的加载行为或项目数据。

## 3.56.0-zh-CN.rc.29

- Ubuntu 24.04 x64 验收候选，尚未发布。翻译飞行器、高级参数链接、模式、预设组和预设设置实际拥有的内建「属性」标题，不修改用户同名项、对象或已保存数据。

## 3.56.0-zh-CN.rc.28

- Ubuntu 24.04 x64 验收候选，尚未发布。VSPAERO 参考机翼、CFD 的源/远场/尾迹组件及修剪曲面尾迹组件保留用户几何名称；选择、参数和计算不变。

## 3.56.0-zh-CN.rc.27

- Ubuntu 24.04 x64 验收候选，尚未发布。波阻参考翼下拉框保留用户几何名称原文，不改变已选几何、工程计算或预设选项。

## 3.56.0-zh-CN.rc.26

- Ubuntu 24.04 x64 验收候选，尚未发布。将 CFD 远场盒体位置控件的误译「人体」更正为「手动」，不改变位置参数或网格行为。

## 3.56.0-zh-CN.rc.25

- Ubuntu 24.04 x64 验收候选，尚未发布。修正机身与堆叠体端盖、截面别名及 FEA 装配元素着色的上下文术语，保留机翼用语和模型行为。

## 3.56.0-zh-CN.rc.24

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐翼段、翼型截面及子曲面的内建属性集合标题；用户属性名称和模型内容原样保留。

## 3.56.0-zh-CN.rc.23

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐拆分缝合导出提示及 VSPAERO 厚薄集合重叠警告的中文显示，保留项目路径、原始名称、导出和求解行为。

## 3.56.0-zh-CN.rc.22

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐 VSPAERO 压力系数切片的坐标和标签，以及几何体默认属性集合标题。保留求解结果、轴名、数据键和用户名称。

## 3.56.0-zh-CN.rc.21

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐属性浏览器的属性组标题与数据列计数，不改变属性名称、数据或项目文件。

## 3.56.0-zh-CN.rc.20

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐属性树的翼段、截面分组，以及有限元部件类型及约束着色标签；不改模型、选择或计算。

## 3.56.0-zh-CN.rc.19

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐螺旋桨子曲面「操纵面」和内置整机备注说明，不改模型数据、参数标识或用户内容。

## 3.56.0-zh-CN.rc.18

- Ubuntu 24.04 x64 验收候选，尚未发布。保留简体中文界面和帮助；文件、求解、导出及应用平台行为以官方 OpenVSP 3.56.0 为准。
- 随包保留原有的五个已审核示例及来源、许可记录。

## 3.56.0-zh-CN.rc.17

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐有限元装配日志、视图平移、子曲面列表和螺旋桨控件显示；不改原始参数、模型或导出数据。

## 3.56.0-zh-CN.rc.16

- Ubuntu 24.04 x64 验收候选，尚未发布。补齐有限元网格控制台的常规进度提示；保留进度计数、原始日志和导出数据。

## 3.56.0-zh-CN.rc.15

- 修正点云投影标签；为翼型导出的剖面读取增加校验，保留原始字段及有效数据输出。

## 3.56.0-zh-CN.rc.12

- 补齐 VSPAERO 扫掠点数、参考尺寸、力矩参考点和二维翼型系数显示，保留原始参数标识和求解输出。

## 3.56.0-zh-CN.rc.11

- 将几何体添加列表中的内置圆盘和克隆类型显示为中文，并补齐属性浏览器添加、筛选菜单及数据标题中的类型。原始对象名称、脚本和模型数据保持不变。
- 沿用已审核的五份整机示例，仅安排 Ubuntu 24.04 x64 原包验收，未发布。

## 3.56.0-zh-CN.rc.10

- 修复纹理导入对灰度和灰度透明图像的像素处理，保留 RGB、RGBA 图像及原有透明度。
- 沿用已审核的五份整机示例，仅安排 Ubuntu 24.04 x64 原包验收，未发布。

## 3.56.0-zh-CN.rc.9

- 补齐附加阻力计算及术语说明、VSPAERO 展向坐标、旋翼推力／前进比／扭矩，以及几何子表面类型的显示翻译。计算、CSV、模型名称和求解器标识保持原样；原包界面回归待验证。

- 沿用已审核的五份整机示例。本候选只用于 Ubuntu 24.04 x64 原包验收，未发布。

## 3.56.0-zh-CN.rc.8

- 统一堆叠体、共形几何体及辅助几何体的创建菜单和编辑器标题，保留用户自定义名称。
- 汉化共形几何体的父级类型错误提示，不改变验证规则。
- 此候选仅用于 Ubuntu 24.04 x64 界面验收；五个整机示例及工具链不变。

## 3.56.0-zh-CN.rc.7

- 翻译集合编辑器的两个内置名称，保留用户自定义集合名称及原有保存格式。
- 将 FEA 单结构及装配 CalculiX 保存框的筛选调整为原有导出后缀 .inp。
- 此候选仅用于 Ubuntu 24.04 x64 界面验收，不发布；五个整机示例及工具链不变。

## 3.56.0-zh-CN.rc.6

- 修正窗口菜单开关文字，补齐属性、集合、三维背景和波阻界面的已验证显示问题。
- 仅构建 Ubuntu 24.04 x64 原包用于界面验收，不发布；五个整机示例及工具链不变。

## 3.56.0-zh-CN.rc.5

- 修正机翼驱动项及翼型理想升力系数的窄栏显示，原参数及快捷提示保持可用。
- 修正平面切片快速键盘切换方向后的计算状态；平面切片、组合几何结果写盘格式不变，仅汉化屏幕中的固定标题、统计及列说明。
- 更正投影面积的计算按钮文案，并保留内置工程常数层合材料的可读下标记法。

## 3.56.0-zh-CN.rc.4

- 仅寄生阻力的狭窄排序表头显示“占比(%)”；其余场景仍按既有规则显示“占总量 (%)”。
- 继承 rc.3 的另存为修复、矢量截图菜单和已审核的五份整机示例；仅供 Ubuntu 单包验证，未发布。

## 3.56.0-zh-CN.rc.3

- 更新隔离候选的另存为：接受绝对路径；写入失败时报告错误，不切换当前模型或导出路径；成功时沿用原有导出默认值更新规则。
- 补充矢量截图菜单翻译；缩短寄生阻力占比表头并补全提示。
- 继续使用已审核的五份整机示例；此候选仅安排 Ubuntu 24.04 x64 单包验证，未发布。

## 3.56.0-zh-CN.rc.2

- 基于 3.56.0 汉化开发线回移上游的 GUI 控制台线程切换修复，保持拆分并缝合导出的后台计算和进度信息。
- 此候选尚未发布；只构建供 Ubuntu 24.04 x64 原包质量验收使用。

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

2026-10-20，新预发布候选，继承本族 rc.2；不移动旧标签或替换历史附件。
以下源码与独立候选验证不代替最终五平台原包验收，实际发布状态以对应 Release 为准。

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

### 共同维护流程与文档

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

2026-10-19 已公开。五族共 25 个原生包、5 份清单和 30 项公开资产的核验结果，以及
Linux AMD64 有限 GUI 操作范围，见[五版本族 rc.1 验收报告](docs/five-family-rc1-acceptance-20261019.md)。
该报告的已发布标签和精确源码是 rc.1 状态依据；当前 main 已回流 3.55.0 产品修复，
其 rc.2 源码及新包仍以各自独立验收为准。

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


### 旧版 Linux 运行验证

3.51.2/3.51.3 在处理命令行参数前初始化 X11 图标。无显示的帮助检查只有在退出码为 1 且完整输出匹配 FLTK 显示不可用错误时，才在 Xvfb 下重试；重试仍须退出 0 并输出中文用法，其他错误保持失败。

PR 自动检查仅覆盖固定的两项 legacy-linux 目标，不代表现代 Mac 回归。手动流程默认三平台 pilot；all 模式继续要求成功且工具一致的 pilot。已发布标签和附件保持不变。

旧版 3.51.2/3.51.3 Ubuntu ARM 包附带 `vsp-zh-CN` 中文 GUI 启动器及应用专用 Fontconfig 配置。请安装 `fontconfig`、`fonts-noto-cjk` 后使用该启动器；直接运行原 `vsp` 仍可能显示中文方框。启动器仅设置自身进程的字体配置，包含系统字体目录与缓存，不修改系统/用户设置或历史二进制。包内说明和验收报告列出补充文件的 SHA-256/权限；GUI 截图通过同一包内启动器生成，字形仍需实际目视审核。
