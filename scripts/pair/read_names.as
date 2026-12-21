// 两个原包只读同一份模型，实际名称和重复项均交给同一检查程序比较。
void main()
{
    ClearVSPModel();
    ReadVSPFile("names.vsp3");
    array<string>@ ids = FindGeoms();
    for (uint i = 0; i < ids.length(); ++i)
        Print("@@NAME|" + GetGeomName(ids[i]) + "|END");
    if (GetNumTotalErrors() == 0)
        Print("@@DONE");
}
