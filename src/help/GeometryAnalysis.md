---
lang: zh-CN
title: '几何分析'
---

几何分析管理器用于配置和执行飞机设计流程中常见的多种几何分析任务。

每次运行都会将计算结果保存为以该工况命名的 Result。点击 *Show Results* 或选择 Analysis > Results...
打开[结果查看器](ResultsViewer.md)，可区分同类分析的不同工况，也可绘制同一工况历次运行的结果。

每项任务都要指定所需几何体。主几何体可以是集合、模式或单个组件；需要次几何体时，
它可以是集合、单个组件，特殊情况下也可直接指定点或平面。

部分任务要求特定几何体类型。例如，用于计算擦尾角的“两点平面接触角”要求次输入为
两点地面辅助几何体。各任务要求如下：

| 几何分析类型 | 主几何体 | 次几何体 |
|:-------------|:---------|:---------|
| [湿表面积与体积](#wetted-area-and-volume) | 任意 | 不需要 |
| [平面切片](#planar-slice) | 任意 | 不需要 |
| [投影面积](#projected-area) | 任意 | 任意 |
| [质量特性](#mass-properties) | 任意 | 不需要 |
| [外部干涉](#external-interference) | 任意 | 任意 |
| [自身外部干涉](#self-external-interference) | 任意 | 不需要 |
| [包容干涉](#packaging-interference) | 任意 | 任意 |
| [平面最小最大距离](#plane-minmax-distance) | 任意 | ZGround、起落架或三点地面平面 |
| [两点平面接触角](#plane-2pt-angle-contact) | 任意 | 两点地面平面 |
| [一点平面接触角](#plane-1pt-angle-contact) | 任意 | 一点地面平面 |
| [后倾角](#tipback-angle) | 两点地面平面 | 不需要 |
| [侧翻角](#tipover-angle) | 两点地面平面 | 不需要 |
| [重量分配](#weight-distribution) | 三点地面平面 | 不需要 |
| [地面机动性](#ground-maneuverability) | 任意 | 三点地面平面 |
| [复合净空包络](#composite-clearance-envelope) | 任意 | 三点复合净空包络 |
| [从点可见性](#from-point-visibility) | 任意 | XYZ、人体几何体或普通几何体 |
| [观察方向可见性](#look-at-visibility) | 任意 | 不需要 |
| [扫掠体积](#swept-volume) | 任意 | 任意或铰链几何体 |
| [风险角](#risk-angle) | 任意 | 旋转部件碎片或甩出桨叶 |
| [气动中心](#aero-center) | 机翼 | 不需要 |

<span id="wetted-area-and-volume"></span>

## 湿表面积与体积

使用 CompGeom 计算主几何体修剪后的外形表面（OML），并由此计算湿表面积和体积。
由于先执行修剪，几何体集合可以包含负几何组件。

<span id="planar-slice"></span>

## 平面切片

计算主几何体的截面积分布。该计算不生成 OML，但仍会正确处理负几何组件。

<span id="projected-area"></span>

## 投影面积

计算主几何体沿指定方向的投影面积。还可由次几何体定义边界并计算有界投影面积，
也可以计算主几何体或次几何体的凸包投影。

<span id="mass-properties"></span>

## 质量特性

计算主几何体的质量、质心和惯量。几何体修剪后的 OML 按每个组件设置的面密度参与计算，
组件体积按体密度参与计算。组件重叠时采用优先级最高组件的密度。管线几何体使用线密度。
任何对象还可包含用户直接指定的质量特性，并一并计入结果。

<span id="file-export"></span>

## 文件导出

湿表面积与体积、平面切片、投影面积和质量特性分析可以输出与 CompGeom、Planar Slice、Projected Area 和
Mass Properties 窗口相同的文件。分析选项底部的 File Export 区域为每个文件提供开关、文件名和选择其他文件名的按钮。
开启后，每次执行分析都会写入相应文件。新建分析时，所有开关默认关闭。

| 几何分析类型 | 文件 | 开关参数 | 文件类型 | 默认后缀 |
|:---|:---|:---|:---|:---|
| 湿表面积与体积 | .txt | `CompGeomTxtFileFlag` | `COMP_GEOM_TXT_TYPE` | `_CompGeom.txt` |
| 湿表面积与体积 | .csv | `CompGeomCsvFileFlag` | `COMP_GEOM_CSV_TYPE` | `_CompGeom.csv` |
| 平面切片 | .txt | `SliceTxtFileFlag` | `SLICE_TXT_TYPE` | `_Slice.txt` |
| 投影面积 | .csv | `ProjAreaCsvFileFlag` | `PROJ_AREA_CSV_TYPE` | `_ProjArea.csv` |
| 质量特性 | .txt | `MassPropTxtFileFlag` | `MASS_PROP_TXT_TYPE` | `_MassProps.txt` |

默认文件名由去掉 `.vsp3` 的模型文件名、下划线、将空格替换为下划线后的分析名称和上表后缀组成。
例如，模型 `MyPlane.vsp3` 中的分析 `Wet Area` 在模型所在目录生成 `MyPlane_Wet_Area_CompGeom.txt`。
另选文件名时，模型会保存相对于模型文件的路径。

通过 API 操作时，这些开关位于分析的 `InterferenceCase` 参数组。使用上表中的文件类型，调用
`SetGeometryAnalysisFileName` 和 `GetGeometryAnalysisFileName` 设置和读取文件名。

<span id="external-interference"></span>

## 外部干涉

检查主、次几何体是否彼此外置而不相交。检查前分别对两个集合执行 CompGeom，得到各自
修剪后的 OML，因此两侧集合均可包含负几何组件。

<span id="self-external-interference"></span>

## 自身外部干涉

检查主几何体的所有曲面是否彼此外置。此分析不执行 CompGeom，因此不能考虑负几何组件，
也不需要次几何体。

需要检查多个简单组件之间，或由对称生成、螺旋桨等复杂组件内部多个曲面之间的外部干涉时，
应使用本分析，而不是[外部干涉](#external-interference)。

<span id="packaging-interference"></span>

## 包容干涉

检查次几何体是否完全包含在主几何体内。检查前分别对两侧集合执行 CompGeom 并计算修剪后的
OML，因此两侧都可以包含负几何组件。

<span id="plane-minmax-distance"></span>

## 平面最小最大距离

计算主几何体相对次几何体所定义平面的最小和最大高度。计算距离前先对主集合执行 CompGeom，
得到修剪后的 OML，因此主集合可包含负几何组件。静态参考平面可以是 Z 常数平面、起落架组件
的标称地面平面，或三点地面辅助几何体。

<span id="plane-2pt-angle-contact"></span>

## 两点平面接触角

计算地面平面绕次几何体指定轴旋转时，与主几何体首次接触的角度。计算前对主集合执行
CompGeom 以得到修剪后的 OML；次几何体必须是两点地面辅助几何体。

若指定接触点是具有串列多轮的转向架，旋转首先绕两转向架枢轴的连线进行，直至达到最大枢转角；
超过该限制后，转向架保持最大枢转角，旋转轴改为相应车轮轴线的连线。对于非串列多轮接触点，
旋转始终绕车轮轴线连线进行。

<span id="plane-1pt-angle-contact"></span>

## 一点平面接触角

计算地面平面绕次几何体指定滚转轴旋转时，与主几何体首次接触的角度。计算前对主集合执行
CompGeom；次几何体必须是一点地面辅助几何体。

滚转轴穿过指定起落架最外侧接触点，并在地面平面内指向前方。

<span id="tipback-angle"></span>

## 后倾角

计算绕起落架枢轴连线、从竖直方向指向质心的角度。枢轴点和质心包络由两点地面辅助几何体指定，
不需要次几何体。分析会计算质心包络八个角点以及标称质心位置的后倾角。

<span id="tipover-angle"></span>

## 侧翻角

计算绕起落架接触点连线、从竖直方向指向质心的角度。接触点和质心包络由两点地面辅助几何体指定，
不需要次几何体。分析会计算质心包络八个角点以及标称质心位置的侧翻角。

<span id="weight-distribution"></span>

## 重量分配

计算主几何体所定义各接触点承担的重量比例。接触点和质心包络由三点地面辅助几何体指定，
不需要次几何体。

<span id="ground-maneuverability"></span>

## 地面机动性

计算主几何体扫过的最大圆弧，以及次几何体指定的起落架接触点地面轨迹。计算前对主集合执行
CompGeom。次几何体必须是三点地面辅助几何体。允许转向角最大的接触点视为可转向起落架，
程序采用能产生最小转弯半径的转向角，但不超过其转向角限制。

<span id="composite-clearance-envelope"></span>

## 复合净空包络

计算主几何体与次几何体指定的复合净空包络之间的最小离地间隙。计算前对主集合执行 CompGeom。
次几何体必须是三点复合净空包络辅助几何体。

<span id="from-point-visibility"></span>

## 从点可见性

该分析支持连续和离散两种模式。连续模式计算从空间指定点看到的可见域或遮挡域；离散模式沿
一组指定方向计算从该点出发的可见性。

计算前对主集合执行 CompGeom 以得到修剪后的 OML；次几何体用于指定观察点。

<span id="look-at-visibility"></span>

## 观察方向可见性

计算从指定方向观察模型时的可见性。计算前对主集合执行 CompGeom，因此可包含负几何组件。

结果包括按曲面、标签和子曲面统计的可见湿表面积、可见投影面积及等效太阳能面积。
观察方向以模型坐标下的方位角和仰角指定，即从驾驶员视角看，向上和向右为正。

等效太阳能面积利用用户指定的玻璃或光学涂层折射率，计算菲涅耳反射修正后的太阳能电池有效面积。

<span id="swept-volume"></span>

## 扫掠体积

执行类似[外部干涉](#external-interference)的检查，但在干涉检查前先计算次几何体的线性扫掠体积。
与[外部干涉](#external-interference)分析一样，分别对主、次集合执行 CompGeom 以计算各自修剪后的 OML，因此两侧都可以包含负几何组件。

若次几何体是启用直线运动的铰链几何体，扫掠位移直接取自该对象；否则由用户提供位移方向。
可分别指定正、负扩散角，使扫掠方向绕 X、Y 或 Z 轴旋转。典型问题中，X 扩散控制前视图方向，
Y 扩散控制侧视图方向。

<span id="risk-angle"></span>

## 风险角

按 FAA AC 20-128A 的定义，计算旋转机械甩出碎片与几何体发生干涉时的平移风险角（度）。
若碎片轨迹未命中目标，风险角为零；分析还会给出碎片释放角的边界。

计算前对主集合执行 CompGeom。次几何体用于描述碎片，必须是 AC 20-128A 旋翼碎片或
AC 25.905-1 甩出桨叶辅助几何体。

<span id="aero-center"></span>

## 气动中心

计算单个机翼几何体的不可压缩气动中心。分析调用 VSPAERO，分别在迎角 0° 和 1° 下运行，
利用两种工况的力与力矩系数变化，求出孤立升力面的气动中心位置。

分析采用基于组件细分分辨率的薄曲面表示，在 Mach=0、ReCref=1e7 和刚性尾迹条件下运行，
并且只使用无黏力与力矩系数进行计算。
