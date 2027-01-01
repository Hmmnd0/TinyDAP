# usage: finish.py posfile routes epvias outdir  (VAR env)
import sys,os
pos_,routes,ev,OUTD=sys.argv[1:5]; sys.argv=["build.py",pos_]
src=open("/private/tmp/claude-501/s/343254667094/scratchpad/lay/wb/build12.py").read().replace('open("geom.txt","w")','open("/dev/null","w")').replace('pcbnew.SaveBoard("out/tinydap-rev-a.kicad_pcb",b)','')
exec(src)
b.SetCopperLayerCount(6)
for l,n in((pcbnew.In1_Cu,"GND1.Cu"),(pcbnew.In2_Cu,"SIG.Cu"),(pcbnew.In3_Cu,"PWR.Cu"),(pcbnew.In4_Cu,"GND2.Cu")): b.SetLayerName(l,n)
LY={0:FC,1:pcbnew.In2_Cu,2:pcbnew.In3_Cu,3:BC}; nv=nt=0
def via(x,y,net):
    global nv
    v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(mm(.2)); v.SetWidth(mm(.45)); v.SetNet(b.FindNet(net)); b.Add(v); nv+=1
seen=set()
for l in open(routes):
    a=l.split()
    if a[0]=="V":
        k=(a[1],a[2],a[3])
        if k in seen: continue
        seen.add(k); via(float(a[2]),float(a[3]),a[1])
    else:
        t=pcbnew.PCB_TRACK(b); t.SetNet(b.FindNet(a[1])); t.SetLayer(LY[int(a[2])]); t.SetWidth(mm(float(a[3]))); t.SetStart(P(float(a[4]),float(a[5]))); t.SetEnd(P(float(a[6]),float(a[7]))); b.Add(t); nt+=1
for l in open(ev):
    x,y=map(float,l.split()); via(x,y,"GND")
OUTL=[(1.85,.3),(BW-.3,.3),(BW-.3,BH-.3),(.3,BH-.3),(.3,9.65),(1.85,9.65)]
def zone(layer,net,name,thermal,pr=0,pts=OUTL):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetZoneName(name); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(P(x,y))
    z.SetNet(b.FindNet(net)); z.SetMinThickness(mm(.12)); z.SetLocalClearance(mm(.12)); z.SetAssignedPriority(pr)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL); z.SetThermalReliefGap(mm(.15)); z.SetThermalReliefSpokeWidth(mm(.15)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
zone(pcbnew.In1_Cu,"GND","Ground plane",False); zone(pcbnew.In3_Cu,"3V3","3.3 V plane",False); zone(pcbnew.In4_Cu,"GND","Ground plane 2",False); zone(pcbnew.In2_Cu,"GND","Ground fill inner",False)
zone(FC,"GND","Ground fill top",True); zone(BC,"GND","Ground fill back",True)
txt=pcbnew.PCB_TEXT(b); txt.SetText("Draft layout, not reviewed, not for manufacture"); txt.SetPosition(P(16,-6)); txt.SetLayer(pcbnew.Cmts_User); txt.SetTextSize(VECTOR2I(mm(1),mm(1))); txt.SetTextThickness(mm(.15)); b.Add(txt)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
os.makedirs(OUTD,exist_ok=True); pcbnew.SaveBoard(OUTD+"/tinydap-rev-a.kicad_pcb",b)
print("tracks",nt,"vias",nv)
