int main() {
 ClearVSPModel(); ReadVSPFile("界面保存 中文100%.vsp3"); Update();
 array<string>@ ids=FindGeoms(); int failures=0; bool fus=false; bool wing=false;
 if(ids.length()!=2) failures++;
 for(uint i=0;i<ids.length();i++) {
  string n=GetGeomName(ids[i]);
  if(n=="用户模型_7") { fus=true; if(abs(GetParmVal(GetParm(ids[i],"Length","Design"))-12.5)>1e-8) failures++; }
  else if(n=="Wing") wing=true;
  else failures++;
 }
 if(!fus || !wing || GetNumTotalErrors()>0) failures++;
 if(failures>0) { Print("GUI_SAVED_FILE_READBACK_FAIL"); return 1; }
 Print("GUI_SAVED_FILE_READBACK_PASS: 2 names preserved, Length=12.5"); return 0;
}
