#include "VSPChinese.h"
#include "DegenGeomWriteStatus.h"
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>

int main()
{
    // 窗口日志只转换已知行，模型名、路径、进度和换行原样保留。
    const std::string progress = "[============            ] 12/24\r";
    const std::string overlap = "Warning: In both the thick and the thin geometry set, so meshed twice: ";
    if ( VSPTranslateFeaConsoleLog( "Finished\n" ) != "已完成\n" ||
         VSPTranslateFeaConsoleLog( "Finished\nWing" ) != "Finished\nWing" ||
         VSPTranslateFeaConsoleLog( "Total Mass =  1.23e+02 kg\n" ) != "总质量 =  1.23e+02 kg\n" ||
         VSPTranslateFeaConsoleLog( "Write STL        " + progress ) != "写入 STL         " + progress ||
         VSPTranslateCfdMeshConsoleLog( "Tag Files        " + progress ) != "标签文件         " + progress ||
         VSPTranslateCfdMeshConsoleLog( "Tag Files [==] 1/2\n" ) != "Tag Files [==] 1/2\n" ||
         VSPTranslateGeometrySetOverlapWarning( overlap + "Wing&Body" ) !=
             "警告：以下几何体同时属于厚曲面集合和薄曲面集合，因此被划分网格两次：Wing&Body" ||
         VSPTranslateMessage( overlap + "Wing" ) != overlap + "Wing" )
    {
        std::cerr << "Unexpected console or overlap translation\n";
        return 10;
    }
    const std::vector<std::string> values = {
        "Wing", "Fuselage", "Center", "CG", "Pod_3", "主翼", "用户模型_7",
        "Export", "Cancel", "机翼", "取消", "Wing &amp; Body",
        "Wing / Fuselage: Export_100%", "@b@.Wing|Left:Right", "Wing&Body_1",
        "/home/test/Wing Design/Export/Mass Properties.vsp3",
        "C:\\Users\\Example\\Fuselage Test\\Model Final.vsp3",
        "/模型/Left Wing 100%/#main.vsp3", "*.vsp3", ""
    };
    // 路径本身也可能出现报告的固定前缀，不能按行或关键字全局替换。
    const std::vector<std::string> paths = { "FAILED TO OPEN: Wing 100% 中文.csv", "Done!\nWing.m" };
    const std::string report = "\nWrote 12 components and 0 blank geoms\nto the following files:\n\n"
        "\t" + paths[0] + "\n\tFAILED TO OPEN: " + paths[1] + "\n";
    const std::string expected = "\n退化几何导出：12 个组件和 0 个空白几何\n输出文件：\n\n"
        "\t" + paths[0] + "\n\t无法打开：" + paths[1] + "\n";
    if (FormatDegenGeomWriteStatus(report, paths) != expected ||
        FormatDegenGeomWriteStatus(report, { paths[1] }) != report ||
        FormatDegenGeomWriteStatus(report + "extra", paths) != report + "extra" ||
        FormatDegenGeomWriteStatus("Done!", paths) != "Done!")
    {
        std::cerr << "DegenGeom status or path changed unexpectedly\n";
        return 10;
    }
    const std::string export_template = VSPTranslateMessage("%s, %s not written");
    if (export_template != "%s，未写入 %s") return 5;
    // Check the exact formatter used by ExportScreen, including '%' in values.
    for (const std::string &value : values)
    {
        if (VSPTranslateLabelAndValue("File Name:", value) != "文件名：" + value)
        {
            std::cerr << "Opaque value was altered\n";
            return 1;
        }
        if (VSPTranslateLabelAndValue("Parm: ", value) != "参数：" + value)
        {
            std::cerr << "Parameter title altered the opaque parameter name\n";
            return 7;
        }
        if (VSPTranslateLabelAndValue("Attribute Explorer: ", value) != "属性浏览器：" + value)
        {
            std::cerr << "Attribute title altered the attached name\n";
            return 8;
        }
        const std::string error = "Cannot export Wing 100% (%s, %n): " + value;
        char rendered[4096];
        const int size = std::snprintf(rendered, sizeof(rendered), export_template.c_str(),
                                       error.c_str(), value.c_str());
        if (size < 0 || static_cast<std::size_t>(size) >= sizeof(rendered) ||
            std::string(rendered) != error + "，未写入 " + value)
        {
            std::cerr << "Export error/path formatter altered opaque values\n";
            return 6;
        }
        const std::string message = "Cannot open model: " + value;
        if (VSPTranslateMessage(message) != message)
        {
            std::cerr << "Unknown message data was altered\n";
            return 2;
        }
    }
    if (VSPTranslateLabelAndValue("Open VSP File", "   (*.vsp3)") != "打开 VSP 文件   (*.vsp3)") return 3;
    for (const auto &value : values)
    {
        if (VSPTranslateFeaConsoleLog(value) != value || VSPTranslateCfdMeshConsoleLog(value) != value) return 11;
    }
    if (VSPTranslateMessage("Cancel") != "取消") return 4;
    if (VSPTranslate("Attribute Explorer") != "属性浏览器") return 9;
    std::cout << "Opaque name/path/message boundaries passed\n";
}
