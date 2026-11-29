// Exercise both real Windows STL writer entry points with UTF-8 directories/names.
int main()
{
    ClearVSPModel();
    string first = AddGeom("POD", "");
    string second = AddGeom("POD", "");
    SetGeomName(first, "First");
    SetGeomName(second, "Second");
    SetParmVal(second, "X_Rel_Location", "XForm", 4.0);
    Update();
    SetParmVal(GetVehicleID(), "MultiSolid", "STLSettings", 0.0);
    if (GetParmVal(GetVehicleID(), "MultiSolid", "STLSettings") != 0.0) return 1;
    string mesh = ExportFile("目录 100%/普通 中文.stl", SET_ALL, EXPORT_STL);
    if (mesh.length() > 0) DeleteGeom(mesh);
    Print("NATIVE_356_STANDARD_STL_PASS");
    SetParmVal(GetVehicleID(), "MultiSolid", "STLSettings", 1.0);
    if (GetParmVal(GetVehicleID(), "MultiSolid", "STLSettings") != 1.0) return 1;
    mesh = ExportFile("目录 100%/多实体 中文.stl", SET_ALL, EXPORT_STL);
    if (mesh.length() > 0) DeleteGeom(mesh);
    if (GetNumTotalErrors() > 0) return 1;
    Print("NATIVE_356_MULTISOLID_STL_PASS");
    return 0;
}
