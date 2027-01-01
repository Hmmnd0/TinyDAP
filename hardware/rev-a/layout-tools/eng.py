import pcbnew,sys,math,collections
for o in sys.argv[1:]:
    b=pcbnew.LoadBoard(o+"/tinydap-rev-a.kicad_pcb"); L=collections.Counter(); V=collections.Counter(); W=collections.defaultdict(set)
    for t in b.GetTracks():
        n=t.GetNetname()
        if t.Type()==pcbnew.PCB_VIA_T: V[n]+=1
        else: L[n]+=t.GetLength()/1e6; W[n].add(t.GetWidth()/1e6)
    print("==",o)
    for n in "XTI XTO HP_L HP_R HPREF_L HPREF_R USB_DP USB_DM SD_CLK SD_CLK_MCU SW_L1 SW_L2 VBUS SYS VBAT 1V8 FILT_P FILT_N VA_N FLYP_VA FLYN_VA VCP_P VCP_N FLYP_VCP FLYN_VCP FLYC_VCP DAC_SCLK".split(): print("%s %.1fmm v%d %s"%(n,L[n],V[n],sorted(W[n])),end=" | ")
    print()
    pads=collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads(): pads[p.GetNetname()].append((f.GetReference(),p.GetNumber(),p.GetPosition()))
    for u,nets in(("U2",["1V8","FILT_P","FILT_N","VA_N","VCP_P","VCP_N","FLYP_VA","FLYP_VCP","XTI","3V3"]),("U4",["SYS","3V3"]),("U3",["VBUS","SYS","VBAT"]),("U1",["3V3"])):
        for n in nets:
            for r,pn,p in pads[n]:
                if r!=u: continue
                c=sorted((math.hypot(q.x-p.x,q.y-p.y)/1e6,rr) for rr,_,q in pads[n] if rr[0] in "CY")[:2]
                print("%s.%s %s %s"%(u,pn,n,["%s %.1f"%(r2,d) for d,r2 in c]),end="; ")
    print()
