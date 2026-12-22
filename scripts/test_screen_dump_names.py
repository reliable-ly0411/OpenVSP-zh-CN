#!/usr/bin/env python3
"""Execute dump naming and the real PNG/EPS write/manifest method with doubles.

Compile the production tab title, path traversal, filename and writer code.
Small image/window/file doubles make the result observable without FLTK, a display, or a native OpenVSP build. Written files are
test markers, not screenshots; this is not graphical acceptance evidence.
"""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from check_translation_catalog import strip_comments

ROOT = Path(__file__).resolve().parents[1]
GUI = ROOT / 'src/gui_and_draw'
CXX = shutil.which('c++') or shutil.which('g++')


def definition(source, prefix, struct=False):
    """Read a complete top-level definition, retaining the production body."""
    start = source.index(prefix)
    end = source.index('\n}', start) + 2
    if struct:
        if source[end] != ';':
            raise ValueError('Missing struct terminator')
        end += 1
    return source[start:end]


@unittest.skipUnless(CXX, 'A C++11 compiler is required for the screen dump fixture')
class ScreenDumpNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='openvsp-screen-dump-')
        cls.root = Path(cls.temp.name)
        log = definition((GUI / 'ScreenBase.h').read_text(encoding='utf-8'),
                         'struct ScreenDumpLog', struct=True)
        source = (GUI / 'ScreenBase.cpp').read_text(encoding='utf-8')
        group = definition((GUI / 'GuiDevice.h').read_text(encoding='utf-8'),
                           'class Vsp_Group :', struct=True)
        title = definition(source, 'void Vsp_Group::SetTabTitle(')
        eps_labels = definition(source, 'struct WingEpsLabels', struct=True)
        prepare_tree = definition((GUI / 'ManageGeomScreen.cpp').read_text(encoding='utf-8'),
                                  'void ManageGeomScreen::PrepareDump(')
        dump = '\n'.join(definition(source, prefix) for prefix in (
            'static string DumpFileName(', 'static void FindTabs(',
            'void VspScreen::ScreenDump(', 'void VspScreen::DumpWindow('))
        driver = r'''#include "VSPChinese.h"
#include <cmath>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
using std::string;
using std::vector;
using std::to_string;
static int shot = 0;
static string mode;
using Fl_Font = int;
enum { FL_HELVETICA, FL_HELVETICA_BOLD, FL_TIMES, FL_BORDER_BOX };
struct Fl { static void screen_work_area(int& x, int& y, int&, int&, int) { x=y=0; } };
struct Fl_Group;
struct Fl_Widget {
    Fl_Group* owner = nullptr;
    string text;
    int font = FL_HELVETICA_BOLD;
    int labelfont() { return font; }
    void labelfont(int value) { font = value; }
    virtual int box() { return 0; }
    bool visible() { return true; }
    Fl_Group* parent() { return owner; }
    virtual Fl_Group* as_group() { return nullptr; }
    const char* label() { return text.c_str(); }
    void copy_label(const char* s) { text = s; }
};
struct Fl_Box : Fl_Widget { int box() override { return FL_BORDER_BOX; } };
struct VspButton : Fl_Widget {};
struct Fl_Group : Fl_Widget {
    vector<Fl_Widget*> pages;
    Fl_Group* as_group() override { return this; }
    bool as_gl_window() { return false; }
    void add(Fl_Widget& w) { pages.push_back(&w); w.owner = this; }
    int children() { return int(pages.size()); }
    Fl_Widget* child(int i) { return pages.at(i); }
};
struct Fl_Tabs : Fl_Group {
    Fl_Widget* selected = nullptr;
    Fl_Widget* value() { return selected; }
    void value(Fl_Widget* w) { selected = w; }
};
struct TestWindow : Fl_Group {
    vector<Fl_Widget*> samples;
    void fonts(const char* stage) {
        if (samples.empty()) return;
        std::cout << stage;
        for (auto* w : samples) std::cout << " " << w->labelfont();
        std::cout << "\n";
    }
    void position(int, int) {}
    void show() {}
    int width = 2, height = 4;
    void size(int x, int y) { width = x; height = y; }
    int w() { return width; } int h() { return height; }
};
struct Fl_RGB_Image {
    unsigned char array[18] = {};
    int data_w() { return 2; }
    int data_h() { return 3; }
    int ld() { return 0; }
    int d() { return 3; }
};
struct Fl_Image_Surface {
    Fl_Image_Surface(int, int, int) {}
    void draw(TestWindow* w) { w->fonts("PNG"); }
    Fl_RGB_Image* image() { return new Fl_RGB_Image; }
};
static int stbi_write_png(const char* name, int, int, int, const void*, int) {
    if (shot == 0 && (mode == "png-fail" || mode == "both-fail")) { return 0; }
    FILE* out = std::fopen(name, "wb");
    if (!out) { return 0; }
    std::fprintf(out, "png fixture %d\n", shot);
    return std::fclose(out) == 0;
}
static FILE* fl_fopen(const char* name, const char* flags) {
    if (shot == 0 && (mode == "eps-fail" || mode == "both-fail")) { return nullptr; }
    return std::fopen(name, flags);
}
struct Fl_EPS_File_Surface {
    FILE* out;
    Fl_EPS_File_Surface(int, int, FILE* f) : out(f) {}
    void draw(TestWindow* w) { w->fonts("EPS"); std::fprintf(out, "eps fixture %d\n", shot); }
    int close() { return std::fclose(out); }
};
'''
        driver += group + title + log + eps_labels + r'''
Vsp_Group::Vsp_Group(int, int, int, int) {}
struct VspScreen {
    TestWindow window;
    TestWindow* m_FLTK_Window = &window;
    // 模拟 3.57 窗口底部的伸缩区，4 像素窗口应输出 3 像素高的图像。
    int m_SpacerH = 1;
    bool IsShown() { return true; }
    void PrepareDump() {}
    void Show() {}
    void Update() {}
    void Hide() {}
    string GetDumpName() { return mode == "other-fonts" ? "Other" : "Wing"; }
    void ScreenDump(ScreenDumpLog& log);
    void DumpWindow(const string& name, ScreenDumpLog& log);
};
struct ManageGeomScreen : VspScreen { void PrepareDump(); };
'''
        # 仅让替身执行 macOS 绘制分支，不改变编译器和系统头文件的平台选择。
        driver += prepare_tree + '\n#ifndef __APPLE__\n#define __APPLE__ 1\n#endif\n' + dump + r'''
int main(int argc, char** argv) {
    if (argc < 3) { return 2; }
    mode = argv[1];
    if (mode == "tree-width") {
        ManageGeomScreen tree;
        tree.window.size(std::stoi(argv[2]), 671);
        tree.PrepareDump();
        std::cout << tree.window.w() << "x" << tree.window.h() << "\n";
        return 0;
    }
    ScreenDumpLog log;
    log.m_Dir = argv[2];
    if (mode == "wing-fonts" || mode == "other-fonts") {
        VspScreen screen;
        Vsp_Group page(0,0,0,0);
        page.SetTabTitle("Mass");
        Fl_Box divider;
        divider.copy_label("指定质量特性");
        VspButton area, mass, u, w, alias, plain, other, cg;
        area.copy_label("质量/面积");
        mass.copy_label("质量 ");
        u.copy_label("U 向数量");
        w.copy_label("W 向数量");
        cg.copy_label("X 重心");
        alias.copy_label("翼型别名");
        plain.copy_label(area.label());
        plain.labelfont(FL_HELVETICA);
        other.copy_label("Ixx");
        Fl_Widget user;
        user.copy_label(area.label());
        screen.window.add(page);
        screen.window.samples = {&divider, &area, &mass, &u, &w, &cg, &alias, &plain, &other, &user};
        for (auto* w : screen.window.samples) { page.add(*w); }
        screen.window.samples.push_back(&page);
        screen.DumpWindow(screen.GetDumpName() + " Mass", log);
        screen.window.fonts("after");
        std::cout << user.label() << "\n";
        return 0;
    }
    VspScreen screens[2];
    for (int i = 3; i < argc; ++i, ++shot) {
        VspScreen& screen = screens[shot % 2];
        screen.window.pages.clear();
        Fl_Tabs tabs, nested;
        Vsp_Group page(0,0,0,0), child(0,0,0,0);
        screen.window.add(tabs);
        tabs.add(page);
        page.SetTabTitle(argv[i], mode != "original");
        // 模拟多个英文原文对应同一中文显示文本。
        if (mode == "same-label") { page.copy_label("常规"); }
        if (mode == "renamed") { page.SetTabTitle("Airfoil"); }
        std::cout << "LABEL\t" << page.label() << "\n";
        if (mode == "nested") {
            page.add(nested);
            nested.add(child);
            child.SetTabTitle("Mass");
        }
        screen.ScreenDump(log);
    }
    for (const string& line : log.m_Lines) { std::cout << "FILE\t" << line << "\n"; }
    std::cout << "FAILED\t" << log.m_NumFailed << "\n";
}
'''
        (cls.root / 'driver.cpp').write_text(driver, encoding='utf-8')
        cls.binary = cls.root / 'screen-dump'
        result = subprocess.run([CXX, '-std=c++11', '-Wall', '-Wextra', '-Werror',
                                 '-I', str(GUI), str(cls.root / 'driver.cpp'), str(GUI / 'VSPChinese.cpp'),
                                 '-o', str(cls.binary)], text=True, capture_output=True)
        if result.returncode:
            cls.temp.cleanup()
            raise AssertionError(result.stdout + result.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_fixture(self, mode, directory, *titles):
        result = subprocess.run([str(self.binary), mode, str(directory), *titles],
                                text=True, encoding='utf-8', capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.splitlines()

    def names(self, *titles, mode='dump'):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            lines = self.run_fixture(mode, directory, *titles)
            self.assertIn('FAILED\t0', lines)
            return [line.split('\t')[1][:-4] for line in lines
                    if line.startswith('FILE\t') and '.png\t' in line]

    def test_tree_dump_leaves_room_for_names_and_keeps_wider_windows(self):
        self.assertEqual(self.run_fixture('tree-width', '275'), ['360x671'])
        self.assertEqual(self.run_fixture('tree-width', '490'), ['490x671'])

    def test_mac_eps_changes_only_fixed_wing_labels_during_draw(self):
        # 分组、四种质量和数量按钮、重心、别名、原常规字重、Ixx、同名用户值、质量页签。
        # 0 为 Helvetica 常规，1 为粗体，2 为 Times。只在机翼 EPS 绘制期间切换。
        original = '1 1 1 1 1 1 1 0 1 1 1'
        for mode, eps in [('wing-fonts', '0 2 2 2 2 0 1 0 1 1 0'), ('other-fonts', original)]:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(dir=self.root) as directory:
                self.assertEqual(self.run_fixture(mode, directory),
                                 ['PNG ' + original, 'EPS ' + eps, 'after ' + original, '质量/面积'])

    def test_same_length_chinese_labels_keep_distinct_original_names(self):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            lines = self.run_fixture('dump', directory, 'Gen', 'XForm', 'Mass')
            self.assertEqual([line for line in lines if line.startswith('LABEL\t')],
                             ['LABEL\t常规', 'LABEL\t变换', 'LABEL\t质量'])
        self.assertEqual(self.names('Gen', 'XForm', 'Mass', 'A0-B_2'),
                         ['Wing_Gen', 'Wing_XForm', 'Wing_Mass', 'Wing_A0_B_2'])

    def test_updated_title_replaces_the_original_dump_name(self):
        self.assertEqual(self.names('XSec', mode='renamed'), ['Wing_Airfoil'])

    def test_nested_tab_paths_keep_both_original_titles(self):
        self.assertEqual(self.names('Gen', 'XForm', mode='nested'),
                         ['Wing_Gen', 'Wing_Gen_Mass', 'Wing_XForm', 'Wing_XForm_Mass'])

    def test_localization_preserves_upstream_names_even_for_colliding_inputs(self):
        # 上游只替换非字母数字字节，不为重名页签分配序号。汉化不能额外引入碰撞。
        for titles in [('A B', 'A/B', 'A_B', 'A B'), ('Gen', 'gen', 'GEN'),
                       ('A_2', 'A', 'A', 'a_3', 'a'), ('A', 'A', 'A_2', 'a_2'),
                       ('ψ', 'β', 'é', '中文', '🛩', r'../x\y:z')]:
            with self.subTest(titles=titles):
                expected = ['Wing_' + re.sub(rb'[^A-Za-z0-9]', b'_', t.encode()).decode()
                            for t in titles]
                self.assertEqual(self.names(*titles, mode='original'), expected)
                self.assertEqual(self.names(*titles), expected)

    def test_large_batch_is_unique_and_deterministic(self):
        titles = [f'{name} {i}' for i in range(100) for name in ('Gen', 'XForm', 'Mass', 'A_2')]
        first = self.names(*titles, mode='same-label')
        self.assertEqual(len(first), 400)
        self.assertEqual(len({name.lower() for name in first}), 400)
        self.assertEqual(first, self.names(*titles, mode='original'))
        self.assertEqual(first, self.names(*titles, mode='same-label'))

    def assert_dump(self, mode, missing):
        with tempfile.TemporaryDirectory(dir=self.root) as directory:
            lines = self.run_fixture(mode, directory, 'Gen', 'XForm', 'Mass')
            entries = [line.split('\t')[1:] for line in lines if line.startswith('FILE\t')]
            self.assertIn(f'FAILED\t{len(missing)}', lines)
            stems = ['Wing_Gen', 'Wing_XForm', 'Wing_Mass']
            expected = {f'{stem}.{ext}': f'{ext} fixture {i}\n'
                        for i, stem in enumerate(stems) for ext in ('png', 'eps')
                        if (i, ext) not in missing}
            actual = {path.name: path.read_text(encoding='utf-8')
                      for path in Path(directory).iterdir()}
            self.assertEqual(actual, expected)
            self.assertEqual({entry[0] for entry in entries}, set(expected))
            self.assertEqual(len(entries), len(expected))
            self.assertTrue(all(entry[1:] == ['2', '3'] for entry in entries))

    def test_real_writer_pairs_formats_and_manifest_without_overwrites(self):
        self.assert_dump('dump', set())

    def test_failed_png_keeps_the_other_files(self):
        self.assert_dump('png-fail', {(0, 'png')})

    def test_failed_eps_keeps_the_other_files(self):
        self.assert_dump('eps-fail', {(0, 'eps')})

    def test_both_failed_formats_leave_other_pages_intact(self):
        self.assert_dump('both-fail', {(0, 'png'), (0, 'eps')})


class ScreenDumpNameSourceTests(unittest.TestCase):
    def test_all_screens_share_the_batch_log_and_each_dump_resets_it(self):
        code = strip_comments((GUI / 'ScreenDump.cpp').read_text(encoding='utf-8'))
        dump = definition(code, 'int ScreenDumper::Dump(')
        self.assertLess(dump.index('m_Log = ScreenDumpLog();'), dump.index('AddDumpGeoms();'))
        arguments = re.findall(r'->ScreenDump\(([^)]*)\)', code)
        self.assertGreaterEqual(len(arguments), 3)
        self.assertEqual({argument.strip() for argument in arguments}, {'m_Log'})
        base = strip_comments((GUI / 'ScreenBase.cpp').read_text(encoding='utf-8'))
        screen = definition(base, 'void VspScreen::ScreenDump(')
        self.assertRegex(screen, r'DumpWindow\(\s*GetDumpName\(\)\s*\+\s*path,\s*log\s*\)')
        self.assertIn('grp->SetTabTitle( title, translate );',
                      definition(base, 'Fl_Group* TabScreen::MakeTab('))


if __name__ == '__main__':
    unittest.main()
