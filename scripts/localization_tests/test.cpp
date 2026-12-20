#include "VSPChinese.h"
#include <iostream>
#include <utility>
#include <vector>
int main()
{
    const std::vector<std::pair<std::string, std::string>> cases = {
        {"Normal Set:", "常规集合："}, {"Degen Set:", "退化几何集合："},
        {"Clone", "克隆"},
        {"Mid Geom", "顶点几何体"},
        {"On", "开"}, {"Off", "关"},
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
        {"Window/Border Toggle", "窗口/显示边框"}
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
    std::cout << "Localization display boundary tests passed\n";
}
