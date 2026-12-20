#ifndef VSP_CHINESE_H
#define VSP_CHINESE_H

#include <string>

// 仅用于界面自有标签。传给 FLTK 时用 copy_label 保存返回的临时字符串。
std::string VSPTranslate( const std::string &text );
std::string VSPTranslate( const char *text );
std::string VSPTranslateViewLabel( const std::string &label );
std::string VSPTranslateMenuPath( const std::string &path );
std::string VSPTranslateBrowserHeader( const std::string &header );

// 消息按整句匹配。名称、路径和筛选条件由调用者作为原始值单独传入。
std::string VSPTranslateSliceDescription( const std::string &field, const std::string &doc );
std::string VSPTranslateMessage( const std::string &text );
std::string VSPTranslateLabelAndValue( const std::string &label, const std::string &value );

#endif
