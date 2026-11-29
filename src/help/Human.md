---
help-renderer: pandoc
title: '人体（Human）'
---

Human 组件用于建立飞行员、乘客或地勤人员的人体模型：按人群统计数据确定尺寸，并逐个关节设置姿态。外形来自成年人体扫描的统计模型，只需性别、身高、身体质量指数、年龄和坐高等少量输入，即可生成完整、逼真的人体。体内骨架可将其调整为站立、坐姿等姿态，十七种预设姿势（大多来自公开测量数据）可作为起点。结果是带有质量、体积及设计眼点的封闭三角网格或一组封闭曲面，可用于检查容纳空间、触及范围、可视性和质量特性。

| 主题 | 选项卡 |
|:-----|:-------|
| [快速入门](#quick-start) | |
| [几何表示](#representation) | Anthropometric（人体测量） |
| [单位](#units) | Anthropometric（人体测量） |
| [体型尺寸](#body-size) | Anthropometric（人体测量） |
| [原点与坐标轴](#origin-and-axes) | |
| [姿态预设](#presets) | Pose（姿态） |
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
3. 在 Pose 选项卡选择坐姿 *Preset（预设）*（SEATED ERECT、PASSENGER、DRIVER、PILOT 等），点击 *Set（应用）*，再调整各关节以适配座椅。
4. 通过 XForm 选项卡按腰部关节位置放置人体（图 3），倾斜座椅可用 *YRot* 调整人体俯仰。为其附加 Super Cone Auxiliary 组件可以显示视场，参见[设计眼点](#design-eye)。

<a id="representation"></a>
## 几何表示

*Shape* 选择人体由哪种几何构成。

- MESH（默认）：人体模型本身的三角网格。
- SURFACE：二十个互相重叠的封闭曲面，包括躯干、头颈，以及左右各一条手臂、一个手掌、一个拇指、四个手指、一条腿和一只脚（图 1）。各部分伸入相邻部分内部，其并集构成封闭人体；CompGeom 和 CFD Mesh 会求出交线，如同机翼与机身求交。除各部分的封闭端点外，曲面均光滑。通常与网格相差约半毫米，几乎所有位置相差不超过几毫米；较大差异出现在摆姿后身体挤压自身的位置，例如坐姿的腹股沟。脚趾连为一体，脚部曲面跨过趾间空隙。眼点固定在头部曲面上。

![图 1. 人体曲面](images/Human_surface.png "图 1. 人体曲面")

*图 1. SURFACE 人体，各部分用不同颜色表示：躯干、头颈，以及左右各一条手臂、手掌、拇指、四个手指、腿和脚。*

两种表示使用相同的体型尺寸、骨架及四面体网格共同摆姿（见[人体如何随骨架变形](#how-the-body-follows)）。两种模式的 Volume 和 Auto Density 密度均以网格为准；曲面并集的体积与网格通常相差不足 1%（默认人体约 0.2%）。需要曲面的分析（见[人体参与的分析](#the-human-in-analyses)）或 STEP、IGES 等光滑几何导出使用 SURFACE，其他情况使用 MESH。

SURFACE 下，Gen 选项卡的 *Num_U*、*Num_W* 分别为每块曲面沿纵向和周向的点数，默认均为 3。

<a id="units"></a>
## 单位

*Length Unit* 和 *Mass Unit* 指定构建人体时使用的单位，而非仅改变显示单位。人体按所选长度单位中的身高建模，因此一个身高 1.756 m 的男性，在 Length Unit 为 M 时高 1.756 个模型单位，为 FT 时高 5.76 个模型单位。应与模型其他部分的单位一致。默认值为 FT 和 LBM。

改变长度单位会保持人体的实际尺寸：身高百分位不变，身高数值换算为新单位。改变质量单位会换算质量数值。

XForm 选项卡的 *Scale（缩放）* 对人体无效；人体尺寸仅由身高和长度单位决定。

<a id="body-size"></a>
## 体型尺寸

人体外形使用 Human Shapes 的统计模型（humanshape.org，由密歇根大学交通研究所 UMTRI 的 Matthew P. Reed 开发），已获得使用许可 [1, 2]。与 UMTRI 的其他体型模型一样，它对数百名成年人的激光扫描进行主成分分析拟合 [3]，以身高、身体质量指数、坐高与身高之比和年龄等少量人体测量输入预测整个皮肤及关节中心。身体各点都是这些输入及 BMI 与年龄乘积的线性函数，因此修改输入会平滑改变体型。Anthropometric 选项卡的这些控件可描述成年人体型的大部分差异。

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

在表列百分位（5、10、15、25、50、75、85、90、95）之间，数值采用平滑插值。切换 *Gender* 会保持百分位不变，因此第 95 百分位男性会变为第 95 百分位女性，身高也会降低。*Stature* 的上下限是所选性别的第 5 和第 95 百分位身高。

这些百分位代表普通成年人口。按职业选拔的人群可能不同，例如军用机组人员经过身材筛选，通常更瘦。对此应依据该人群自己的调查数据设置 *Stature* 和 *Mass*（或 *BMI*），例如美军 ANSUR II [5]；百分位控件此时表示该人体在普通人口中的相对位置。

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

体积会随姿态变化，因为深度弯曲的关节会压缩软组织。默认人体坐下时比站立时的体积小 6%—7%，下蹲时最多小 11%（见[人体如何随骨架变形](#how-the-body-follows)）。开启 *Auto Density* 后，人体质量不变，密度相应升高。

<a id="origin-and-axes"></a>
## 原点与坐标轴

人体面朝 $-X$，$Z$ 向上，人体右侧朝 $+Y$，与坐在机头朝 $-X$ 的飞机中的飞行员方向一致（图 2）。原点位于腰部关节，不随姿态改变：站立时双腿从腰部向下伸展，坐姿时在腰部前方弯折（图 3）。放置坐姿乘员时应以腰部关节为定位点，而非座椅或脚部。

![图 2. 人体坐标轴](images/Human_axes.png "图 2. 人体坐标轴")

*图 2. 新建人体、腰部关节处的原点及坐标轴。人体面朝 $-X$，右手朝 $+Y$。*

![图 3. 站立与坐姿](images/Human_seated.png "图 3. 站立与坐姿")

*图 3. 新建人体的默认站姿与 Sitting 预设坐姿。两种姿态的原点均位于身体同一点。*

<a id="pose"></a>
<a id="presets"></a>
## 姿态预设

姿态通过骨架关节使人体弯曲。Pose 选项卡顶部的 *Preset* 和 *Set* 将人体置于标准姿势（图 4—5）。Set 替换所有关节角，并按姿势需要开启或关闭 *R/L Sym（左右对称）*；应先选预设，再进行调整。脚本中的 `SetHumanPresetPose` 作用相同，使用下表枚举（见[脚本](#scripting)）。新建人体采用 Standing 站姿。

有公开测量数据的姿势按数据设定，其他按对应姿态绘制，表中标为「示意」。预设只设置关节。躺卧、爬行或后仰需要在 XForm 调整整个人体俯仰：*YRot* 为 -90 时面朝下，适于爬行；正值使人体后仰。

| 预设 | 枚举 | 姿势 | 来源 |
|:-----|:-----|:-----|:-----|
| STANDING | `HUMAN_PRESET_STANDING` | 自然站立，双臂下垂；默认姿势 | |
| SITTING | `HUMAN_PRESET_SITTING` | 坐姿，双手放在大腿上 | 示意 |
| SEATED ERECT | `HUMAN_PRESET_SEATED_ERECT` | 人体测量用直立坐姿，大腿与前臂水平 | [5] |
| PASSENGER | `HUMAN_PRESET_PASSENGER` | 放松的汽车乘客 | [6] |
| DRIVER | `HUMAN_PRESET_DRIVER` | 汽车驾驶员，双手握方向盘 | [7] |
| PILOT | `HUMAN_PRESET_PILOT` | 飞行员，右手握中央驾驶杆、左手握油门；关闭左右对称 | 示意 |
| RECUMBENT | `HUMAN_PRESET_RECUMBENT` | 类似猎户座飞船的后仰乘员座椅姿势 | [8] |
| NBP SKYLAB | `HUMAN_PRESET_NBP_SKYLAB` | 天空实验室测得的失重中性姿态 | [9, 10] |
| NBP ISS | `HUMAN_PRESET_NBP_ISS` | 国际空间站测得的中性姿态 | [11] |
| KNEELING | `HUMAN_PRESET_KNEELING` | 双膝跪地、上身直立 | [12]，示意 |
| KNEELING ONE KNEE | `HUMAN_PRESET_KNEELING_ONE_KNEE` | 左膝跪地、右脚在前；关闭左右对称 | [13]，示意 |
| SQUATTING | `HUMAN_PRESET_SQUATTING` | 下蹲，脚跟着地 | [12]，示意 |
| CRAWLING | `HUMAN_PRESET_CRAWLING` | 手膝着地，配合整个人体前倾 90 度 | [12]，示意 |
| FORWARD REACH | `HUMAN_PRESET_FORWARD_REACH` | 右臂前伸、手掌向下；关闭左右对称 | [5] |
| OVERHEAD REACH | `HUMAN_PRESET_OVERHEAD_REACH` | 右臂竖直上举；关闭左右对称 | [5] |
| SPAN | `HUMAN_PRESET_SPAN` | 双臂向两侧平伸，手掌向前 | [5] |
| WALKING | `HUMAN_PRESET_WALKING` | 右脚跟着地的步态；关闭左右对称 | 示意 |

两种中性姿态采用文献中的关节角，但上臂旋转（Shoulder IE 30）按文献图示匹配。中性姿态是身体在失重环境中放松时的姿势，可作为航天器工作台高度和触及范围的参考。

![图 4. 坐姿预设](images/Human_presets_seated.png "图 4. 坐姿预设")

*图 4. 应用 Set 后的坐姿和失重姿态。RECUMBENT 还需在 XForm 中随座椅一起后仰。*

![图 5. 其他预设](images/Human_presets_other.png "图 5. 其他预设")

*图 5. 应用 Set 后的站立、跪姿、下蹲、爬行和伸展姿势；CRAWLING 在 XForm 中前倾了 90 度。*

<a id="joint-angles"></a>
## 关节角

所有角度均以度计。名称采用解剖学术语：AB/AD 为外展（远离身体中线）与内收，FE 为屈曲与伸展，IE 为内旋与外旋。Pose 选项卡先列 Torso and Head（躯干和头部），再列 Limbs（四肢）。每个手臂和腿部关节分别出现在 Right Arm/Left Arm、Right Leg/Left Leg 两列，参数以 `Rt`、`Lt` 结尾；右列的行标签同时对应两侧（图 6）。

![图 6. Pose 选项卡](images/Human_pose_tab.png "图 6. Pose 选项卡")

*图 6. 新建人体的姿态选项卡，包括预设、方法、躯干头部及四肢。FAST 模式下 ARAP 设置变灰；开启 R/L Sym 时左侧变灰。*

左右侧相同角度表示相同动作：正 Shoulder AB/AD 使各臂向自身外侧抬起，左侧按右侧设置时得到镜像姿态。Limbs 分隔栏上的 *R/L Sym* 默认开启，左侧复制右侧且控件变灰；关闭后可独立设置。

角度范围大致遵循临床测得的成人正常关节活动范围 [14]，在部分预设需要时有所放宽。范围内的姿势仍可能使身体部分互相穿透（见[碰撞](#collisions)）。

<a id="torso-and-head"></a>
### 躯干与头部

| 控件 | 参数 | 默认值 | 范围 | 正角度对应的动作 |
|:-----|:-----|:-------|:-----|:-----------------|
| Back | `Back` | 0 | -15 - 45 | 上身从背部中段向前弯曲。 |
| Waist | `Waist` | 0 | -15 - 45 | 上身从腰部向前弯曲。 |
| Twist | `TorsoTwist` | 0 | -45 - 45 | 骨盆不动，胸部向人体右侧转动。 |
| Side Bend | `TorsoBend` | 0 | -30 - 30 | 上身向人体右侧弯曲。 |
| Nod | `Nod` | 0 | -60 - 50 | 头部前倾，下巴向下。 |
| Rotate | `RotateHead` | 0 | -80 - 80 | 头部转向人体右侧。 |
| Tilt | `HeadTilt` | 0 | -40 - 40 | 头部向右肩倾斜。 |

Back 和 Waist 都使上身前弯，前者在背部中段，后者在腰部关节（图 7）。Side Bend 平均分配在这两处。Twist 绕脊柱转动胸部，并沿脊柱分散扭转，使躯干平滑扭转而不是仅转动一个关节（图 8）。这些动作均保持腿部和原点不动。头部绕颈根转动，颈部随之平滑弯曲。

![图 7. 背部、腰部与点头](images/Human_pose_body.png "图 7. 背部、腰部与点头")

*图 7. Back、Waist 和 Nod 为 30 时的状态。着色部分表示运动部位在原站姿中的位置。*

![图 8. 扭转、侧弯和头部](images/Human_pose_torso.png "图 8. 扭转、侧弯和头部")

*图 8. Twist、Rotate 从上方观察，Side Bend、Tilt 从人体前方观察。*

<a id="arms"></a>
### 手臂

| 控件 | 参数 | 默认值 | 范围 | 正角度对应的动作 |
|:-----|:-----|:-------|:-----|:-----------------|
| Shoulder AB/AD | `ShoulderABADRt` | 20 | -20 - 180 | 手臂向身体侧方抬起（外展）。 |
| Shoulder FE | `ShoulderFERt` | 0 | -60 - 180 | 手臂向前、向上摆动（屈曲）。 |
| Shoulder IE | `ShoulderIERt` | 0 | -90 - 90 | 上臂绕自身长轴向内转动（内旋）。 |
| Elbow | `ElbowRt` | 15 | 0 - 150 | 弯曲肘部（屈曲）。 |
| Forearm | `ForearmRt` | 0 | -90 - 90 | 手掌朝身体并向后转动（旋前）。 |
| Wrist FE | `WristRt` | 0 | -90 - 80 | 手向掌侧弯曲（屈曲）。 |
| Wrist Deviation | `WristDevRt` | 0 | -20 - 35 | 手向小指侧弯曲（尺偏）。 |

肩角从手臂竖直下垂计量。其他角为零时，Shoulder AB/AD 90 使手臂向侧方平伸，Shoulder FE 90 使手臂向前平伸，不受体型尺寸影响（图 9）。默认手臂与人体外侧成 20 度，与统计体型模型一致。AB/AD 与 FE 合成一次旋转，沿从下垂位置出发的最短弧转向侧方与前方之间的方向。例如两者均为 45 时，手臂约抬起 64 度，位于两个平面的中间。因此手臂向前或向上时，两个角仍保持各自含义。Shoulder IE 再使上臂绕长轴转动，前臂和手随之运动；屈肘时最易观察，内旋使前臂横过身体。

举臂同时会带动肩部，模拟真实肩带运动。锁骨和肩胛骨随手臂离开下垂位置的抬升角按比例转动，采用 Holzbaur、Murray、Delp 上肢模型的肩部节律 [15]，其依据是 de Groot、Brand 的测量 [16]。手臂上举时，肩关节上升、后移并靠近颈部，肩顶部随之升高。节律仅依赖抬升角，放下手臂后肩部回到原位。

*Elbow* 是上下臂夹角，伸直时为零。前臂在上臂平面内向前弯曲，保持静止前臂略向外的提携角。*Forearm* 绕前臂长轴旋转前臂与手，零值时手掌朝大腿；肘弯 90 度时正值使手掌向下，下垂时使手掌向后。*Wrist FE* 使手向掌侧屈曲或向手背伸展；*Wrist Deviation* 再在掌面内向小指（尺偏）或拇指（桡偏）摆动。手掌贴大腿时，正值使指尖向后。符号遵循国际生物力学学会 ISB 的关节坐标系 [17]：屈曲、尺偏和旋前为正。

![图 9. 手臂](images/Human_pose_arm.png "图 9. 手臂")

*图 9. 肩、肘、前臂及手腕的正角动作。Shoulder AB/AD、Forearm、Wrist FE 从前方观察右臂；Shoulder FE、Elbow、Wrist Deviation 从人体左侧观察左臂；Shoulder IE 从上方观察肘角为 90 的右臂。着色部分表示原位置。*

<a id="legs"></a>
### 腿部

| 控件 | 参数 | 默认值 | 范围 | 正角度对应的动作 |
|:-----|:-----|:-------|:-----|:-----------------|
| Hip AB/AD | `HipABADRt` | 0.5 | -30 - 45 | 腿向身体侧方摆动（外展）。 |
| Hip FE | `HipFERt` | 2.5 | -30 - 130 | 腿向前摆动（屈曲）。 |
| Hip IE | `HipIERt` | 0 | -45 - 45 | 大腿绕自身长轴向内转动（内旋）。 |
| Knee | `KneeRt` | 0 | 0 - 140 | 弯曲膝部，使脚向后运动（屈曲）。 |
| Ankle | `AnkleRt` | 0 | -50 - 35 | 抬起脚趾（背屈）。 |

髋部按 ISB 髋关节坐标系顺序旋转 [18]：先按 Hip FE 向前摆腿，再从该位置按 Hip AB/AD 向外摆，最后按 Hip IE 绕长轴转动。因此坐姿时 Hip AB/AD 按自身角度分开两膝；Hip IE 使小腿摆动，大腿内旋会使脚向外摆（图 10）。

![图 10. 腿部](images/Human_pose_leg.png "图 10. 腿部")

*图 10. 髋、膝、踝的正角动作。Hip AB/AD、Hip IE 从前方观察右腿；Hip FE、Knee、Ankle 从人体左侧观察左腿。*

<a id="collisions"></a>
### 碰撞

骨架不检查碰撞，某些姿势可能使手臂穿过身体或两腿互相穿透，复杂姿态须目视检查。身体互相挤压时，例如坐姿中腹部压在大腿上、下蹲时小腿贴大腿，两处皮肤会重叠而非压平接触。

旧版本保存的文件保留原关节角，但这些角现在表示本文所述动作：肩角和髋角从竖直方向计量并按上述方式组合，腕部屈曲为正。因此旧姿态可能需要调整。

<a id="how-the-body-follows"></a>
## 人体如何随骨架变形

皮肤平滑跟随骨骼，使弯曲肘部或髋部时周围软组织变形，而不是仅转动刚性部件。为此，身体内部以约 40 mm 格距填充约 37,000 个四面体，皮肤顶点及骨骼上的点也是四面体顶点。网格只构建一次，供两种性别的所有体型使用，且左右镜像对称，因此对称姿态产生对称人体。网格顶点随体型尺寸移动。

摆姿时，骨骼上的点随骨骼移动，其他四面体网格随之变形。上臂、前臂、大腿、脊柱和颈部等扭转骨骼沿长度分散扭转。皮肤以及 SURFACE 的曲面控制点随包含它们的四面体运动，使网格和曲面得到相同姿态。

*Method* 选择四面体变形方法，另一方法的设置变灰。

- FAST（默认）：Fast Automatic Skinning Transformations [19]。每个网格点以在身体内部平滑衰减的有界双调和权重 [20] 混合骨骼运动，并加入由 FAST 求解运动的额外权重，使变形尽量接近刚性。*FAST It.* 为迭代次数，默认 30。默认人体每个姿态耗时几毫秒，可在拖动滑块时实时摆姿。
- ARAP：体积型尽可能刚性变形 [21, 22]。骨骼点固定在骨骼指定位置，其余网格点自由移动，使各四面体尽可能保持刚性旋转。迭代到十次迭代期间所有皮肤点移动均不超过 *ARAP Tol*（毫米，默认 0.2），或达到 *ARAP It.* 次（默认 100）即停止。默认人体每个姿态约十分之一秒，约为 FAST 的三十倍。

适度姿态下两者接近；深度屈曲时 ARAP 更能保持体积。默认人体下蹲时，ARAP 体积减少约 4%，FAST 约 11%；双臂上举时分别少于 1% 和接近 4%。摆姿过程用 FAST，最终姿态深度弯曲或重视体积、质量分布时用 ARAP。

两者均为迭代近似，结果取决于迭代次数。ARAP 容差衡量十次迭代中的皮肤位移，而非距最终收敛形状的误差；极端姿势可能在仍缓慢变化时停止。默认设置下，坐姿距离收敛形状约 5 mm 以内，但爬行姿态的腹部可能相差超过 150 mm，双臂上举的上背部约 90 mm。增加 *ARAP It.* 或降低 *ARAP Tol* 可更接近收敛形状，但耗时增加，部分姿势可能始终不收敛。两种方法都不能阻止深度折叠处皮肤自穿透，例如坐姿腹股沟、举臂腋窝；双臂上举时颈根也会略收窄。结果可重复：相同体型、姿态及设置产生相同形状，与之前的姿态无关。

两种方法都使用 libigl 计算 [23]。

<a id="design-eye"></a>
## 设计眼点

人体在双眼之间设有一个设计眼点（图 2），随头部移动和旋转。有两项功能使用该点：

- 以人体为父组件的 Super Cone [Auxiliary](Auxiliary.md) 组件会放置在设计眼点，并随头部转动，用于显示该人体的视场。
- Geometry Analysis 中的 [From Point Visibility（从点观察的可视性）](GeometryAnalysis.md#from-point-visibility) 可选择人体作为观察位置，从设计眼点进行观察。

使用对称复制时，每个人体副本都有独立的设计眼点。附加的 Super Cone 会随人体姿态或尺寸变化而跟随眼点。

<a id="the-human-in-analyses"></a>
## 人体参与的分析

MESH 人体是封闭三角网格，各分析均使用同一网格。CompGeom、Mass Properties、切片分析、干涉检查和网格导出使用它，VSPAERO 将其作为一个组件。网格由模型固定决定，Gen 的细分控件不适用。它不是曲面，没有子曲面，退化几何为空，也不参与需要曲面的 CFD Mesh、FEA Mesh、Fit Model 或投影边界与方向定义。

SURFACE 人体与其他曲面组件相同：CompGeom、Mass Properties、CFD Mesh 使用各部分的并集，支持 STEP、IGES 导出，退化几何每部分一项，VSPAERO 每部分作为一个组件。但投影、Fit Model 或 FEA 固定点的组件选择窗口仍不列出人体。

XForm 的 Symmetry 和 Flip 与其他组件相同，参见[对称](XFormTab.md#symmetry)和[翻转](XFormTab.md#flip)。

<a id="scripting"></a>
## 脚本

通过 `Anthropometric`、`Pose` 参数组中上表的参数构建和摆放人体；`SetHumanPresetPose` 可应用预设。*Shape* 对应 `Design` 组的 `Representation`，可选 `HUMAN_REP_MESH` 或 `HUMAN_REP_SURF`。曲面顺序为躯干、头部，然后各右侧部分及对应左侧部分（手臂、手掌、拇指、从食指起的其他手指、腿、脚）。*Method* 对应 `Pose` 组的 `PoseMethod`，可选 `HUMAN_POSE_ARAP` 或 `HUMAN_POSE_FAST`，相关设置为 `FASTIter`、`ARAPMaxIter`、`ARAPTol`。*R/L Sym* 对应 `RLSym`。

`SetHumanPresetPose` 与 *Set* 一样设置 `RLSym` 和全部姿态角，保留方法、算法设置和体型尺寸。预设使用上表的 `HUMAN_PRESET_POSE` 枚举，之后调用 `Update`。随后可用 `SetParmVal` 单独调整各角，与 Pose 选项卡相同。`Anthropometric` 组的 `ShowSkelFlag` 随特征线绘制骨架，未摆姿为黑色、摆姿后为蓝色；界面没有对应控件。

```python
import openvsp as vsp

h = vsp.AddGeom( "HUMAN" )
vsp.SetParmVal( h, "LenUnit", "Anthropometric", vsp.LEN_M )
vsp.SetParmVal( h, "Stature_pct", "Anthropometric", 0.95 )

# 应用驾驶姿态，头部向左转 20 度
vsp.SetHumanPresetPose( h, vsp.HUMAN_PRESET_DRIVER )
vsp.SetParmVal( h, "RotateHead", "Pose", -20.0 )

vsp.Update()
```

AngelScript 写法：

```cpp
string h = AddGeom( "HUMAN" );
SetParmVal( h, "LenUnit", "Anthropometric", LEN_M );
SetParmVal( h, "Stature_pct", "Anthropometric", 0.95 );

// 应用驾驶姿态，头部向左转 20 度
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
