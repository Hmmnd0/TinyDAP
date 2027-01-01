import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.FromMM
for r in("U3","U4","L1"):
    c=b.FindFootprintByReference(r).GetCourtyard(pcbnew.F_CrtYd).BBox(); print(r,c.GetTop()/1e6,c.GetBottom()/1e6)
L=b.FindFootprintByReference("L1"); u3=b.FindFootprintByReference("U3").GetCourtyard(pcbnew.F_CrtYd).BBox().GetBottom(); u4=b.FindFootprintByReference("U4").GetCourtyard(pcbnew.F_CrtYd).BBox().GetTop()
c=L.GetCourtyard(pcbnew.F_CrtYd).BBox(); dy=(u3+u4)//2-(c.GetTop()+c.GetBottom())//2; print("L1 gap total",(u4-u3-(c.GetBottom()-c.GetTop()))/1e6,"move",dy/1e6)
L.Move(pcbnew.VECTOR2I(0,dy))
for t in list(b.GetTracks()):
    if t.Type()==pcbnew.PCB_VIA_T: continue
    p=t.GetStart(),t.GetEnd(); near=lambda x,y:any(abs(q.x/1e6-x)<.02 and abs(q.y/1e6-y)<.02 for q in p)
    if t.GetNetname()=="SW_L2" and near(129.4,124.7): t.SetWidth(mm(.2)); print("narrowed",t.GetLength()/1e6)
    if t.GetNetname()=="SYS" and t.GetLength()<mm(.11) and near(131.8,110.3): b.Delete(t); print("removed stub")
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2],b)
