import pcbnew, os, sys
from pcbnew import VECTOR2I, FromMM as mm
LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OUT=sys.argv[1]; PRETTY=OUT+"/TinyDAP.pretty"; os.makedirs(PRETTY,exist_ok=True)
FC,BC=pcbnew.F_Cu,pcbnew.B_Cu
def V(x,y): return VECTOR2I(mm(x),mm(-y))
def rect(fp,x0,y0,x1,y1,layer,w=0.1):
    s=pcbnew.PCB_SHAPE(fp,pcbnew.SHAPE_T_RECT); s.SetStart(V(x0,y0)); s.SetEnd(V(x1,y1)); s.SetLayer(layer); s.SetWidth(mm(w)); fp.Add(s)
def smd(fp,n,x,y,w,h,back=False):
    p=pcbnew.PAD(fp); p.SetNumber(str(n)); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetSize(VECTOR2I(mm(w),mm(h))); p.SetPosition(V(x,y))
    p.SetLayerSet(pcbnew.PAD.SMDMask()); fp.Add(p)
def hole(fp,x,y,d,n="",pad=None):
    p=pcbnew.PAD(fp); p.SetNumber(n); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE); p.SetDrillSize(VECTOR2I(mm(d),mm(d)))
    p.SetSize(VECTOR2I(mm(pad or d),mm(pad or d))); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH if pad else pcbnew.PAD_ATTRIB_NPTH)
    p.SetLayerSet(pcbnew.PAD.PTHMask() if pad else pcbnew.PAD.UnplatedHoleMask()); p.SetPosition(V(x,y)); fp.Add(p)
def new(name,descr,box):
    fp=pcbnew.FOOTPRINT(None); fp.SetFPID(pcbnew.LIB_ID("TinyDAP",name)); fp.SetLibDescription(descr); fp.SetAttributes(pcbnew.FP_SMD)
    x0,y0,x1,y1=box; rect(fp,x0,y0,x1,y1,pcbnew.F_Fab); return fp
def court(fp,x0,y0,x1,y1): rect(fp,x0,y0,x1,y1,pcbnew.F_CrtYd,0.05)
def poly(fp,pts):
    for a,b2 in zip(pts,pts[1:]+pts[:1]):
        s=pcbnew.PCB_SHAPE(fp,pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*b2)); s.SetLayer(pcbnew.F_CrtYd); s.SetWidth(mm(.05)); fp.Add(s)
C={}
# Jack: maker's layout; pads trimmed at the board edge. Origin = connector edge, on the axis
f=new("SJ-43516-SMT","Same Sky SJ-43516-SMT-TR. From the datasheet layout, pads trimmed to 2.6 mm (pad 1 to 1.15 x 2.25 mm) to clear the board edge",(0,-3.8,15.5,3))
for n,x,y,w,h in [("6",2.5,3.3,2,2.6),("3",5.3,3.3,2,2.6),("1",1.025,-3.125,1.15,2.25),("4",3.5,-3.3,2,2.6),("2",13,-3.3,2,2.6),("5",17,0.8,3,2)]: smd(f,n,x,y,w,h)
hole(f,4.5,0,1.9); hole(f,11.5,0,1.9); poly(f,[(-1.6,-4.7),(15.7,-4.7),(15.7,-.3),(18.52,-.3),(18.52,1.9),(15.7,1.9),(15.7,4.7),(-1.6,4.7)]); C["jack"]=f
# microSD, already turned so the card enters from -X
f=new("MEM2075-00-140-01-A","GCT MEM2075-00-140-01-A, from the maker's recommended layout",(0,-7.525,14.75,7.525))
for i in range(8): smd(f,i+1,15.4,-(2.105-1.1*i),1.4,0.62)
smd(f,"CD",15.4,6.695,1.4,0.62)
for v in (4.4,13.4):
    for u in (-8.075,8.075): smd(f,"SH",v,u,2.4,1.1)
hole(f,3.98,-2.915,0.95); hole(f,3.98,3.885,0.95); court(f,-0.1,-8.7,16.2,8.7); C["sd"]=f
# Side switch, pressed from +X. Origin = body front, on the axis
f=new("SWT0005","GCT SWT0005-015516SSA, from the maker's layout; shell pads trimmed at the board edge",(-1.95,-1.975,0,1.975))
for s,n in ((-1,"1"),(1,"2")):
    smd(f,n,-1.9,s*1.325,1.1,0.7); hole(f,-0.55,s*1.85,0.55,"SH",0.9); smd(f,"SH",-0.465,s*1.725,1.03,1.15)
smd(f,"SH",-1.85,0,0.6,1.4); court(f,-2.5,-2.28,0.05,2.28); C["sw"]=f
# ESP32-S3-PICO-1 LGA56
f=new("ESP32-S3-PICO-1","Espressif LGA-56 7x7 mm, 0.4 mm pitch, 4x4 mm ground pad. Pads from the package outline: CHECK against Espressif's land pattern",(-3.5,-3.5,3.5,3.5))
for i in range(14):
    a=2.6-0.4*i
    smd(f,1+i,-3.24,a,0.4,0.2); smd(f,15+i,-a,-3.24,0.2,0.4); smd(f,29+i,3.24,-a,0.4,0.2); smd(f,43+i,a,3.24,0.2,0.4)
smd(f,57,0,0,4,4); court(f,-3.75,-3.75,3.75,3.75); C["mcu"]=f
# OLED tail, 30 pads at 0.7 mm
f=new("WEO012864D_HotBar","Winstar WEO012864DWPP3N00006 soldered tail, 30 contacts at 0.7 mm. Confirm pin 1 end when the fold is fixed",(-11,-1,11,1))
for i in range(30): smd(f,i+1,-10.15+0.7*i,0,0.4,2)
court(f,-11.1,-1.2,11.1,1.2); C["tail"]=f
f=new("LPS3015","Coilcraft LPS3015-152MRC, 2.95 mm square. Pads are a PLACEHOLDER: copy Coilcraft's land pattern",(-1.475,-1.475,1.475,1.475))
smd(f,1,-1.05,0,0.85,2.6); smd(f,2,1.05,0,0.85,2.6); court(f,-1.6,-1.6,1.6,1.6); C["ind"]=f
def ph(name,w,h):
    f=new(name,"Space reserved. Part not chosen yet, so it has no pads",(-w/2,-h/2,w/2,h/2)); court(f,-w/2-.1,-h/2-.1,w/2+.1,h/2+.1); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES); return f
C["ldo"]=ph("RESERVED_1V8_regulator",1.6,1.6); C["ls"]=ph("RESERVED_level_shifter",2.5,2.0)
IO=pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)
for k,f in C.items():
    pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP).FootprintSave(PRETTY,f)
B=OUT+"/tinydap-rev-a.kicad_pcb"
b=pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(4); b.GetDesignSettings().SetBoardThickness(mm(0.8))
b.SetLayerName(pcbnew.In1_Cu,"GND.Cu"); b.SetLayerName(pcbnew.In2_Cu,"PWR.Cu")
gnd=pcbnew.NETINFO_ITEM(b,"GND"); b.Add(gnd); vbus=pcbnew.NETINFO_ITEM(b,"VBUS"); b.Add(vbus)
OX,OY=100,130  # sheet place of the board's lower left corner
def P(x,y): return VECTOR2I(mm(OX+x),mm(OY-y))
r=1.4; BW,BH=32.45,27.0; NX,NY=1.55,9.35
def line(x0,y0,x1,y1):
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(x0,y0)); s.SetEnd(P(x1,y1)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
def arc(cx,cy,sx,sy,ex,ey):
    k=.70710678; mx=cx+r*k*(1 if (sx+ex)/2>cx else -1); my=cy+r*k*(1 if (sy+ey)/2>cy else -1)
    s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_ARC); s.SetArcGeometry(P(sx,sy),P(mx,my),P(ex,ey)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
line(NX,0,BW-r,0);line(BW,r,BW,BH-r);line(BW-r,BH,r,BH);line(0,BH-r,0,NY);line(0,NY,NX,NY);line(NX,NY,NX,0)
arc(BW-r,r,BW-r,0,BW,r);arc(BW-r,BH-r,BW,BH-r,BW-r,BH);arc(r,BH-r,r,BH,0,BH-r)
def put(f,ref,val,x,y,rot=0,back=False):
    if str(f.GetFPID().GetLibNickname())=='TinyDAP': f=IO.FootprintLoad(PRETTY,str(f.GetFPID().GetLibItemName())); f.SetFPID(pcbnew.LIB_ID('TinyDAP',str(f.GetFPID().GetLibItemName())))
    f.SetReference(ref); f.SetValue(val); b.Add(f); f.SetPosition(P(x,y))
    if back: f.Flip(P(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    if rot: f.SetOrientationDegrees(rot)
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for p in f.Pads():
        if p.GetNumber() in ("SH","57") or (ref=="J2" and p.GetNumber() in ("SH","S1","A1","A12","B1","B12")): p.SetNet(gnd)
        if ref=='J2' and p.GetNumber() in ('A4','A9','B4','B9'): p.SetNet(vbus)
    return f
L=lambda lib,n: pcbnew.FootprintLoad(f"{LIB}/{lib}.pretty",n)
put(C["jack"],"J1","SJ-43516-SMT-TR",21.05,0.1,90)
u=put(L("Connector_USB","USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal"),"J2","USB4105-GF-A-060",9.75,3)
ys=sorted({round(p.GetPosition().y/1e6,3) for p in u.Pads() if p.GetNumber()=="SH"})
u.SetPosition(u.GetPosition()+VECTOR2I(0,mm(OY-1.3-ys[-1])))
put(C["sd"],"J3","MEM2075-00-140-01-A",0,18.1)
for ref,n,x,y,rot in [("SW1","PREV",32.15,3.4,0),("SW2","PLAY",32.15,10,0),("SW3","NEXT",32.15,16.6,0),("SW4","VOL-",1.85,2.5,180),("SW5","VOL+",1.85,7.07,180)]: put(C["sw"],ref,n,x,y,rot)
put(C["mcu"],"U1","ESP32-S3-PICO-1-N8R8",20.0,22.9)
put(L("Package_DFN_QFN","QFN-40-1EP_5x5mm_P0.4mm_EP3.6x3.6mm"),"U2","CS43131-CNZ",26.87,22.9)
put(L("Package_DFN_QFN","Texas_DLH0010A_WSON-10-1EP_2.2x2mm_P0.4mm_EP0.9x1.5mm"),"U3","BQ25185DLHR",27.7,12.1)
put(L("Package_SON","WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm"),"U4","TPS63031DSKR",27.7,5.4,90)
put(C["ldo"],"U5","1.8V LDO (TBD)",27.7,16.9); put(C["ls"],"U6","Level shifter (TBD)",27.7,14.8)
put(C["ind"],"L1","LPS3015-152MRC",27.7,8.95)
put(L("RF_Antenna","Johanson_2450AT18x100"),"AE1","Chip antenna (TBD)",31.34,23.4,90)
put(C["tail"],"J4","WEO012864D tail",17,25.8,0,True)
def zone(layers,pts,name,keep=False):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET()
    for l in layers: ls.AddLayer(l)
    z.SetLayerSet(ls); z.SetZoneName(name); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(P(x,y))
    if keep:
        z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else: z.SetNet(gnd); z.SetMinThickness(mm(.15)); z.SetLocalClearance(mm(.15)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    b.Add(z)
zone([FC,pcbnew.In1_Cu,pcbnew.In2_Cu,BC],[(30.35,20),(BW,20),(BW,BH),(30.35,BH)],"Antenna: no copper",True)
zone([pcbnew.In1_Cu],[(NX+.3,.3),(BW-.3,.3),(BW-.3,BH-.3),(.3,BH-.3),(.3,NY+.3),(NX+.3,NY+.3)],"Ground plane")
def txt(s,x,y,layer,h=1.0):
    t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x,y)); t.SetLayer(layer); t.SetTextSize(VECTOR2I(mm(h),mm(h))); t.SetTextThickness(mm(h*.15)); b.Add(t)
    if layer in (pcbnew.B_SilkS,): t.SetMirrored(True)
txt("TinyDAP Rev A\nPLACEMENT STUDY",16,16,pcbnew.B_SilkS,1.2)
txt("Placement study, not for manufacture: no schematic, no routing, some parts not chosen",16,-6,pcbnew.Cmts_User,1)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B,b)
open(OUT+"/fp-lib-table","w").write('(fp_lib_table\n  (version 7)\n  (lib (name "TinyDAP")(type "KiCad")(uri "${KIPRJMOD}/TinyDAP.pretty")(options "")(descr "TinyDAP Rev A footprints"))\n)\n')
