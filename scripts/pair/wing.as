// 仅供同一 Windows 作业中的两份原包使用。两条路径由同一组字节预置。
bool showWing(const string &in stage)
{
    array<string>@ ids = FindGeoms();
    Print("@@COUNT|" + stage + "|" + ids.length());
    for (uint i = 0; i < ids.length(); ++i)
        Print("@@NAME|" + stage + "|" + GetGeomName(ids[i]) + "|END");
    return ids.length() == 1 && GetGeomName(ids[0]) == "WingGeom";
}

void main()
{
    Print("@@VERSION|" + GetVSPVersion());
    if (GetVSPVersion() != "OpenVSP 3.56.0") return;

    ClearVSPModel();
    ReadVSPFile("TR1208.vsp3");
    if (!showWing("open")) return;

    // 两侧分别保存到最初为空的新位置，避免旧输出被误当作成功。
    WriteVSPFile("copy.vsp3", SET_ALL);
    ClearVSPModel();
    ReadVSPFile("copy.vsp3");
    bool reopened = showWing("reopen");

    // 单独打开同字节机翼，避免把另存后内容的差异归到路径上。
    ClearVSPModel();
    ReadVSPFile("中文 100% & 文件/机翼 & TR1208 100%.vsp3");
    bool special = showWing("special");
    if (reopened && special) Print("@@DONE");
}
