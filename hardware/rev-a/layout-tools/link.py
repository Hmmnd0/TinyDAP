import pcbnew,sys,xml.etree.ElementTree as E
b=pcbnew.LoadBoard(sys.argv[1]); r=E.parse("/private/tmp/claude-501/s/343254667094/scratchpad/net.xml").getroot()
for c in r.findall("components/comp"):
    f=b.FindFootprintByReference(c.get("ref")); f.SetPath(pcbnew.KIID_PATH(c.find("sheetpath").get("tstamps")+c.findtext("tstamps").split()[0]))
    f.SetSheetname(c.find("sheetpath").get("names")); 
    for x in c.findall("fields/field"):
        if x.get("name") not in("Footprint","Datasheet","Description") and x.text:
            f.SetField(x.get("name"),x.text); f.GetField(x.get("name")).SetVisible(False)
    if c.get("ref")[:2] in("TP","NT"): f.SetExcludedFromBOM(True)
for n in b.GetNetInfo().NetsByName().values():
    if "unconnected" in n.GetNetname() and "/" in n.GetNetname(): n.SetNetname(n.GetNetname().replace("/","{slash}"))
pcbnew.SaveBoard(sys.argv[2],b)
