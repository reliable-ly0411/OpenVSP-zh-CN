---
lang: zh-CN
title: '人体（Human）'
---

Human 组件用于建立飞行员、乘客或地勤人员的人体模型：按人群统计数据确定尺寸，并逐个关节设置姿态。外形来自成年人体扫描的统计模型，只需性别、身高、身体质量指数、年龄和坐高等少量输入，即可生成完整、逼真的人体。体内骨架可将人体调整为站立、坐姿等姿态。可从 17 种预设姿态开始调整，其中大部分来自已发表的测量数据。结果为带有质量、体积及设计眼点的封闭三角网格或一组封闭曲面，可用于检查容纳空间、触及范围、可视性和质量特性。

| 主题 | 选项卡 |
|:-----|:-------|
| [快速入门](#quick-start) | |
| [表示方式](#representation) | Anthropometric（人体测量） |
| [单位](#units) | Anthropometric（人体测量） |
| [体型尺寸](#body-size) | Anthropometric（人体测量） |
| [原点与坐标轴](#origin-and-axes) | |
| [预设](#presets) | Pose（姿态） |
| [关节角](#joint-angles) | Pose（姿态） |
| [人体如何随骨架变形](#how-the-body-follows) | Pose（姿态） |
| [设计眼点](#design-eye) | |
| [人体参与的分析](#the-human-in-analyses) | |
| [脚本](#scripting) | |
| [参考文献](#references) | |

Gen、XForm 和 Mass 是所有组件共有的选项卡，参见 [Gen](GenTab.md)、[XForm](XFormTab.md) 和 [Mass](MassTab.md)。Human 没有 Sub 选项卡。

<a id="quick-start"></a>
## 快速入门

<a id="a-standing-person"></a>
### 站立人体

1. 在 Anthropometric 选项卡选择 *Gender（性别）*，再将 *Length Unit（长度单位）* 和 *Mass Unit（质量单位）* 设为模型使用的单位。
2. 设置 *% Stature（身高百分位）* 和 *% BMI（BMI 百分位）*，或直接输入 *Stature（身高）* 和 *Mass（质量）*。
3. 保持初始姿态；新建人体默认为站立。
4. 在 XForm 选项卡放置人体。原点在腰部关节，因此应设置腰部位置，而不是脚部位置。

<a id="a-seated-occupant"></a>
### 坐姿乘员

1. 选择 *Gender*，再设置与模型一致的 *Length Unit* 和 *Mass Unit*。
2. 与站立人体相同，设置体型尺寸。
3. 在 Pose 选项卡选择坐姿 *Preset（预设）*，如 SEATED ERECT、PASSENGER、DRIVER 或 PILOT，点击 *Set（应用）*，再调整各关节以适配座椅。
4. 通过 XForm 选项卡按腰部关节位置放置人体（图 3）。若座椅后倾，可用 *YRot* 调整俯仰角。为其附加 Super Cone Auxiliary 组件可以显示视场，参见[设计眼点](#design-eye)。

<a id="representation"></a>
## 表示方式

*Shape* 用于选择人体的几何表示方式。

- MESH 是默认选项，使用人体模型本身的三角网格。
- SURFACE 由 20 个相互重叠的封闭曲面组成，分别为躯干、头颈，以及两侧各自的手臂、手掌、拇指、其余四指、腿和脚（图 1）。每个部位都伸入相邻部位，其并集构成封闭人体。CompGeom 和 CFD Mesh 会像处理机翼与机身那样求出各部位的交线。除各部位的封闭端外，曲面处处光滑。与网格的偏差通常在半毫米以内，几乎所有位置都在几毫米以内。差异最大处在姿态引起的身体挤压部位，例如坐姿时的腹股沟。脚趾相连，足部曲面跨过趾缝。双眼是头部曲面上的固定点。

![图 1. 人体曲面](images/Human_surface.png "图 1. 人体曲面")

*图 1. SURFACE 人体的各部位以不同颜色显示，包括躯干、头颈，以及两侧各自的手臂、手掌、拇指、其余四指、腿和脚。*

两种表示使用相同的体型、骨架和四面体网格，姿态同步变化，见[人体如何随骨架变形](#how-the-body-follows)。
两者的 Volume 及 Auto Density 给出的密度都以网格为准。曲面并集与网格的体积差不到 1%（默认人体为 0.2%）。
需要曲面时（见[人体参与的分析](#the-human-in-analyses)），或导出 STEP、IGES 等光滑几何体时，使用 SURFACE。其余情况使用 MESH。

选择 SURFACE 时，Gen 选项卡中的 *Num_U* 和 *Num_W* 指定各曲面片纵向和周向的点数，默认均为 3。

<a id="units"></a>
## 单位

*Length Unit* 和 *Mass Unit* 指定构建人体时使用的单位，而非仅改变显示单位。人体按所选长度单位中的身高建模，因此一个身高 1.756 m 的男性，在 Length Unit 为 M 时高 1.756 个模型单位，为 FT 时高 5.76 个模型单位。应与模型其他部分的单位一致。默认值为 FT 和 LBM。

改变长度单位会保持人体的实际尺寸：身高百分位不变，身高数值换算为新单位。改变质量单位会换算质量数值。

XForm 选项卡的 *Scale（缩放）* 对人体无效；人体尺寸仅由身高和长度单位决定。

<a id="body-size"></a>
## 体型尺寸

人体外形采用密歇根大学交通研究所（UMTRI）Matthew P. Reed 开发的 Human Shapes 统计体型模型（humanshape.org），已获使用许可 [1, 2]。与 UMTRI 的其他体型模型一样 [3]，该模型通过主成分分析拟合数百名成年人的激光扫描数据，根据身高、身体质量指数、坐高与身高之比和年龄，预测整个身体的皮肤和关节中心。身体各点的位置是这些输入及 BMI 与年龄乘积的线性函数，因此任一输入变化时，体型都能平滑变化。Anthropometric 选项卡的控件可描述成年人体型的大部分差异。

| 控件 | 参数 | 默认值 | 范围 | 含义 |
|:-----|:-----|:-------|:-----|:-----|
| Gender | `GenderFlag` | MALE | | 选择人体模型及对应的人群统计数据。 |
| Stature | `Stature` | 第 50 百分位 | 第 5 至第 95 百分位 | 站立身高，使用所选长度单位。 |
| % Stature | `Stature_pct` | 0.5 | 0.05 - 0.95 | 以小数表示的身高百分位。 |
| BMI | `BMI` | 第 50 百分位 | 16 - 55 | 身体质量指数，kg/m^2。 |
| % BMI | `BMI_pct` | 0.5 | 0.05 - 0.95 | 以小数表示的 BMI 百分位。 |
| Mass | `Mass` | | | 体重，使用所选质量单位。 |
| Age | `Age` | 30 | 18 - 80 | 年龄，单位为岁。 |
| Sitting H / H | `SitFrac` | 0.51 | 0.4 - 0.6 | 坐高除以身高。 |
| Volume | `Volume` | | | 输出：当前姿态下人体的体积。 |
| Auto Density | `AutoDensity` | 开启 | | 将 Mass 选项卡的密度设为 Mass / Volume。 |

<a id="stature-and-bmi"></a>
### 身高与 BMI

身高和 BMI 均有数值与百分位两种表示；设置其中一个，另一个随之变化。百分位来自美国 2011—2014 年 NHANES 调查中 20 岁及以上成年人的数据，男性和女性分别统计 [4]：

| 百分位 | 男性身高，mm | 女性身高，mm | 男性 BMI | 女性 BMI |
|:-------|:-------------|:-------------|:---------|:---------|
| 第 5 百分位 | 1634 | 1498 | 20.7 | 19.6 |
| 第 50 百分位 | 1756 | 1619 | 27.7 | 27.7 |
| 第 95 百分位 | 1881 | 1735 | 39.8 | 43.3 |

程序在表列百分位（5、10、15、25、50、75、85、90、95）之间平滑插值。切换 *Gender* 会保持百分位不变，因此第 95 百分位男性会变为第 95 百分位女性，身高也会降低。*Stature* 的上下限是所选性别的第 5 和第 95 百分位身高。

这些百分位针对一般成年人群。按职业选取的人群会有差异，例如军用航空机组人员经过体型筛选，体型更瘦。此时应采用对应人群的调查数据设置 *Stature* 和 *Mass*（或 *BMI*），如美军的 ANSUR II 调查 [5]。百分位控件随后会显示该个体在一般人群中的位置。

质量、BMI 和身高的关系为：

$$
\mathrm{BMI} = \frac{m}{h^2}
$$

其中质量 $m$ 以千克计，身高 $h$ 以米计。设置 *Mass* 会确定 BMI；设置 *BMI* 或 *% BMI* 会确定质量。改变身高时保持 BMI 不变并改变质量，因此同样体型的人越高，质量也越大。

<a id="age-and-sitting-height"></a>
### 年龄与坐高

*Age* 和 *Sitting H / H* 改变体型，但不改变身高。较大的坐高比会使躯干更长、腿更短。年龄对体型的影响程度取决于 BMI。除非已知目标人体与默认情况不同，否则保持两者默认值即可。

<a id="volume-and-density"></a>
### 体积与密度

*Volume* 是当前姿态下封闭人体的体积，单位为所选长度单位的立方。开启 *Auto Density* 时，Mass 选项卡中的人体密度被设为 *Mass* / *Volume*，使模型的质量特性在正确位置计入人体质量。关闭后可手动指定密度。

关节大幅弯曲时，周围软组织受到挤压，因此体积随姿态变化。默认人体坐姿时的体积比站立时小 6% 至 7%，下蹲时最多减少 11%（见[人体如何随骨架变形](#how-the-body-follows)）。开启 *Auto Density* 后，质量保持不变，密度相应增大。

<a id="origin-and-axes"></a>
## 原点与坐标轴

人体面朝 $-X$，$Z$ 向上，人体右侧朝 $+Y$，与坐在机头朝 $-X$ 的飞机中的飞行员方向一致（图 2）。原点位于腰部关节，不随姿态改变：站立时双腿从腰部向下伸展，坐姿时在腰部前方弯折（图 3）。放置坐姿乘员时应以腰部关节为定位点，而非座椅或脚部。

![图 2. 人体坐标轴](images/Human_axes.png "图 2. 人体坐标轴")

*图 2. 新建人体、腰部关节处的原点及坐标轴。人体面朝 $-X$，右手朝 $+Y$。*

![图 3. 站立与坐姿](images/Human_seated.png "图 3. 站立与坐姿")

*图 3. 新建人体的默认站姿与 Sitting 预设坐姿。两种姿态的原点均位于身体同一点。*

<a id="presets"></a>
## 预设

人体沿骨架各关节弯曲。在 Pose 选项卡顶部选择 *Preset*，点击 *Set* 即可应用标准姿态（图 4、图 5）。Set 会替换所有关节角，并按姿态需要打开或关闭 *R/L Sym*。先选择预设，再做调整。脚本可将下表中的枚举传给 `SetHumanPresetPose` 执行相同操作（见[脚本](#scripting)）。新建人体使用 STANDING 站姿。

预设尽量采用已公布的测量数据，其余按姿态名称绘制并标为「示意」。预设只调整关节。卧姿、爬行或后仰还需在 XForm 选项卡调整整个人体的俯仰角。*YRot* 设为 -90° 时人体面朝下，可用于爬行。正值使人体后仰。

| 预设 | 枚举 | 姿态 | 来源 |
|:---|:---|:---|:---|
| STANDING | `HUMAN_PRESET_STANDING` | 放松站立，双臂下垂，默认姿态 |  |
| SITTING | `HUMAN_PRESET_SITTING` | 坐姿，双手放在大腿上 | 示意 |
| SEATED ERECT | `HUMAN_PRESET_SEATED_ERECT` | 人体测量用坐姿，大腿和前臂水平 | [5] |
| PASSENGER | `HUMAN_PRESET_PASSENGER` | 放松的汽车乘客 | [6] |
| DRIVER | `HUMAN_PRESET_DRIVER` | 汽车驾驶员，双手握方向盘 | [7] |
| PILOT | `HUMAN_PRESET_PILOT` | 飞行员，右手握中央操纵杆，左手握油门杆，关闭 R/L Sym | 示意 |
| RECUMBENT | `HUMAN_PRESET_RECUMBENT` | 乘员躺卧座椅，例如猎户座飞船座椅 | [8] |
| NBP SKYLAB | `HUMAN_PRESET_NBP_SKYLAB` | 天空实验室测得的失重中性姿态 | [9, 10] |
| NBP ISS | `HUMAN_PRESET_NBP_ISS` | 国际空间站测得的失重中性姿态 | [11] |
| KNEELING | `HUMAN_PRESET_KNEELING` | 双膝跪地，上身直立 | [12], 示意 |
| KNEELING ONE KNEE | `HUMAN_PRESET_KNEELING_ONE_KNEE` | 左膝跪地，右脚在前，关闭 R/L Sym | [13], 示意 |
| SQUATTING | `HUMAN_PRESET_SQUATTING` | 下蹲，脚跟着地 | [12], 示意 |
| CRAWLING | `HUMAN_PRESET_CRAWLING` | 手膝着地，需将身体前倾 90° | [12], 示意 |
| FORWARD REACH | `HUMAN_PRESET_FORWARD_REACH` | 右臂前伸，掌心向下，关闭 R/L Sym | [5] |
| OVERHEAD REACH | `HUMAN_PRESET_OVERHEAD_REACH` | 右臂竖直上举，关闭 R/L Sym | [5] |
| SPAN | `HUMAN_PRESET_SPAN` | 双臂向两侧平伸，掌心向前 | [5] |
| WALKING | `HUMAN_PRESET_WALKING` | 右脚跟触地，关闭 R/L Sym | 示意 |

两种中性姿态都采用已发表的关节角，只有上臂旋转角（Shoulder IE 为 30°）按已发表的姿态图设置。中性姿态指人体在失重环境下自然放松时的姿态，是航天器工作台高度和触及范围的参考。

![图 4. 坐姿预设](images/Human_presets_seated.png "图 4. 坐姿预设")

*图 4. 应用 Set 后的坐姿和失重姿态。RECUMBENT 还需在 XForm 选项卡中随座椅一起后仰。*

![图 5. 其他预设](images/Human_presets_other.png "图 5. 其他预设")

*图 5. 应用 Set 后的站立、跪姿、下蹲、爬行和伸手姿态。CRAWLING 另在 XForm 选项卡中向前倾斜了 90°。*

<a id="joint-angles"></a>
## 关节角

角度单位均为度。名称采用解剖学术语，AB/AD 表示外展（远离身体中线）和内收，FE 表示屈曲和伸展，IE 表示内旋和外旋。Pose 选项卡先列出躯干和头部，再列出四肢。上肢和下肢的关节分别列在 Right Arm、Left Arm 以及 Right Leg、Left Leg 两列，参数名分别以 `Rt`、`Lt` 结尾。右侧肢体一列的标签同时说明左右两侧的同一行（图 6）。

![图 6. 姿态选项卡](images/Human_pose_tab.png "图 6. 姿态选项卡")

*图 6. 新建人体的 Pose 选项卡，包括预设、方法、躯干和头部、四肢。选择 FAST 时 ARAP 设置呈灰色。开启 R/L Sym 时左侧肢体控件呈灰色。*

左右两侧的角度表示相同的动作。例如 Shoulder AB/AD 取正值时，两臂各自向外抬起，左右设置相同便形成镜像。Limbs 分隔栏上的 *R/L Sym* 默认开启，左侧复制右侧设置且其控件呈灰色。关闭后可分别调整两侧。

角度范围大致依据临床测量的成人正常活动范围 [14]，个别范围为适应预设姿态而扩大。即便在允许范围内，身体不同部位也可能互相穿透（见[碰撞](#collisions)）。

<a id="torso-and-head"></a>
### 躯干和头部

| 控件 | 参数 | 默认值 | 范围 | 正角度的作用 |
|:---|:---|:---|:---|:---|
| Back | `Back` | 0 | -15 - 45 | 上身从背部中段向前弯曲。 |
| Waist | `Waist` | 0 | -15 - 45 | 上身从腰部向前弯曲。 |
| Twist | `TorsoTwist` | 0 | -45 - 45 | 骨盆保持不动，胸部向人体右侧转动。 |
| Side Bend | `TorsoBend` | 0 | -30 - 30 | 上身向人体右侧弯曲。 |
| Nod | `Nod` | 0 | -60 - 50 | 低头，下巴向下。 |
| Rotate | `RotateHead` | 0 | -80 - 80 | 头向人体右侧转动。 |
| Tilt | `HeadTilt` | 0 | -40 - 40 | 头向右肩倾斜。 |

Back 和 Waist 都使上身前倾。Back 在较高的背部中段弯曲，Waist 在腰关节弯曲（图 7）。Side Bend 平均分配在这两处。Twist 使胸部绕脊柱转动，扭转量沿脊柱长度分布，躯干平滑扭转（图 8）。这些动作都保持腿部和原点位置不变。头部在颈根处转动，颈部随之平滑弯曲。

![图 7. 背部、腰部与低头](images/Human_pose_body.png "图 7. 背部、腰部与低头")

*图 7. Back、Waist 和 Nod 分别为 30°。着色区域表示运动部位在原站姿中的位置。*

![图 8. 扭转、侧弯与头部姿态](images/Human_pose_torso.png "图 8. 扭转、侧弯与头部姿态")

*图 8. Twist 和 Rotate 为俯视图，Side Bend 和 Tilt 为人体正视图。*

<a id="arms"></a>
### 上肢

| 控件 | 参数 | 默认值 | 范围 | 正角度的作用 |
|:---|:---|:---|:---|:---|
| Shoulder AB/AD | `ShoulderABADRt` | 20 | -20 - 180 | 手臂向侧面抬起（外展）。 |
| Shoulder FE | `ShoulderFERt` | 0 | -60 - 180 | 手臂向前上方摆动（屈曲）。 |
| Shoulder IE | `ShoulderIERt` | 0 | -90 - 90 | 上臂绕自身长轴向内转动（内旋）。 |
| Elbow | `ElbowRt` | 15 | 0 - 150 | 屈肘。 |
| Forearm | `ForearmRt` | 0 | -90 - 90 | 手掌朝身体及后方转动（旋前）。 |
| Wrist FE | `WristRt` | 0 | -90 - 80 | 手向掌侧弯曲（掌屈）。 |
| Wrist Deviation | `WristDevRt` | 0 | -20 - 35 | 手向小指侧弯曲（尺偏）。 |

肩角从手臂竖直下垂的位置量起。无论体型如何，其他角度均为零时，Shoulder AB/AD 取 90° 使手臂向侧面平伸，Shoulder FE 取 90° 使手臂向前平伸（图 9）。默认情况下，手臂与人体模型一样向外张开 20°。Shoulder AB/AD 与 FE 合成一次旋转，手臂从下垂位置沿最短弧摆向侧方与前方之间的方向。两者都为 45° 时，手臂在两平面正中抬起约 64°。因此整个范围内，包括手臂正前伸或竖直上举时，这两个角度始终有效。随后 Shoulder IE 使上臂绕自身长轴转动，带动前臂和手。屈肘时最容易观察到这一动作，内旋会使前臂向内摆到身前，如图 9 所示。

抬臂时肩部也会像真实肩带一样移动。锁骨和肩胛骨的转角与手臂相对下垂位置的抬升角成正比，遵循 Holzbaur、Murray 和 Delp 上肢模型中的肩部运动节律 [15]。该模型的节律来自 de Groot 和 Brand 的测量 [16]。随手臂抬高，肩关节上移、后移并向颈部靠拢，肩顶部也随之抬起。该节律只取决于手臂抬升角，放下手臂后肩部回到原位。

*Elbow* 为上臂与前臂之间的角度，伸直时为零。屈肘时前臂在上臂所在平面内向前弯曲，保留静息状态下略向外的提携角。*Forearm* 使前臂和手绕前臂长轴转动。零位时掌心朝向大腿，屈肘 90° 时旋前使掌心朝下，手臂下垂时则使掌心向后。*Wrist FE* 使手在腕关节处向掌侧屈曲或向手背侧伸展。*Wrist Deviation* 随后使手在手掌平面内向小指侧（尺偏）或拇指侧（桡偏）摆动。手掌贴大腿时，正角度使指尖向后摆动。符号遵循国际生物力学学会（ISB）推荐的关节坐标系 [17]，屈曲、尺偏和旋前为正。

![图 9. 上肢](images/Human_pose_arm.png "图 9. 上肢")

*图 9. 肩、肘、前臂和手腕的正角度。Shoulder AB/AD、Forearm 和 Wrist FE 从正面观察，右臂运动。Shoulder FE、Elbow 和 Wrist Deviation 从人体左侧观察，左臂运动。Shoulder IE 从上方观察，右臂运动，肘角为 90°。着色区域表示手臂原来的位置。*

<a id="legs"></a>
### 下肢

| 控件 | 参数 | 默认值 | 范围 | 正角度的作用 |
|:---|:---|:---|:---|:---|
| Hip AB/AD | `HipABADRt` | 0.5 | -30 - 45 | 腿向侧面摆动（外展）。 |
| Hip FE | `HipFERt` | 2.5 | -30 - 130 | 腿向前摆动（屈曲）。 |
| Hip IE | `HipIERt` | 0 | -45 - 45 | 大腿绕自身长轴向内转动（内旋）。 |
| Knee | `KneeRt` | 0 | 0 - 140 | 屈膝，脚向后移动。 |
| Ankle | `AnkleRt` | 0 | -50 - 35 | 抬起脚尖（背屈）。 |

髋关节采用 ISB 髋关节坐标系的转动顺序 [18]。腿先按 Hip FE 向前摆动，再从该位置按 Hip AB/AD 向外摆动，最后按 Hip IE 绕自身长轴旋转。因此在坐姿下，Hip AB/AD 使双膝按设定角度向外张开，Hip IE 则使小腿摆动。大腿内旋时脚向外摆动（图 10）。

![图 10. 下肢](images/Human_pose_leg.png "图 10. 下肢")

*图 10. 髋、膝和踝关节的正角度。Hip AB/AD 和 Hip IE 从正面观察，右腿运动。Hip FE、Knee 和 Ankle 从人体左侧观察，左腿运动。*

<a id="collisions"></a>
### 碰撞

骨架不检查碰撞，因此手臂可能穿过躯干，一条腿也可能穿过另一条腿。复杂姿态需要目视检查。身体部位相互挤压时，例如坐姿下腹部压在大腿上或下蹲时小腿紧贴大腿，两处皮肤会互相重叠，无法模拟受压变平。

旧版 OpenVSP 保存的文件会保留原关节角数值，并按本页所述方式解释。肩角和髋角从竖直方向量起，按上述规则组合，腕部屈曲取正值。旧版保存的姿态可能需要调整。

<a id="how-the-body-follows"></a>
## 人体如何随骨架变形

皮肤平滑跟随骨骼运动，肘或髋弯曲时周围的软组织也会变形。人体内部采用四面体网格，在皮肤内侧以 40 mm 间距布置格点，形成约 37,000 个四面体。网格顶点包括皮肤顶点和各骨骼上的点。该网格只构建一次，供男女各种体型共用。网格镜像对称，因此对称姿态会产生对称的人体。网格顶点与皮肤一起随体型变化。

调整姿态时，各骨骼上的点随骨骼移动，四面体网格的其余部分随之变形。上臂、前臂、大腿、脊柱和颈部等发生扭转的部位沿骨骼长度分配扭转量。皮肤和 SURFACE 的曲面控制点跟随各自所在的四面体，因此网格和曲面的姿态一致。

*Method* 选择四面体网格的变形方法，另一种方法的设置呈灰色。

- FAST 为默认方法，即快速自动蒙皮变换 [19]。每个网格点按在体内平滑衰减的有界双调和权重 [20] 混合各骨骼运动。FAST 还会求解附加权重对应的运动，使变形尽可能接近刚体运动。*FAST It.* 为迭代次数，默认为 30。默认人体的每次姿态计算仅需几毫秒，拖动滑块时即可更新姿态。
- ARAP 是尽可能保持刚性的体变形方法 [21, 22]。骨骼上的点固定在骨骼带动后的位置，其余网格点自由移动，使每个四面体的转动都尽可能接近刚体转动。当连续十次迭代中各皮肤点的移动距离均不超过 *ARAP Tol*（单位为毫米，默认 0.2），或迭代次数达到 *ARAP It.*（默认 100）时停止。默认人体每次姿态计算约需 0.1 秒，约为 FAST 的 30 倍。

两种方法在中等幅度的姿态下结果一致。大幅屈曲时 ARAP 能更好地保持体积。默认人体下蹲时，ARAP 的体积损失约为 4%，FAST 约为 11%。向上伸手时，ARAP 的损失小于 1%，FAST 接近 4%。调整姿态时可使用 FAST。若最终姿态弯曲幅度较大，或需关注体积和质量分布，可切换到 ARAP。

两种方法均采用迭代求得近似结果，结果与迭代次数有关。ARAP 的容差衡量皮肤在十次迭代中的位移，不能直接反映与最终收敛形状的距离。因此极端姿态下，形状仍在缓慢变化时迭代就可能停止。默认设置下，坐姿停止时与收敛形状相差约 5 mm 以内，爬行姿态的腹部则相差超过 150 mm，双臂上举时上背部相差约 90 mm。增大 *ARAP It.* 或减小 *ARAP Tol* 可使结果更接近收敛形状，但会增加耗时。某些姿态下计算始终无法收敛。

两种方法都无法避免身体深度折叠处的皮肤相互穿透，例如坐姿时的腹股沟、手臂抬起时的腋窝。双臂上举时，颈根也会略微变窄。结果可重复，相同体型、姿态和设置总会生成相同形状，与上一个姿态无关。

两种方法均使用 libigl [23] 计算。

<a id="design-eye"></a>
## 设计眼点

人体在双眼之间设有一个设计眼点（图 2），随头部移动和旋转。有两项功能使用该点：

- 以人体为父组件的 Super Cone [Auxiliary](Auxiliary.md) 组件会放置在设计眼点，并随头部转动，用于显示该人体的视场。
- Geometry Analysis 中的 [From Point Visibility（从点观察的可视性）](GeometryAnalysis.md#from-point-visibility) 可选择人体作为观察位置，从设计眼点进行观察。

使用对称复制时，每个人体副本都有独立的设计眼点。附加的 Super Cone 会随人体姿态或尺寸变化而跟随眼点。

<a id="the-human-in-analyses"></a>
## 人体参与的分析

选择 MESH 时，各项分析均使用同一封闭三角网格。CompGeom、质量特性、切片分析、干涉检查和网格导出都采用该网格。VSPAERO 将其作为一个组件。网格由人体模型固定，Gen 选项卡的离散细分控件不起作用。网格没有子曲面，退化几何为空，也不参与需要曲面的操作，如 CFD Mesh、FEA Mesh、Fit Model，或用作投影边界或投影方向。

选择 SURFACE 时，人体与其他由曲面构成的组件类似。CompGeom、质量特性和 CFD Mesh 作用于各部位的并集，可导出 STEP 和 IGES。每个部位各有一项退化几何，VSPAERO 将每个部位视为单独的组件。用于选择投影、Fit Model 或 FEA 固定点组件的窗口仍不列出人体。

XForm 选项卡中的 Symmetry 和 Flip 与其他组件的用法一致，见[对称](XFormTab.md#symmetry)和[翻转](XFormTab.md#flip)。

<a id="scripting"></a>
## 脚本

通过 `Anthropometric` 和 `Pose` 组中的参数建立人体并设置姿态，参数名见上表。调用 `SetHumanPresetPose` 可应用预设。
*Shape* 对应 `Design` 组的 `Representation`，取值为 `HUMAN_REP_MESH` 或 `HUMAN_REP_SURF`。曲面顺序为躯干、头部，然后依次为手臂、手掌、拇指、从食指开始的各指、腿和脚，每个部位先右后左。
*Method* 对应 `Pose` 组的 `PoseMethod`，取值为 `HUMAN_POSE_ARAP` 或 `HUMAN_POSE_FAST`，相关参数为 `FASTIter`、`ARAPMaxIter` 和 `ARAPTol`。*R/L Sym* 对应 `RLSym`。

`SetHumanPresetPose` 与 *Set* 一样，设置 `RLSym` 及所有姿态角，保留变形方法、方法设置和体型。预设使用上表所列的 `HUMAN_PRESET_POSE` 枚举值。之后调用 `Update`。可用 `SetParmVal` 像在 Pose 选项卡中一样逐个调整角度。`Anthropometric` 组的 `ShowSkelFlag` 可随特征线一同绘制骨架，原始骨架为黑色，调整姿态后的骨架为蓝色。界面中没有对应控件。

```python
import openvsp as vsp

h = vsp.AddGeom( "HUMAN" )
vsp.SetParmVal( h, "LenUnit", "Anthropometric", vsp.LEN_M )
vsp.SetParmVal( h, "Stature_pct", "Anthropometric", 0.95 )

# Seated as a driver, the head turned 20 degrees to the left
vsp.SetHumanPresetPose( h, vsp.HUMAN_PRESET_DRIVER )
vsp.SetParmVal( h, "RotateHead", "Pose", -20.0 )

vsp.Update()
```

对应的 AngelScript 示例

```cpp
string h = AddGeom( "HUMAN" );
SetParmVal( h, "LenUnit", "Anthropometric", LEN_M );
SetParmVal( h, "Stature_pct", "Anthropometric", 0.95 );

// Seated as a driver, the head turned 20 degrees to the left
SetHumanPresetPose( h, HUMAN_PRESET_DRIVER );
SetParmVal( h, "RotateHead", "Pose", -20.0 );

Update();
```

<a id="references"></a>
## 参考文献

1. Reed, M. P., "Human Shapes," University of Michigan Transportation Research Institute.  <http://humanshape.org/>
2. Reed, M. P., Raschke, U., Tirumali, R. and Parkinson, M. B., "Developing and Implementing Parametric Human Body Shape
   Models in Ergonomics Software," Digital Human Modeling Symposium, 2014.
3. Park, B.-K. and Reed, M. P., "Parametric Body Shape Model of Standing Children Aged 3-11 Years," Ergonomics, Vol. 58,
   No. 10, 2015, pp. 1714-1725.  doi:10.1080/00140139.2015.1033480
4. Fryar, C. D., Gu, Q., Ogden, C. L. and Flegal, K. M., "Anthropometric Reference Data for Children and Adults: United
   States, 2011-2014," Vital and Health Statistics, Series 3, No. 39, National Center for Health Statistics, DHHS
   Publication No. 2016-1604, 2016.  Tables 9 and 11 (stature) and 14 and 15 (body mass index).
5. Gordon, C. C., Blackwell, C. L., Bradtmiller, B., Parham, J. L., Barrientos, P., Paquette, S. P., Corner, B. D.,
   Carson, J. M., Venezia, J. C., Rockwell, B. M., Mucher, M. and Kristensen, S., "2012 Anthropometric Survey of U.S.
   Army Personnel: Methods and Summary Statistics," Technical Report NATICK/TR-15/007, U.S. Army Natick Soldier
   Research, Development and Engineering Center, 2014.  DTIC ADA611869.
6. Reed, M. P., "Survey of Auto Seat Design Recommendations for Improved Comfort," University of Michigan Transportation
   Research Institute, 2000.  Table 12.
7. Reed, M. P., Manary, M. A., Flannagan, C. A. C. and Schneider, L. W., "Comparison of Methods for Predicting
   Automobile Driver Posture," SAE Technical Paper 2000-01-2180, 2000.  Table 2.  doi:10.4271/2000-01-2180
8. Blackledge, C., Margerum, S., Ferrer, M., Morency, R. and Rajulu, S., "Modeling the Impact of Space Suit Components
   and Anthropometry on the Center of Mass of a Seated Crewmember," International Conference on Applied Human Factors
   and Ergonomics (AHFE), Miami, 2010.  NASA NTRS 20100008465.  Table 1.
9. NASA, "Man-Systems Integration Standards," NASA-STD-3000, Volume I, Revision B, 1995.  Figure 3.3.4.3-1.
10. Mount, F. E., Whitmore, M. and Stealey, S. L., "Evaluation of Neutral Body Posture on Shuttle Mission STS-57
    (SPACEHAB-1)," NASA/TM-2003-104805, NASA Johnson Space Center, 2003.  Table 1.
11. Kim, K. H., Young, K. S. and Rajulu, S. L., "Neutral Body Posture in Spaceflight," Proceedings of the Human Factors
    and Ergonomics Society Annual Meeting, Vol. 63, No. 1, 2019, pp. 992-996.  doi:10.1177/1071181319631129
12. U.S. Department of Defense, "Department of Defense Design Criteria Standard: Human Engineering," MIL-STD-1472H,
    2020.
13. Moore, S. M., Pollard, J. P., Porter, W. L., Gallagher, S. and Mayton, A. G., "Demands on the Knee During Kneeling
    and Squatting Activities Common to Low-Seam Mining," Report of Investigations 9681, DHHS (NIOSH) Publication No.
    2011-176, National Institute for Occupational Safety and Health, 2011.
14. Soucie, J. M., Wang, C., Forsyth, A., Funk, S., Denny, M., Roach, K. E., Boone, D. and the Hemophilia Treatment
    Center Network, "Range of Motion Measurements: Reference Values and a Database for Comparison Studies," Haemophilia,
    Vol. 17, No. 3, 2011, pp. 500-507.  doi:10.1111/j.1365-2516.2010.02399.x
15. Holzbaur, K. R. S., Murray, W. M. and Delp, S. L., "A Model of the Upper Extremity for Simulating Musculoskeletal
    Surgery and Analyzing Neuromuscular Control," Annals of Biomedical Engineering, Vol. 33, No. 6, 2005, pp. 829-840.
    doi:10.1007/s10439-005-3320-7
16. de Groot, J. H. and Brand, R., "A Three-Dimensional Regression Model of the Shoulder Rhythm," Clinical Biomechanics,
    Vol. 16, No. 9, 2001, pp. 735-743.  doi:10.1016/S0268-0033(01)00065-1
17. Wu, G., van der Helm, F. C. T., Veeger, H. E. J., Makhsous, M., Van Roy, P., Anglin, C., Nagels, J., Karduna, A. R.,
    McQuade, K., Wang, X., Werner, F. W. and Buchholz, B., "ISB Recommendation on Definitions of Joint Coordinate
    Systems of Various Joints for the Reporting of Human Joint Motion -- Part II: Shoulder, Elbow, Wrist and Hand,"
    Journal of Biomechanics, Vol. 38, No. 5, 2005, pp. 981-992.  doi:10.1016/j.jbiomech.2004.05.042
18. Wu, G., Siegler, S., Allard, P., Kirtley, C., Leardini, A., Rosenbaum, D., Whittle, M., D'Lima, D. D., Cristofolini,
    L., Witte, H., Schmid, O. and Stokes, I., "ISB Recommendation on Definitions of Joint Coordinate System of Various
    Joints for the Reporting of Human Joint Motion -- Part I: Ankle, Hip, and Spine," Journal of Biomechanics, Vol. 35,
    No. 4, 2002, pp. 543-548.  doi:10.1016/S0021-9290(01)00222-6
19. Jacobson, A., Baran, I., Kavan, L., Popovic, J. and Sorkine, O., "Fast Automatic Skinning Transformations," ACM
    Transactions on Graphics, Vol. 31, No. 4 (SIGGRAPH 2012), Article 77, 2012.  doi:10.1145/2185520.2185573
20. Jacobson, A., Baran, I., Popovic, J. and Sorkine, O., "Bounded Biharmonic Weights for Real-Time Deformation," ACM
    Transactions on Graphics, Vol. 30, No. 4 (SIGGRAPH 2011), Article 78, 2011.  doi:10.1145/2010324.1964973
21. Sorkine, O. and Alexa, M., "As-Rigid-As-Possible Surface Modeling," Proceedings of the Eurographics Symposium on
    Geometry Processing, 2007, pp. 109-116.  doi:10.2312/SGP/SGP07/109-116
22. Chao, I., Pinkall, U., Sanan, P. and Schroeder, P., "A Simple Geometric Model for Elastic Deformations," ACM
    Transactions on Graphics, Vol. 29, No. 4 (SIGGRAPH 2010), Article 38, 2010.  doi:10.1145/1778765.1778775
23. Jacobson, A., Panozzo, D., et al., "libigl: A Simple C++ Geometry Processing Library," 2018.
    <https://libigl.github.io/>
