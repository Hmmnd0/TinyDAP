# netlist + fixed positions -> board with every footprint; dumps geometry
import pcbnew,sys,re,json,xml.etree.ElementTree as E,os
exec(open("../kicad_gen2.py").read().split("def put(")[0].replace("sys.argv[1]","'/private/tmp/claude-501/s/343254667094/scratchpad/lay/out'"))
SRC="/Users/joe/GPT Projects/TinyDAP/hardware/rev-a/kicad/TinyDAP.pretty"
r_=E.parse("../net.xml").getroot(); comps={c.get("ref"):(c.findtext("value"),c.findtext("footprint")) for c in r_.findall("components/comp")}
pn={}; nets={}
for n in r_.findall("nets/net"):
    nm=n.get("name"); 
    if nm not in("GND","VBUS"): b.Add(pcbnew.NETINFO_ITEM(b,nm))
    for a in n.findall("node"): pn[a.get("ref"),a.get("pin")]=nm
J4R=0; V_=os.environ.get("VAR","90 22.05 0").split(); U1R=(float(V_[0]),); U2Y=float(V_[1]); U2R=float(V_[2])
FIX={"J1":(21.05,.1,90,0),"J3":(0,18.1,0,0),"SW1":(32.15,3.62,0,0),"SW2":(32.15,10,0,0),"SW3":(32.15,16.6,0,0),"SW4":(1.85,2.5,180,0),"SW5":(1.85,7.07,180,0),"SW6":(28.1,.3,90,1),
"U1":(20.3,22.9,*U1R,0),"U2":(27.95,U2Y,U2R,0),"U3":(27.7,12.1,0,0),"U4":(27.7,5.4,90,0),"L1":(27.7,9.05,0,0),"J4":(17,25.8,J4R,1),"J2":(9.75,3,0,0),"RT1":(8,14,0,1)}
def place(f,x,y,rot,back):
    f.SetPosition(P(x,y))
    if f.IsFlipped()!=bool(back): f.Flip(P(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot+(180 if back else 0))
pos=dict(FIX)
if len(sys.argv)>1:
    for l in open(sys.argv[1]):
        a=l.split()
        if a[0][0]=='@': pn['U1',a[0][1:]]=a[1]; continue
        pos[a[0]]=(float(a[1]),float(a[2]),float(a[3]),int(a[4]))
F={}
for ref,(val,fpid) in comps.items():
    lib,nm=fpid.split(":"); f=pcbnew.FootprintLoad(SRC if lib=="TinyDAP" else f"{LIB}/{lib}.pretty",nm); assert f,fpid
    f.SetFPID(pcbnew.LIB_ID(lib,nm)); f.SetReference(ref); f.SetValue(val); b.Add(f); F[ref]=f
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for p in f.Pads():
        k=(ref,p.GetNumber())
        if k in pn: p.SetNet(b.FindNet(pn[k]))
for ref,f in F.items(): place(f,*pos.get(ref,(0,0,0,0)))
u=F["J2"]; ys=sorted({round(p.GetPosition().y/1e6,3) for p in u.Pads() if p.GetNumber()=="SH"}); u.SetPosition(u.GetPosition()+VECTOR2I(0,mm(OY-1.3-ys[-1])))
def geo(f,ox,oy,s=1):
    out=[]
    for p in f.Pads():
        q=p.GetPosition(); bb=p.GetBoundingBox(); th=p.GetAttribute() in(pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH)
        if not(p.IsOnLayer(FC) or p.IsOnLayer(BC) or th): continue
        side=2 if th else (1 if p.IsOnLayer(BC) else 0)
        np=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
        out.append((p.GetNumber() or "-", "-" if np else (p.GetNetname() or "NC_%s_%s"%(f.GetReference(),p.GetNumber() or "x")),side,int(np),(bb.GetLeft()/1e6-ox),(oy-bb.GetBottom()/1e6),(bb.GetRight()/1e6-ox),(oy-bb.GetTop()/1e6)))
    return out
def crt(f,ox,oy):
    bb=f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd).BBox(); return bb.GetLeft()/1e6-ox,oy-bb.GetBottom()/1e6,bb.GetRight()/1e6-ox,oy-bb.GetTop()/1e6
with open("geom.txt","w") as o:
    for ref,f in sorted(F.items()):
        fixed=ref in FIX or len(sys.argv)>1
        if fixed: ox,oy=OX,OY
        else: q=f.GetPosition(); ox,oy=q.x/1e6,q.y/1e6
        c=crt(f,ox,oy); g_=geo(f,ox,oy)
        o.write("C %s %d %d %.4f %.4f %.4f %.4f %d\n"%(ref,fixed,int(f.IsFlipped()),*c,len(g_)))
        for g1 in g_: o.write("P %s %s %d %d %.4f %.4f %.4f %.4f\n"%g1)
os.makedirs("out",exist_ok=True); pcbnew.SaveBoard("out/tinydap-rev-a.kicad_pcb",b)
print(len(F),"parts")
