#include "VSPChinese.h"
#include "MaterialPreset.h"
#include <iostream>
#include <string>
#include <vector>

using std::string;
using std::vector;

// 仅模拟菜单存储和界面开关，选项重载、数据及刷新逻辑取自 GuiDevice。
struct Menu
{
    vector<string> labels;
    int selected = 0;
    void clear() { labels.clear(); }
    int value() const { return selected; }
    void value(int index) { selected = index; }
    void add(const char* label, int, int, int, int) { labels.emplace_back(label); }
    void replace(int index, const char* label) { labels.at(index) = label; }
};
struct ScreenMgr
{
    ScreenMgr* GetScreenMgr() { return this; }
    bool IsGUIElementDisabled(int) { return false; }
};
struct ChoiceFixture
{
    Menu menu;
    Menu* m_Choice = &menu;
    ScreenMgr* m_Screen = nullptr;
    int m_Type = 0;
    void Activate() {}
    void Deactivate() {}
    static string GenerateRandomID(int) { return "placeholder"; }
};
#include "choice_methods.inc"

int main()
{
    if (VSPTranslate("Customize Material") != "自定义") return 1;
    if (VSPTranslate("Custom") != "自定义几何体") return 2;

    // Exact catalog keys and their translations are still opaque as user values.
    const std::vector<std::string> names = {
        "Custom", "Customize Material", "自定义", "自定义几何体",
        "Custom & 100%", "@b@.Custom|Left:Right", "用户材质 Custom"
    };
    for (const std::string& name : names)
    {
        if (VSPTranslateLabelAndValue("Material:", name) != "材料：" + name)
        {
            std::cerr << "Opaque material name changed\n";
            return 3;
        }
    }
    Choice choice;
    choice.AddItem("Custom");
    choice.AddItem(string("Custom"));
    choice.AddItem("Customize Material", 17);
    choice.AddItem(string("Customize Material"), 23);
    choice.UpdateItems();
    if (choice.menu.labels != vector<string>{"自定义几何体", "Custom", "自定义", "Customize Material"} ||
        choice.GetItems() != vector<string>{"Custom", "Custom", "Customize Material", "Customize Material"} ||
        choice.m_Vals != vector<int>{0, 1, 17, 23})
    {
        std::cerr << "Fixed labels and material names collided or selection values changed\n";
        return 4;
    }
    choice.ClearItems();
    for (const auto& name : names) choice.AddItem(name);
    choice.menu.value(2);
    choice.UpdateItems(true);
    if (choice.menu.labels != names || choice.GetItems() != names || choice.menu.value() != 2)
    {
        std::cerr << "Repopulated material chooser altered user names or selection\n";
        return 5;
    }
    // 同名字面量不能决定来源。只有材质管理器确认的预设可使用中文别名。
    if ( VSPTranslateMaterialPreset( "Emerald", false ) != "祖母绿" ||
         VSPTranslateMaterialPreset( "Blank", false ) != "空白材质" ||
         VSPTranslateMaterialPreset( "Gold", true ) != "Gold" ||
         VSPTranslateMaterialPreset( "Emerald", true ) != "Emerald" ||
         VSPTranslateMaterialPreset( "Wing", false ) != "Wing" ) return 6;
    std::cout << "Material action context and 7 opaque names passed\n";
}
