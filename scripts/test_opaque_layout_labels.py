#!/usr/bin/env python3
"""Source contracts and a focused production-method test seam for opaque labels.

The generated C++ includes actual GroupLayout method bodies, not reimplemented
translation logic. Small FLTK/device doubles record labels and layout calls;
this does not replace a native build or graphical acceptance test.
"""
from pathlib import Path
import argparse
import re
import unittest

from check_translation_catalog import strip_comments

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / 'src/gui_and_draw'


def method(source, name, first_arg):
    code = strip_comments(source)
    match = re.search(r'(?:void|Fl_Box\*|string)\s+GroupLayout::' + name +
                      r'\(\s*' + first_arg + r'[^)]*\)\s*(?:const\s*)?\{', code)
    if not match:
        raise ValueError('Missing GroupLayout method: ' + name)
    depth = 1
    end = match.end()
    while depth and end < len(code):
        depth += (code[end] == '{') - (code[end] == '}')
        end += 1
    if depth:
        raise ValueError('Unbalanced method body: ' + name)
    return code[match.start():end]


def dynamic_call(source, layout, argument):
    return re.search(r'\b' + layout + r'\.(\w+)\(\s*' + argument + r'\s*\)',
                     strip_comments(source))


def label_output_only():
    # Upstream added output-only table labels in 3.54; retain older behavior.
    version = (ROOT / 'src/cmake/VSP_Version.cmake').read_text(encoding='utf-8')
    minor = int(re.search(r'SET\(\s*VSPVER_MINOR\s+(\d+)\s*\)', version)[1])
    return minor >= 54


def generate(destination):
    """Extract production layout methods and the dynamic entry points they use."""
    destination.mkdir(parents=True, exist_ok=True)
    header = strip_comments((GUI / 'GroupLayout.h').read_text(encoding='utf-8'))
    source = (GUI / 'GroupLayout.cpp').read_text(encoding='utf-8')
    declarations, definitions = [], []
    # 保留生产代码中的开关初值和设置方法，普通布局、脚本布局使用同一组控件。
    for pattern in (r'bool m_TranslateLabels\s*=\s*\w+;', r'void SetTranslateLabels\([^)]*\)\s*\{[^}]+\}'):
        declarations.append(re.search(pattern, header).group())
    for name, arg in [('DisplayLabel', 'const string&'),
                      ('AddButton', 'TriggerButton&'), ('AddButtonRaw', 'TriggerButton&'),
                      ('AddDividerBox', 'const string&'), ('AddDividerBoxRaw', 'const string&'),
                      ('AddLabel', r'const char\*'), ('AddLabelRaw', r'const char\*')]:
        declaration = re.search(r'(?:void|Fl_Box\*|string)\s+' + name + r'\(\s*' +
                                arg + r'[^;]+;', header)
        if declaration:
            declarations.append(declaration.group())
            definitions.append(method(source, name, arg))
    component = dynamic_call((GUI / 'ParasiteDragScreen.cpp').read_text(encoding='utf-8'),
                             'm_TableCompNamesLayout', r'm_labels\[index\],\s*label\.c_str\(\s*\)')
    group = dynamic_call((GUI / 'UserParmScreen.cpp').read_text(encoding='utf-8'),
                         'm_AdjustLayout', 'groupName')
    excrescence = dynamic_call((GUI / 'ParasiteDragScreen.cpp').read_text(encoding='utf-8'),
                                'm_TableCompNamesLayout',
                                r'excresRowVec\[i\]\.Label\.c_str\(\s*\),\s*TYPICAL_INPUT_WIDTH \* 2 - 15')
    if not component or not group or not excrescence:
        raise ValueError('Cannot identify the production dynamic-label call sites')
    definitions += [
        'const bool kLabelOutputOnly = ' + str(label_output_only()).lower() + ';',
        'void component_label(GroupLayout& layout, TriggerButton& button, const string& label)\n'
        '{ layout.' + component[1] + '(button, label.c_str()); }',
        'Fl_Box* user_group_label(GroupLayout& layout, const string& label)\n'
        '{ return layout.' + group[1] + '(label); }',
        'void excrescence_label(GroupLayout& layout, const string& label)\n'
        '{ layout.' + excrescence[1] + '(label.c_str(), 145); }',
    ]
    (destination / 'layout_label_declarations.inc').write_text('\n'.join(declarations), encoding='utf-8')
    (destination / 'layout_label_definitions.inc').write_text('\n\n'.join(definitions), encoding='utf-8')


class OpaqueLayoutLabelTests(unittest.TestCase):
    def test_run_browser_translates_only_the_header(self):
        source = strip_comments((GUI / 'GuiDevice.cpp').read_text(encoding='utf-8'))
        header = source.split('void ColCheckBrowser::AddHeader(', 1)[1].split('\n}', 1)[0]
        row = source.split('void ColCheckBrowser::AddLine(', 1)[1].split('\n}', 1)[0]
        self.assertIn('string( 1, column_char() ) + VSPTranslateBrowserHeader( text );', header)
        self.assertIn('string( 1, column_char() ) + text;', row)
        self.assertNotIn('VSPTranslate', row)
        for body in (header, row):
            self.assertIn('add( line.c_str() );', body)

    def test_component_label_uses_raw_button(self):
        source = (GUI / 'ParasiteDragScreen.cpp').read_text(encoding='utf-8')
        call = dynamic_call(source, 'm_TableCompNamesLayout',
                            r'm_labels\[index\],\s*label\.c_str\(\s*\)')
        self.assertIsNotNone(call)
        self.assertEqual(call[1], 'AddButtonRaw')
        self.assertIn('GetComponentTableLabel( subsurfFlag, lastID, index )', source)

    def test_user_group_header_uses_raw_divider(self):
        source = (GUI / 'UserParmScreen.cpp').read_text(encoding='utf-8')
        call = dynamic_call(source, 'm_AdjustLayout', 'groupName')
        self.assertIsNotNone(call)
        self.assertEqual(call[1], 'AddDividerBoxRaw')
        self.assertIn('string groupName = p->GetDisplayGroupName();', source)
        self.assertIn('m_PredefGroup.AddDividerBox( "Predefined" );', source)

    def test_excrescence_name_uses_raw_label(self):
        source = (GUI / 'ParasiteDragScreen.cpp').read_text(encoding='utf-8')
        call = dynamic_call(source, 'm_TableCompNamesLayout',
                            r'excresRowVec\[i\]\.Label\.c_str\(\s*\),\s*TYPICAL_INPUT_WIDTH \* 2 - 15')
        self.assertIsNotNone(call)
        self.assertEqual(call[1], 'AddLabelRaw')
        self.assertIn('AddLabel( "Excrescence"', source)

    def test_raw_helpers_copy_without_translation(self):
        source = (GUI / 'GroupLayout.cpp').read_text(encoding='utf-8')
        for name, arg, widget, value in [('AddButtonRaw', 'TriggerButton&', 'flbutton', 'label'),
                                         ('AddDividerBoxRaw', 'const string&', 'flbox', r'text\.c_str\(\s*\)'),
                                         ('AddLabelRaw', r'const char\*', 'button', 'label')]:
            body = method(source, name, arg)
            self.assertRegex(body, r'SetMathLabel\(\s*' + widget + r',\s*' + value + r'\s*\)')
            self.assertNotRegex(body, r'\b(?:VSPTranslate\w*|DisplayLabel)\s*\(')
            self.assertIn('m_Group->add(', body)
            if name == 'AddLabelRaw':
                self.assertEqual('set_output();' in body, label_output_only())
                self.assertNotIn('NewLineX();', body)
            else:
                self.assertIn('NewLineX();', body)

    def test_math_label_copies_the_original_text(self):
        # 3.57 的通用公式排版入口只设置绘制方式，不应再翻译用户标签。
        source = strip_comments((GUI / 'MathLabel.cpp').read_text(encoding='utf-8'))
        widget = source.split('void SetMathLabel( Fl_Widget* w, const char* label )', 1)[1].split('\n}', 1)[0]
        self.assertRegex(widget, r'w->copy_label\(\s*label\s*\)')
        menu = source.split('void SetMathLabel( Fl_Menu_Item* item )', 1)[1].split('\n}', 1)[0]
        self.assertIn('HasMath( item->label() )', menu)
        self.assertNotRegex(widget + menu, r'\b(?:VSPTranslate\w*|DisplayLabel)\s*\(')

    def test_static_helpers_translate_once_before_raw_construction(self):
        source = (GUI / 'GroupLayout.cpp').read_text(encoding='utf-8')
        for name, arg, value in [('AddButton', 'TriggerButton&', 'label'),
                                 ('AddDividerBox', 'const string&', 'text'),
                                 ('AddLabel', r'const char\*', 'label')]:
            body = method(source, name, arg)
            self.assertEqual(body.count('DisplayLabel('), 1)
            self.assertNotIn('VSPTranslate(', body)
            self.assertIn(name + 'Raw(', body)
            self.assertRegex(body, r'DisplayLabel\(\s*' + value + r'\s*\)')

    def test_script_layout_disables_translation_for_user_labels(self):
        custom = strip_comments((GUI / 'CustomScreen.cpp').read_text(encoding='utf-8'))
        constructor = custom.split('CustomScreen::CustomScreen(', 1)[1].split('\n}', 1)[0]
        self.assertRegex(constructor, r'm_Layout\.SetTranslateLabels\(\s*false\s*\)')
        self.assertNotRegex(custom, r'VSPTranslate\w*\([^;]*?def\.m_Label')
        for method_name in ('AddButton', 'AddDividerBox', 'AddSlider', 'AddChoice'):
            self.assertRegex(custom, rf'm_Layout\.{method_name}\([^;]*?def\.m_Label\.c_str\(')
        layout = strip_comments((GUI / 'GroupLayout.cpp').read_text(encoding='utf-8'))
        display = method(layout, 'DisplayLabel', 'const string&')
        self.assertEqual(display.count('VSPTranslate('), 1)
        self.assertNotRegex(layout.replace(display, ''), r'VSPTranslate\(\s*(?:label|text)\s*\)')

    def test_callsite_guards_ignore_comments(self):
        for text in ['// m_AdjustLayout.AddDividerBoxRaw( groupName );',
                     '/* m_AdjustLayout.AddDividerBoxRaw( groupName ); */']:
            self.assertIsNone(dynamic_call(text, 'm_AdjustLayout', 'groupName'))
        wrong = dynamic_call('m_AdjustLayout.AddDividerBox(groupName);', 'm_AdjustLayout', 'groupName')
        self.assertNotEqual(wrong[1], 'AddDividerBoxRaw')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--generate', type=Path)
    parser.add_argument('--source-root', type=Path, default=ROOT)
    args, rest = parser.parse_known_args()
    ROOT = args.source_root
    GUI = ROOT / 'src/gui_and_draw'
    if args.generate:
        generate(args.generate)
    else:
        unittest.main(argv=[__file__] + rest)
