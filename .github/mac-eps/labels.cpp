// 单独的 FLTK 标签试样，不打开产品或显示窗口，不写模型。每组为同一组控件。
#include <FL/Fl.H>
#include <FL/Fl_Box.H>
#include <FL/Fl_Button.H>
#include <FL/Fl_Image_Surface.H>
#include <FL/Fl_PostScript.H>
#include <FL/platform.H>
#include <cstdio>
#include "VSPChinese.h"

int main()
{
    fl_open_display();
    Fl::scheme( "GTK+" );
    // 沿用机翼截图的默认密度，每个逻辑点对应一个像素，只影响本次独立进程。
    Fl_Image_Surface density( 100, 100, 1 );
    Fl_RGB_Image* probe = density.image();
    if ( !probe ) return 1;
    Fl::screen_scale( 0, Fl::screen_scale( 0 ) * 100.0f / probe->data_w() );
    delete probe;
    struct Style { const char* name; Fl_Font font; int button; int divider; };
    const Style styles[] = {
        { "#62 Helvetica", FL_HELVETICA, 12, 14 },
        { "Times 12", FL_TIMES, 12, 12 },
        { "Times 13", FL_TIMES, 13, 13 },
        { "Times 11", FL_TIMES, 11, 11 },
        { "Times 14 / 12", FL_TIMES, 14, 12 },
        { "Screen 12", FL_SCREEN, 12, 12 },
        { "Screen 13", FL_SCREEN, 13, 13 }
    };
    // 以 #62 ARM64 画面中的按钮和分组高度做近似，字号以点计。
    const int width = 450, button = 74, bar = 13, row = 16, block = 2 * row + 3 * bar + 6;
    const int height = block * ( sizeof( styles ) / sizeof( styles[0] ) );
    Fl_Group sheet( 0, 0, width, height );
    sheet.box( FL_FLAT_BOX );
    int y = 0;
    for ( const Style &s : styles )
    {
        new Fl_Box( 0, y, width, row, s.name );
        y += row;
        // 三种标题共用原来的宽度和背景，检查黑白字是否都能留出内笔画。
        for ( const char* key : { "Specified Mass Properties", "Volume-Based Mass Properties", "OML-Based Mass Properties" } )
        {
            Fl_Box* title = new Fl_Box( 0, y, width, bar );
            title->box( FL_BORDER_BOX );
            title->color( (Fl_Color)12 );
            title->labelcolor( FL_BACKGROUND2_COLOR );
            title->labelfont( s.font );
            title->labelsize( s.divider );
            title->copy_label( VSPTranslate( key ).c_str() );
            y += bar;
        }
        int x = 0;
        for ( const char* key : { "Mass/Area", "Mass ", "Num_U", "Num_W", "X CG", "Ixx" } )
        {
            Fl_Button* b = new Fl_Button( x, y, button, row );
            b->copy_label( VSPTranslate( key ).c_str() );
            b->box( FL_THIN_UP_BOX );
            b->labelfont( s.font );
            b->labelsize( s.button );
            if ( x == 2 * button ) b->deactivate();
            x += button;
        }
        y += row + 6;
    }
    sheet.end();
    Fl_Image_Surface image( width, height, 1 );
    image.draw( &sheet );
    Fl_RGB_Image* rgb = image.image();
    if ( !rgb ) return 1;
    std::printf( "Control image %d x %d, EPS %d x %d\n", rgb->data_w(), rgb->data_h(), width, height );
    delete rgb;
    FILE* file = std::fopen( "labels.eps", "wb" );
    if ( !file ) return 1;
    Fl_EPS_File_Surface eps( width, height, file );
    eps.draw( &sheet );
    return eps.close();
}
