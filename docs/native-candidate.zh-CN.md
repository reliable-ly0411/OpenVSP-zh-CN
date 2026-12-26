# 3.56.0-zh-CN.rc.44 候选核对清单

> **历史记录**　下表只对应未晋级的构建 #61。2026-12-22 公开的 [3.56.0 RC 44](../README_zh-CN.md#3560-zh-cnrc44) 使用[构建 #63 的五个原包及同批清单](https://github.com/reliable-ly0411/OpenVSP-zh-CN/releases/tag/3.56.0-zh-CN.rc.44)，校验时请以该预发布页为准。

**[构建 #61](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884) 失败，未归集，不能晋级。** [汉化源码与构建流程](https://github.com/reliable-ly0411/OpenVSP-zh-CN/commit/a0000190cd9f747a6418304af3888ef64808dff9)同为 `a0000190cd9f747a6418304af3888ef64808dff9`。
[官方标签 OpenVSP_3.56.0](https://github.com/OpenVSP/OpenVSP/tree/OpenVSP_3.56.0) 对应 `ca4958f2cf98d5e787a2a3fa37efb497e4903902`。

五份原包各通过 15 项原生检查。下表链接指向同次作业，摘要取自内层 ZIP。各原始报告的目视状态仍为 `pending`。

| 原包及作业 | ZIP SHA-256 | 实际结果 |
|---|---|---|
| [OpenVSP-3.56.0-Ubuntu-24.04_amd64-zh-CN.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884/job/156993713068) | `5b12b53c283e7a75c0a2f5ac5b406f862b546ef3174e9b15c85f2e47ff91b0bf` | 成功，主窗、机翼、名称及特殊路径已复核 |
| [OpenVSP-3.56.0-Ubuntu-24.04_arm64-Python3.12-zh-CN.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884/job/156993713003) | `3ff86ac43dcd726653a1a3d3c44497d332cfb632fcc0b3540d3c54533c35caa0` | 成功，已审原图，未验桌面交互 |
| [OpenVSP-3.56.0-win64-Python3.11-zh-CN.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884/job/156993712975) | `9b8ee77e2c640c14fb5d787ab256be0fe1371073ba4fc647120f09d83ac16dc3` | 失败，未取得窗口图像 |
| [OpenVSP-3.56.0-macos-15-ARM64-Python3.11-zh-CN.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884/job/156993712958) | `c2e38a87849abc4f0925885e6d7b6038f2affc77f43f12bd8de95be63ca29813` | 作业成功，机翼 EPS 中文笔画粘连 |
| [OpenVSP-3.56.0-macos-15-intel-X64-Python3.11-zh-CN.zip](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50863856884/job/156993712974) | `bd6ecd31f9d89b2c9bf669e7fcbbf9c18d7faa8032f5888006ba06db27288282` | 作业成功，机翼 EPS 中文笔画粘连 |

[同机原包对照](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/50881011143)也以失败结束。仅按同版、同机、同输入和操作逐项判定。

- **共同失败**　Windows 主窗、机翼、普通路径机翼树导出均退出 3221226525，特殊路径机翼树均退出 2。各项双侧提示同类，未见汉化加重。两种 Mac 的主窗和部分数值框均有裁切。
- **汉化加重**　两种 Mac 的机翼 EPS 中“质量”“属性”等中文标签笔画粘连，须用修复后的原包分别复核。
- **未观察**　Windows 普通路径另存重开和中文特殊路径读取成功。特殊目录写入、窗口目视和 14 名称树对照未完成，机翼样本不能替代名称样本。
- **历史限制**　Ubuntu AMD64 原包及同版官方对照本次各连续通过前 232 项。早期 Linux 额外崩溃原因仍未确定，保留晋级阻止条件。

源码仓库的手动对照入口 `native-pair.yml` 当前仅核准构建 #61 的 Windows x64、macOS ARM64 和 Intel 原包。
换批须重新核对构建来源、官方包与汉化包摘要、平台、样本和操作条件，再确认脚本适用范围。仅更新 `scripts/pair/pins.json` 不足以确认可比性。
不得沿用旧结果、拼包或用本表代替[五平台原包验收与发布校验](RELEASING.zh-CN.md#两阶段发布)。
