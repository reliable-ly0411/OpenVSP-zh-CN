#!/usr/bin/env python3
"""Check GUI call sites as well as catalog strings for display/data boundaries.

These source contracts complement the real VSPChinese C++ tests. They are not
native GUI execution or visual acceptance tests.
"""
from pathlib import Path
import re
import unittest

from check_translation_catalog import has_unconditional_translation_include, strip_comments

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / 'src/gui_and_draw'


def export_alert_is_safe(source):
    """The format is translated before opaque values reach FLTK's formatter."""
    return bool(re.search(
        r'\bfl_alert\s*\(\s*VSPTranslateMessage\s*\(\s*"%s, %s not written"\s*\)'
        r'\s*\.c_str\(\s*\)\s*,\s*err\.c_str\(\s*\)\s*,\s*newfile\.c_str\(\s*\)\s*\)',
        strip_comments(source)))


def parm_title_is_safe(source):
    # 标题第一项用于内部查找，第二项才是显示文本；两者都必须保留用户命名。
    code = strip_comments(source)
    return all(re.search(pattern, code) for pattern in (
        r'parm_name\s*=\s*parm_ptr->GetName\(\s*\)\s*;',
        r'header_str\s*=\s*"Parm: "\s*\+\s*parm_name\s*;',
        r'\bSetTitle\(\s*header_str\s*,\s*VSPTranslateLabelAndValue\(\s*"Parm: "\s*,\s*parm_name\s*\)\s*\)',
    ))


def file_chooser_title_is_safe(source):
    return bool(re.search(
        r'\bSetTitle\(\s*title\s*\+\s*filter_str\s*,\s*'
        r'VSPTranslateLabelAndValue\(\s*title\s*,\s*filter_str\s*\)\s*\)',
        strip_comments(source)))


def attribute_title_is_safe(source):
    code = strip_comments(source)
    return all(re.search(pattern, code) for pattern in (
        r'header_str\s*=\s*"Attribute Explorer"\s*;',
        r'name\s*=\s*AttributeMgr\.GetName\(\s*ac_ptr->GetAttachID\(\s*\)\s*\)\s*;',
        r'\bSetTitle\(\s*header_str\s*\+\s*" : "\s*\+\s*name\s*,\s*'
        r'VSPTranslateLabelAndValue\(\s*"Attribute Explorer: "\s*,\s*name\s*\)\s*\)',
        r'\bSetTitle\(\s*header_str\s*\)',
    ))


def parm_description_is_safe(source):
    code = strip_comments(source)
    # 3.51.x already displays every description raw. Do not require it to add
    # translation or a newer distinction just to satisfy this regression test.
    if re.search(r'm_DescString\.Update\(\s*parm_ptr->GetDescript\(\s*\)\s*\)', code):
        return True
    # 两个参数均须匹配对象、参数和默认文案，避免误译同名用户记录。
    if re.search(
        r'string description\s*=\s*parm_ptr->GetDescript\(\s*\)\s*;\s*'
        r'const auto \*pod\s*=\s*dynamic_cast<const PodGeom \*>\(\s*parm_ptr->GetContainer\(\s*\)\s*\);\s*'
        r'const auto \*ellipsoid\s*=\s*dynamic_cast<const EllipsoidGeom \*>\(\s*parm_ptr->GetContainer\(\s*\)\s*\);\s*'
        r'if\s*\(\s*pod\s*&&\s*parm_ptr\s*==\s*&pod->m_Length\s*&&\s*description\s*==\s*"Length of pod"\s*\)\s*'
        r'\{\s*description\s*=\s*VSPTranslate\(\s*description\s*\);\s*\}\s*'
        r'else if\s*\(\s*ellipsoid\s*&&\s*parm_ptr\s*==\s*&ellipsoid->m_Bradius\s*&&\s*'
        r'description\s*==\s*"B \(y\) radius of ellipsoid"\s*\)\s*'
        r'\{\s*description\s*=\s*"椭球沿 Y 轴的半径（B）";\s*\}\s*'
        r'm_DescString\.Update\(\s*description\s*\)', code):
        return True
    return bool(re.search(
        r'const string description\s*=\s*LinkMgr\.GetUserParmIndex\(\s*pid\s*\)\s*>=\s*0\s*\?\s*'
        r'parm_ptr->GetDescript\(\s*\)\s*:\s*VSPTranslate\(\s*parm_ptr->GetDescript\(\s*\)\s*\)\s*;\s*'
        r'm_DescString\.Update\(\s*description\s*\)', code))


def vector_alert_is_safe(source):
    return bool(re.search(
        r'\bAlert\s*\(\s*VSPTranslateLabelAndValue\s*\(\s*"Could not write the vector file "'
        r'\s*,\s*fname\s*\)\s*\)', strip_comments(source)))


def prop_preset_prompt_is_safe(source):
    return bool(re.search(
        r'\bfl_choice\s*\(\s*"%s"\s*,\s*VSPTranslate\(\s*"Cancel"\s*\)\.c_str\(\s*\)\s*,\s*'
        r'VSPTranslate\(\s*"Ok"\s*\)\.c_str\(\s*\)\s*,\s*0\s*,\s*'
        r'VSPTranslateMessage\(\s*"Replace the sections, blade curves, pitch and rotation with the preset\?"'
        r'\s*\)\.c_str\(\s*\)\s*\)\s*==\s*1', strip_comments(source)))


class DisplayTranslationBoundaryTests(unittest.TestCase):
    def test_attribute_types_are_labels_and_counts_are_scoped_to_groups(self):
        screen = strip_comments((GUI / 'AttributeScreen.cpp').read_text(encoding='utf-8'))
        for choice in ('m_AttrTypeSearchChoice', 'm_AttrTypeChoice'):
            self.assertIn(choice + '.AddItem( label, type );', screen)
            self.assertIn(choice + '.GetVal()', screen)
        tree = strip_comments((GUI / 'AttributeEditor.cpp').read_text(encoding='utf-8'))
        helper = tree.split('std::string AttributeTreeValue(', 1)[1].split('\n}', 1)[0]
        self.assertIn('data.GetType() == vsp::ATTR_COLLECTION_DATA', helper)
        self.assertIn('return data.GetAsString( true );', helper)
        self.assertEqual(tree.count('AttributeTreeValue( *nvd )'), 2)
        self.assertEqual(tree.count('VSPTranslateResultType( nvd->GetTypeName() )'), 2)

    def test_only_owned_collections_and_synthetic_attribute_branches_are_translated(self):
        tree = strip_comments((GUI / 'AttributeEditor.cpp').read_text(encoding='utf-8'))
        branch = tree.split('string AttributeBranchLabel(', 1)[1].split('\n}', 1)[0]
        self.assertIn('AttributeMgr.GetObjectType( marker ) != vsp::ATTROBJ_FREE', branch)
        for marker, kind in (('Geoms', 'GEOM'), ('Measures', 'MEASURE'), ('Modes', 'MODE'),
                             ('VarPresetGroups', 'VARGROUP'), ('Sections', 'SEC'), ('XSecs', 'XSEC'),
                             ('SubSurfs', 'SUBSURF'), ('Parms', 'PARM'), ('Settings', 'VARSETTING')):
            self.assertRegex(branch, rf'marker == "{marker}"[^\n]*type == vsp::ATTROBJ_{kind}\b')
        self.assertIn('dynamic_cast<WingSect *>( ParmMgr.FindParmContainer( child ) )', branch)
        self.assertIn('collection->GetAttachID() == child', branch)
        self.assertIn('setting->GetGroupID() == ids[pos - 1]', branch)
        self.assertIn('AttributeMgr.GetCollectionFromParentID( owner ) == collection', tree)
        self.assertIn('editor_root && link && link->GetAttrCollection() == collection', tree)
        row = tree.split('nvd = AttributeMgr.GetAttributePtr( id );', 1)[1].split('m_AttrTree->AddRow', 1)[0]
        self.assertRegex(row, r'(?s)if \( nvd \).*?AttributeTreeValue\( \*nvd \).*?else\s*\{\s*'
                              r'if \( ac && id == coll_id && row_str == "Attributes" &&\s*IsDefaultAttributeCollection')
        self.assertIn('else if ( row_str == id )', row)
        self.assertNotIn('VSPTranslate( row_str', row)

    def test_both_parameter_link_lists_use_the_translated_header(self):
        source = strip_comments((GUI / 'ParmScreen.cpp').read_text(encoding='utf-8'))
        header = 'const string header = VSPTranslateBrowserHeader( "@b@.COMP:@b@.GROUP:@b@.PARM:" );'
        self.assertIn(header, source)
        for browser in ('m_LinkToBrowser', 'm_LinkFromBrowser'):
            first = source.split(browser + '->clear();', 1)[1].split(browser + '->add(', 1)[1]
            self.assertTrue(first.startswith(' header.c_str() );'), browser)

    def test_geometry_labels_bypass_the_fixed_caption_overload(self):
        # snprintf 写入的 char 数组会匹配固定标签重载，显式转 string 走原文路径。
        for name, controls in {
            'WaveDrag': ['m_RefWingChoice'], 'VSPAERO': ['m_RefWingChoice'],
            'CfdMesh': ['m_SourcesSelectComp', 'm_Comp', 'm_ComponentChoice'],
            'SurfaceIntersection': ['m_Comp'], 'ManageTexture': ['m_GeomChoice', 'm_EditChoice'],
        }.items():
            source = strip_comments((GUI / (name + 'Screen.cpp')).read_text(encoding='utf-8'))
            for control in controls:
                self.assertIn(control + '.AddItem( string( str ) );', source, name)

    def test_vector_export_alert_preserves_the_filename(self):
        source = (GUI / 'VectorScreenshotScreen.cpp').read_text(encoding='utf-8')
        self.assertTrue(vector_alert_is_safe(source))
        self.assertTrue(has_unconditional_translation_include(source))
        safe = 'Alert(VSPTranslateLabelAndValue("Could not write the vector file ", fname));'
        self.assertTrue(vector_alert_is_safe(safe))
        self.assertFalse(vector_alert_is_safe('Alert("Could not write the vector file " + fname);'))
        self.assertFalse(vector_alert_is_safe(safe.replace('fname', 'VSPTranslate(fname)')))
        self.assertFalse(vector_alert_is_safe('// ' + safe))

    def test_propeller_preset_prompt_translates_before_fltk_formatting(self):
        source = (GUI / 'PropScreen.cpp').read_text(encoding='utf-8')
        self.assertTrue(prop_preset_prompt_is_safe(source))
        self.assertTrue(has_unconditional_translation_include(source))
        self.assertFalse(prop_preset_prompt_is_safe(source.replace('VSPTranslateMessage', 'Untranslated')))
        self.assertFalse(prop_preset_prompt_is_safe(source.replace('VSPTranslate( "Cancel" ).c_str()', '"Cancel"')))
        self.assertFalse(prop_preset_prompt_is_safe(source.replace(') == 1', ') == 0')))

    def test_export_alert_translates_template_before_formatting(self):
        source = (GUI / 'ExportScreen.cpp').read_text(encoding='utf-8')
        self.assertIn('SplitStitchSurfaces', strip_comments(source))
        self.assertTrue(export_alert_is_safe(source))
        self.assertTrue(has_unconditional_translation_include(source))

    def test_export_alert_guard_rejects_dead_catalog_entry(self):
        unsafe = 'fl_alert("%s, %s not written", err.c_str(), newfile.c_str());'
        self.assertFalse(export_alert_is_safe(unsafe))
        safe = ('fl_alert(VSPTranslateMessage("%s, %s not written").c_str(), '
                'err.c_str(), newfile.c_str());')
        self.assertTrue(export_alert_is_safe(safe))
        self.assertFalse(export_alert_is_safe('// ' + safe))
        self.assertFalse(export_alert_is_safe(safe.replace('VSPTranslateMessage', 'VSPTranslate')))

    def test_parameter_title_preserves_names_without_a_second_translation(self):
        source = (GUI / 'ParmScreen.cpp').read_text(encoding='utf-8')
        self.assertTrue(parm_title_is_safe(source))
        screen = (GUI / 'ScreenBase.cpp').read_text(encoding='utf-8')
        default, raw = strip_comments(screen).split('void BasicScreen::SetTitle(')[1:3]
        self.assertRegex(default, r'SetTitle\(\s*title,\s*VSPTranslate\(\s*title\s*\)\s*\)')
        raw = raw.split('\n}', 1)[0]
        self.assertRegex(raw, r'm_Title\s*=\s*title\s*;')
        self.assertRegex(raw, r'copy_label\(\s*display\.c_str\(\s*\)\s*\)')
        self.assertNotRegex(raw, r'\bVSPTranslate\w*\s*\(')

    def test_parameter_title_guard_rejects_translating_user_names(self):
        safe = ('parm_name = parm_ptr->GetName(); header_str = "Parm: " + parm_name; '
                'SetTitle(header_str, VSPTranslateLabelAndValue("Parm: ", parm_name));')
        self.assertTrue(parm_title_is_safe(safe))
        self.assertFalse(parm_title_is_safe(safe.replace('header_str, ', '')))
        self.assertFalse(parm_title_is_safe(safe.replace('parm_ptr->GetName()', 'VSPTranslate(parm_ptr->GetName())')))
        self.assertFalse(parm_title_is_safe('SetTitle("Parm: " + parm_ptr->GetName());'))
        self.assertFalse(parm_title_is_safe('/* ' + safe + ' */'))

    def test_file_chooser_composes_title_and_filter_without_retranslation(self):
        source = (GUI / 'SelectFileScreen.cpp').read_text(encoding='utf-8')
        self.assertTrue(file_chooser_title_is_safe(source))
        self.assertRegex(source, r'snprintf\(\s*filter_str,\s*sizeof\(\s*filter_str\s*\),\s*'
                                r'"   \(%s\)",\s*filter\.c_str\(\s*\)\s*\)')

    def test_file_chooser_title_guard_rejects_merged_or_double_translation(self):
        safe = 'SetTitle(title + filter_str, VSPTranslateLabelAndValue(title, filter_str));'
        self.assertTrue(file_chooser_title_is_safe(safe))
        self.assertFalse(file_chooser_title_is_safe(safe.replace('title + filter_str, ', '')))
        self.assertFalse(file_chooser_title_is_safe('SetTitle(title + filter_str);'))
        self.assertFalse(file_chooser_title_is_safe('SetTitle(title + filter_str, VSPTranslate(title + filter_str));'))
        self.assertFalse(file_chooser_title_is_safe('/* ' + safe + ' */'))

    def test_native_chooser_translates_only_title_and_preserves_filesystem_values(self):
        source = (GUI / 'ScreenMgr.cpp').read_text(encoding='utf-8')
        self.assertIn('string ScreenMgr::NativeFileChooser(', strip_comments(source))
        native = strip_comments(source).split('string ScreenMgr::NativeFileChooser(', 1)[1].split('\n}', 1)[0]
        # FLTK 回退对话框借用指针，译文的存储期必须持续到 show() 返回。
        self.assertRegex(native, r'translated_title\s*=\s*VSPTranslate\(\s*title\s*\)\s*;'
                                 r'[^{}]*?->title\(\s*translated_title\.c_str\(\s*\)\s*\)'
                                 r'[^{}]*?->show\(\s*\)')
        for method, value in [('filter', 'filter'), ('directory', 'dir'), ('preset_file', 'preset_fname')]:
            self.assertRegex(native, rf'->{method}\(\s*{value}\.c_str\(\s*\)\s*\)')
        translated = re.findall(r'\bVSPTranslate\w*\(([^)]*)\)', native)
        self.assertEqual([value.strip() for value in translated], ['title'])

    def test_attribute_title_preserves_attached_geometry_or_collection_name(self):
        source = (GUI / 'AttributeScreen.cpp').read_text(encoding='utf-8')
        body = source.split('void AttributeExplorer::AttrTypeDispGroup(', 1)[1]
        self.assertTrue(attribute_title_is_safe(body))
        self.assertTrue(has_unconditional_translation_include(source))
        self.assertFalse(attribute_title_is_safe(body.replace('header_str + " : " + name, ', '')))
        self.assertFalse(attribute_title_is_safe(body.replace('VSPTranslateLabelAndValue', 'VSPTranslate')))

    def test_margin_and_bc_fallback_translate_only_typed_display_sites(self):
        pd = " ".join((GUI / "ParasiteDragScreen.cpp").read_text(encoding="utf-8").split())
        self.assertEqual(pd.count('row.Type == vsp::EXCRESCENCE_MARGIN && row.TypeString == "Margin"'), 1)
        self.assertIn('row.Type == vsp::EXCRESCENCE_COUNT && row.TypeString == "Count (10000*CD)"', pd)
        self.assertIn('ExcrescenceTypeDisplayName( excresVec[i] )', pd)
        self.assertIn('ExcrescenceTypeDisplayName( excresRowVec[i] )', pd)
        self.assertIn('key << excresVec[i].Label << " " << excresVec[i].TypeString', pd)
        self.assertIn('m_TableCompNamesLayout.AddLabelRaw( excresRowVec[i].Label.c_str()', pd)
        mgr = (ROOT / "src/geom_core/ParasiteDragMgr.cpp").read_text(encoding="utf-8")
        self.assertIn('tempStruct.TypeString = "Margin";', mgr)
        self.assertIn("m_excres_Type.push_back( m_ExcresRowVec[i].TypeString.c_str() );", mgr)
        bc = " ".join((GUI / "StructScreen.cpp").read_text(encoding="utf-8").split())
        self.assertIn('bc.m_FeaBCType() == vsp::FEA_BC_PART && !StructureMgr.GetFeaPart( bc.GetPartID() )', bc)
        self.assertIn('bc.m_FeaBCType() == vsp::FEA_BC_SUBSURF && !StructureMgr.GetFeaSubSurf( bc.GetSubSurfID() )', bc)
        self.assertIn('desc.compare( 0, dof.size(), dof ) == 0 && desc.compare( dof.size(), missing.size(), missing ) == 0', bc)
        self.assertIn("FeaBcDescriptionForBrowser( *bc_vec[i] )", bc)
        core = (ROOT / "src/geom_core/FeaStructure.cpp").read_text(encoding="utf-8")
        self.assertEqual(core.count('desc += string( "Not Found " );'), 2)
        self.assertNotIn('未找到', core)

    def test_console_translations_are_scoped_to_their_windows(self):
        source = strip_comments((GUI / "ScreenMgr.cpp").read_text(encoding="utf-8"))
        self.assertEqual(source.count("VSPTranslateFeaConsoleLog("), 3)
        self.assertEqual(source.count("VSPTranslateCfdMeshConsoleLog("), 1)
        self.assertIn("data.m_IntVec.front() == vsp::VSP_GEOM_IN_BOTH_SETS", source)
        self.assertIn("overlap ? VSPTranslateGeometrySetOverlapWarning( message )", source)

    def test_fixed_types_do_not_replace_user_names(self):
        source = strip_comments((GUI / "StructScreen.cpp").read_text(encoding="utf-8"))
        self.assertIn("fea_type = FeaPartTypeLabel( feaprt_vec[i]->GetType() )", source)
        self.assertIn("fea_name = feaprt_vec[i]->GetName()", source)
        self.assertIn("prop_name = property_vec[i]->GetName()", source)
        self.assertIn("prop_mat = fea_mat->GetName()", source)
        self.assertIn("!material->m_UserFeaMaterial", source)
        self.assertNotIn("VSPTranslate( prop_name", source)

    def test_user_parm_names_stay_verbatim_on_sliders_and_variable_tree(self):
        # Length / Design 和 Span / Wing 是合法的用户参数，两个入口须按归属区分同名项。
        source = strip_comments((GUI / 'GuiDevice.cpp').read_text(encoding='utf-8'))
        helper = source.split('static string ParmDisplayName(', 1)[1].split('\n}', 1)[0]
        self.assertRegex(helper, r'const string name\s*=\s*parm->GetName\(\);')
        self.assertRegex(helper, r'return parm->GetContainer\(\)\s*==\s*LinkMgr.GetUserParmContainer\(\)'
                                 r'\s*\?\s*name\s*:\s*VSPTranslate\(\s*name\s*\);')
        for method in ('ParmButton::Update', 'ParmTreePicker::AddParmEntry'):
            with self.subTest(method=method):
                body = source.split('void ' + method + '(', 1)[1].split('\n}', 1)[0]
                self.assertRegex(body, r'copy_label\(\s*ParmDisplayName\(\s*\w+\s*\)\.c_str\(\)\s*\)')
                self.assertNotRegex(body, r'VSPTranslate\(\s*\w+->GetName\(')

    def test_user_description_is_opaque_and_builtin_description_remains_translatable(self):
        source = (GUI / 'ParmScreen.cpp').read_text(encoding='utf-8')
        self.assertTrue(parm_description_is_safe(source))
        self.assertFalse(parm_description_is_safe('m_DescString.Update(VSPTranslate(parm_ptr->GetDescript()));'))
        self.assertTrue(parm_description_is_safe('m_DescString.Update(parm_ptr->GetDescript());'))
        unsafe = source.replace('GetUserParmIndex( pid ) >= 0', 'GetUserParmIndex( pid ) < 0')
        if 'const string description' in source:
            self.assertFalse(parm_description_is_safe(unsafe))
        if 'pod->m_Length' in source:
            for condition in ('pod && ', 'parm_ptr == &pod->m_Length && ', ' && description == "Length of pod"',
                              'ellipsoid && ', 'parm_ptr == &ellipsoid->m_Bradius && ',
                              ' && description == "B (y) radius of ellipsoid"'):
                with self.subTest(missing=condition):
                    self.assertFalse(parm_description_is_safe(source.replace(condition, '')))
        device = (GUI / 'GuiDevice.cpp').read_text(encoding='utf-8')
        raw = device.split('void StringOutput::Update(', 1)[1].split('\n}', 1)[0]
        self.assertRegex(raw, r'm_String\s*=\s*val\s*;')
        self.assertRegex(raw, r'm_Output->value\(\s*m_String\.c_str\(\s*\)\s*\)')
        self.assertNotRegex(strip_comments(raw), r'\bVSPTranslate\w*\s*\(')


if __name__ == '__main__':
    unittest.main()
