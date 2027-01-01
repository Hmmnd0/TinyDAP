import xml.etree.ElementTree as E,pcbnew,sys
r=E.parse("/private/tmp/claude-501/s/343254667094/scratchpad/net.xml").getroot(); sch={}
for n in r.findall("nets/net"):
    for a in n.findall("node"): sch[a.get("ref"),a.get("pin")]=n.get("name").lstrip("/")
comps={c.get("ref"):(c.findtext("value"),c.findtext("footprint")) for c in r.findall("components/comp")}
b=pcbnew.LoadBoard(sys.argv[1]); bad=0; seen=set(); pcb={}
for f in b.GetFootprints():
    pcb[f.GetReference()]=f
    for p in f.Pads():
        k=(f.GetReference(),p.GetNumber())
        if not k[1]: continue
        seen.add(k); a=sch.get(k,""); q=p.GetNetname().lstrip("/")
        if a!=q and not(a.startswith("unconnected") and not q): bad+=1; print("DIFF",k,a,q)
print("parts",len(comps),len(pcb),"same refs",set(comps)==set(pcb),"pins checked",len(seen),"schematic pins missing on board",[k for k in sch if k not in seen],"differences",bad)
print("values differ",[r for r in comps if r in pcb and comps[r][0]!=pcb[r].GetValue()],"footprints differ",[r for r in comps if r in pcb and comps[r][1].split(":")[1]!=str(pcb[r].GetFPID().GetLibItemName())])
