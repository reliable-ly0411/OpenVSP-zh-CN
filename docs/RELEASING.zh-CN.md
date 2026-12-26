# 发布与分支规范

## 版本与来源

- 发布版本遵循 [SemVer 2.0.0](https://semver.org/lang/zh-CN/)。先定义 API、宿主/SDK ABI、命令或文件格式的兼容性边界，再决定主、次、修订版本递增。
- 固定本仓的标签前缀、预发布序列及版本文件映射。预发布使用有序标识，例如 `-rc.1`；`v` 仅为标签前缀；构建元数据不参与优先级比较，不能用改哈希替代版本递增。
- 上游版本、包管理器版本和本仓发布版本须分别记录，准确说明真实基线。不要伪造上游身份、宿主版本或二进制兼容性。
- 发布后不移动标签，不覆盖或删除既有附件以替换版本；修复用新版本。历史链接需要变化时单独列影响并取得授权，不绕过不可变保护。

## 分支与历史

- 汉化 `main` 是唯一集成主线。专项改动通过独立主题分支审阅。保留原提交、标签和原包。
- 纯上游镜像维持上游历史和命名，不混入本地规范或汉化改动。保留有意义的提交及真实上游祖先；普通 merge，不 squash、不强推、不改写公开历史。
- 不因整理而删除未合入、未证明等价替代的改动。历史分支默认保留。删除分支须有明确授权和恢复依据。
- 文档存档用附注标签 `archive/docs/<软件版本>-zh-CN/<YYYYMMDD>` 标记汉化 `main` 上的说明修订。
  它只标识该版文档，不改软件版本、不占 RC 编号、不构建或发布。`git describe` 可能显示存档名，
  查找发行源码须核对原发布标签及其提交。

## 包与附件

- 有上游时，输出清单与包名结构应接近对应上游；多版本或多架构可按实际需要扩展。汉化产物在上游风格中添加 `-zh-CN`，不添加 `Codex-AI` 过程标识；非汉化插件不强加语言标识。
- 架构、操作系统、最低系统版本、Python/SDK ABI 必须真实，未验兼容性不得冒称。
- 下载附件保留成果和必要校验清单，简介写入正文。构建记录、截图、过程日志和交接材料放包内、源码技术文档或 CI 工件，不堆进 Release 下载区。
- 清单记录实际文件名和 SHA-256，原生报告另核对字节数；手工源码包须与 GitHub 自动 Source code ZIP/TAR 区分。

## 正文与公开沟通

- 同仓库各版本的标题、章节和包名保持相近风格。
- Release 正文先交代上游来源和版本，再列本分支差异、安装、兼容性、已知限制、验证范围及校验信息，末节保留对应上游发布说明全文。不能只给上游链接。无对应上游 Release 时明确说明，不编造说明。
- 若采用上游发布后的快照，分别列上游发布基线和新增提交，避免以基础版本号掩盖开发快照。
- 上游没有 GitHub Release 时核对官网公告或源仓 CHANGELOG 对应章节。全文转载必须符合上游许可；未获转载权时明确报告阻碍，不把链接或摘要冒称全文。软件修改与再分发许可需独立核验。
- 公开说明只写客观项目事实。去除 AI 完成用户任务、私人审批、内部交接或与复现无关的私人操作过程；产品本身涉及 Codex/AI 的技术名称正常保留。
- Issue 只在原验收范围和精确证据相符时关闭；部分解决需列剩余项。

## 发布检查

1. 核对基线、许可证、标签、软件内嵌版本、包管理器版本和下载名的映射。
2. 独立主题提交、轻量文档检查或相关代码测试、审阅、普通合并；分别记录通过、失败、跳过和未运行。
3. 固定源码和构建流程提交，验收最终原包，不以临时包结果冒充最终包，也不在验收后悄悄重建。
4. 正确设置正式/预发布和 Latest；开发 SDK 不替换稳定版 Latest。
5. 发布后重新下载校验附件，并确认旧标签/附件未变。无法验证的项目如实保留为限制。

## 本版历史与检查

### OpenVSP 3.57.1 的交付记录

3.57.1 以官方 [OpenVSP_3.57.1](https://github.com/OpenVSP/OpenVSP/commit/db456f703b28991c9fe269a393a297ef12c030aa)
和本族接续时的公开修订 [3.57.1-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/0cf41df969cd22da8809b09421968ab6120d21b6)
为基线。已从汉化 `main` 的 3.57.0 rc.3 实交记录接续，保留本族原有历史。
同条件共同问题和未确认项按 [验收规则](../AGENTS.md) 分类，保留首次证据。

发布前核对远端标签、草稿及公开 Release。首个公开号为 rc.1，续发按本族最后公开编号加一。
内部试编和重跑不占号，未公开草稿或孤立标签同号冲突时停止核对，不跳号、不覆盖。
本族 rc.1 和 rc.2 的标题、原包及下载名均保留历史记录，见[中文说明](../README_zh-CN.md)。

2026-12-24 已交付 [3.57.1-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.1-zh-CN.rc.3) 五平台预发布。
标签与 `target_commitish` 均指向原构建源码 [`40ca862a274b163a8a4f761f4b1e0143758d60ca`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/40ca862a274b163a8a4f761f4b1e0143758d60ca)。
五包与清单逐件回读一致。[本版验收范围和限制](../README_zh-CN.md#3571-zh-cnrc3)随交付保留。

### OpenVSP 3.57.0 的交付记录

3.57.0 以官方 [OpenVSP_3.57.0](https://github.com/OpenVSP/OpenVSP/commit/fc634bd2a78fecacca834448ce028add1caad7ee)
和本族接续时的公开修订 [3.57.0-zh-CN.rc.2](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/df9189dc79db641dbe65a902b8b8ec3a1059e79a)
为基线。已从汉化 `main` 的 3.56.0 rc.44 实交记录接续，保留本族原有历史。
同条件共同问题和未确认项按 [验收规则](../AGENTS.md) 分类，保留首次证据。

发布前核对远端标签、草稿及公开 Release。首个公开号为 rc.1，续发按本族最后公开编号加一。
内部试编和重跑不占号，未公开草稿或孤立标签同号冲突时停止核对，不跳号、不覆盖。
本族 rc.1 和 rc.2 的标题、原包及下载名均保留历史记录，见[中文说明](../README_zh-CN.md)。

2026-12-24 已交付 [3.57.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.57.0-zh-CN.rc.3) 五平台预发布。
标签与 `target_commitish` 均指向原构建源码 [`a992b7e93a7005d22ea4733d0ae571ba8a269fd7`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/a992b7e93a7005d22ea4733d0ae571ba8a269fd7)。
五包与清单逐件回读一致。[本版验收范围和限制](../README_zh-CN.md#3570-zh-cnrc3)随交付保留。

### OpenVSP 3.56.0 的交付记录

3.56.0 以官方 [OpenVSP_3.56.0](https://github.com/OpenVSP/OpenVSP/commit/ca4958f2cf98d5e787a2a3fa37efb497e4903902)
和本族首次接续时的公开修订 [rc.43](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/0a0ffb05c8564248b0ca2b9fc869ca49643a6924)
为基线。后续源码须继承两者及届时本族最新公开修订。核对五份整机模型及其哈希。
同条件对照与未决问题按[本版验收规则](../AGENTS.md#同版本汉化回归判定)判定，保留首次证据。

- [rc.41](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/1bdee8d612f790f82fe41f8326fad1f79b3856ef) 是本族首次公开预发布。
  [rc.42](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/07b91d75d98cd5a900e4d76389894553dcf566ea) 从同一官方标签重新移植，只公开 Ubuntu AMD64 测试包，曾为 rc.43 的构建基线。
- rc.43 经单独授权在完整验收前提供五平台测试包，历史标题为 `OpenVSP 3.56.0-zh-CN.rc.43 简体中文版（预发布）`。
  rc.42 和 rc.43 当时使用 `OpenVSP-<完整汉化标签>-<平台>.zip`。详见[原包记录](../README_zh-CN.md#3560-zh-cnrc43)。
  历史例外不延续。主线已接入 rc.41 与 rc.43 的原提交，保留早期 Linux 汉化独有的连续运行异常记录及晋级复核要求。

2026-12-22 已交付 [3.56.0-zh-CN.rc.44](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.44) 五平台预发布。
标签与 `target_commitish` 均指向原构建源码 [`50a86dac0ce9985038f6c8c0da4a7166113ff51e`](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/50a86dac0ce9985038f6c8c0da4a7166113ff51e)。
五包与清单逐件回读一致。[本版验收范围和限制](../README_zh-CN.md#3560-zh-cnrc44)随交付保留。
五平台验收、原包晋级与公开回读均以冻结的主线提交为准。

## 本仓映射

### OpenVSP 维护线与版本

汉化 `main` 已按官方标签顺序逐版合并并交付 3.56.0 → 3.57.0 → 3.57.1。
每版独立验收、公开并回读后，再从该版的实交记录接续下一版。最后另审官方 `main` 的新增提交。
分版树只用于阶段性整改和复核。长期保留 `archive/openvsp-closed-ci-history` 归档分支。
下表和历史 Release 的 `target_commitish` 中的旧分支名仅供追溯。旧版源码按原发布标签及其提交核对。

定时和手动准备均从触发时汉化 `main` 的精确提交检出完整历史。该提交必须继承
[3.57.1 rc.3 的实交源码](#openvsp-3571-的交付记录)。先复制可信维护工具，再从同一提交准备候选。
登记的上游未变时只验证该主线提交。发现新变化时以该提交为第一父、上游为第二父，
仅推送独立候选，复用前核对双父及完整源码树。纯上游镜像 `upstream-main` 只允许快进。
同步只在候选树更新 `VSP_ZH_VERSION`。官方版本标签用 `<版本>-zh-CN.candidate.<提交前12位>`，
上游主线或未标记提交用 `<版本>-zh-CN.dev.<提交前12位>`。核对 README、CMake 与
`.github/upstream.json` 的来源类别和上游提交。此阶段不自动合入主线、不构建安装包、不发布。
历史稳定 Latest 目前是 `3.53.0-Codex-AI-zh-CN`，预发布不替换它。
官方只读来源为 [OpenVSP/OpenVSP](https://github.com/OpenVSP/OpenVSP)，不向官方仓库推送本地规范或汉化改动。
3.51.3、3.53.0、3.54.0、3.55.0 已有对应官方标签的 Git 祖先。3.51.2 的最初源码是独立导入根
`e20c0da4a8860b0cc53a57a8f09668f9943264db`，其 CHANGELOG 与官方 3.51.2 相同，但尚未接续官方祖先；
不得把下表官方版本参考称为该旧族已验证的直接 Git 基线。保留这套历史与本仓已有官方历史，不重写旧提交。

| 软件版本 | 官方版本参考（OpenVSP_<版本>） | 阶段性或历史分支 | 新预发布标签 |
|---|---|---|---|
| 3.57.1 | [`db456f703b28991c9fe269a393a297ef12c030aa`](https://github.com/OpenVSP/OpenVSP/commit/db456f703b28991c9fe269a393a297ef12c030aa) | `develop/3.57.1-zh-CN` | `3.57.1-zh-CN.rc.N` |
| 3.57.0 | [`fc634bd2a78fecacca834448ce028add1caad7ee`](https://github.com/OpenVSP/OpenVSP/commit/fc634bd2a78fecacca834448ce028add1caad7ee) | `develop/3.57.0-zh-CN` | `3.57.0-zh-CN.rc.N` |
| 3.56.0 | [`ca4958f2cf98d5e787a2a3fa37efb497e4903902`](https://github.com/OpenVSP/OpenVSP/commit/ca4958f2cf98d5e787a2a3fa37efb497e4903902) | `develop/3.56.0-zh-CN` | `3.56.0-zh-CN.rc.N` |
| 3.55.0 | [`5240ef210f41c5d6aeed0ba7687f6fab0ca0cafb`](https://github.com/OpenVSP/OpenVSP/commit/5240ef210f41c5d6aeed0ba7687f6fab0ca0cafb) | `develop/3.55.0-zh-CN` | `3.55.0-zh-CN.rc.N` |
| 3.54.0 | [`db6c6fe8f4eca27d7517f4ae0b2078abdd3fd927`](https://github.com/OpenVSP/OpenVSP/commit/db6c6fe8f4eca27d7517f4ae0b2078abdd3fd927) | `develop/3.54.0-zh-CN` | `3.54.0-zh-CN.rc.N` |
| 3.53.0 | [`fbf9afc31d3bf337a75253e403423cb8c8dd86dc`](https://github.com/OpenVSP/OpenVSP/commit/fbf9afc31d3bf337a75253e403423cb8c8dd86dc) | `develop/3.53.0-zh-CN` | `3.53.0-zh-CN.rc.N` |
| 3.51.3 | [`51bdec01d9a50fa4bdbc960b0def21dcd6330f72`](https://github.com/OpenVSP/OpenVSP/commit/51bdec01d9a50fa4bdbc960b0def21dcd6330f72) | `develop/3.51.3-zh-CN` | `3.51.3-zh-CN.rc.N` |
| 3.51.2 | [`052e7a98afd4c8f6855c2ec2b8849a2995e9eab1`](https://github.com/OpenVSP/OpenVSP/commit/052e7a98afd4c8f6855c2ec2b8849a2995e9eab1) | `develop/3.51.2-zh-CN` | `3.51.2-zh-CN.rc.N` |

`N` 取同族最新公开 RC 加一，首次为 1。内部试编、草稿和孤立标签不占公开号。
已公开的单平台预发布和 3.56.0 rc.41 均占用原编号。遇到冲突先核实身份，不跳号、不覆盖。
下一编号仅在发布前核定。
`-zh-CN.rc.N` 整体是 SemVer 预发布标识，不能称为正式稳定版。
上游软件版本取 `src/cmake/VSP_Version.cmake`，保持原值；汉化修订由上述标签、
`README_zh-CN.md` 当前版本及对应章节、关于窗口共同标识。源码快照、打包版本与发布版本分别记录，
不因本地化修订篡改上游的版本/API/参数 ID/文件格式。

3.56.0、3.57.0 和 3.57.1 的远端 `develop/<版本>-zh-CN` 分支已退役。
各分支的最后提交均已合入 `main`，对应以下三版接续前的公开起点。

- `3.56.0-zh-CN.rc.43` 对应 `0a0ffb05c8564248b0ca2b9fc869ca49643a6924`。
- `3.57.0-zh-CN.rc.2` 对应 `df9189dc79db641dbe65a902b8b8ec3a1059e79a`。
- `3.57.1-zh-CN.rc.2` 对应 `0cf41df969cd22da8809b09421968ab6120d21b6`。

恢复分支时，先用原标签或独立备份核对完整提交号。仅在获授权且原名空缺时重建，不强推、不移动标签。

### 主线接续核验

首步从已核对的汉化 `main` 提交 `f26e5dc5c76dcc6b421a06a312118e0689aa4d41` 接续。
其第一父链已有 [3.55.0-zh-CN.rc.3](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.55.0-zh-CN.rc.3)
实交源码 `c3792211f02f0d25620b3ca72ab1a8c8ef60da89`。3.56.0 rc.43 单独不具备这段历史。

- 上一实交标签须解析到已登记源码，且源码位于新候选第一父链。当版官方标签提交和本族最新公开
  修订也必须是真实祖先。汉化标签从完整的汉化仓库核验。官方标签由计划步骤只读查询官方仓库，
  离线检查则解析已有的本地官方标签。缺失、漂移或无法核验即停止。
- 同版续发从最近一次实交接续，登记的标签和源码须与本族最新公开修订一致。按上表规则递增 RC。
  无需重查首次跨版合并，也不要求候选与上次实交的 `src` 目录有差异。
- 跨版按官方实际标签顺序接续。核对前一版实交与候选的 `src` 树差异，以及首次汇入官方提交和
  本族公开修订时的合并父提交与源码树。程序可识别直接空挂或整树选边，无法判断语义等价。
  记录冲突处置及逐项复测，注明前版和本族改动哪些保留、等价实现、被上游替代或明确撤销，待核项单列。
  仅有祖先关系或源码树变化不足以确认有效改动已继承。
- 完成五平台验收及下述公开回读后，按实际新标签与源码 SHA 审阅更新
  `scripts/native_plan.py` 的 `LAST_DELIVERY` 和 `RELEASES`，并同步回归样本。保留
  `INITIAL_FAMILIES` 和历史补构表，不预填将来的标签或提交。
- 当前已交付至 3.57.1 rc.3。下一版本族待官方标签出现后，另行审阅版本映射及接续检查。

### 两阶段发布

1. 英文首页保留上游原文、非官方声明、中文入口及对比徽章。中文说明沿用
   [3.54.0 rc.1 的布局](https://github.com/reliable-ly0411/OpenVSP-zh-CN/blob/6215cd8d1513cb0fffd062b1b75b1073e1379b4b/README_zh-CN.md)。
   首页列软件版本和唯一当前汉化版本，依次说明汉化范围与兼容性、五平台下载与校验、
   安装与运行、示例、源码构建和上游更新。各版验证范围和限制随版本记录保留。平时更新
   `## 未发布`，候选冻结时整理到唯一的 `## <完整标签>`，仍保留未发布标题。
   三版的 `src/CMakeLists.txt` 用 `VSP_ZH_RC` 生成完整汉化标识，核对关于窗口、命令帮助和 CPack。
2. 在受审的 `main` 派发 `native-prerelease.yml`。`source_sha` 必须等于派发时的 40 位小写主线提交，
   `new_tag` 指定本族下一 RC。先用可信工具检查实际源码、官方版本标签及提交、同族公开基线与
   祖先，再核对候选自带的守卫。三版只允许五份已审 CC0 整机模型，保留上游示例与许可。
   3.56.0 旧 main 快照仍有八份，不能充当新包输入。五平台全部完成同次构建并各通过
   `scripts/native_plan.py` 的 15 项检查。禁止用单平台、临时 QA 或本地拼装包替代。
3. 下载同一 run 的原件，核验五份报告、清单和全部 ZIP。逐平台记录实际尝试和验收范围，
   人工抽查 Linux AMD64 主界面、机翼页、模型名称和特殊路径往返。按[同版对照规则](../AGENTS.md#同版本汉化回归判定)
   复用同条件证据，只补缺项。保留实际失败和未验项，截图和脚本通过均不能替代目视。
   汉化独有、加重或未归因的故障仍须处理。
   三版在受审主线以 `docs/release-reviews/<标签>.json` 绑定源码、标签、构建 run 及汇总报告、
   清单和 Linux AMD64 原包的摘要。两版 3.57 还核对实际 run 尝试次数。

   **仅适用于 3.56.0**　早期 Linux 额外崩溃未归因。须以该版当批 AMD64 原包与同条件官方记录
   按原序连续核对前 232 项。双方全部通过且正常退出并经独立复核，只能说明该批未复现。
   原构建限首次尝试，另以同目录 `<标签>.prefix.json` 核对配对和独立复核凭据。
   源码、原件或审阅依据不符，或缺少上述复核，均阻止晋级。
   公开 rc.43 不含 rc.41 祖先，逐项复核历史变更，禁止用空合并冒充继承。

4. 经授权后在 `main` 派发 `native-promote.yml`。输入原 run ID、相同源码 SHA 与标签、
   清单及 Linux 原包的 SHA-256 和真实目视记录。构建工具提交必须为晋级工具提交或其祖先，
   分别记录两者。核对同仓手动构建、原始工件、同族最新公开修订及祖先。同一 run 按作业核对
   最新尝试，可沿用未重跑作业的原始成功记录，不得以早先的成功覆盖后来的失败。
   只晋级原字节，不重建或修改 ZIP。中断仅恢复同一标签、源码、标题、正文和既有附件字节的草稿。
5. 标签和 `target_commitish` 同指精确源码 SHA。草稿下载全部六件，与原件逐一比对并实际执行
   `sha256sum -c SHA256SUMS.txt`。确认附件身份未变后再公开。公开后重新读取标签、标题、正文、
   预发布状态、附件身份及全部内容，核对稳定 Latest。异常时停止并记录，不回写已公开内容。

### 五平台下载名映射

对照 [官方当前下载页](https://openvsp.org/download.php) 和
[官方旧版下载页](https://openvsp.org/download_old.php) 的拼写风格，当前新包如下：

| 实际目标 | 下载文件名（<版本> 为上表软件版本） | 边界 |
|---|---|---|
| Ubuntu 24.04 AMD64 | `OpenVSP-<版本>-Ubuntu-24.04_amd64-zh-CN.zip` | 保留官方 Ubuntu 拼写；本仓使用 ZIP |
| Ubuntu 24.04 ARM64 | `OpenVSP-<版本>-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip` | 本仓新增原生目标，不称官方预编译包 |
| Windows x64 | `OpenVSP-<版本>-win64-Python3.11-zh-CN.zip` | Python 3.11 |
| macOS ARM64（3.51–3.55 历史族） | `OpenVSP-<版本>-macos-14-ARM64-Python3.11-zh-CN.zip` | 实际最低系统与运行证据必须满足 macOS 14 |
| macOS ARM64（3.56.0、3.57.0、3.57.1） | `OpenVSP-<版本>-macos-15-ARM64-Python3.11-zh-CN.zip` | 与 3.56.0 rc.41 的实际目标一致 |
| macOS Intel x86_64 | `OpenVSP-<版本>-macos-15-intel-X64-Python3.11-zh-CN.zip` | 本仓实际构建目标为 macOS 15，不冒称更低系统兼容 |

每族只选对应的一个 ARM64 Mac 目标。三版在首次封包前核对 CPack 的完整标签，
公开 ZIP 根目录按下载名去掉 `.zip`。历史包按其实际结构读取。
新构建 Linux Python 为 3.12，Windows/macOS 为 3.11，NumPy 1.26.4、依赖约束 `<2`。
3.56.0 rc.41 保留官方 Python requirements，是历史差异。
2026-10-20 对应官方旧版清单确认：Windows 和 Intel Mac 的 Python 3.11 包采用上述结构；
官方 Ubuntu AMD64 为 `.deb`，本仓改用便携 ZIP。官方 3.55.0/3.54.0 的 ARM64 Mac 包名为
`macos-15-ARM64-Python3.11`，本仓实际使用 macOS 14 原生目标；旧五族中其余三族官方 ARM64 包名为
`macos-14-ARM64-Python3.11`。这些差异必须在 Release 正文写明，不仅添加语言后缀而冒称同一产物。
同一软件版本的不同 rc 可能采用相同 ZIP 基名，下载 URL 由精确标签区分，必须分目录保存，
并只配对同一 Release 的 `SHA256SUMS.txt`。发布资产仅五个 ZIP 和这一份完整清单；
简介放正文。源码自动下载入口由 GitHub 提供，不冒充已测试的二进制包。
标题统一为 `OpenVSP <版本> 简体中文版（RC N）`，`prerelease=true`、`make_latest=false`。

### 上游说明与本地差异

官方 GitHub 仓库截至 2026-12-21 没有 Release 条目，但官网公告和源仓 `CHANGELOG.md` 有版本说明。
发布正文应完整保留精确官方标签的 `CHANGELOG.md` 对应版本章节，附固定提交链接及官网公告来源，
3.57.1 的独立公告尚未核实，使用固定源码和官网历史下载页。明确这是上游作者原文。该文档随上游源码按 [NOSA 1.3](../LICENSE) 提供，转载保留归属、许可、警告和链接。
原文涉及开发工具或 AI 的叙述属于上游历史，不删改、不转写成汉化维护者自己的成果声明。
已审全文与固定来源元数据保存在 `docs/upstream-release-notes/`；
`scripts/upstream_release_notes.py` 校验版本、来源提交、许可链接和完整字节哈希，
`scripts/native_release.py` 生成正文，相关正反例在晋级前执行。
若源码包含官方标签之后的上游改动，单列精确提交差异；本地修复另列，不混入上游引文。

3.56.0、3.57.0 和 3.57.1 同版续发时，“本地变化”取自同批 Linux AMD64 原包根目录下的 `README_zh-CN.md`。
构建时与冻结源码逐字节比对该文件，晋级时核对原包的 `source_sha` 和摘要。只取唯一的 `## <完整标签>` 章节中
独占一行的 `**本地变化**` 下的列表，至下一小节或该章节结尾。每项以 `- ` 开头，续行缩进两格。
章节或小节缺失、重复，列表为空或含非列表正文时，停止晋级。技术验证与审阅范围另列。

正文开头注明版本、上游来源、归属和精确源码，依次使用“本地变化”“下载与校验”
“安装、兼容性与限制”“验证范围”“上游版本说明（全文）”五节。列明 Python ABI、macOS
签名和公证状态、社区模型许可及缺口、原生检查、实际 GUI 平台、未验范围和技术报告链接。
Linux GUI 抽查不能替代 Windows/macOS/ARM GUI 验收；旧 rc 的通过记录不能充当新包证据。
发布直接晋级已验原包；任何正文纠错与新包发布都不得移动历史标签或改变旧附件字节。

### 平台锁定与本仓维护规则

2026-10-20 核实：仓库级 `Enable release immutability` 已关闭，汉化标签的禁止改指向/删除
保护仍保留，允许创建新标签。已经锁定的 `3.55.0-zh-CN.rc.1` 仍显示 `immutable=true`；
关闭仓库开关不会将其解锁，不通过删除、重建或移动标签绕过保护。
新 rc 不要求 `immutable=true`，验收报告记录实际平台字段，不能把关闭状态写成已实施全局锁定。
本仓发布程序仍拒绝覆盖旧标签和附件，并保留同族祖先、完整哈希清单、原包晋级及远程读回门禁。

旧版说明补充优先使用[固定版本全文索引](upstream-release-notes/README.md)及普通文档 PR；
该操作不会自动修改旧 Release 页面、标签或附件。需要修改旧页面时另按明确目标和当前平台状态核验。
