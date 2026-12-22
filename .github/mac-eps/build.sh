#!/bin/sh
set -eu
# 参数依次是 #62 源码根和原生构建所用的 fltk-config 绝对路径。输出仅在当前隔离目录。
gui="$1/src/gui_and_draw"
cfg="$2"
"$cfg" --version
"${CXX:-c++}" -std=c++17 $("$cfg" --cxxflags) -I"$gui" labels.cpp "$gui/VSPChinese.cpp" $("$cfg" --ldstaticflags) -o labels
