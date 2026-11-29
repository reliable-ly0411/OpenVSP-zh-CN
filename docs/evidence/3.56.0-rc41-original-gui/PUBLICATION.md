# 3.56.0-zh-CN.rc.41 发布回读

- [公开预发布](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.41)，Release ID `462569527`，发布时间 `2026-11-29T18:31:56Z`。
- 标签直接指向产品提交 `1bdee8d612f790f82fe41f8326fad1f79b3856ef`，官方 3.56.0 基线为 `ca4958f2cf98d5e787a2a3fa37efb497e4903902`。
- 五平台原包构建：[run 46290063631](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/46290063631)，构建控制提交 `f000397669758e2ee6d2092985df7345fbb80b99`。
- 原包晋级：[run 46295563729](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/46295563729)，晋级控制提交 `0f8af93b214069ab9921ff5f2e5687c7b7b5227f`。该次仅补发布文字和回归检查，没有重新构建。
- 发布后回读：`draft=false`，`prerelease=true`；Latest 仍为 `3.53.0-Codex-AI-zh-CN`（ID `399756372`），未变更旧发布。
- 五个公开 ZIP 和校验清单已完整重新下载；所有大小、SHA-256 与原始构建工件一致。结果见 [public-readback.json](public-readback.json)，五包清单见 [SHA256SUMS.txt](SHA256SUMS.txt)。
- 原始聚合自动验收记录已保存为 [native-release-evidence.zip](native-release-evidence.zip)，原始外层 SHA-256：`6d61e8c84408371486cd6227cbc9c8624ea99a9d8ee5d54ec126738a7a7f2c15`。

## 验收边界

五平台均完成原生构建和原包自动验收。Linux AMD64 原包在 Debian 13 x86_64 桌面完成主界面、机翼平面形页目视抽查，以及中文目录另存为、新建后重开、用户名称和尺寸回读。[原始窗口图与检查说明](README.md)。

这不是全部页面或功能的 GUI 全测。Windows、macOS、Linux ARM64 GUI 未作同范围验收。两项 XML 实体名称边界未执行，不计入通过范围。Windows 非 UTF-8 区域下的 CRT、目录模式及普通/多实体 STL 中文路径原包回归见 [windows-native-regression.zip](windows-native-regression.zip)。
