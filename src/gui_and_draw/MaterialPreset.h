#pragma once

#include <string>
#include <vector>

class Choice;

// 材质名参与选择回读。只替换菜单显示，用户材质始终保留原名。
std::string VSPTranslateMaterialPreset( const std::string &name, bool user_material );
void LocalizeMaterialChoices( Choice &choice, const std::vector<std::string> &names );
