"""Issue #19 source contracts complement the real C++ translator tests.

These tests check UI ownership and enum wiring. They do not assert that a
native GUI has been displayed or that an independent specialist has signed off.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / "src/gui_and_draw"


class EngineeringTermContextTests(unittest.TestCase):
    def test_super_cone_notes_match_all_four_stock_sentences(self):
        source = (GUI / "AuxiliaryGeomScreen.cpp").read_text(encoding="utf-8")
        core = (ROOT / "src/geom_core/AuxiliaryGeom.cpp").read_text(encoding="utf-8")
        stock = core.split("string AuxiliaryGeom::GetNotes()", 1)[1].split(
            "case vsp::AUX_GEOM_SUPER_CONE:", 1)[1].split("break;", 1)[0]
        block = source.split("else if ( mode == vsp::AUX_GEOM_SUPER_CONE &&", 1)[1].split(
            "m_AuxiliaryGeomModeNotesOutput.Update( notes );", 1)[0]
        original, display = block.split("notes = ", 1)
        self.assertIn("notes == ", original)
        sentences = re.findall(r'"([^"]+)"', stock)
        self.assertEqual(len(sentences), 4)
        self.assertEqual(re.findall(r'"([^"]+)"', original), sentences)
        self.assertIn("AddOutput( m_AuxiliaryGeomModeNotesOutput, 4 )", source)
        lines = "".join(re.findall(r'"([^"]+)"', display)).split(r"\n")
        self.assertEqual(len(lines), 4)
        self.assertTrue(all(0 < len(line) <= 18 for line in lines))

    def test_auxiliary_compact_cl_is_limited_to_modified_sections(self):
        source = (GUI / "AuxiliaryGeomScreen.cpp").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'AddSlider\( (\w+), "Compact ideal CL"', source),
                         ["m_FourModCLiSlider", "m_FiveModCLiSlider"])
        self.assertEqual(source.count(', "Ideal CL", 1, "%7.5f"'), 4)

    def test_hinge_axis_aliases_keep_raw_items_and_enum_order(self):
        source = (GUI / "HingeScreen.cpp").read_text(encoding="utf-8")
        names = ["VECTOR3D", "POINT3D", "SURFPT", "UDIR", "WDIR", "NDIR"]
        self.assertEqual(re.findall(r'm_PrimTypeChoice\.AddItem\( "([^"]+)" \)', source), names)
        self.assertIn("m_PrimTypeChoice.Update( hinge_geom_ptr->m_PrimaryType.GetID() )", source)
        self.assertIn("axis_type = m_PrimTypeChoice.GetFlChoice()", source)
        for name, caption in zip(names, ["3D vector", "三维点", "曲面点", "U 向", "W 向", "法向"]):
            self.assertRegex(source, rf'axis_type->replace\( vsp::HINGE_PRIM_{name}, .*"{caption} \({name}\)"')

    def test_vspaero_aliases_keep_symbols_and_parameter_bindings(self):
        source = (GUI / "VSPAEROScreen.cpp").read_text(encoding="utf-8")
        aliases = re.findall(r'LocalizeVSPAEROSlider\( m_(\w+)Slider, "(\w+)", "([^"]+)",\s*"([^"]+)"', source)
        self.assertEqual([symbol for _, symbol, _, _ in aliases],
                         ["Sref", "bref", "cref", "Xref", "Yref", "Zref", "CLMax2D", "Clo2D"])
        exact = (GUI / "VSPChinese.cpp").read_text(encoding="utf-8").split("PhraseTranslations()", 1)[0]
        for name, symbol, caption, meaning in aliases:
            with self.subTest(symbol=symbol):
                self.assertIn(f'AddSlider( m_{name}Slider, "{symbol}",', source)
                self.assertRegex(source, rf'm_{name}Slider\.Update\(\s*VSPAEROMgr\.m_{name}\.GetID\(\)\s*\)')
                self.assertIn(f'{{ "{caption}",', exact)
                self.assertIn(f'{{ "{meaning}",', exact)
        self.assertIn('string( symbol ) + ": " + VSPTranslateMessage( description )', source)
        self.assertIn('label->copy_tooltip( tooltip.c_str() )', source)
        self.assertIn('m_ReCrefStartInput, m_ReCrefEndInput, m_ReCrefNptsInput, "ReCref", "%g"', source)

    def test_rotor_flapping_uses_a_distinct_display_key(self):
        source = (GUI / "PropScreen.cpp").read_text(encoding="utf-8")
        self.assertRegex(source, r'm_HingeLayout\.AddDividerBox\(\s*"Flapping"\s*,\s*0,\s*'
                                 r'DrawObjKeyColor\(\s*PropGeom::HingeDrawColor\(\s*PropGeom::FLAP_HINGE\s*\)')
        self.assertNotRegex(source, r'm_HingeLayout\.AddDividerBox\(\s*"Flap"')
        # The opaque hinge identifier remains upstream's FLAP_HINGE.
        self.assertIn(r'AddHarmonicGui( m_FlapHarmonicGui, m_FlapAngleSlider, "\\beta" );', source)
        self.assertIn('angle, "Angle ($" + greek + "$)"', source)
        self.assertIn('gui.m_MeanSlider, "Mean ($" + greek + "_0$)"', source)

    def test_plan_is_the_wing_planform_tab(self):
        wing = (GUI / "WingScreen.cpp").read_text(encoding="utf-8")
        self.assertRegex(wing, r'plan_tab\s*=\s*AddTab\(\s*"Plan",\s*4\s*\)')
        self.assertIn('m_PlanLayout.AddDividerBox( "Total Planform" )', wing)
        plan_files = [path.name for path in GUI.glob("*.cpp")
                      if path.name != "VSPChinese.cpp"
                      and '"Plan"' in path.read_text(encoding="utf-8")]
        self.assertEqual(sorted(plan_files), ["WingScreen.cpp"])

    def test_end_caps_have_context_specific_display_keys_and_unchanged_enums(self):
        expected = {"WingScreen.cpp", "PropScreen.cpp", "ConformalScreen.cpp", "ScreenBase.cpp"}
        found = set()
        pattern = r'\.AddItem\(\s*"([^"]+)",\s*vsp::(FLAT|ROUND)_END_CAP\s*\)'
        for path in GUI.glob("*.cpp"):
            pairs = re.findall(pattern, path.read_text(encoding="utf-8"))
            end_caps = [(label, kind) for label, kind in pairs if "End Cap" in label]
            if end_caps:
                found.add(path.name)
                count = 1 if path.name == "ScreenBase.cpp" else 2
                self.assertEqual(end_caps.count(("Flat End Cap", "FLAT")), count)
                self.assertEqual(end_caps.count(("Round End Cap", "ROUND")), count)
            for label, kind in pairs:
                self.assertIn(label, (kind, kind.title() + " End Cap"))
        self.assertEqual(found, expected)

    def test_nose_and_tail_use_the_shared_end_cap_choices(self):
        # 3.57 将机身和堆叠几何体的首尾端盖合并到 EndCapGUI，分别核对两端的绑定。
        source = (GUI / "ScreenBase.cpp").read_text(encoding="utf-8")
        build = source.split("void EndCapGUI::Build(", 1)[1].split("\n}", 1)[0]
        for kind in ("FLAT", "ROUND"):
            self.assertIn(f'm_TypeChoice.AddItem( "{kind.title()} End Cap", vsp::{kind}_END_CAP )', build)
        self.assertIn("layout.AddChoice( m_TypeChoice, label.c_str(),", build)
        for screen, geom in (("Fuselage", "fuselage_ptr"), ("Stack", "stackgeom_ptr")):
            header = (GUI / f"{screen}Screen.h").read_text(encoding="utf-8")
            source = (GUI / f"{screen}Screen.cpp").read_text(encoding="utf-8")
            for end, umax in (("Nose", "false"), ("Tail", "true")):
                name = f"m_{end}CapGUI"
                self.assertIn(f"EndCapGUI {name};", header)
                self.assertIn(f'{name}.Build( m_DesignLayout, this, "{end} Cap Type" );', source)
                self.assertIn(f"{name}.Update( {geom}, {umax} );", source)

    def test_tire_flat_contact_does_not_acquire_an_end_cap_label(self):
        source = (GUI / "AuxiliaryGeomScreen.cpp").read_text(encoding="utf-8")
        labels = re.findall(r'AddItem\(\s*"([^"]+)",\s*vsp::TIRE_FLAT_CONTACT\s*\)', source)
        self.assertEqual(labels, ["Flat"] * 9)

    def test_airfoil_edge_cap_labels_remain_in_their_original_context(self):
        for name in ("WingScreen.cpp", "PropScreen.cpp", "BORScreen.cpp"):
            source = (GUI / name).read_text(encoding="utf-8")
            for end in ("LE", "TE"):
                for kind in ("FLAT", "ROUND"):
                    self.assertIn(f'm_{end}CapChoice.AddItem( "{kind}", vsp::{kind}_END_CAP )', source)

    def test_to_fem_is_a_converted_value_heading_not_a_conversion_button(self):
        counts = {}
        for path in GUI.glob("*.cpp"):
            if path.name == "VSPChinese.cpp":
                continue
            source = path.read_text(encoding="utf-8")
            count = source.count('"To FEM"')
            if count:
                counts[path.name] = count
                self.assertEqual(len(re.findall(r'AddDividerBox\(\s*"To FEM"\s*\)', source)), count)
        self.assertEqual(counts, {"StructScreen.cpp": 9, "FeaPartEditScreen.cpp": 1})
        fea = (ROOT / "src/geom_core/FeaStructure.cpp").read_text(encoding="utf-8")
        self.assertIn('m_FixPointMass_FEM = ConvertMass( m_FixPointMass(), m_MassUnit(), mass_unit );', fea)
        self.assertIn('m_CrossSecArea_FEM = ConvertLength2( m_CrossSecArea.Get(), m_LengthUnit(), length_unit );', fea)

    def test_activity_factor_is_the_single_blade_geometry_integral(self):
        source = (GUI / "PropScreen.cpp").read_text(encoding="utf-8")
        self.assertIn('const string af_caption = VSPTranslateMessage( "Propeller Activity Factor" );', source)
        self.assertRegex(source, r'AddOutput\(\s*m_AFOutput,\s*af_caption == "Propeller Activity Factor"'
                                 r'\s*\? "Activity Factor" : af_caption\.c_str\(\),\s*"%6\.2f",'
                                 r'\s*m_DesignLayout\.GetW\(\) / 2\s*\);')
        self.assertIn("m_AFOutput.Update( propeller_ptr->m_AF.GetID() );", source)
        captions = (GUI / "VSPChinese.cpp").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'\{\s*"Activity Factor"\s*,\s*"([^"]+)"', captions), ["Activity Factor"])
        self.assertNotRegex(captions, r'\{\s*"AF"\s*,')
        prop = (ROOT / "src/geom_core/PropGeom.cpp").read_text(encoding="utf-8")
        self.assertIn('m_AF.Init( "AF", "Design",', prop)
        self.assertIn('m_AF.SetDescript( "Propeller activity factor" );', prop)
        self.assertIn('m_AF.Set( ( 100000.0 / 16.0 ) * 0.5 * m_ChordCurve.IntegrateCrv_rcub( m_AFLimit() ) );', prop)

    def test_transverse_isotropy_keeps_the_orthotropic_material_enum(self):
        source = (GUI / "StructScreen.cpp").read_text(encoding="utf-8")
        self.assertIn('AddItem( "Orthotropic w/ Transverse Isotropy", vsp::FEA_ENG_ORTHO_TRANS_ISO )', source)
        fea = (ROOT / "src/geom_core/FeaStructure.cpp").read_text(encoding="utf-8")
        for constraint in ("m_E3 = m_E2();", "m_G13 = m_G12();", "m_nu13 = m_nu12();",
                           "m_G23 = m_E2() / ( 2.0 * (1.0 + m_nu23() ) );"):
            self.assertIn(constraint, fea)

    def test_covert_remains_a_formula_name_in_both_dropdowns(self):
        source = (GUI / "ParasiteDragScreen.cpp").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'm_ffType\[index\]\.AddItem\(\s*"Covert"\s*\)', source)), 2)
        enums = (ROOT / "src/geom_api/APIDefines.h").read_text(encoding="utf-8")
        self.assertIn("FF_B_COVERT", enums)
        self.assertIn("FF_W_COVERT", enums)


if __name__ == "__main__":
    unittest.main()
