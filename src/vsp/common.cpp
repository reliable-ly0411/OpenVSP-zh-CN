//
// This file is released under the terms of the NASA Open Source Agreement (NOSA)
// version 1.3 as detailed in the LICENSE file which accompanies this software.
//

#include <cctype>
#include <cstdio>
#include <filesystem>
#include <string>

#include "common.h"
#include "main.h"
#include "VSP_Geom_API.h"
#include "DesignVarMgr.h"

#ifdef _WIN32
// 放在项目头之后，避免 Windows 宏影响 OpenVSP 的声明。
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#endif

static void PrintCliLine( const std::string &line )
{
#ifdef _WIN32
    // 仅向控制台直写 Unicode，不改变调用者的代码页。管道和文件仍接收原 UTF-8。
    HANDLE output = GetStdHandle( STD_OUTPUT_HANDLE );
    DWORD mode;
    if ( GetConsoleMode( output, &mode ) )
    {
        const std::string text = line + "\r\n";
        const int bytes = static_cast<int>( text.size() );
        std::wstring wide( text.size(), L'\0' );
        const int count = MultiByteToWideChar( CP_UTF8, MB_ERR_INVALID_CHARS, text.data(), bytes, wide.data(), bytes );
        DWORD written;
        if ( count > 0 && WriteConsoleW( output, wide.data(), count, &written, nullptr ) )
        {
            return;
        }
    }
#endif
    std::puts( line.c_str() );
}

// Bitwise adds ecode to the current exit status code and returns to current exit status code
int vsp_add_and_get_estatus( unsigned int ecode )
{
    static int exit_status_code = ESTATUS_NO_ERRORS;
    exit_status_code |= ecode;

    return exit_status_code;
}

void vsp_exit( int ret )
{
    unsigned int uret = ret;
    int exit_status = vsp_add_and_get_estatus( uret );
    exit( exit_status );
}

// True when s is a whole number written in digits alone
static bool IsWholeNumber( const char* s )
{
    if ( !s || !s[0] )
    {
        return false;
    }

    for ( int i = 0; s[i]; i++ )
    {
        if ( !isdigit( ( unsigned char )s[i] ) )
        {
            return false;
        }
    }
    return true;
}

// Reads a screen number below n into val; false, with a message, when s is not one
static bool ReadScreenNumber( const char* option, const char* s, int n, int &val )
{
    if ( IsWholeNumber( s ) )
    {
        long v = strtol( s, nullptr, 10 );
        if ( v < n )
        {
            val = ( int )v;
            return true;
        }
    }

    PrintCliLine( std::string( option ) + " 需要 0 到 " + std::to_string( n - 1 ) + " 范围内的窗口编号" );
    return false;
}

//=====================================================//
//===== Batch Mode Check - Parse the Command Line =====//
//=====================================================//
int batchMode( int argc, char *argv[], Vehicle* vPtr, int &ret, ScreenDumpArgs &dump )
{
    ret = 0; // Success
    int i;
    int validFile = 1;
    int scriptModeFlag = 0;
    int desModeFlag = 0;
    int xddmModeFlag = 0;
    int vspFileFlag = 0;

    string vsp_filename;
    string script_filename;
    string des_filename;
    string xddm_filename;

    i = 1;

    while ( i <= argc - 1 )
    {
        if ( strcmp( argv[i], "-script" ) == 0 )
        {
            if ( i + 1 < argc )
            {
                script_filename = string( argv[++i] );
                scriptModeFlag = 1;
            }
        }
        else if ( strcmp( argv[i], "-des" ) == 0 )
        {
            if ( i + 1 < argc )
            {
                des_filename = string( argv[++i] );
                desModeFlag = 1;
            }
        }
        else if ( strcmp( argv[i], "-xddm" ) == 0 )
        {
            if ( i + 1 < argc )
            {
                xddm_filename = string( argv[++i] );
                xddmModeFlag = 1;
            }
        }
        else if ( strcmp( argv[i], "-exp" ) == 0 )
        {
            vPtr->SetExperimental( true );
        }
        else if ( strcmp( argv[i], "-snap" ) == 0 )
        {
            dump.m_Dump = true;
            if ( i + 1 < argc && IsWholeNumber( argv[i + 1] ) )
            {
                if ( !ReadScreenNumber( "-snap", argv[++i], vsp::VSP_NUM_SCREENS, dump.m_Screen ) )
                {
                    ret = ESTATUS_GENERAL_ERROR;
                    return 1;
                }
            }
        }
        else if ( strcmp( argv[i], "-snapgeom" ) == 0 )
        {
            dump.m_Dump = true;
            const char* n = nullptr;
            if ( i + 1 < argc )
            {
                n = argv[++i];
            }

            if ( !ReadScreenNumber( "-snapgeom", n, vsp::NUM_GEOM_SCREENS, dump.m_GeomScreen ) )
            {
                ret = ESTATUS_GENERAL_ERROR;
                return 1;
            }
        }
        else if ( strcmp( argv[i], "-snapdir" ) == 0 )
        {
            if ( i + 1 >= argc )
            {
                PrintCliLine( "-snapdir 需要指定输出目录" );
                ret = ESTATUS_GENERAL_ERROR;
                return 1;
            }

            dump.m_Dir = string( argv[++i] );
        }
        else if ( strcmp( argv[i], "-snapscale" ) == 0 )
        {
            char* end = nullptr;
            double scale = 0.0;
            if ( i + 1 < argc )
            {
                scale = strtod( argv[++i], &end );
            }

            if ( !end || *end != '\0' || scale <= 0.0 || scale > 8.0 )
            {
                PrintCliLine( "-snapscale 的比例必须大于 0 且不超过 8" );
                ret = ESTATUS_GENERAL_ERROR;
                return 1;
            }
            dump.m_Scale = scale;
        }
        else
        {
            vsp_filename = string( argv[i] );
            vspFileFlag = 1;
        }

        if ( strcmp( argv[i], "-help" ) == 0 || strcmp( argv[i], "-h" ) == 0 || strcmp( argv[i], "--help" ) == 0 )
        {
            PrintCliLine( "" );
            PrintCliLine( "          " VSPVERSION1 );
            PrintCliLine( "-----------------------------------------------------------" );
            PrintCliLine( "OpenVSP 简体中文 " VSP_ZH_VERSION );
            PrintCliLine( "用法：vsp [inputfile.vsp3]             交互运行" );
            PrintCliLine( "      vsp -script <vspscriptfile>      运行脚本" );
            PrintCliLine( "命令行选项：" );
            PrintCliLine( "  -help              显示帮助" );
            PrintCliLine( "  -des <desfile>     按 *.des 文件设置变量" );
            PrintCliLine( "  -xddm <xddmfile>   按 *.xddm 文件设置变量" );
            PrintCliLine( "  -snap [N]          将所有窗口和标签页保存为 PNG 和 EPS 后退出。" );
            PrintCliLine( "                     指定 N 时仅保存 GUI_VSP_SCREEN 的第 N 个窗口。" );
            PrintCliLine( "                     在 -script 后使用时，保存脚本运行后的模型界面。" );
            PrintCliLine( "  -snapgeom <N>      同 -snap，仅保存 GUI_GEOM_SCREEN 中几何体窗口 N 的各页" );
            PrintCliLine( "  -snapdir <dir>     截图输出目录（默认当前目录）" );
            PrintCliLine( "  -snapscale <S>     截图尺寸相对于窗口大小的倍数（默认 1）" );
            PrintCliLine( "" );
            PrintCliLine( "-----------------------------------------------------------" );
            return 1;
        }

        i++;
    }

    // The folder is made once every argument has been read, and only for a dump.
    if ( dump.m_Dump && !dump.m_Dir.empty() )
    {
        std::error_code ec;
        std::filesystem::create_directories( dump.m_Dir, ec );
        if ( !std::filesystem::is_directory( dump.m_Dir, ec ) )
        {
            PrintCliLine( "无法创建目录 " + dump.m_Dir );
            ret = ESTATUS_GENERAL_ERROR;
            return 1;
        }
    }

    if ( vspFileFlag )
    {
        vPtr->SetVSP3FileName( vsp_filename );
        validFile = vPtr->ReadXMLFile( vsp_filename );

        if ( validFile != 0 && dump.m_Dump )
        {
            PrintCliLine( "无法读取 " + vsp_filename );
            ret = ESTATUS_INVALID_FILE_ERROR;
            return 1;
        }
    }

    if ( desModeFlag && vspFileFlag )
    {
        DesignVarMgr.ReadDesVarsDES( des_filename );
    }

    if ( xddmModeFlag && vspFileFlag )
    {
        DesignVarMgr.ReadDesVarsXDDM( xddm_filename );
    }

    if ( scriptModeFlag )
    {
        // Read Script File
        ret = vPtr->RunScript( script_filename );

        // A screen dump follows the script, whatever it returns: a script whose main is void returns
        // no value
        if ( dump.m_Dump )
        {
            ret = 0;
            return 0;
        }
        return scriptModeFlag;
    }
    return 0;
}
