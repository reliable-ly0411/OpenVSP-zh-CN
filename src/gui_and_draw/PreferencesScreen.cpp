//
// This file is released under the terms of the NASA Open Source Agreement (NOSA)
// version 1.3 as detailed in the LICENSE file which accompanies this software.
//

// PreferencesScreen.cpp: implementation of the PreferencesScreen class.
//
//////////////////////////////////////////////////////////////////////

#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>

#include <FL/Fl_Box.H>
#include <FL/fl_ask.H>
#include <FL/filename.H>

#include "PreferencesScreen.h"
#include "VSPChinese.h"
#include "MainVSPScreen.h"
#include "ScreenMgr.h"
#include "NavController.h"
#include "NavDevice.h"

// Values offered for the numeric 3D interaction preferences.
static const double BALL_SIZES[] = { 0.6, 0.75, 0.9, 1.0 };
static const double BALL_SPEED_MIN = 0.1;
static const double BALL_SPEED_MAX = 2.0;
static const double TURNTABLE_GAINS[] = { 0.2, 0.3, 0.4, 0.6 };
static const double ZOOM_SPEEDS[] = { 0.5, 1.0, 2.0 };
static const int CLICK_DISTANCES[] = { 0, 2, 4, 8 };

// The buttons a binding can need: one, and another held with it.
static const int BUTTONS[] = { FL_BUTTON1, FL_BUTTON2, FL_BUTTON3, FL_BUTTON4, FL_BUTTON5 };
static const char * const BUTTON_NAMES[] = { "Mouse left", "Mouse middle", "Mouse right", "Mouse back", "Mouse forward" };
static const int NUM_BUTTONS = 5;

static const int MODIFIER_BITS[] = { FL_SHIFT, FL_CTRL, FL_ALT, FL_META };

// What a modifier must be for a binding to act.
enum
{
    MOD_UP,         // Must not be down.
    MOD_DOWN,       // Must be down.
    MOD_EITHER      // Either.
};

static const int ALL_BUTTONS = FL_BUTTON1 | FL_BUTTON2 | FL_BUTTON3 | FL_BUTTON4 | FL_BUTTON5;
static const int ALL_MODIFIERS = FL_SHIFT | FL_CTRL | FL_ALT | FL_META;

static std::string ActionName( int action )
{
    switch ( action )
    {
    case VSPGUI::NAV_ROTATE:
        return VSPTranslate( "Rotate" );
    case VSPGUI::NAV_ROLL:
        return VSPTranslate( "Roll" );
    case VSPGUI::NAV_PAN:
        return VSPTranslate( "Pan" );
    case VSPGUI::NAV_ZOOM:
        return VSPTranslate( "Zoom" );
    case VSPGUI::NAV_ZOOM_BOX:
        return VSPTranslate( "Zoom box" );
    case VSPGUI::NAV_SET_PIVOT:
        return VSPTranslate( "Rotation center" );
    case VSPGUI::NAV_SELECT:
        return VSPTranslate( "Select Geom" );
    case VSPGUI::NAV_ZOOM_IN:
        return VSPTranslate( "Zoom in" );
    case VSPGUI::NAV_ZOOM_OUT:
        return VSPTranslate( "Zoom out" );
    default:
        return VSPTranslate( "Tool picks only" );
    }
}

// Index of the offered value nearest a stored one.
static int NearestIndex( const double * vals, int n, double v )
{
    int best = 0;
    for ( int i = 1; i < n; i++ )
    {
        if ( std::abs( vals[i] - v ) < std::abs( vals[best] - v ) )
        {
            best = i;
        }
    }
    return best;
}

// A box that remembers the buttons, modifiers and letter or digit keys down at a press in it.
class NavPressBox : public Fl_Box
{
public:
    NavPressBox( int x, int y, int w, int h ) : Fl_Box( x, y, w, h )
    {
        box( FL_DOWN_BOX );
        color( FL_WHITE );
        labelsize( 12 );
        align( FL_ALIGN_CENTER | FL_ALIGN_INSIDE | FL_ALIGN_WRAP );
        m_HasPress = false;
    }

    int handle( int event )
    {
        if ( event == FL_PUSH )
        {
            m_Press = VSPGUI::NavPress();
            m_Press.m_Buttons = Fl::event_state() & ALL_BUTTONS;
            m_Press.m_Modifiers = Fl::event_state() & ALL_MODIFIERS;

            int b = Fl::event_button();
            if ( b == FL_LEFT_MOUSE )
            {
                m_Press.m_PressedButton = FL_BUTTON1;
            }
            else if ( b == FL_MIDDLE_MOUSE )
            {
                m_Press.m_PressedButton = FL_BUTTON2;
            }
            else if ( b == FL_RIGHT_MOUSE )
            {
                m_Press.m_PressedButton = FL_BUTTON3;
            }
            else if ( b == FL_BACK_MOUSE )
            {
                m_Press.m_PressedButton = FL_BUTTON4;
            }
            else if ( b == FL_FORWARD_MOUSE )
            {
                m_Press.m_PressedButton = FL_BUTTON5;
            }

            for ( int k = 'a'; k <= 'z'; k++ )
            {
                if ( Fl::event_key( k ) )
                {
                    m_Press.m_HeldKeys.insert( k );
                }
            }
            for ( int k = '0'; k <= '9'; k++ )
            {
                if ( Fl::event_key( k ) )
                {
                    m_Press.m_HeldKeys.insert( k );
                }
            }

            // Buttons beyond the third (back, forward) cannot be bound.
            if ( m_Press.m_Buttons == 0 )
            {
                return 1;
            }

            m_HasPress = true;
            do_callback();
            return 1;
        }
        if ( event == FL_RELEASE || event == FL_DRAG || event == FL_ENTER || event == FL_LEAVE )
        {
            return 1;
        }
        return Fl_Box::handle( event );
    }

    VSPGUI::NavPress m_Press;
    bool m_HasPress;
};

//==== Preferences File ====//

// A preferences file is a copy of FLTK's own, which is text the same on every platform and holds
// every preference, including ones added later.

// The first line of FLTK's preferences file.
static const char * PREFS_HEADER = "; FLTK preferences file format 1.0";

// The path of the preferences file, written out first so it holds every change.
static string PrefsFileName()
{
    Fl_Preferences prefs( Fl_Preferences::USER, "openvsp.org", "VSP" );
    prefs.flush();

    char buf[ FL_PATH_MAX ];
    buf[0] = '\0';
    prefs.filename( buf, sizeof( buf ) );
    return string( buf );
}

// Copy the preferences file to fname.  False if it was not written.
static bool SavePrefsFile( const string & fname )
{
    std::error_code ec;
    std::filesystem::copy_file( PrefsFileName(), fname, std::filesystem::copy_options::overwrite_existing, ec );
    return !ec;
}

// Copy fname over the preferences file if it is one.  Returns why it was not, or an empty string.
static string LoadPrefsFile( const string & fname )
{
    std::ifstream in( fname );
    string line;
    if ( !in || !std::getline( in, line ) )
    {
        return "无法读取";
    }
    in.close();

    if ( !line.empty() && line.back() == '\r' )
    {
        line.pop_back();
    }
    if ( line != PREFS_HEADER )
    {
        return "不是首选项文件";
    }

    std::filesystem::path dest = PrefsFileName();
    std::error_code ec;
    std::filesystem::create_directories( dest.parent_path(), ec );
    std::filesystem::copy_file( fname, dest, std::filesystem::copy_options::overwrite_existing, ec );
    if ( ec )
    {
        return "无法复制到首选项中";
    }
    return string();
}

//////////////////////////////////////////////////////////////////////
// Construction/Destruction
//////////////////////////////////////////////////////////////////////

PreferencesScreen::PreferencesScreen( ScreenMgr* mgr ) : TabScreen( mgr, 460, 800, "Preferences", "MouseKeyboard.html", 30 )
{
    m_SelBinding = -1;
    m_FCTypeAtShow = vsp::FC_OPENVSP;
    m_ToolbarAtShow = TOOLBAR_MEDIUM;
    m_WindowModeAtShow = vsp::WINDOW_MODE_FREE;
    m_BrowserPlaceAtShow = BROWSER_FLOATING;
    m_ModeChanging = false;

    //==== General ====//
    Fl_Group * gen_tab = AddTab( "General" );
    Fl_Group * gen_group = AddSubGroup( gen_tab, 5 );
    m_GenLayout.SetGroupAndScreen( gen_group, this );

    m_GenLayout.AddDividerBox( "File Chooser GUI" );
    m_GenLayout.AddYGap();

    m_FCTypeChoice.AddItem( "OpenVSP Default", vsp::FC_OPENVSP );
    m_FCTypeChoice.AddItem( "Native", vsp::FC_NATIVE );
    m_FCTypeChoice.UpdateItems();

    m_GenLayout.AddChoice( m_FCTypeChoice, "File Chooser" );

    m_GenLayout.AddYGap();
    m_GenLayout.AddDividerBox( "Main Window" );

    m_ToolbarChoice.AddItem( "Toolbar hidden", TOOLBAR_HIDDEN );
    m_ToolbarChoice.AddItem( "Small", TOOLBAR_SMALL );
    m_ToolbarChoice.AddItem( "Medium", TOOLBAR_MEDIUM );
    m_ToolbarChoice.AddItem( "Large", TOOLBAR_LARGE );
    m_ToolbarChoice.UpdateItems();
    m_GenLayout.AddChoice( m_ToolbarChoice, "Toolbar" );
    m_ToolbarChoice.GetFlChoice()->tooltip( "菜单栏下方的按钮。也可以在“窗口”菜单中切换工具栏的显示状态。" );

    m_GenLayout.AddYGap();
    m_GenLayout.AddDividerBox( "Windows" );

    m_WindowModeChoice.AddItem( "Free Windows", vsp::WINDOW_MODE_FREE );
    m_WindowModeChoice.AddItem( "Captive Windows", vsp::WINDOW_MODE_CAPTIVE );
    m_WindowModeChoice.UpdateItems();
    m_GenLayout.AddChoice( m_WindowModeChoice, "Screens" );
    m_WindowModeChoice.GetFlChoice()->tooltip( "各页面可作为独立窗口，也可嵌入主窗口并叠放在三维视图上。" );

    m_BrowserPlaceChoice.AddItem( "Floating", BROWSER_FLOATING );
    m_BrowserPlaceChoice.AddItem( "Docked", BROWSER_DOCKED );
    m_BrowserPlaceChoice.UpdateItems();
    m_GenLayout.AddChoice( m_BrowserPlaceChoice, "Geom Browser" );
    m_BrowserPlaceChoice.GetFlChoice()->tooltip( "几何体浏览器可浮在三维视图右侧或停靠在旁边。停靠时三维视图会变窄。" );

    //==== 3D View ====//
    Fl_Group * view_tab = AddTab( "3D View" );
    Fl_Group * view_group = AddSubGroup( view_tab, 5 );
    m_ViewLayout.SetGroupAndScreen( view_group, this );

    for ( int i = 0; i < VSPGUI::NAV_NUM_PRESETS; i++ )
    {
        m_ProfileChoice.AddItem( VSPGUI::NavProfile::PresetLabel( i ), i );
        m_ButtonsProfileChoice.AddItem( VSPGUI::NavProfile::PresetLabel( i ), i );
    }
    m_ProfileChoice.AddItem( "Custom", VSPGUI::NAV_NUM_PRESETS );
    m_ButtonsProfileChoice.AddItem( "Custom", VSPGUI::NAV_NUM_PRESETS );
    m_ProfileChoice.UpdateItems();
    m_ButtonsProfileChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_ProfileChoice, "Scheme" );
    m_ViewLayout.AddYGap();

    m_ViewLayout.AddDividerBox( "Rotation" );

    m_RotateModeChoice.AddItem( "Ball", VSPGUI::NAV_ROTATE_BALL );
    m_RotateModeChoice.AddItem( "Turntable", VSPGUI::NAV_ROTATE_TURNTABLE );
    m_RotateModeChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_RotateModeChoice, "Start With" );

    m_PivotChoice.AddItem( "Rotation center", VSPGUI::NAV_PIVOT_FIXED );
    m_PivotChoice.AddItem( "Point under cursor", VSPGUI::NAV_PIVOT_UNDER_CURSOR );
    m_PivotChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_PivotChoice, "Rotate About" );
    m_PivotChoice.GetFlChoice()->tooltip( "选择光标下的点后，每次拖动时以按下位置的曲面点为中心旋转。没有曲面点时使用已有旋转中心。原旋转中心保持不变。" );
    m_ViewLayout.AddYGap();

    m_ViewLayout.AddDividerBox( "Ball" );

    m_BallTypeChoice.AddItem( "Rounded Arcball", VSPGUI::NAV_BALL_ROUNDED_ARCBALL );
    m_BallTypeChoice.AddItem( "OpenVSP Classic", VSPGUI::NAV_BALL_CLASSIC );
    m_BallTypeChoice.AddItem( "Trackball", VSPGUI::NAV_BALL_TRACKBALL );
    m_BallTypeChoice.AddItem( "Tumbler", VSPGUI::NAV_BALL_TUMBLER );
    m_BallTypeChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_BallTypeChoice, "Type" );

    // A SliderInput's widgets, as Ball Speed is a preference rather than a Parm; the label as wide as
    // the choices' on this tab.
    int ball_button_w = m_ViewLayout.GetButtonWidth();
    m_ViewLayout.SetButtonWidth( m_ViewLayout.GetChoiceButtonWidth() );
    m_ViewLayout.AddSliderInputWidgets( "Speed", &m_BallSpeedLabel, &m_BallSpeedSlider, &m_BallSpeedInput );
    m_ViewLayout.SetButtonWidth( ball_button_w );
    m_BallSpeedSlider->bounds( BALL_SPEED_MIN, BALL_SPEED_MAX );
    m_BallSpeedSlider->callback( staticScreenCB, this );
    m_BallSpeedInput->callback( staticScreenCB, this );
    m_BallSpeedSlider->tooltip( "旋转球的速度倍率。翻转式旋转的速度单独设置。" );
    m_BallSpeedInput->tooltip( "旋转球的速度倍率。翻转式旋转的速度单独设置。" );

    m_BallSizeChoice.AddItem( "60% of view", 0 );
    m_BallSizeChoice.AddItem( "75% of view", 1 );
    m_BallSizeChoice.AddItem( "90% of view", 2 );
    m_BallSizeChoice.AddItem( "100% of view", 3 );
    m_BallSizeChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_BallSizeChoice, "Size" );
    m_BallSizeChoice.GetFlChoice()->tooltip( "仅适用于圆滑弧球" );

    m_BallOutlineChoice.AddItem( "Show while rotating", 1 );
    m_BallOutlineChoice.AddItem( "Hide", 0 );
    m_BallOutlineChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_BallOutlineChoice, "Outline" );
    m_BallOutlineChoice.GetFlChoice()->tooltip( "仅适用于圆滑弧球" );
    m_ViewLayout.AddYGap();

    m_ViewLayout.AddDividerBox( "Turntable and Tumbler" );

    m_TurntableSpeedChoice.AddItem( "0.2 deg/point", 0 );
    m_TurntableSpeedChoice.AddItem( "0.3 deg/point", 1 );
    m_TurntableSpeedChoice.AddItem( "0.4 deg/point", 2 );
    m_TurntableSpeedChoice.AddItem( "0.6 deg/point", 3 );
    m_TurntableSpeedChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_TurntableSpeedChoice, "Speed" );
    m_TurntableSpeedChoice.GetFlChoice()->tooltip( "鼠标每移动一点时旋转的角度（度）" );
    m_ViewLayout.AddYGap();

    m_ViewLayout.AddDividerBox( "Zoom" );

    m_WheelDirChoice.AddItem( "Forward zooms in", 0 );
    m_WheelDirChoice.AddItem( "Forward zooms out", 1 );
    m_WheelDirChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_WheelDirChoice, "Wheel Direction" );

    m_WheelAnchorChoice.AddItem( "At pointer", VSPGUI::NAV_ANCHOR_POINTER );
    m_WheelAnchorChoice.AddItem( "At view center", VSPGUI::NAV_ANCHOR_CENTER );
    m_WheelAnchorChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_WheelAnchorChoice, "Wheel Zooms" );

    m_WheelStepChoice.AddItem( "Fixed per notch", VSPGUI::NAV_WHEEL_PER_EVENT );
    m_WheelStepChoice.AddItem( "By scroll amount", VSPGUI::NAV_WHEEL_PROPORTIONAL );
    m_WheelStepChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_WheelStepChoice, "Wheel Step" );
    m_ViewLayout.AddYGap();

    m_DragZoomDirChoice.AddItem( "Down zooms in", 0 );
    m_DragZoomDirChoice.AddItem( "Down zooms out", 1 );
    m_DragZoomDirChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_DragZoomDirChoice, "Drag Direction" );

    m_DragZoomAnchorChoice.AddItem( "At view center", VSPGUI::NAV_ANCHOR_CENTER );
    m_DragZoomAnchorChoice.AddItem( "At press point", VSPGUI::NAV_ANCHOR_POINTER );
    m_DragZoomAnchorChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_DragZoomAnchorChoice, "Drag Zooms" );

    m_DragZoomLawChoice.AddItem( "Classic, per event", VSPGUI::NAV_ZOOM_PER_EVENT );
    m_DragZoomLawChoice.AddItem( "By distance", VSPGUI::NAV_ZOOM_CONTINUOUS );
    m_DragZoomLawChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_DragZoomLawChoice, "Drag Step" );
    m_ViewLayout.AddYGap();

    m_ZoomSpeedChoice.AddItem( "Slow", 0 );
    m_ZoomSpeedChoice.AddItem( "Normal zoom speed", 1 );
    m_ZoomSpeedChoice.AddItem( "Fast", 2 );
    m_ZoomSpeedChoice.UpdateItems();
    m_ViewLayout.AddChoice( m_ZoomSpeedChoice, "Zoom Speed" );
    m_ZoomSpeedChoice.GetFlChoice()->tooltip( "按滚动量缩放或按拖动距离缩放时的速度" );

    if ( VSPGUI::NavDevice::IsBuilt() )
    {
        m_ViewLayout.AddYGap();
        m_ViewLayout.AddDividerBox( "3D Device" );

        m_DeviceChoice.AddItem( "Use when present", 1 );
        m_DeviceChoice.AddItem( "Off", 0 );
        m_DeviceChoice.UpdateItems();
        m_ViewLayout.AddChoice( m_DeviceChoice, "Rotatrix" );
        m_DeviceChoice.GetFlChoice()->tooltip( "通过配套程序（1.6 或更高版本）使用 Rotatrix 三维轨迹球。OpenVSP 验证该程序后启用设备。" );

        int view_button_w = m_ViewLayout.GetButtonWidth();
        m_ViewLayout.SetButtonWidth( m_ViewLayout.GetChoiceButtonWidth() );
        m_ViewLayout.AddOutput( m_DeviceStatus, "Status" );
        m_ViewLayout.SetButtonWidth( view_button_w );
    }

    //==== Mouse Buttons ====//
    Fl_Group * buttons_tab = AddTab( "Mouse Buttons" );
    Fl_Group * buttons_group = AddSubGroup( buttons_tab, 5 );
    m_ButtonsLayout.SetGroupAndScreen( buttons_group, this );

    m_ButtonsLayout.AddChoice( m_ButtonsProfileChoice, "Scheme" );
    m_ButtonsLayout.AddYGap();

    int label_w = m_ButtonsLayout.GetChoiceButtonWidth();

    m_ButtonsLayout.AddDividerBox( "All Bindings" );

    // What the first two settings mean, in the window rather than only in tooltips.
    int about_h = 3 * m_ButtonsLayout.GetStdHeight();
    Fl_Box * about = new Fl_Box( m_ButtonsLayout.GetX(), m_ButtonsLayout.GetY(), m_ButtonsLayout.GetW(), about_h );
    about->box( FL_NO_BOX );
    about->labelsize( 12 );
    about->align( FL_ALIGN_LEFT | FL_ALIGN_TOP | FL_ALIGN_INSIDE | FL_ALIGN_WRAP );
    about->label( "按下后移动距离未达下方阈值时仍视为单击。因此，单击中键可设置旋转中心，拖动中键可旋转。"
                  "同时按下两个键后松开一个，可以沿用 OpenVSP 的方式继续操作，也可以像 CAD 软件一样停止。" );
    buttons_group->add( about );
    m_ButtonsLayout.AddY( about_h );

    m_ButtonsLayout.SetChoiceButtonWidth( 130 );

    m_ClickDistanceChoice.AddItem( "At once (no clicks while moving)", 0 );
    m_ClickDistanceChoice.AddItem( "After 2 points", 1 );
    m_ClickDistanceChoice.AddItem( "After 4 points", 2 );
    m_ClickDistanceChoice.AddItem( "After 8 points", 3 );
    m_ClickDistanceChoice.UpdateItems();
    m_ButtonsLayout.AddChoice( m_ClickDistanceChoice, "Drag Starts" );
    m_ClickDistanceChoice.GetFlChoice()->tooltip( "按下后移动到多远才视为拖动" );

    m_ChordChoice.AddItem( "Go on with the other button", 0 );
    m_ChordChoice.AddItem( "Stop", 1 );
    m_ChordChoice.UpdateItems();
    m_ButtonsLayout.AddChoice( m_ChordChoice, "Release One of Two" );
    m_ChordChoice.GetFlChoice()->tooltip( "同时按下两个按键后松开其中一个的行为" );

    m_EmulateMiddleChoice.AddItem( "As bound", 0 );
    m_EmulateMiddleChoice.AddItem( "Middle button", 1 );
    m_EmulateMiddleChoice.UpdateItems();
    m_ButtonsLayout.AddChoice( m_EmulateMiddleChoice, "Alt + Left" );
    m_EmulateMiddleChoice.GetFlChoice()->tooltip( "中键模式可让没有中键的鼠标或触控板用 Alt（Option）和左键模拟中键。如果已绑定 Alt + 左键，则沿用已有绑定。部分 Linux 桌面用 Alt + 拖动移动窗口。" );

    m_ButtonsLayout.SetChoiceButtonWidth( label_w );
    m_ButtonsLayout.AddYGap();

    m_ButtonsLayout.AddDividerBox( "Bindings: the first that fits a press acts" );

    static int binding_widths[] = { 120, 190, 110, 0 };
    m_BindingBrowser = m_ButtonsLayout.AddColResizeBrowser( binding_widths, 3, 160 );
    m_BindingBrowser->callback( staticScreenCB, this );

    int bw = m_ButtonsLayout.GetW() / 4;
    m_ButtonsLayout.SetSameLineFlag( true );
    m_ButtonsLayout.SetFitWidthFlag( false );
    m_ButtonsLayout.SetButtonWidth( bw );
    m_ButtonsLayout.AddButton( m_AddBindingButton, "Add" );
    m_ButtonsLayout.AddButton( m_DeleteBindingButton, "Delete" );
    m_ButtonsLayout.AddButton( m_UpBindingButton, "Raise binding" );
    m_ButtonsLayout.AddButton( m_DownBindingButton, "Lower binding" );
    m_ButtonsLayout.ForceNewLine();
    m_ButtonsLayout.SetSameLineFlag( false );
    m_ButtonsLayout.SetFitWidthFlag( true );
    m_AddBindingButton.GetFlButton()->tooltip( "在所选绑定上方添加相似的绑定" );

    m_ButtonsLayout.AddYGap();
    m_ButtonsLayout.AddDividerBox( "Selected Binding" );

    const int actions[] = { VSPGUI::NAV_ROTATE, VSPGUI::NAV_ROLL, VSPGUI::NAV_PAN, VSPGUI::NAV_ZOOM, VSPGUI::NAV_ZOOM_IN,
                            VSPGUI::NAV_ZOOM_OUT, VSPGUI::NAV_ZOOM_BOX, VSPGUI::NAV_SET_PIVOT, VSPGUI::NAV_SELECT };
    for ( int i = 0; i < ( int )( sizeof( actions ) / sizeof( actions[0] ) ); i++ )
    {
        m_ActionChoice.AddItem( ActionName( actions[i] ), actions[i] );
    }
    m_ActionChoice.AddItem( ActionName( VSPGUI::NAV_NONE ), VSPGUI::NAV_NONE );
    m_ActionChoice.UpdateItems();

    int half = m_ButtonsLayout.GetW() / 2;

    m_TriggerChoice.AddItem( "Mouse drag", VSPGUI::NAV_ON_DRAG );
    m_TriggerChoice.AddItem( "Click", VSPGUI::NAV_ON_CLICK );
    m_TriggerChoice.UpdateItems();

    m_WithButtonChoice.AddItem( "None", 0 );
    for ( int i = 0; i < NUM_BUTTONS; i++ )
    {
        m_ButtonChoice.AddItem( VSPTranslate( BUTTON_NAMES[i] ), i );
        m_WithButtonChoice.AddItem( VSPTranslate( BUTTON_NAMES[i] ), i + 1 );
    }
    m_ButtonChoice.UpdateItems();
    m_WithButtonChoice.UpdateItems();

    m_ButtonsLayout.SetSameLineFlag( true );
    m_ButtonsLayout.SetChoiceButtonWidth( 90 );
    m_ButtonsLayout.AddChoice( m_ActionChoice, "Action", half );
    m_ButtonsLayout.AddChoice( m_TriggerChoice, "Trigger event", half );
    m_ButtonsLayout.ForceNewLine();
    m_ActionChoice.GetFlChoice()->tooltip( "仅工具拾取时，按键只用于旋转中心、标尺、探针等工具的拾取操作" );
    m_ButtonsLayout.AddChoice( m_ButtonChoice, "Button", half );
    m_ButtonsLayout.AddChoice( m_WithButtonChoice, "With", half );
    m_ButtonsLayout.ForceNewLine();
    m_ButtonChoice.GetFlChoice()->tooltip( "必须按下的键。后退键和前进键位于鼠标侧面。" );
    m_WithButtonChoice.GetFlChoice()->tooltip( "组合操作中必须同时按下的第二个键，也可选择无。" );

    for ( int i = 0; i < 4; i++ )
    {
        m_ModChoice[i].AddItem( "Button released", MOD_UP );
        m_ModChoice[i].AddItem( "Button pressed", MOD_DOWN );
        m_ModChoice[i].AddItem( "Either", MOD_EITHER );
        m_ModChoice[i].UpdateItems();
    }
    m_ButtonsLayout.AddChoice( m_ModChoice[0], VSPGUI::NavModifierName( FL_SHIFT ), half );
    m_ButtonsLayout.AddChoice( m_ModChoice[1], VSPGUI::NavModifierName( FL_CTRL ), half );
    m_ButtonsLayout.ForceNewLine();
    m_ButtonsLayout.AddChoice( m_ModChoice[2], VSPGUI::NavModifierName( FL_ALT ), half );
    m_ButtonsLayout.AddChoice( m_ModChoice[3], VSPGUI::NavModifierName( FL_META ), half );
    m_ButtonsLayout.ForceNewLine();

    m_OtherButtonsChoice.AddItem( "Button released", 0 );
    m_OtherButtonsChoice.AddItem( "Either", 1 );
    m_OtherButtonsChoice.AddItem( "Any other button", 2 );
    m_OtherButtonsChoice.UpdateItems();
    m_ButtonsLayout.AddChoice( m_OtherButtonsChoice, "Other Buttons", half );
    m_OtherButtonsChoice.GetFlChoice()->tooltip( "是否允许同时按下此绑定不需要的鼠标按键" );
    int button_w = m_ButtonsLayout.GetButtonWidth();
    m_ButtonsLayout.SetButtonWidth( 90 );
    m_ButtonsLayout.AddInput( m_HeldKeyInput, "Held Key", half );
    m_ButtonsLayout.SetButtonWidth( button_w );
    m_ButtonsLayout.ForceNewLine();

    m_WhereChoice.AddItem( "Anywhere", VSPGUI::NAV_ANYWHERE );
    m_WhereChoice.AddItem( "On geometry", VSPGUI::NAV_ON_GEOMETRY );
    m_WhereChoice.AddItem( "On background", VSPGUI::NAV_ON_BACKGROUND );
    m_WhereChoice.UpdateItems();
    m_PickFirstChoice.AddItem( "Not offered", 0 );
    m_PickFirstChoice.AddItem( "Offered first", 1 );
    m_PickFirstChoice.UpdateItems();
    m_ButtonsLayout.AddChoice( m_WhereChoice, "Where", half );
    m_ButtonsLayout.AddChoice( m_PickFirstChoice, "Tool Picks", half );
    m_PickFirstChoice.GetFlChoice()->tooltip( "优先传递时，正在拾取的工具（旋转中心、标尺、探针等）会优先接收按键。" );
    m_ButtonsLayout.ForceNewLine();
    m_ButtonsLayout.SetSameLineFlag( false );
    m_ButtonsLayout.SetChoiceButtonWidth( label_w );

    m_ButtonsLayout.AddYGap();
    m_ButtonsLayout.AddDividerBox( "Try a Press" );

    int box_h = 44;
    m_PressBox = new NavPressBox( m_ButtonsLayout.GetX(), m_ButtonsLayout.GetY(), m_ButtonsLayout.GetW(), box_h );
    m_PressBox->callback( staticScreenCB, this );
    buttons_group->add( m_PressBox );
    m_ButtonsLayout.AddY( box_h );
    m_ButtonsLayout.AddButton( m_UsePressButton, "Use This Press for the Selected Binding" );

    m_ButtonsLayout.AddYGap();
    int notes_h = 4 * m_ButtonsLayout.GetStdHeight();
    m_NotesOutput = new Fl_Multiline_Output( m_ButtonsLayout.GetX(), m_ButtonsLayout.GetY(), m_ButtonsLayout.GetW(), notes_h );
    m_NotesOutput->wrap( 1 );
    m_NotesOutput->textsize( 12 );
    m_NotesOutput->color( ( Fl_Color )23 );
    buttons_group->add( m_NotesOutput );
    m_ButtonsLayout.AddY( notes_h );

    //==== Bottom ====//
    m_BottomLayout.SetGroupAndScreen( m_FLTK_Window, this );
    m_BottomLayout.SetY( m_FLTK_Window->h() - 27 );
    m_BottomLayout.SetSameLineFlag( true );
    m_BottomLayout.SetFitWidthFlag( false );

    int gap = ( m_BottomLayout.GetW() - 5 * m_BottomLayout.GetButtonWidth() ) / 6;

    m_BottomLayout.AddX( gap );
    m_BottomLayout.AddButton( m_SaveButton, "Save..." );
    m_BottomLayout.AddX( gap );
    m_BottomLayout.AddButton( m_LoadButton, "Load..." );
    m_BottomLayout.AddX( gap );
    m_BottomLayout.AddButton( m_DefaultsButton, "Defaults" );
    m_BottomLayout.AddX( gap );
    m_BottomLayout.AddButton( m_RevertButton, "Revert" );
    m_BottomLayout.AddX( gap );
    m_BottomLayout.AddButton( m_CloseButton, "Close" );

    m_SaveButton.GetFlButton()->tooltip( "将首选项保存到文件，便于在本机或其他计算机上加载。" );
    m_LoadButton.GetFlButton()->tooltip( "加载文件中保存的首选项。选择“还原”可撤销这次操作。" );
    m_DefaultsButton.GetFlButton()->tooltip( "将所有首选项恢复为 OpenVSP 默认值。选择“还原”可撤销这次操作。" );
    m_RevertButton.GetFlButton()->tooltip( "修改后立即生效并保存。选择“还原”可恢复打开此窗口时的首选项。" );

    // Open on the first tab.
    GetTabs()->value( gen_tab );
}

PreferencesScreen::~PreferencesScreen()
{
}

bool PreferencesScreen::Update()
{
    TabScreen::Update();

    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main && VSPGUI::NavDevice::IsBuilt() )
    {
        m_DeviceStatus.Update( main->GetNavDevice()->GetStatus() );
    }

    m_FLTK_Window->redraw();

    return false;
}

void PreferencesScreen::Show()
{
    // Opening the window again keeps what it was reverting to.
    if ( !IsShown() && !m_ModeChanging )
    {
        m_FCTypeAtShow = GetFCType();
        m_NavAtShow.Load();
        m_ToolbarAtShow = GetToolbarSize();
        m_WindowModeAtShow = m_ScreenMgr->GetWindowMode();
        m_BrowserPlaceAtShow = GetBrowserPlace();
    }

    m_FCTypeChoice.SetVal( GetFCType() );
    m_ToolbarChoice.SetVal( GetToolbarSize() );
    m_WindowModeChoice.SetVal( m_ScreenMgr->GetWindowMode() );
    m_BrowserPlaceChoice.SetVal( GetBrowserPlace() );

    m_Nav.Load();
    ShowNav();

    m_ScreenMgr->SetUpdateFlag( true );
    TabScreen::Show();
}

void PreferencesScreen::ShowNav()
{
    m_RotateModeChoice.SetVal( m_Nav.m_StartupRotateMode );
    m_BallTypeChoice.SetVal( m_Nav.m_BallType );
    m_BallSizeChoice.SetVal( NearestIndex( BALL_SIZES, 4, m_Nav.m_BallSize ) );
    ShowBallSpeed();
    m_BallOutlineChoice.SetVal( ( int )m_Nav.m_ShowBallOutline );
    m_PivotChoice.SetVal( m_Nav.m_Pivot );
    m_EmulateMiddleChoice.SetVal( ( int )m_Nav.m_EmulateMiddle );
    m_TurntableSpeedChoice.SetVal( NearestIndex( TURNTABLE_GAINS, 4, m_Nav.m_TurntableGain ) );

    m_WheelDirChoice.SetVal( ( int )m_Nav.m_WheelReverse );
    m_WheelAnchorChoice.SetVal( m_Nav.m_WheelAnchor );
    m_WheelStepChoice.SetVal( m_Nav.m_WheelStep );
    m_DragZoomDirChoice.SetVal( ( int )m_Nav.m_DragZoomReverse );
    m_DragZoomAnchorChoice.SetVal( m_Nav.m_DragZoomAnchor );
    m_DragZoomLawChoice.SetVal( m_Nav.m_DragZoomLaw );
    m_ZoomSpeedChoice.SetVal( NearestIndex( ZOOM_SPEEDS, 3, m_Nav.m_ZoomSpeed ) );
    if ( VSPGUI::NavDevice::IsBuilt() )
    {
        m_DeviceChoice.SetVal( ( int )m_Nav.m_UseDevice );
    }

    ShowActive();
    ShowScheme();
    ShowBindings();
}

void PreferencesScreen::ShowBallSpeed()
{
    m_BallSpeedSlider->value( m_Nav.m_BallSpeed );
    char str[32];
    snprintf( str, sizeof( str ), "%5.3f", m_Nav.m_BallSpeed );
    m_BallSpeedInput->value( str );
}

void PreferencesScreen::ShowActive()
{
    // The ball's other settings shape the rounded arcball alone.
    if ( m_Nav.m_BallType == VSPGUI::NAV_BALL_ROUNDED_ARCBALL )
    {
        m_BallSizeChoice.Activate();
        m_BallOutlineChoice.Activate();
    }
    else
    {
        m_BallSizeChoice.Deactivate();
        m_BallOutlineChoice.Deactivate();
    }

    // The Tumbler's speed is the one it shares with the Turntable.
    if ( m_Nav.m_BallType == VSPGUI::NAV_BALL_TUMBLER )
    {
        m_BallSpeedLabel->deactivate();
        m_BallSpeedSlider->deactivate();
        m_BallSpeedInput->deactivate();
    }
    else
    {
        m_BallSpeedLabel->activate();
        m_BallSpeedSlider->activate();
        m_BallSpeedInput->activate();
    }

    // The zoom speed scales only the wheel by scroll amount and the drag by distance.
    if ( m_Nav.m_WheelStep == VSPGUI::NAV_WHEEL_PROPORTIONAL || m_Nav.m_DragZoomLaw == VSPGUI::NAV_ZOOM_CONTINUOUS )
    {
        m_ZoomSpeedChoice.Activate();
    }
    else
    {
        m_ZoomSpeedChoice.Deactivate();
    }
}

bool PreferencesScreen::ReadNav( GuiDevice * device )
{
    if ( device == &m_BallTypeChoice )
    {
        m_Nav.m_BallType = m_BallTypeChoice.GetVal();
    }
    else if ( device == &m_BallSizeChoice )
    {
        m_Nav.m_BallSize = BALL_SIZES[ m_BallSizeChoice.GetVal() ];
    }
    else if ( device == &m_RotateModeChoice )
    {
        m_Nav.m_StartupRotateMode = m_RotateModeChoice.GetVal();
    }
    else if ( device == &m_BallOutlineChoice )
    {
        m_Nav.m_ShowBallOutline = ( m_BallOutlineChoice.GetVal() != 0 );
    }
    else if ( device == &m_PivotChoice )
    {
        m_Nav.m_Pivot = m_PivotChoice.GetVal();
    }
    else if ( device == &m_EmulateMiddleChoice )
    {
        m_Nav.m_EmulateMiddle = ( m_EmulateMiddleChoice.GetVal() != 0 );
    }
    else if ( device == &m_TurntableSpeedChoice )
    {
        m_Nav.m_TurntableGain = TURNTABLE_GAINS[ m_TurntableSpeedChoice.GetVal() ];
    }
    else if ( device == &m_WheelDirChoice )
    {
        m_Nav.m_WheelReverse = ( m_WheelDirChoice.GetVal() != 0 );
    }
    else if ( device == &m_WheelAnchorChoice )
    {
        m_Nav.m_WheelAnchor = m_WheelAnchorChoice.GetVal();
    }
    else if ( device == &m_WheelStepChoice )
    {
        m_Nav.m_WheelStep = m_WheelStepChoice.GetVal();
    }
    else if ( device == &m_DragZoomDirChoice )
    {
        m_Nav.m_DragZoomReverse = ( m_DragZoomDirChoice.GetVal() != 0 );
    }
    else if ( device == &m_DragZoomAnchorChoice )
    {
        m_Nav.m_DragZoomAnchor = m_DragZoomAnchorChoice.GetVal();
    }
    else if ( device == &m_DragZoomLawChoice )
    {
        m_Nav.m_DragZoomLaw = m_DragZoomLawChoice.GetVal();
    }
    else if ( device == &m_ZoomSpeedChoice )
    {
        m_Nav.m_ZoomSpeed = ZOOM_SPEEDS[ m_ZoomSpeedChoice.GetVal() ];
    }
    else if ( device == &m_DeviceChoice )
    {
        m_Nav.m_UseDevice = ( m_DeviceChoice.GetVal() != 0 );
    }
    else
    {
        return false;
    }
    return true;
}

bool PreferencesScreen::ReadBinding( GuiDevice * device )
{
    std::vector < VSPGUI::NavBinding > & bindings = m_Nav.m_Profile.m_Bindings;

    if ( device == &m_ClickDistanceChoice )
    {
        m_Nav.m_Profile.m_ClickDistance = CLICK_DISTANCES[ m_ClickDistanceChoice.GetVal() ];
        return true;
    }
    if ( device == &m_ChordChoice )
    {
        m_Nav.m_Profile.m_ChordEnds = ( m_ChordChoice.GetVal() != 0 );
        return true;
    }

    if ( device == &m_AddBindingButton )
    {
        VSPGUI::NavBinding b = VSPGUI::NavBind( FL_BUTTON1, 0, VSPGUI::NAV_ROTATE );
        int at = 0;
        if ( m_SelBinding >= 0 && m_SelBinding < ( int )bindings.size() )
        {
            b = bindings[ m_SelBinding ];
            at = m_SelBinding;
        }
        bindings.insert( bindings.begin() + at, b );
        m_SelBinding = at;
        return true;
    }

    if ( m_SelBinding < 0 || m_SelBinding >= ( int )bindings.size() )
    {
        return false;
    }
    VSPGUI::NavBinding & b = bindings[ m_SelBinding ];

    if ( device == &m_DeleteBindingButton )
    {
        bindings.erase( bindings.begin() + m_SelBinding );
        if ( m_SelBinding >= ( int )bindings.size() )
        {
            m_SelBinding = ( int )bindings.size() - 1;
        }
    }
    else if ( device == &m_UpBindingButton )
    {
        if ( m_SelBinding > 0 )
        {
            std::swap( bindings[ m_SelBinding ], bindings[ m_SelBinding - 1 ] );
            m_SelBinding--;
        }
    }
    else if ( device == &m_DownBindingButton )
    {
        if ( m_SelBinding + 1 < ( int )bindings.size() )
        {
            std::swap( bindings[ m_SelBinding ], bindings[ m_SelBinding + 1 ] );
            m_SelBinding++;
        }
    }
    else if ( device == &m_ActionChoice )
    {
        b.m_Action = ( VSPGUI::NavAction )m_ActionChoice.GetVal();
        if ( b.m_Action == VSPGUI::NAV_ZOOM_IN || b.m_Action == VSPGUI::NAV_ZOOM_OUT )
        {
            b.m_Trigger = VSPGUI::NAV_ON_DRAG;
        }
    }
    else if ( device == &m_TriggerChoice )
    {
        b.m_Trigger = m_TriggerChoice.GetVal();
    }
    else if ( device == &m_ButtonChoice || device == &m_WithButtonChoice )
    {
        // Other buttons allowed before stay allowed, except those now needed.
        bool any_other = ( b.m_OtherButtons == ( ALL_BUTTONS & ~b.m_Buttons ) );
        b.m_Buttons = BUTTONS[ m_ButtonChoice.GetVal() ];
        int with = m_WithButtonChoice.GetVal();
        if ( with > 0 )
        {
            b.m_Buttons |= BUTTONS[ with - 1 ];
        }
        b.m_OtherButtons &= ~b.m_Buttons;
        if ( any_other )
        {
            b.m_OtherButtons = ALL_BUTTONS & ~b.m_Buttons;
        }
        if ( ( b.m_PressedButton & b.m_Buttons ) == 0 )
        {
            b.m_PressedButton = 0;
        }
    }
    else if ( device == &m_OtherButtonsChoice )
    {
        // Some only shows a partial set; choosing it changes nothing.
        if ( m_OtherButtonsChoice.GetVal() == 0 )
        {
            b.m_OtherButtons = 0;
        }
        else if ( m_OtherButtonsChoice.GetVal() == 1 )
        {
            b.m_OtherButtons = ALL_BUTTONS & ~b.m_Buttons;
        }
    }
    else if ( device == &m_WhereChoice )
    {
        b.m_Where = m_WhereChoice.GetVal();
    }
    else if ( device == &m_PickFirstChoice )
    {
        b.m_PickFirst = ( m_PickFirstChoice.GetVal() != 0 );
    }
    else if ( device == &m_HeldKeyInput )
    {
        std::string key = m_HeldKeyInput.GetString();
        b.m_HeldKey = 0;
        if ( !key.empty() && std::isalnum( ( unsigned char )key[0] ) )
        {
            b.m_HeldKey = std::tolower( ( unsigned char )key[0] );
        }
    }
    else if ( device == &m_UsePressButton )
    {
        if ( !m_PressBox->m_HasPress )
        {
            return false;
        }
        // Exactly this press: the buttons and keys down, and no others.
        const VSPGUI::NavPress & p = m_PressBox->m_Press;
        b.m_Buttons = p.m_Buttons;
        b.m_OtherButtons = 0;
        b.m_Modifiers = p.m_Modifiers;
        b.m_OtherModifiers = 0;
        if ( ( b.m_PressedButton & b.m_Buttons ) == 0 )
        {
            b.m_PressedButton = 0;
        }
        b.m_HeldKey = 0;
        if ( !p.m_HeldKeys.empty() )
        {
            b.m_HeldKey = *p.m_HeldKeys.begin();
        }
    }
    else
    {
        bool found = false;
        for ( int i = 0; i < 4; i++ )
        {
            if ( device == &m_ModChoice[i] )
            {
                int bit = MODIFIER_BITS[i];
                b.m_Modifiers &= ~bit;
                b.m_OtherModifiers &= ~bit;
                if ( m_ModChoice[i].GetVal() == MOD_DOWN )
                {
                    b.m_Modifiers |= bit;
                }
                else if ( m_ModChoice[i].GetVal() == MOD_EITHER )
                {
                    b.m_OtherModifiers |= bit;
                }
                found = true;
            }
        }
        if ( !found )
        {
            return false;
        }
    }
    return true;
}

void PreferencesScreen::ShowBindings()
{
    const std::vector < VSPGUI::NavBinding > & bindings = m_Nav.m_Profile.m_Bindings;
    std::vector < int > shadowed = m_Nav.m_Profile.Shadowed();

    if ( m_SelBinding >= ( int )bindings.size() )
    {
        m_SelBinding = ( int )bindings.size() - 1;
    }

    int vpos = m_BindingBrowser->vposition();
    m_BindingBrowser->clear();
    m_BindingBrowser->column_char( ':' );
    m_BindingBrowser->add( VSPTranslateBrowserHeader( "@b@.ACTION:@b@.PRESS:@b@.NOTE" ).c_str() );

    for ( int i = 0; i < ( int )bindings.size(); i++ )
    {
        const VSPGUI::NavBinding & b = bindings[i];

        std::string note;
        if ( std::find( shadowed.begin(), shadowed.end(), i ) != shadowed.end() )
        {
            note = "@C1@.不生效";
        }
        else if ( b.m_Where == VSPGUI::NAV_ON_GEOMETRY )
        {
            note = "@.几何体上";
        }
        else if ( b.m_Where == VSPGUI::NAV_ON_BACKGROUND )
        {
            note = "@.背景上";
        }
        else if ( b.m_OtherModifiers != 0 )
        {
            note = "@.允许其他键";
        }

        std::string row = std::string( "@." ) + ActionName( b.m_Action ) + ":@." + VSPGUI::NavDescribe( b ) + ":" + note;
        m_BindingBrowser->add( row.c_str() );
    }
    if ( m_SelBinding >= 0 )
    {
        m_BindingBrowser->select( m_SelBinding + 2 );
    }
    m_BindingBrowser->vposition( vpos );

    // The selected binding.
    bool has_sel = ( m_SelBinding >= 0 );
    GuiDevice * edits[] = { &m_DeleteBindingButton, &m_UpBindingButton, &m_DownBindingButton, &m_ActionChoice,
                            &m_TriggerChoice, &m_ButtonChoice, &m_WithButtonChoice, &m_ModChoice[0], &m_ModChoice[1],
                            &m_ModChoice[2], &m_ModChoice[3], &m_OtherButtonsChoice, &m_HeldKeyInput, &m_WhereChoice,
                            &m_PickFirstChoice };
    for ( int i = 0; i < ( int )( sizeof( edits ) / sizeof( edits[0] ) ); i++ )
    {
        if ( has_sel )
        {
            edits[i]->Activate();
        }
        else
        {
            edits[i]->Deactivate();
        }
    }
    // Zoom in and Zoom out act at the press; On does not apply.
    if ( has_sel && ( bindings[ m_SelBinding ].m_Action == VSPGUI::NAV_ZOOM_IN ||
                      bindings[ m_SelBinding ].m_Action == VSPGUI::NAV_ZOOM_OUT ) )
    {
        m_TriggerChoice.Deactivate();
    }
    if ( has_sel && m_PressBox->m_HasPress )
    {
        m_UsePressButton.Activate();
    }
    else
    {
        m_UsePressButton.Deactivate();
    }

    if ( has_sel )
    {
        const VSPGUI::NavBinding & b = bindings[ m_SelBinding ];
        m_ActionChoice.SetVal( b.m_Action );
        m_TriggerChoice.SetVal( b.m_Trigger );
        // The lowest button needed is the button, and the next the one with it.
        int button = -1;
        int with = 0;
        for ( int i = 0; i < NUM_BUTTONS; i++ )
        {
            if ( b.m_Buttons & BUTTONS[i] )
            {
                if ( button < 0 )
                {
                    button = i;
                }
                else if ( with == 0 )
                {
                    with = i + 1;
                }
            }
        }
        if ( button < 0 )
        {
            button = 0;
        }
        m_ButtonChoice.SetVal( button );
        m_WithButtonChoice.SetVal( with );
        for ( int i = 0; i < 4; i++ )
        {
            int state = MOD_UP;
            if ( b.m_Modifiers & MODIFIER_BITS[i] )
            {
                state = MOD_DOWN;
            }
            else if ( b.m_OtherModifiers & MODIFIER_BITS[i] )
            {
                state = MOD_EITHER;
            }
            m_ModChoice[i].SetVal( state );
        }
        int others = 2;
        if ( b.m_OtherButtons == 0 )
        {
            others = 0;
        }
        else if ( b.m_OtherButtons == ( ALL_BUTTONS & ~b.m_Buttons ) )
        {
            others = 1;
        }
        m_OtherButtonsChoice.SetVal( others );
        std::string key;
        if ( b.m_HeldKey != 0 )
        {
            key += ( char )b.m_HeldKey;
        }
        m_HeldKeyInput.Update( key );
        m_WhereChoice.SetVal( b.m_Where );
        int pick = 0;
        if ( b.m_PickFirst )
        {
            pick = 1;
        }
        m_PickFirstChoice.SetVal( pick );
    }

    int slop = 0;
    for ( int i = 1; i < 4; i++ )
    {
        if ( std::abs( CLICK_DISTANCES[i] - m_Nav.m_Profile.m_ClickDistance ) < std::abs( CLICK_DISTANCES[slop] - m_Nav.m_Profile.m_ClickDistance ) )
        {
            slop = i;
        }
    }
    m_ClickDistanceChoice.SetVal( slop );
    int chord = 0;
    if ( m_Nav.m_Profile.m_ChordEnds )
    {
        chord = 1;
    }
    m_ChordChoice.SetVal( chord );

    // Notes: bindings that can never act, and gestures a one-button mouse cannot make.
    std::string notes;
    if ( !shadowed.empty() )
    {
        notes += "红色行的按键组合已被前面的绑定全部覆盖。请上移红色行或为前面的绑定增加条件。\n";
    }

    const VSPGUI::NavAction moves[] = { VSPGUI::NAV_ROTATE, VSPGUI::NAV_PAN, VSPGUI::NAV_ZOOM };
    std::string missing;
    for ( int a = 0; a < 3; a++ )
    {
        bool left_only = false;
        for ( int i = 0; i < ( int )bindings.size(); i++ )
        {
            bool usable = ( std::find( shadowed.begin(), shadowed.end(), i ) == shadowed.end() );
            if ( usable && bindings[i].m_Action == moves[a] && bindings[i].m_Trigger == VSPGUI::NAV_ON_DRAG )
            {
                int buttons = bindings[i].m_Buttons;
                // Alt + left stands in for the middle button when that is on and free.
                if ( buttons == FL_BUTTON2 && m_Nav.m_EmulateMiddle && ( bindings[i].m_Modifiers & FL_ALT ) == 0 )
                {
                    VSPGUI::NavPress alt_left;
                    alt_left.m_Buttons = FL_BUTTON1;
                    alt_left.m_Modifiers = FL_ALT | bindings[i].m_Modifiers;
                    alt_left.m_PressedButton = FL_BUTTON1;
                    VSPGUI::NavPress p = m_Nav.Effective( alt_left );
                    if ( m_Nav.m_Profile.Match( p, VSPGUI::NAV_ON_DRAG ) == &bindings[i] )
                    {
                        buttons = FL_BUTTON1;
                    }
                }
                if ( buttons == FL_BUTTON1 )
                {
                    left_only = true;
                }
            }
        }
        if ( !left_only )
        {
            if ( !missing.empty() )
            {
                missing += ", ";
            }
            missing += ActionName( moves[a] );
        }
    }
    if ( !missing.empty() )
    {
        notes += "仅用左键（单键鼠标或触控板）无法执行" + missing + "。请绑定左键和键盘按键，或在“三维视图”中将 Alt + 左键设为中键。\n";
    }

#if !defined( __APPLE__ ) && !defined( _WIN32 )
    for ( int i = 0; i < ( int )bindings.size(); i++ )
    {
        if ( bindings[i].m_Modifiers & FL_ALT )
        {
            notes += "部分 Linux 桌面用 Alt + 拖动移动窗口，OpenVSP 可能无法接收到此操作。\n";
            break;
        }
    }
#endif

    if ( notes.empty() )
    {
        notes = "选择一行进行编辑。在上方框内按键可查看对应操作。";
    }
    m_NotesOutput->value( notes.c_str() );

    ShowTriedPress();
}

void PreferencesScreen::ShowTriedPress()
{
    static std::string label;

    if ( !m_PressBox->m_HasPress )
    {
        label = "在此按下鼠标键和键盘按键试用";
    }
    else
    {
        VSPGUI::NavPress press = m_Nav.Effective( m_PressBox->m_Press );
        label = VSPGUI::NavDescribe( m_PressBox->m_Press ) + ":  ";

        const std::vector < VSPGUI::NavBinding > & bindings = m_Nav.m_Profile.m_Bindings;
        const VSPGUI::NavBinding * drag = m_Nav.m_Profile.Match( press, VSPGUI::NAV_ON_DRAG );
        const VSPGUI::NavBinding * click = m_Nav.m_Profile.Match( press, VSPGUI::NAV_ON_CLICK );

        if ( drag )
        {
            label += std::string( "拖动执行" ) + ActionName( drag->m_Action ) + " (行 " + std::to_string( ( int )( drag - &bindings[0] ) + 1 ) + ")";
        }
        else
        {
            label += "拖动无操作";
        }
        if ( click )
        {
            label += std::string( "，单击执行" ) + ActionName( click->m_Action ) + " (行 " + std::to_string( ( int )( click - &bindings[0] ) + 1 ) + ")";
        }
    }
    m_PressBox->label( label.c_str() );
    m_PressBox->redraw();
}

void PreferencesScreen::Hide()
{
    VspScreen::Hide();
    m_ScreenMgr->SetUpdateFlag( true );
}

void PreferencesScreen::CallBack( Fl_Widget* w )
{
    if ( w == m_BindingBrowser )
    {
        m_SelBinding = m_BindingBrowser->value() - 2;
        ShowBindings();
    }
    else if ( w == m_PressBox )
    {
        ShowBindings();
    }
    else if ( w == m_BallSpeedSlider || w == m_BallSpeedInput )
    {
        double speed = m_BallSpeedSlider->value();
        if ( w == m_BallSpeedInput )
        {
            speed = atof( m_BallSpeedInput->value() );
        }
        m_Nav.m_BallSpeed = std::max( BALL_SPEED_MIN, std::min( BALL_SPEED_MAX, speed ) );
        ShowBallSpeed();
        ShowScheme();
        ApplyNav();
    }
    m_ScreenMgr->SetUpdateFlag( true );
}

void PreferencesScreen::GuiDeviceCallBack( GuiDevice* device )
{
    assert( m_ScreenMgr );

    if ( device == &m_FCTypeChoice )
    {
        SetFCType( m_FCTypeChoice.GetVal() );
    }
    else if ( device == &m_ToolbarChoice )
    {
        SetToolbarSize( m_ToolbarChoice.GetVal() );
    }
    else if ( device == &m_WindowModeChoice )
    {
        SetWindowMode( m_WindowModeChoice.GetVal() );
    }
    else if ( device == &m_BrowserPlaceChoice )
    {
        SetBrowserPlace( m_BrowserPlaceChoice.GetVal() );
    }
    else if ( device == &m_SaveButton )
    {
        string fname = m_ScreenMgr->FileChooser( "Save Preferences", "*.vspprefs", vsp::SAVE );
        if ( !fname.empty() && !SavePrefsFile( fname ) )
        {
            fl_alert( VSPTranslateMessage( "Preferences not written to %s" ).c_str(), fname.c_str() );
        }
    }
    else if ( device == &m_LoadButton )
    {
        string fname = m_ScreenMgr->FileChooser( "Load Preferences", "*.vspprefs" );
        if ( !fname.empty() )
        {
            string err = LoadPrefsFile( fname );
            if ( !err.empty() )
            {
                fl_alert( VSPTranslateMessage( "%s %s.  No preferences were changed." ).c_str(), fname.c_str(), err.c_str() );
            }
            else
            {
                ApplyStored();
            }
        }
    }
    else if ( device == &m_DefaultsButton )
    {
        SetFCType( vsp::FC_OPENVSP );
        m_FCTypeChoice.SetVal( vsp::FC_OPENVSP );
        SetToolbarSize( TOOLBAR_MEDIUM );
        m_ToolbarChoice.SetVal( TOOLBAR_MEDIUM );
        SetWindowMode( vsp::WINDOW_MODE_FREE );
        m_WindowModeChoice.SetVal( vsp::WINDOW_MODE_FREE );
        SetBrowserPlace( BROWSER_FLOATING );
        m_BrowserPlaceChoice.SetVal( BROWSER_FLOATING );
        m_Nav = VSPGUI::NavSettings();
        ShowNav();
        ApplyNav();
    }
    else if ( device == &m_RevertButton )
    {
        SetFCType( m_FCTypeAtShow );
        m_FCTypeChoice.SetVal( m_FCTypeAtShow );
        SetToolbarSize( m_ToolbarAtShow );
        m_ToolbarChoice.SetVal( m_ToolbarAtShow );
        SetWindowMode( m_WindowModeAtShow );
        m_WindowModeChoice.SetVal( m_WindowModeAtShow );
        SetBrowserPlace( m_BrowserPlaceAtShow );
        m_BrowserPlaceChoice.SetVal( m_BrowserPlaceAtShow );
        m_Nav = m_NavAtShow;
        ShowNav();
        ApplyNav();
    }
    else if ( device == &m_CloseButton )
    {
        Hide();
    }
    else if ( device == &m_ProfileChoice )
    {
        ApplyScheme( m_ProfileChoice.GetVal() );
    }
    else if ( device == &m_ButtonsProfileChoice )
    {
        ApplyScheme( m_ButtonsProfileChoice.GetVal() );
    }
    else if ( ReadNav( device ) )
    {
        ShowActive();
        ShowScheme();
        ShowBindings();
        ApplyNav();
    }
    else if ( ReadBinding( device ) )
    {
        ShowScheme();
        ShowBindings();
        ApplyNav();
    }

    m_ScreenMgr->SetUpdateFlag( true );
}

int PreferencesScreen::GetToolbarSize()
{
    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main )
    {
        return main->GetToolbarSize();
    }
    return TOOLBAR_MEDIUM;
}

void PreferencesScreen::SetToolbarSize( int size )
{
    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main )
    {
        main->SetToolbarSize( size );
    }
}

int PreferencesScreen::GetBrowserPlace()
{
    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main )
    {
        return main->GetBrowserPlace();
    }
    return BROWSER_FLOATING;
}

void PreferencesScreen::SetBrowserPlace( int place )
{
    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main )
    {
        main->SetBrowserPlace( place );
    }
}

void PreferencesScreen::SetWindowMode( int mode )
{
    ScreenMgr::SetWindowModePref( mode );

    // After this control's callback, as its window moves
    if ( mode != m_ScreenMgr->GetWindowMode() )
    {
        Fl::add_timeout( 0.0, StaticWindowModeCB, this );
    }
}

void PreferencesScreen::StaticWindowModeCB( void* data )
{
    PreferencesScreen* ps = static_cast< PreferencesScreen* >( data );
    ps->m_ModeChanging = true;
    ps->m_ScreenMgr->SetWindowMode( ScreenMgr::GetWindowModePref() );
    ps->m_ModeChanging = false;
}

void PreferencesScreen::ApplyNav()
{
    m_Nav.Save();

    MainVSPScreen * main = dynamic_cast < MainVSPScreen * > ( m_ScreenMgr->GetScreen( vsp::VSP_MAIN_SCREEN ) );
    if ( main )
    {
        main->SetNavSettings( m_Nav );
    }
}

void PreferencesScreen::ApplyStored()
{
    m_FCTypeChoice.SetVal( GetFCType() );

    int size = TOOLBAR_MEDIUM;
    int place = BROWSER_FLOATING;
    {
        Fl_Preferences prefs( Fl_Preferences::USER, "openvsp.org", "VSP" );
        Fl_Preferences app( prefs, "Application" );
        app.get( "Toolbar_Size", size, TOOLBAR_MEDIUM );
        app.get( "Geom_Browser_Place", place, BROWSER_FLOATING );
    }
    SetToolbarSize( size );
    m_ToolbarChoice.SetVal( GetToolbarSize() );

    SetBrowserPlace( place );
    m_BrowserPlaceChoice.SetVal( GetBrowserPlace() );

    int mode = ScreenMgr::GetWindowModePref();
    SetWindowMode( mode );
    m_WindowModeChoice.SetVal( mode );

    m_Nav.Load();
    ShowNav();
    ApplyNav();
}

void PreferencesScreen::ApplyScheme( int scheme )
{
    // A preset sets everything it covers; Custom keeps the settings as they are.
    if ( scheme < VSPGUI::NAV_NUM_PRESETS )
    {
        m_Nav.ApplyPreset( scheme );
    }
    ShowNav();
    ApplyNav();
}

void PreferencesScreen::ShowScheme()
{
    int preset = m_Nav.FindPreset();
    if ( preset < 0 )
    {
        preset = VSPGUI::NAV_NUM_PRESETS;
    }
    m_ProfileChoice.SetVal( preset );
    m_ButtonsProfileChoice.SetVal( preset );

    m_ProfileTip = m_Nav.m_Profile.Summary();
    m_ProfileChoice.GetFlChoice()->tooltip( m_ProfileTip.c_str() );
    m_ButtonsProfileChoice.GetFlChoice()->tooltip( m_ProfileTip.c_str() );
}

int PreferencesScreen::GetFCType()
{
    Fl_Preferences prefs( Fl_Preferences::USER, "openvsp.org", "VSP" );
    Fl_Preferences app( prefs, "Application" );

    int fc_type = vsp::FC_OPENVSP;
    app.get( "File_Chooser", fc_type, vsp::FC_OPENVSP );

    return fc_type;
}

void PreferencesScreen::SetFCType( int fc )
{
    Fl_Preferences prefs( Fl_Preferences::USER, "openvsp.org", "VSP" );
    Fl_Preferences app( prefs, "Application" );

    app.set( "File_Chooser", fc );

    prefs.flush();
}
