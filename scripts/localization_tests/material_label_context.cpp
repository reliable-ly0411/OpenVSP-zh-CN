#include "VSPChinese.h"
#include <iostream>
#include <string>
#include <vector>

using std::string;
using std::vector;

// 仅模拟菜单存储和界面开关，选项重载、数据及刷新逻辑取自 GuiDevice。
struct Fl_Menu_Item
{
    string text;
    bool math_checked = false;
};
void SetMathLabel(Fl_Menu_Item* item) { item->math_checked = true; }
struct Menu
{
    vector<Fl_Menu_Item> items;
    int selected = 0;
    void clear() { items.clear(); }
    int value() const { return selected; }
    void value(int index) { selected = index; }
    void add(const char* label, int, int, int, int)
    {
        items.emplace_back();
        items.back().text = label;
    }
    void replace(int index, const char* label) { items.at(index).text = label; }
    const Fl_Menu_Item* menu() const { return items.data(); }
    vector<string> labels() const
    {
        vector<string> result;
        for (const auto& item : items) result.push_back(item.text);
        return result;
    }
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
    if (choice.menu.labels() != vector<string>{"自定义几何体", "Custom", "自定义", "Customize Material"} ||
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
    if (choice.menu.labels() != names || choice.GetItems() != names || choice.menu.value() != 2)
    {
        std::cerr << "Repopulated material chooser altered user names or selection\n";
        return 5;
    }
    // 3.57 的菜单项检查公式时仍须区分固定标签、同名用户值及枚举值。
    choice.ClearItems();
    choice.AddItem("Mouse drag", 11);
    choice.AddItem(string("Mouse drag"), 14);
    choice.AddItem("$C_D$", 21);
    choice.AddItem("SPAN", 15);
    choice.AddItem(string("SPAN"), 32);
    choice.UpdateItems();
    if (choice.menu.labels() != vector<string>{"拖动", "Mouse drag", "$C_D$", "双臂平举", "SPAN"} ||
        choice.GetItems() != vector<string>{"Mouse drag", "Mouse drag", "$C_D$", "SPAN", "SPAN"} ||
        choice.m_Vals != vector<int>{11, 14, 21, 15, 32} || !choice.menu.items.at(2).math_checked)
    {
        std::cerr << "Choice math label, display context or values changed\n";
        return 6;
    }
    std::cout << "Material action context, 7 opaque names and math choice labels passed\n";
}
