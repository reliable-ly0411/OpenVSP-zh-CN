// Issue #19: execute the production translator, including context boundaries.
#include "VSPChinese.h"
#include "MaterialPreset.h"
#include <iostream>
#include <string>
#include <utility>
#include <vector>

int main()
{
    const std::vector<std::pair<std::string, std::string>> labels = {
        { "Transparency", "透明度" },
        { "Alpha Start", "起始迎角 α" },
        { "Beta Start", "起始侧滑角 β" },
        { "Mach Start", "起始马赫数" },
        { "ReCref Start", "起始 ReCref" },
        { "Material Alpha", "不透明度 α" },
        { "PowX", "PowX" },
        { "<multiple>", "<多个>" },
        { "Percentage Total Contributed to Final Cd0", "占总寄生阻力系数 Cd0 的百分比" },
        { "Compact percent total", "占比(%)" },
        { "% Total", "占总量 (%)" },
        { "Axis Location", "轴向位置" },
        { "H/W Ratio", "高宽比 H/W" },
        { "Alpha", "迎角 α" },
        { "Project", "工程" },
        { "Tip Treatment", "翼尖处理" },
        { "Sect Alias", "翼段别名" },
        { "Ideal CL", "理想升力系数 CL" },
        { "W Scale", "W 向缩放" },
        { "Apply", "应用" },
        { "*UPDATE*", "*更新*" },
        { "PodGeom", "吊舱几何体" },
        { "Shown", "已显示" },
        { "Not_Shown", "未显示" },
        { "None", "无" },
        { "Average reference chord (Cave)", "平均弦长" },
        { "Load design variables file", "加载" },
        { "Manual", "手动" },
        { "Chosen", "已选" },
        { "The curve being edited does not plot chosen Results", "当前曲线未使用选定的运行记录" },
        { "Skin constraint set action", "设定" },
        { "Point cloud projection", "投影" },
        { "3D point (POINT3D)", "三维点 (POINT3D)" },
        { "Surface point (SURFPT)", "曲面点 (SURFPT)" },
        { "U direction (UDIR)", "U 向 (UDIR)" },
        { "W direction (WDIR)", "W 向 (WDIR)" },
        { "Normal (NDIR)", "法向 (NDIR)" },
        { "Compact ideal CL", "理想 CL" },
        { "Body section alias", "截面别名" },
        { "r/R Split", "r/R 分割" },
        { "Body end cap treatment", "端盖处理" },
        { "Multiple Data Types", "多种数据类型" },
        { "Cobra profile exponent", "轮廓指数" },
        { "Nose exponent for the top and side profiles", "头部俯视、侧视轮廓指数" },
        { "Cobra upper section exponent", "上截面指数" },
        { "Nose upper cross-section exponent", "头部上半横截面指数" },
        { "Cobra lower section exponent", "下截面指数" },
        { "Nose lower cross-section exponent", "头部下半横截面指数" },
        { "Aft base upper cross-section exponent", "尾底上半横截面指数" },
        { "Aft base lower cross-section exponent", "尾底下半横截面指数" },
        { "Texture opacity control", "不透明度" },
        { "2D background image width scale", "宽度缩放" },
        { "3D background in front of model", "模型前方" },
        { "3D background behind model", "模型后方" },
        { "Set", "集合" },
        { "Load", "载荷" },
        { "fix", "固定" },
        { "free", "自由" },
        { "Covert", "Covert" },
        { "Sweep", "后掠" },
        { "Condition Sweep", "工况扫描" },
        { "DegenGeom...", "退化几何..." },
        { "Degen Geom - Compute Models, File IO", "退化几何——计算模型与文件输入输出" },
        { "Degen Set:", "退化几何集合：" },
        { "Degen", "退化几何" },
        { "Surface Degen", "退化曲面模型" },
        { "Plate Degen", "退化板模型" },
        { "Camber Degen", "退化弯度面" },
        { "Orthotropic w/ Transverse Isotropy", "正交各向异性（横观各向同性）" },
        { "Orthotropic", "正交各向异性" },
        { "Isotropic", "各向同性" },
        { "Activity Factor", "Activity Factor" },
        { "Plan", "平面形" },
        { "Plane", "平面" },
        { "Flat End Cap", "平头端盖" },
        { "Round End Cap", "圆头端盖" },
        { "Flat", "平直" },
        { "Round", "圆滑" },
        { "FLAT", "平直" },
        { "ROUND", "圆滑" },
        { "To FEM", "FEM 单位值" }
    };
    for ( const auto &entry : labels )
    {
        const std::string actual = VSPTranslate( entry.first );
        if ( actual != entry.second )
        {
            std::cerr << entry.first << " -> " << actual
                      << "; expected " << entry.second << '\n';
            return 1;
        }
    }

    const std::vector<std::string> identifiers = {
        "DegenGeom", "CreateDegenGeom", "DegenGeom.csv", "model_DegenGeom.m",
        "FF_B_COVERT", "FF_W_COVERT", "FEA_ENG_ORTHO_TRANS_ISO",
        "FLAT_END_CAP", "ROUND_END_CAP", "TIRE_FLAT_CONTACT",
        "AF", "AFLimit", "E1", "E2", "E3", "G23", "nu23",
        "Hoerner", "Torenbeek", "Shevell", "Williams", "Kroo"
    };
    for ( const std::string &value : identifiers )
    {
        if ( VSPTranslate( value ) != value )
        {
            std::cerr << "Technical identifier changed: " << value << '\n';
            return 2;
        }
    }

    // Identical words may be user names or paths. Only the known label is
    // translated at the opaque-value boundary, never the value itself.
    const std::vector<std::string> values = {
        "Plan", "Flat", "Round", "Flat End Cap", "Round End Cap", "To FEM",
        "DegenGeom...", "Activity Factor", "Covert", "Design", "用户机翼 Plan_7",
        "/tmp/Plan/Flat End Cap/Covert_DegenGeom.vsp3",
        "C:\\模型\\Activity Factor\\Round.vsp3"
    };
    for ( const std::string &value : values )
    {
        if ( VSPTranslateLabelAndValue( "Name", value ) != "名称" + value )
        {
            std::cerr << "Opaque user value changed: " << value << '\n';
            return 3;
        }
    }

    if ( VSPTranslateSplitStitchReason( "No surfaces to export" ) != "没有可导出的曲面" ||
         VSPTranslateSplitStitchReason( "Surface Intersection is running" ) != "正在进行曲面求交" ||
         VSPTranslateSplitStitchReason( "Wing" ) != "Wing" ) return 22;
    const std::string bar = "[============            ] 1/2";
    if ( VSPTranslateTrimmedSurfaceLog( "Trim Surfaces    " + bar + "\r" ) != "修剪曲面         " + bar + "\r" ||
         VSPTranslateTrimmedSurfaceLog( "Write IGES/STEP  " + bar + "\n" ) != "写入 IGES/STEP   " + bar + "\n" ||
         VSPTranslateTrimmedSurfaceLog( "Done\n" ) != "完成\n" ||
         VSPTranslateTrimmedSurfaceLog( "Trim Surfaces    Wing\n" ) != "Trim Surfaces    Wing\n" ||
         VSPTranslateTrimmedSurfaceLog( "Done" ) != "Done" ) return 23;

    if ( VSPTranslateMaterialPreset( "Emerald", false ) != "祖母绿" ||
         VSPTranslateMaterialPreset( "Emerald", true ) != "Emerald" ||
         VSPTranslateMaterialPreset( "Blank", false ) != "空白材质" ||
         VSPTranslateMaterialPreset( "Gold", true ) != "Gold" ||
         VSPTranslateMaterialPreset( "Wing", false ) != "Wing" )
    {
        std::cerr << "Material preset boundary failed.\n";
        return 21;
    }

    if ( VSPTranslateResultType( "string" ) != "字符串" ||
         VSPTranslateResultType( "integer" ) != "整数" ||
         VSPTranslateResultType( "attribute group" ) != "属性组" ||
         VSPTranslateMessage( "Multiple Data Types" ) != "多种数据类型" ||
         VSPTranslateMessage( "No Attributes Selected" ) != "未选择属性" ||
         VSPTranslateMessage( "9 Attributes" ) != "9 Attributes" ||
         VSPTranslateResultType( "double matrix" ) != "双精度矩阵" ||
         VSPTranslateResultType( "Wing" ) != "Wing" )
    {
        std::cerr << "Result type label boundary failed.\n";
        return 20;
    }

    // 字段名称与内置说明必须共同命中，Wing 等用户文本不能落入普通词表。
    if ( VSPTranslateMessage( "Planar slicing results." ) != "平面切片结果。" ||
         VSPTranslateSliceDescription( "Axis_Vector", "Normal vector for slice generation." ) != "切片平面的法向量。" ||
         VSPTranslateSliceDescription( "Slice_Area_Center", "Slice center of area." ) != "切片形心。" ||
         VSPTranslateSliceDescription( "Slice_Area", "Area of slice." ) != "切片面积。" ||
         VSPTranslateSliceDescription( "Slice_Area", "Wing" ) != "Wing" ||
         VSPTranslateSliceDescription( "User_Area", "Area of slice." ) != "Area of slice." ||
         VSPTranslateSliceDescription( "Slice_Loc", "Wing vs Index (all)" ) != "Wing vs Index (all)" )
    {
        std::cerr << "Planar slicing description boundary failed.\n";
        return 8;
    }

    if ( VSPTranslateMenuPath( "Analysis/DegenGeom..." ) != "分析/退化几何..." ) return 4;
    if ( VSPTranslateBrowserHeader( "@b@.NORMAL SET:@b@.DEGEN SET" ) !=
         "@b@.常规集合:@b@.退化几何集合" ) return 5;
    if ( VSPTranslate( "@b@.DEGEN SET" ) != "@b@.DEGEN SET" ) return 6;
    if ( VSPTranslateBrowserHeader( "User:DEGEN SET" ) != "User:DEGEN SET" ) return 7;
    // 固定说明需和字段对应。用户文本、同名不同义字段和参数标识不翻译。
    if ( VSPTranslateCompGeomDescription( "Comp_Name", "Component names." ) != "部件名称。" ||
         VSPTranslateCompGeomDescription( "Num_Meshes", "Number of components." ) != "部件数。" ||
         VSPTranslateCompGeomDescription( "Total_Num_Meshes", "Number of starting meshes." ) != "初始网格数。" ||
         VSPTranslateCompGeomDescription( "Total_Wet_Area", "Trimmed combined wetted surface area." ) != "裁剪后的总湿表面积。" ||
         VSPTranslateSliceDescription( "Num_Meshes", "Number of starting meshes." ) != "初始网格数。" ||
         VSPTranslateCompGeomDescription( "Num_Meshes", "Number of starting meshes." ) != "Number of starting meshes." ||
         VSPTranslateCompGeomDescription( "Custom", "Component names." ) != "Component names." ||
         VSPTranslateCompGeomDescription( "Comp_Name", "free" ) != "free" ||
         VSPTranslateCompGeomDescription( "Comp_Name", "PodGeom" ) != "PodGeom" )
    {
        std::cerr << "CompGeom description boundary failed.\n";
        return 9;
    }
    const std::string comp_lf =
        "...Comp Geom...\n1 Num Comps\n1 Total Num Meshes\n272 Total Num Tris\n"
        "Theo_Area   Wet_Area   Theo_Vol    Wet_Vol  Name\n"
        "29.924  29.924  7.647  7.647  Totals\n"
        "UNKNOWN WARNING\nTag_Theo_Area   Tag_Wet_Area    Tag_Name\n"
        "100  100  Name Num Comps\n SS_Theo_Area    SS_Wet_Area    SS_Name";
    const std::string comp_lf_expected =
        "…组合几何…\n1 组件数\n1 网格总数\n272 三角形总数\n"
        "列：理论面积、湿表面积；\n理论体积、裁剪后体积、名称\n"
        "Theo_Area   Wet_Area   Theo_Vol    Wet_Vol  Name\n"
        "29.924  29.924  7.647  7.647  Totals\n"
        "UNKNOWN WARNING\n标签：理论面积、湿表面积、名称\n"
        "Tag_Theo_Area   Tag_Wet_Area    Tag_Name\n"
        "100  100  Name Num Comps\n子曲面：理论面积、湿表面积、名称\n"
        " SS_Theo_Area    SS_Wet_Area    SS_Name";
    if ( VSPTranslateCompGeomReport( comp_lf ) != comp_lf_expected ) return 12;
    if ( VSPTranslateCompGeomReport( "...Comp Geom...\r\n2 Num Comps\r\n" ) !=
         "…组合几何…\r\n2 组件数\r\n" ) return 13;
    if ( VSPTranslateCompGeomReport( "Other\n1 Num Comps\n" ) != "Other\n1 Num Comps\n" ) return 14;
    if ( VSPTranslateCompGeomReport( "...Comp Geom...\nuser Num Comps\n" ) !=
         "…组合几何…\nuser Num Comps\n" ) return 15;
    if ( !VSPTranslateCompGeomReport( "" ).empty() ) return 16;
    const std::string slice = "...Slice...\r\n1 Num Comps\r\n1 Total Num Meshes\r\n272 Total Num Tris\r\n"
        "1.00000 0.00000 0.00000 Axis Vector\r\n\r\n    Loc    XCenter  YCenter  ZCenter         Area\r\n"
        "  1.00  2.00  3.00  4.00  5.00\r\n2 Num Comps";
    const std::string expected = "…平面切片…\r\n1 组件数\r\n1 网格总数\r\n272 三角形总数\r\n"
        "1.00000 0.00000 0.00000 法向量 (XYZ)\r\n\r\n列：位置、X/Y/Z 中心、面积\r\n"
        "    Loc    XCenter  YCenter  ZCenter         Area\r\n  1.00  2.00  3.00  4.00  5.00\r\n2 Num Comps";
    if ( VSPTranslatePlanarSliceReport( slice ) != expected ||
         VSPTranslatePlanarSliceReport( comp_lf ) != comp_lf ||
         VSPTranslateCompGeomReport( slice ) != slice ) return 17;
    // WriteSliceFile 在标题前逐行写出警告和原名，名称即使与词表相同也不能翻译。
    const std::string warnings = "WARNING: 1 degenerate triangle removed\r\n"
                                 "WARNING: 1 open meshes removed\r\n     Removed: Area\r\n"
                                 "WARNING: 1 open meshes merged\r\n     Merged: WingGeom\r\n";
    const std::string merged = "WARNING: 1 open meshes merged\n     Merged: WingGeom\n";
    if ( VSPTranslatePlanarSliceReport( warnings + slice ) != warnings + expected ||
         VSPTranslatePlanarSliceReport( merged + "...Slice...\n1 Num Comps\n" ) != merged + "…平面切片…\n1 组件数\n" ||
         VSPTranslatePlanarSliceReport( warnings ) != warnings ||
         VSPTranslatePlanarSliceReport( "WARNING: unfinished" ) != "WARNING: unfinished" ||
         VSPTranslatePlanarSliceReport( "User\n" + slice ) != "User\n" + slice ) return 18;
    if ( VSPTranslateResultType( "double" ) != "双精度" ||
         VSPTranslateResultType( "integer" ) != "整数" ||
         VSPTranslateResultType( "Wing" ) != "Wing" ||
         VSPTranslateResultType( "Int" ) != "Int" ) return 19;
    // 螺旋桨页走精确消息入口，通用短语和参数说明仍保留英文。
    if ( VSPTranslateMessage( "Propeller Activity Factor" ) != "桨叶面积因子 AF" ||
         VSPTranslateMessage( "Activity Factor" ) != "Activity Factor" ||
         VSPTranslateMessage( "Propeller activity factor" ) != "Propeller activity factor" ) return 24;
    std::cout << "Engineering terminology passed: " << labels.size() << " labels, "
              << identifiers.size() << " identifiers, " << values.size()
              << " opaque values, 4 menu/header boundaries.\n";
    return 0;
}
