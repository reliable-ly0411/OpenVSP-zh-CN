# 汉化维护架构与 Agent 强制规则

本文件规定汉化层维护流程与仓库级 Agent 规则。发布映射统一见 [发布与分支规范](docs/RELEASING.zh-CN.md)。用户安装、使用、
构建说明及版本变化统一记录在 `README_zh-CN.md`；不要在其他说明文件中重复维护这些内容。

## 项目边界

- 官方只读上游：`https://github.com/OpenVSP/OpenVSP.git`。
- 汉化仓库：`https://github.com/reliable-ly0411/OpenVSP-zh-CN`。
- 当前官方基线：OpenVSP 3.57.1，提交
  `db456f703b28991c9fe269a393a297ef12c030aa`；同步元数据见 `.github/upstream.json`。
- 只做汉化及必要的显示适配。目标平台兼容、示例打包和仓库维护只保留交付所需的最小差异。
  不改软件业务逻辑或算法。按上游接口保留原有行为，通用修正与汉化分开审阅。
- OpenVSP 原软件、算法及英文源码的版权和作者归属不变，并遵循 NOSA 1.3；本项目是
  非官方简体中文本地化，不改变原作者归属。
- `upstream` 必须保持只读，不得向官方仓库推送汉化分支或自动创建拉取请求。

## 汉化架构

汉化采用“显示时翻译”。固定界面文字只译一次。按来源区分内置项与用户数据，
用户名称即使与词表或默认名称相同，也须保留原文。不得改动内部数据、参数 ID、文件格式、脚本接口或用户输入。

- `src/gui_and_draw/VSPChinese.h/.cpp`：统一翻译表、动态短语和边界处理，新增翻译的首选位置。
- `VSPTranslate()`：翻译完整标签、已审动态短语、可确认的内置名称和组合标题。
- `VSPTranslateMenuPath()`：逐段翻译 FLTK 菜单路径。
- `GroupLayout.cpp`、`GuiDevice.cpp`、`ScreenBase.cpp`：通用控件与参数页入口。
  沿用 [3.55.0 rc.3 的三处原文显示](docs/opaque-layout-label-regression-20261020.md)。
  寄生阻力主表的几何体名称用 `AddButtonRaw`，逐项附加阻力的条目名称用 `AddLabelRaw`，
  用户参数“调整”页的自定义分组名用 `AddDividerBoxRaw`。固定表头和预定义分组仍走通用翻译入口。
- `MenuItem.cpp`、`MainVSPScreen.cpp`：菜单、主窗口和汉化“关于”。
- `ManageGeomScreen.cpp`、`AttributeEditor.cpp`、`ScreenMgr.cpp`、`SelectFileScreen.cpp`：
  动态树、集合、消息框、文件选择等绕过通用入口的界面。
- `src/help`：中文 Markdown 帮助源；修改后用 `build_help_zh.js` 重新生成 `src/help/html`。

以下内容原则上保持原样：OpenVSP API、AngelScript/Python 函数名、参数 ID、文件扩展名、
坐标符号、物理单位、公式、标准气动缩写、求解器/产品名称及用户自行输入的名称。

## 修改流程

1. 在实际界面复现用户可见英文，并用 `rg` 定位来源。
2. 优先在统一翻译表或动态短语规则中修改；只有绕过公共入口时才在显示位置调用
   `VSPTranslate()`。
3. 只在显示层处理界面文本，保留模型原值、路径、格式占位符和列表控制码。复用已有航空工程术语，
   无法确认的短语保留整句原文并记录待核项。
4. 针对实际问题修正，复用已有入口和回归用例，避免重复检查或无关重构。按影响补验构建、原包和实际使用入口。
5. 源码检查仅对同仓库 `docs/`、`fix/`、`feat/` 分支修改已有文件的普通 PR 按文件选测。
   两份 README 可走文档及发布标记回归，改动 `src/gui_and_draw/` 下的 `VSPChinese.cpp` 或
   `VSPChinese.h` 另做轻量 C++ 回归。目标为 `main` 时文档仅限中文 README 的“未发布”小节。
   不符合选测条件的 PR 和同步候选执行完整源码检查。单独将 README、`AGENTS.md` 或 `docs/` 推到
   `main` 不触发这些工作流，按实际情况记录本地检查。发布仍须完整验收原包。
6. 在 `README_zh-CN.md` 的“未发布”章节记录用户可见变化、兼容性、依赖及已完成验证。

## 上游同步与发布规则

- 汉化 `main` 是唯一集成主线。保留纯上游镜像 `upstream-main` 和长期归档 `archive/openvsp-closed-ci-history`。
  分版树仅用于阶段性整改和复核。保留原提交、旧标签及原包，退役分支须有明确授权和可恢复的提交记录。
  已按官方标签顺序接续并分别交付 3.56.0 rc.44、3.57.0 rc.3 和 3.57.1 rc.3 五平台预发布。
  同版续发从最近一次实交接续。跨版按[主线接续核验](docs/RELEASING.zh-CN.md#主线接续核验)检查首次合并。
  上一实交源码须在主线第一父链上，本版须继承当版官方标签提交及本族最新公开修订。
  逐项核实有效改动及冲突处置，不得用空合并或整树替换制造继承关系。
  按实际标签逐版完成交付，再单独审阅官方 `main` 超出最后一个标签的改动。
- 现有 `Prepare and validate OpenVSP upstream candidates` 配置每日检查上游 `main` 开发快照，
  也支持独立手动指定上游 tag/commit；只创建双父候选和轻量源检查，不构建安装包、
  不自动推进 `main` 或重建已退役的版本分支。策略路径 push 只跑轻量检查，不创建同步候选。
  可信工具与候选源码共用触发时汉化 `main` 的精确提交，须继承 3.57.1 rc.3 的实交源码。
  登记的上游提交未变时，按该主线提交执行轻量检查，不重复创建候选。旧版本分支仅用于追溯。
- 版本标签候选使用 `<版本>-zh-CN.candidate.<上游提交前12位>`，来源记为 `version-tag`，
  不证明已正式发布；`main` 或未标记提交使用 `<版本>-zh-CN.dev.<提交前12位>`。
  截至 2026-12-21 官方 GitHub Releases 为空，未配置可信发布识别适配器；自动原生构建/
  发布保持关闭。未来适配器须另审精确版本族、官方提交、产物身份及初始化基线，不补跑历史。
- 相同 downstream base、上游提交和来源 ref 复用已有候选前，须验证完整双父身份及源码树；
  不重写/强推/删除，身份不符即停止。复用仍重跑轻量检查，不把分支存在当作验收通过。
- 上游准备只使用合并前 main 复制的可信维护工具；checkout 不保存凭据，仅独立候选推送
  步骤临时使用内置令牌。保留显式列出的同步、校验和手动发布门禁等维护策略；
  其他产品脚本正常合并。新增 GUI 字符串静态清单仅作为人工审阅证据。
- 候选回收与失败 Issue 为独立、默认关闭的 Actions variable 开关；启用时只回收至少
  7 天、已合入 main、无未关闭 PR 的运行候选，保存精确恢复 SHA；不删除未合入历史。
- 真实代码冲突停止，不自动选择一方。修复提交 → 汉化主线 → 新预发布均保留完整历史；
  普通 push/merge，不强推、不压平、不移动任何旧标签。
- 新预发布使用 SemVer `<版本>-zh-CN.rc.N`，标题 `OpenVSP <版本> 简体中文版（RC N）`。
  N 按同族最新公开 RC 加一，首次为 1。内部试编不占号，历史公开号保留，冲突即停。
  历史 `-Codex-AI-zh-CN*` 名称只用于溯源及历史校验，不修改历史记录，不用于新产物。
- 构建和晋级使用受审的 `main` 工具。`Build five-platform localized prerelease` 输入精确 40 位 `source_sha` 与 `new_tag`；必须
  使用派发时同一主线提交的工具与源码，并通过 Linux AMD64/ARM64、Windows x64、macOS ARM64/Intel
  五个原生构建和验收。此流程只生成 CI 产物，任一目标未运行/失败均不得视为通过。
- GUI 截图是待目视证据。先下载原始包，至少逐族检查 Linux 主界面、机翼页、模型名称及
  特殊字符路径回归，再用 `Promote GUI-reviewed native prerelease` 指定原构建 run、源码 SHA、
  标签、SHA256SUMS 文件哈希、目视通过的 Linux ZIP 哈希及真实审阅说明；不得重编译替代已审包。
- 公开资产仅五个官方风格 `OpenVSP-<版本>-<平台>-zh-CN.zip` 和精确覆盖它们的
  `SHA256SUMS.txt`。简介放 Release 正文。技术验证 JSON、日志和截图仅存 CI 或 `docs/`。
- 发布先创建新标签和未公开草稿，`target_commitish` 固定到源码 SHA。下载全部资产，
  校验原构建哈希及实际文件名清单后才公开，公开后再回读。不得手工拼包、事后改包或单平台发 RC。
  草稿恢复只允许补缺项及验证相同字节，不删除/覆盖资产；本发布流程始终拒绝修改已公开 Release。
  已明确授权的历史正文纠错可独立进行，但必须读回确认标签、附件字节、预发布及 Latest 状态未变。
  旧草稿维护入口只读。保留稳定版 Latest。仓库级保护设置需另行授权，不由本流程改动。
- 每次代码、构建或发布修改都更新 `README_zh-CN.md`“未发布”；发布前整理为与目标标签
  一致的章节，并保留唯一的 `## 未发布` 标题。新规范、界面与产物不含工具宣传；既有版权、许可、历史变更记录保持原样。

## 同版本汉化回归判定

本轮及后续官方标签均按实际存在的标签顺序验收。只从正常使用入口，在同一上游版本、
同一环境、相同输入和操作下比较原版与汉化版的可见结果。复用已满足条件的原始证据，
保留实际退出状态和失败记录。只补缺失的对照，不因换人或汇总而重跑全套。

| 可见结果 | 汉化回归判定 |
|---|---|
| 两版都能复现同类型错误，汉化版未明显加重 | 记录共同失败，列为已知上游问题。仅该项汉化对照通过，原操作仍失败，不单凭此项阻止发布。 |
| 仅汉化版出错或汉化版明显更严重 | 列明汉化回归及其影响，处理前阻止发布。 |
| 缺少可比条件或证据不足 | 待确认。未观察的界面和操作仍记未验，不以单项通过抹去此前异常。 |

禁止嗅探、抓包、内存或调试器分析，禁止追查底层错误及重试此前被安全检查挡下的步骤。
判定仅适用于已对照的具体项目，其他平台、打包、发布和已有阻塞的要求不变。

## 发布候选最低验收

- `python3 scripts/check_localization_release.py` 通过；新候选用可信脚本附加 `--source <源码目录> --expected-tag <标签> --release-candidate`。
- `vsp -help` 显示中文用法；本地化“关于”显示运行时软件版本和汉化仓库。
- 至少抽查主窗口、几何体树、常用机翼页面及本次修改涉及的专业页面。
- `package` 成功，包内包含 `README.md`、`README_zh-CN.md`、`AGENTS.md`、完整
  `Official_Examples`、上游顶层运行资源目录和许可来源说明。
- Linux 包不得存在未解析动态库，也不得意外依赖系统 `libcminpack.so`。
- Python 构建与 requirements 使用 NumPy 1.26.4，子包依赖约束 `<2`；从全新 venv 按随包
  requirements 安装后导入两个扩展并核对软件/Python 版本。
- 工作流 YAML、文档链接和目标标签对应的版本更新说明必须通过校验。
- 3.56.0 早期 Linux 异常按[该版专项要求](docs/RELEASING.zh-CN.md#两阶段发布)核对。
  rc.44 原包连续对照前 232 项未复现，原因仍未确定，后续用例未验。

不要宣称汉化“绝对完整”。发现漏译时记录具体页面、显示路径和验证结果，让后续维护从
可证实状态继续。

## Release and repository maintenance

Before changing versions, branches, packaging, release notes, or public issue summaries, read `docs/RELEASING.zh-CN.md` and follow its repository-specific mapping. Preserve all other instructions in this file and any narrower directory instructions. Published tags and asset bytes are immutable: fix a release through a new version, never by moving a published tag or overwriting assets. Keep upstream mirrors free of fork-only policy and localization changes. Release preparation does not itself grant permission to publish, merge, delete, or change repository settings.
