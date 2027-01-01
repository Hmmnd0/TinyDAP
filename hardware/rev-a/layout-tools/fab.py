"""Writes fab/: parts list and placement file for JLCPCB. Run from hardware/rev-a."""
import csv, sys, collections
pos = list(csv.DictReader(open(sys.argv[1])))
# value (or MPN) -> JLCPCB part number, exact part, unit price for 1, stock. Read from jlcpcb.com on 2027-01-01.
L = {
"1uF 25V X5R":("C15849","CL10A105KB8NNNC (50V)",.0087,11934682), "10uF 10V X5R":("C19702","CL10A106KP8NNNC",.0131,8297394),
"10uF 6.3V X5R":("C19702","CL10A106KP8NNNC (10V)",.0131,8297394), "1uF 10V X5R":("C52923","CL05A105KA5NQNC (25V)",.0039,12944025),
"1uF":("C52923","CL05A105KA5NQNC (25V)",.0039,12944025), "1uF 10V X7R":("C47325373","TCC0402X7R105K100AT",.0046,417131),
"100nF":("C1525","CL05B104KO5NNNC (16V X7R)",.0021,38287355), "100nF X7R":("C1525","CL05B104KO5NNNC (16V X7R)",.0021,38287355),
"4.7uF 6.3V X5R":("C19666","CL10A475KO8NNNC (16V)",.0114,3743087), "4.7uF 10V X5R":("C19666","CL10A475KO8NNNC (16V)",.0114,3743087),
"22uF 6.3V X5R":("C59461","CL10A226MQ8NRNC",.0139,3396037), "2.2uF X5R":("C326606","CC0402KRX5R6BB225 (10V)",.0162,187156),
"2.2uF 10V X5R":("C326606","CC0402KRX5R6BB225",.0162,187156), "15uF 6.3V X5R":("C445715","C1608X5R0J156MT000E",.0923,8328),
"2.2uF 16V X5R":("C23630","CL10A225KO8NNNC",.0062,2155629), "12pF C0G":("C1547","0402CG120J500NT",.0019,2101165),
"100pF":("C1546","0402CG101J500NT",.0015,3710704),
"10k":("C25744","0402WGF1002TCE",.0008,33482920), "5.1k 1%":("C25905","0402WGF5101TCE",.0008,7959945), "1.5k 1%":("C25867","0402WGF1501TCE",.0018,1796792),
"18k 1%":("C25762","0402WGF1802TCE",.0011,545151), "1M 1%":("C26083","0402WGF1004TCE",.0010,3995047), "100k":("C25741","0402WGF1003TCE",.0010,13719955),
"200k":("C25764","0402WGF2003TCE",.0013,2233951), "4.7k":("C25900","0402WGF4701TCE",.0010,12439588), "33R":("C25105","0402WGF330JTCE",.0009,6911485),
"150k 1%":("C25755","0402WGF1503TCE",.0012,478014), "22R":("C25092","0402WGF220JTCE",.0010,6496269),
"10k B25/85=3435K":("C77131","NCP15XH103F03RC",.0166,1453980),
"USBLC6-2P6":("C15999","USBLC6-2P6 (ST)",.2842,34519), "PESD5V0S1BL":("C84374","PESD5V0S1BL,315",.0364,101274),
"SJ-43516-SMT-TR":("C4992780","SJ-43516-SMT-TR",1.9739,489), "USB4105-GF-A-060":("C3025063","USB4105-GF-A-060",1.4661,1440),
"MEM2075-00-140-01-A":("C3029735","MEM2075-00-140-01-A",2.7487,328), "1.5uH":("C17382749","LPS3015-152MRC",1.6889,1087),
"ESP32-S3-PICO-1-N8R8":("C7545129","ESP32-S3-PICO-1-N8R8",7.5154,446), "CS43131-CNZ":("C965907","CS43131-CNZR",5.5907,110),
"BQ25185DLHR":("C19725033","BQ25185DLHR",1.6872,11649), "TPS63031DSKR":("C15516","TPS63031DSKR",.9911,13620),
"TPS7A2018PDQNR":("C2878130","TPS7A2018PDQNR",.1402,6), "SN74AXC4T774RSVR":("C1849454","SN74AXC4T774RSVR",1.0779,12040),
"PCA9306DQER":("C440032","PCA9306DQER",.7748,27822), "TPS22919DCKR":("C2149796","TPS22919DCKR",.1303,57705),
"SWT0005-015516SSA":("C52164009","SWT0005-015516SSA",.5176,0), "22.5792MHz":("","NX2016SA 22.5792M EXS00A-CS09116",None,0),
}
HAND = {"J4","J5"}          # screen tail and battery wires: soldered by hand afterwards
g = collections.OrderedDict(); place = []
for r in sorted(pos, key=lambda r:(r["Ref"].rstrip("0123456789"), int("".join(c for c in r["Ref"] if c.isdigit()) or 0))):
    ref = r["Ref"]
    if ref in HAND or ref[:2] in ("TP","NT"): continue
    g.setdefault((L[r["Val"]][0], L[r["Val"]][1].split(" (")[0]), []).append((ref, r["Val"], r["Package"])); place.append(r)
with open("fab/bom-jlcpcb.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["Comment","Designator","Footprint","JLCPCB Part #"])
    for (c, m), v in g.items(): w.writerow([m, ",".join(x[0] for x in v), v[0][2], c])
with open("fab/placement-jlcpcb.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["Designator","Mid X","Mid Y","Layer","Rotation"])
    for r in place: w.writerow([r["Ref"], f'{float(r["PosX"]):.4f}mm', f'{float(r["PosY"]):.4f}mm', r["Side"].capitalize(), f'{float(r["Rot"])%360:g}'])
with open("fab/parts-stock.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["Part","JLCPCB part","Qty per board","Parts","Price each (USD, qty 1)","Per board (USD)","JLCPCB stock 2027-01-01"])
    tot = 0
    for (c, m), v in g.items():
        x = L[v[0][1]]; n = len(v); tot += n*(x[2] or 0)
        w.writerow([m, c or "not listed", n, " ".join(a[0] for a in v), x[2] if x[2] is not None else "unknown", f"{n*x[2]:.3f}" if x[2] is not None else "unknown", x[3]])
print(len(place), "placed,", len(g), "different parts,", round(tot,2), "USD per board without crystal and screen")
