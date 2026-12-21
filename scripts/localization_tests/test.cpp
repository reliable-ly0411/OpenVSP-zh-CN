#include "VSPChinese.h"
#include "DegenGeomWriteStatus.h"
#include <iostream>
#include <utility>
#include <vector>
int main()
{
    const std::vector<std::pair<std::string, std::string>> cases = {
        {"Normal Set:", "常规集合："}, {"Degen Set:", "退化几何集合："},
        {"Clone", "克隆"},
        {"Material Alpha", "不透明度 α"}, {"Alpha", "迎角 α"},
        {"Apply", "应用"}, {"Calculate", "计算"}, {"START", "起始"},
        {"Left Arm", "左臂"}, {"Right Arm", "右臂"}, {"Left Leg", "左腿"}, {"Right Leg", "右腿"},
        {"H/W Ratio", "高宽比 H/W"}, {"Axis Location", "轴向位置"},
        {"Mid Geom", "顶点几何体"},
        {"On", "开"}, {"Off", "关"},
        {"Trigger event", "触发方式"},
        {"Hidden", "消隐线"}, {"Toolbar hidden", "隐藏"},
        {"Normal", "法向"}, {"Normal zoom speed", "正常"},
        {"Drag", "阻力"}, {"Mouse drag", "拖动"},
        {"SPAN", "双臂平举"}, {"Span", "展长"}, {"HUMAN_PRESET_SPAN", "HUMAN_PRESET_SPAN"},
        {"Top", "顶部"}, {"Left", "左侧"}, {"Center", "中心"},
        {"Run", "Run"}, {"Kind", "Kind"}, {"Made", "Made"},
        {"True", "True"}, {"False", "False"},
        {"Joint", "关节"}, {"Rng", "范围"},
        {"Clones", "克隆体"},
        {"Name Suffix", "名称后缀"},
        {"Replace With Copy Of Original", "替换为原始几何体副本"},
        {"Name After Original", "跟随原始名称"},
        {"Copy From Original", "从原始几何体复制"},
        {"Symmetry and Flip", "对称与翻转"},
        {"Set Membership", "集合归属"},
        {"Color and Material", "颜色与材质"},
        {"Color:", "颜色："},
        {"Container", "容器"}, {"Group", "组"}, {"Parm", "参数"},
        {"Parameter link lower value bound", "下限"}, {"Parameter link upper value bound", "上限"},
        {"Copy Current to Limit", "取值"}, {"Bogie longitudinal wheel spacing", "纵向轮距"},
        {"Gear Down", "放下"}, {"Gear Up", "收起"}, {"Gear Up and Down", "收起和放下"},
        {"Intermediate Position", "中间位置"}, {"Down", "下"}, {"Up", "上"}, {"Up and Down", "上下"},
        {"3D vector (VECTOR3D)", "三维向量 (VECTOR3D)"}, {"VECTOR3D", "VECTOR3D"},
        {"Attributes", "属性"}, {"Comp_Geom", "Comp_Geom"},
        {"Length of pod", "吊舱长度"}, {"Length of pod 2", "Length of pod 2"},
        {"CompGeom CSG mesh generation results.", "CompGeom CSG 网格生成结果。"},
        {"Rotor Tip Path and Thrown Blade Auxiliary Geoms must be children of a Prop Geom.",
         "桨尖轨迹和桨叶抛离辅助几何体\n必须附属于螺旋桨几何体。"},
        {"Lower", "下部"}, {"Upper", "上部"}, {"Pitch", "桨距"}, {"Set", "集合"},
        {"Joint Deflection", "关节偏转"},
        {"Leave Empty", "保留空克隆体"},
        {"Delete Too", "一并删除"},
        {"Cut Too", "一并剪切"},
        {"Deleting this would leave %d Clones with nothing to copy:\n\n", "删除此几何体后，%d 个克隆体将失去复制来源：\n\n"},
        {"_Clone", "_Clone"},
        {"Wing_Clone", "Wing_Clone"},
        {"用户机翼_Clone", "用户机翼_Clone"},
        {"CloneUser_7", "CloneUser_7"},
        {"SetGeomCloneNameSuffix", "SetGeomCloneNameSuffix"},
        {"Sort by Dist", "按距离排序"}, {"Undo", "撤销"},
        {"Convert to Stack", "转为堆叠几何体"},
        {"Convert Fuselage to Stack Geom (can not be un-done)?", "将机身转为堆叠几何体？此操作不可撤销。"},
        {"Angle Basis From Curve", "以截面曲线为角度基准"},
        {"Show Tangent Vectors", "显示切向量"}, {"Show Curvature Vectors", "显示曲率向量"},
        {"Sides", "四侧"}, {"Spines", "脊线"}, {"Spine Skinning", "脊线蒙皮"},
        {"Show Blending Vectors", "显示过渡向量"}, {"Spine_12", "脊线 12"},
        {"Surf_3", "曲面 3"}, {"L/R Sym", "左右对称"}, {"T/B Sym", "上下对称"},
        {"Point Cloud (.pts, .csv)", "点云 (.pts, .csv)"},
        {"@2<<", "@2<<"}, {"*.{pts,csv}", "*.{pts,csv}"},
        {"%s:%6.4f:%s", "%s:%6.4f:%s"}, {"UserCustomName_7", "UserCustomName_7"},
        {"W01", "W01"}, {"", ""}
    };
    for (const auto &c : cases) {
        const std::string actual = VSPTranslate(c.first);
        if (actual != c.second) {
            std::cerr << c.first << " -> " << actual << "; expected " << c.second << '\n';
            return 1;
        }
    }
    // FLTK 将斜杠解析为子菜单。核对完整路径，勾选项用正向文字表示可见状态。
    const std::vector<std::pair<std::string, std::string>> menus = {
        {"File/Open...", "文件/打开..."},
        {"Window/Vector Screenshot...", "窗口/矢量截图..."},
        {"Window/Axis Toggle", "窗口/显示坐标轴"},
        {"Window/Border Toggle", "窗口/显示边框"},
        {"Window/Show toolbar", "窗口/显示工具栏"},
        {"View/Ball Rotation", "视图/自由旋转"},
        {"View/Turntable Rotation", "视图/转台旋转"},
        {"View/Zoom Box", "视图/框选放大"},
        {"View/Lock Rotatrix Pivot", "视图/锁定 Rotatrix 旋转中心"},
        {"View/Rotatrix Trackball", "视图/Rotatrix 轨迹球"},
        {"Analysis/Results...", "分析/结果..."}
    };
    for (const auto &c : menus) {
        const std::string actual = VSPTranslateMenuPath(c.first);
        if (actual != c.second) {
            std::cerr << c.first << " -> " << actual << "; expected " << c.second << '\n';
            return 2;
        }
    }
    if (!VSPTranslate(static_cast<const char *>(nullptr)).empty()) return 3;
    if (VSPTranslateMessage("On") != "开" || VSPTranslateMessage("Off") != "关") return 4;
    if (VSPTranslateBrowserHeader("@b@.NAME:@b@.NORMAL SET:@b@.DEGEN SET:@b@.SETTINGS") !=
        "@b@.名称:@b@.常规集合:@b@.退化几何集合:@b@.设置") return 5;
    if (VSPTranslateBrowserHeader("@b@.ACTION:@b@.PRESS:@b@.NOTE") !=
        "@b@.操作:@b@.按键:@b@.说明") return 6;
    if (VSPTranslateBrowserHeader("@b@.Run\t@b@.Name\t@b@.Kind\t@b@.Made") !=
        "@b@.运行\t@b@.名称\t@b@.类型\t@b@.生成时间") return 8;
    if (VSPTranslateBrowserHeader("@b@.Run\t@b@.Name\t@b@.Mach\t@b@.Set\t@b@.Made") !=
        "@b@.运行\t@b@.名称\t@b@.马赫数\t@b@.集合\t@b@.生成时间") return 9;
    // 3.57 的视图工具栏与菜单共享视图方向，普通方位标签保留原有含义。
    const std::vector<std::pair<std::string, std::string>> views = {
        {"Top", "顶视图"}, {"Bottom", "底视图"}, {"Left", "左视图"}, {"Right", "右视图"},
        {"Front", "前视图"}, {"Rear", "后视图"}, {"Center", "居中"}, {"Zoom Box", "框选放大"}
    };
    for (const auto &c : views) {
        if (VSPTranslateViewLabel(c.first) != c.second ||
            VSPTranslateMenuPath("View/" + c.first) != "视图/" + c.second) {
            std::cerr << "View label or menu path changed: " << c.first << '\n';
            return 7;
        }
    }
    // 导出路径可含换行和与错误提示相同的字样。非预期格式或路径必须原样显示。
    const std::vector<std::string> paths = {"FAILED TO OPEN: 中文.csv", "子目录/一\n二.m"};
    const std::string report = "\nWrote 12 components and 3 blank geoms\nto the following files:\n\n\t"
        + paths[0] + "\n\tFAILED TO OPEN: " + paths[1] + "\n";
    const std::string expected = "\n退化几何导出：12 个组件和 3 个空白几何\n输出文件：\n\n\t"
        + paths[0] + "\n\t无法打开：" + paths[1] + "\n";
    if (FormatDegenGeomWriteStatus(report, paths) != expected ||
        FormatDegenGeomWriteStatus(report, {"other.csv"}) != report ||
        FormatDegenGeomWriteStatus(report + "extra", paths) != report + "extra") {
        std::cerr << "Unexpected DegenGeom display or path change\n";
        return 10;
    }
    std::cout << "Localization display boundary tests passed\n";
}
