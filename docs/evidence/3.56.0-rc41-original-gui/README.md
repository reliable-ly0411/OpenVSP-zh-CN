# 3.56.0 RC41 原包界面短验

- 产品：`1bdee8d612f790f82fe41f8326fad1f79b3856ef`，官方 3.56.0 基线 `ca4958f2cf98d5e787a2a3fa37efb497e4903902`。
- 构建：[46290063631](https://github.com/reliable-ly0411/OpenVSP-zh-CN/actions/runs/46290063631)，控制提交 `f000397669758e2ee6d2092985df7345fbb80b99`。
- 被检查的原 ZIP：`OpenVSP-3.56.0-Ubuntu-24.04_amd64-zh-CN.zip`，SHA-256 `f3c8cd511cf19dd456d4152265bf45169b79f3aa71d0a2b5325a77a165f07bab`。
- 检查宿主：Debian 13 x86_64 云桌面。运行的是上述 ZIP 解压出的程序，未重编译、未修改资源。并不等于 Ubuntu 桌面实机验收。
- 图像是实际应用窗口的原始截图，不是合成界面；图像字节及尺寸见 `provenance.json`。

## 已通过

1. 主窗口菜单、几何体树和文件选择器显示中文；主窗口能显示合成机身与机翼，执行“全部适合窗口”后模型完整可见。
2. 机翼“平面形”页的总平面形、翼尖处理、根部安装角、网格细分控制和机翼扭转控制文字清楚，没有遮挡相应数值和操作区域。
3. 从中文目录 `中文目录 100%` 打开合成模型，在 GUI 另存为 `界面保存 中文100%.vsp3`，新建空模型后重新打开该文件。
4. 重开后用户名称 `用户模型_7` 与 `Wing` 保留，后者没有被误翻译成界面术语；机身设计长度仍为 12.50000。
5. 再由随包 `vspscript` 只读回读 GUI 保存结果，确认两项几何体名称与长度。见 `gui-readback.as`、`gui-readback.log`。保存模型 SHA-256：`1647d794eeecf2b4afd5a68c2902b92c37a6725b5688da71ed731a94103fea2e`。

## 原图

主窗口（模型重开并适合窗口）：

![主窗口](rc41-main-after-reopen.jpg)

机翼平面形完整窗口：

![机翼平面形](rc41-wing-after-reopen.jpg)

模型树中的中文名称和原始名称：

![模型名称](rc41-names-after-reopen.jpg)

## 范围

这是晋级前的指定页面短验，不是全部窗口、全部功能或五平台 GUI 全测。Windows、macOS、Linux ARM64 的自动原包测试记录由同一构建保存；这里的 Linux AMD64 界面结果不替代其桌面验收。官方 XML 实体名称边界仍是已知未覆盖项。

## 关联的 Windows 原包回归

同一构建的 `native-unicode-win64` 工件原字节保存在 [windows-native-regression.zip](windows-native-regression.zip)，SHA-256 `c5a36b8c350ec5c04bd5cbbbeae8ca9ce1ebe4b191845dfd2d1802982849311a`。

- 实际 Windows ACP 1252 / OEM 437：CRT 路径16项通过，目录/文件名扫描10项通过；对照官方代码的文件名异常也已实际复现。
- 最终产品原包执行普通 STL 和 Multi-Solid STL 两个入口，目录和文件名均含中文。普通模式输出544个有效三角形、1实体、163601字节；多实体模式输出544个有效三角形、2实体、163684字节。
- `stl-modes.json` 绑定产品提交、实际可执行文件与脚本哈希，并记录两个独立输出文件的哈希。它不是仅凭脚本退出码判断导出成功。
- 以上是自动原包测试，不是 Windows GUI 实测。
