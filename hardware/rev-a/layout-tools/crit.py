import pcbnew,sys,math,collections
b=pcbnew.LoadBoard(sys.argv[1]); mm=lambda v:v/1e6
T=[t for t in b.GetTracks()]
def items(n): return [t for t in T if t.GetNetname()==n]+[p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n]
clk=["XTI","XTO","DAC_CLKOUT","DAC_SCLK","DAC_LRCK","DAC_SDIN","SD_CLK","SD_CLK_MCU","OLED_SCK","SW_L1","SW_L2","I2S_BCLK"]
def dist(a,c):
    best=9
    for l in(pcbnew.F_Cu,pcbnew.In2_Cu,pcbnew.In3_Cu,pcbnew.B_Cu):
        A=[x for x in items(a) if x.IsOnLayer(l)]; C=[x for x in items(c) if x.IsOnLayer(l) and not isinstance(x,pcbnew.PAD)]
        for x in A:
            s=x.GetEffectiveShape(l)
            for y in C:
                t=y.GetEffectiveShape(l)
                lo=0;hi=int(best*1e6)
                if not s.Collide(t,hi): continue
                while hi-lo>20000:
                    m=(lo+hi)//2
                    if s.Collide(t,m): hi=m
                    else: lo=m
                best=min(best,hi/1e6)
    return round(best,2)
for f in("FILT_P","FILT_N","HP_L","HP_R"): print(f,{c:dist(f,c) for c in clk if dist(f,c)<1.0})
L=collections.Counter()
for t in T:
    if t.Type()!=pcbnew.PCB_VIA_T: L[t.GetNetname()]+=mm(t.GetLength())
print({n:round(L[n],1) for n in "XTI XTO HP_L HP_R HPREF_L HPREF_R USB_DP USB_DM SW_L1 SW_L2 VBUS SYS 1V8 FILT_P FILT_N VA_N FLYP_VA FLYN_VA VCP_P VCP_N FLYP_VCP FLYN_VCP FLYC_VCP DAC_SCLK SD_CLK".split()})
w=collections.defaultdict(set)
for t in T:
    if t.Type()!=pcbnew.PCB_VIA_T: w[t.GetNetname()].add(mm(t.GetWidth()))
print({n:sorted(w[n]) for n in("VBUS","SYS","VBAT","1V8","SD_3V3","HP_L","HP_R","SW_L1","SW_L2")})
