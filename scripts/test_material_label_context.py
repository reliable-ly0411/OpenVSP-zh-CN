"""Source contracts for material action labels and opaque material names.

Together with material_label_context.cpp these are focused source/unit checks;
they do not substitute for displaying and inspecting the native FLTK GUI.
"""
from pathlib import Path
import re
import unittest
import sys

from check_translation_catalog import strip_comments

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / 'src/gui_and_draw'


class MaterialLabelContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.screen = (GUI / 'ScreenBase.cpp').read_text(encoding='utf-8')
        cls.custom = (GUI / 'CustomScreen.cpp').read_text(encoding='utf-8')
        cls.header = (GUI / 'GuiDevice.h').read_text(encoding='utf-8')

    def test_material_button_uses_its_own_fixed_context(self):
        labels = re.findall(r'AddButton\(\s*m_CustomMaterialButton\s*,\s*"([^"]+)"\s*\)', self.screen)
        self.assertEqual(labels, ['Customize Material'])
        self.assertRegex(self.custom, r'CustomScreen::CustomScreen\([^\n]+GeomScreen\([^\n]+"Custom"\s*,\s*"Custom\.html"\s*\)')

    def test_material_names_are_passed_raw_without_translation(self):
        for name in ('ScreenBase.cpp', 'MultTransScreen.cpp'):
            source = strip_comments((GUI / name).read_text(encoding='utf-8'))
            body = source.split('::UpdateMaterialNames()', 1)[1].split('\n}', 1)[0]
            self.assertIn('matNames = MaterialMgr.GetNames();', body)
            self.assertRegex(body, r'm_MaterialChoice\.AddItem\(\s*matNames\[i\]\s*\)')
            self.assertNotRegex(body, r'\bVSPTranslate\w*\s*\(')

    def test_preset_aliases_only_replace_the_menu_label(self):
        for name in ('ScreenBase.cpp', 'MultTransScreen.cpp'):
            source = strip_comments((GUI / name).read_text(encoding='utf-8'))
            start = source.index('m_MaterialChoice.UpdateItems();')
            update = source[start:source.index('m_MaterialChoice.SetVal', source.index('mat->m_Name == choices[i]', start))]
            self.assertIn('choices = m_MaterialChoice.GetItems();', update)
            self.assertIn('LocalizeMaterialChoices( m_MaterialChoice, choices );', update)
        helper = self.screen.split('void LocalizeMaterialChoices(', 1)[1].split('\n}', 1)[0]
        self.assertIn('MaterialMgr.FindMaterial( i - 1, mat ) && mat.m_Name == names[i]', helper)
        self.assertIn('VSPTranslateMaterialPreset( mat.m_Name, mat.m_UserMaterial )', helper)
        self.assertIn('menu->replace( i, label.c_str() );', helper)

    def test_original_custom_material_name_and_selection_are_unchanged(self):
        callback = self.screen.split('void GeomScreen::GuiDeviceCallBack(', 1)[1]
        custom = callback.split('else if ( device == &m_CustomMaterialButton )', 1)[1].split(
            'else if ( device == &m_ScaleAcceptButton )', 1)[0]
        self.assertIn('custom.m_Name = "Custom";', custom)
        self.assertIn('geom_ptr->SetMaterial( custom );', custom)
        self.assertNotRegex(custom, r'\bVSPTranslate\w*\s*\(')
        self.assertIn('geom_ptr->SetMaterial( mat.m_Name, mat.m_Ambi, mat.m_Diff, mat.m_Spec, mat.m_Emis, mat.m_Shininess );', callback)

    def test_choice_keeps_the_original_items(self):
        choice = strip_comments(self.header).split('class Choice : public GuiDevice', 1)[1].split('\n};', 1)[0]
        self.assertRegex(choice, r'GetItems\(\s*\)\s*\{\s*return m_Items;\s*\}')
        self.assertIn('void UpdateItems( bool keepsetting = false );', choice)


def generate(destination):
    # 取生产代码的完整重载组和更新方法，实际执行 C++ 重载选择及菜单刷新。
    header = strip_comments((GUI / 'GuiDevice.h').read_text(encoding='utf-8'))
    choice = header.split('class Choice : public GuiDevice', 1)[1].split('\n};', 1)[0]
    methods = choice[choice.index('virtual void ClearItems'):choice.index('virtual void SetFlagByVal')]
    methods += choice[choice.index('virtual vector< string > GetItems'):choice.index('virtual void SetButtonNameUpdate')]
    fields = choice[choice.index('vector< string > m_Items;'):]
    source = strip_comments((GUI / 'GuiDevice.cpp').read_text(encoding='utf-8'))
    update = source[source.index('void Choice::UpdateItems('):source.index('void Choice::DeviceCB(')]
    destination.write_text('struct Choice : ChoiceFixture {\n' + methods + fields + '\n};\n' + update, encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--generate']:
        generate(Path(sys.argv[2]))
    else:
        unittest.main()
