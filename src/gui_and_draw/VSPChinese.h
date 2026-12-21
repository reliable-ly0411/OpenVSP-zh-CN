#ifndef VSP_CHINESE_H
#define VSP_CHINESE_H

#include <string>

// 仅用于界面自有标签。传给 FLTK 时用 copy_label 保存返回的临时字符串。
std::string VSPTranslate( const std::string &text );
std::string VSPTranslate( const char *text );
std::string VSPTranslateViewLabel( const std::string &label );
std::string VSPTranslateMenuPath( const std::string &path );
std::string VSPTranslateBrowserHeader( const std::string &header );

// 严格匹配固定原因和完整进度行，不处理路径或自由文本。
std::string VSPTranslateSplitStitchReason( const std::string &reason );

// 仅处理相应窗口的固定状态消息，重叠提示由调用方核实错误码。
std::string VSPTranslateGeometrySetOverlapWarning( const std::string &message );
std::string VSPTranslateFeaConsoleLog( const std::string &text );
std::string VSPTranslateCfdMeshConsoleLog( const std::string &text );
std::string VSPTranslateTrimmedSurfaceLog( const std::string &text );

// 仅传入内置数据类型名，未知类型保留原文。
std::string VSPTranslateResultType( const std::string &type );

// 仅用于窗口中的报告副本，保留原始表头、数据和换行。
std::string VSPTranslateCompGeomReport( const std::string &report );
std::string VSPTranslatePlanarSliceReport( const std::string &report );

// 仅翻译内置结果的字段说明，保留字段名和数值。
std::string VSPTranslateSliceDescription( const std::string &field, const std::string &doc );
std::string VSPTranslateCompGeomDescription( const std::string &field, const std::string &doc );

// 消息按整句匹配。名称、路径和筛选条件由调用者作为原始值单独传入。
std::string VSPTranslateMessage( const std::string &text );
std::string VSPTranslateLabelAndValue( const std::string &label, const std::string &value );

#endif
