---
lang: zh-CN
title: 'OpenVSP 中文帮助'
---

> **汉化说明：本项目提供非官方简体中文界面与帮助文档。**
> OpenVSP 原始软件的版权和作者归属仍属于 NASA/OpenVSP 原作者及贡献者，
> 本汉化不改变原项目的 NOSA 1.3 许可与归属。

OpenVSP 是一款面向概念设计的参数化几何建模工具。程序采用直观的图形界面，
多数常用操作无需额外说明即可完成。

内置帮助提供高级功能说明。目录中标有「中文」的条目提供简体中文，其他条目保留上游英文。

<a id="using-openvsp"></a>

## 使用 OpenVSP

- [鼠标与键盘](MouseKeyboard.md)

<a id="tools"></a>

## 工具

- [高级参数链接（中文）](AdvLink.md)
- [属性浏览器（中文）](AttributeExplorer.md)
- [CFD 网格](CFDMesh.md)
- [面向 POGS 的 OpenVSP](POGS.md)
- [几何分析（中文）](GeometryAnalysis.md)
- [结果查看器（中文）](ResultsViewer.md)
- [集合编辑器（中文）](SetEdit.md)
- [VSPAERO 结果（中文）](VSPAEROResults.md)
- [波阻](WaveDrag.md)

<a id="components"></a>

## 组件

OpenVSP 使用一组参数化组件描述几何体。每种组件有特定用途，可按需加入模型。

<a id="assemblies-and-mechanisms"></a>

### 组合与机构

- [空白组件（中文）](Blank.md)
- [铰链（中文）](Hinge.md)

<a id="geometry"></a>

### 几何组件

- [机翼](Wing.md)
- [机身与堆叠几何体（中文）](FuselageStack.md)
  - [发动机模型（中文）](EngineModel.md)
  - [堆叠几何预设（中文）](StackPresets.md)
  - [锯齿边缘（中文）](Chevron.md)
- [螺旋桨](Propeller.md)
- [椭球体（中文）](Ellipsoid.md)
- [Cobra（中文）](Cobra.md)
- [吊舱（中文）](Pod.md)
- [旋转体（中文）](BOR.md)
- [起落架（中文）](Gear.md)
- [人体（中文）](Human.md)

<a id="scripted-components"></a>

### 脚本组件

- [自定义组件](Custom.md)

<a id="datcom-components"></a>

### DATCOM 组件

这些组件按 DATCOM 输入的方式布置几何体，控件沿用相应名称列表（namelist）中的输入变量名。

- [MDC_BOD](MdcBod.md)
- [MDC_PROTUB](MdcProtub.md)
- [MDC_INLET](MdcInlet.md)
- [MDC_FIN](MdcFin.md)

<a id="special-geometry"></a>

### 特殊几何组件

- [保形组件（中文）](Conformal.md)
- [管线（中文）](Routing.md)
- [克隆（中文）](Clone.md)
- [辅助几何体](Auxiliary.md)

<a id="meshes-and-imported-geometry"></a>

### 网格与导入几何体

- [网格（中文）](Mesh.md)
- [多边形网格（中文）](NGonMesh.md)
- [点云（中文）](PtCloud.md)
- [线框（中文）](Wire.md)

<a id="shared-capabilities"></a>

### 通用功能

- 通用组件标签页
  - [常规（中文）](GenTab.md)
  - [变换（中文）](XFormTab.md)
  - [质量（中文）](MassTab.md)
  - [子曲面（中文）](SubTab.md)
- [截面曲线](XSecCurves.md)
- [翼型（中文）](Airfoils.md)
- [截面蒙皮（中文）](XSecSkinning.md)
