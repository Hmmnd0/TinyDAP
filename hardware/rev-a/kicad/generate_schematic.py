#!/usr/bin/env python3
"""Writes the Rev A schematic (root + 4 sheets) and TinyDAP.kicad_sym.

Running this OVERWRITES the .kicad_sch files. Once you edit the schematic by
hand in KiCad, stop using this script.   Usage: python3 generate_schematic.py
"""
import os, re, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
PROJ = "tinydap-rev-a"
NS = uuid.UUID("5d1b0f3e-0c0e-4a6e-9d55-7d1da9a0a001")
_n = [0]
def uid(k=None):
    _n[0] += 1
    return str(uuid.uuid5(NS, k or f"i{_n[0]}"))
Q = lambda s: '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'  # a raw newline makes KiCad drop the rest of the sheet
G = 2.54
snap = lambda v: round(v / 1.27) * 1.27

# ---------- symbols ----------
def std(lib, name):
    t = open(f"{SYM}/{lib}.kicad_sym").read()
    i = t.index(f'(symbol "{name}"'); d = 0; j = i; q = False
    while True:
        c = t[j]
        if c == '"' and t[j-1] != "\\": q = not q
        if not q: d += (c == "(") - (c == ")")
        j += 1
        if d == 0: break
    return t[i:j].replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)

FX = "(effects (font (size 1.27 1.27)))"
HID = "(effects (font (size 1.27 1.27)))\n(hide yes)"
def box(name, left, right, w):
    """left/right: lists of (number, name, type) or None for a gap."""
    n = max(len(left), len(right)); h = (n + 1) * G / 2; h = round(h / G + .49) * G
    s = f'(symbol "@{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    for k, v, y in (("Reference", "U", h + 1.27), ("Value", name, -h - 1.27)):
        s += f'(property "{k}" "{v}" (at 0 {y:.2f} 0) {FX})\n'
    for k in ("Footprint", "Datasheet", "Description"):
        s += f'(property "{k}" "" (at 0 0 0) {HID})\n'
    s += f'(symbol "{name}_0_1" (rectangle (start {-w} {h:.2f}) (end {w} {-h:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "{name}_1_1"\n'
    pins = {}
    for side, lst in ((-1, left), (1, right)):
        for i, p in enumerate(lst):
            if not p: continue
            num, nm, ty = p; y = h - G * (i + 1); x = side * (w + G)
            pins[num] = (x, y, side, ty)
            s += f'(pin {ty} line (at {x:.2f} {y:.2f} {0 if side<0 else 180}) (length 2.54) (name {Q(nm)} {FX}) (number "{num}" {FX}))\n'
    return s + "))", pins, h
I, O, B, P, PI, PO, OC, NC = "input output bidirectional passive power_in power_out open_collector no_connect".split()

LIB = {}
def mk(name, left, right, w): LIB[name] = box(name, left, right, w)
mk("ESP32-S3-PICO-1-N8R8",
   [("2","VDD3P3",PI),("3","VDD3P3",PI),("20","VDD3P3_RTC",PI),("46","VDD3P3_CPU",PI),("55","VDDA",PI),("56","VDDA",PI),("57","GND",PI),None,
    ("4","CHIP_PU",I),("5","GPIO0",B),None,("6","GPIO1",B),("7","GPIO2",B),("8","GPIO3",B),("9","GPIO4",B),("10","GPIO5",B),("11","GPIO6",B),("12","GPIO7",B),("13","GPIO8",B),("14","GPIO9",B),("15","GPIO10",B),("16","GPIO11",B),("17","GPIO12",B),("18","GPIO13",B),("19","GPIO14",B),("1","LNA_IN",P)],
   [("21","GPIO15",B),("22","GPIO16",B),("23","GPIO17",B),("24","GPIO18",B),("25","GPIO19/USB_D-",B),("26","GPIO20/USB_D+",B),("27","GPIO21",B),("43","GPIO38",B),("44","GPIO39",B),("45","GPIO40",B),("47","GPIO41",B),("48","GPIO42",B),("49","GPIO43/U0TXD",B),("50","GPIO44/U0RXD",B),("51","GPIO45",B),("52","GPIO46",B),("37","GPIO47",B),("36","GPIO48",B),None]
   +[(n,x,P) for n,x in (("28","GPIO26 (PSRAM)"),("29","VDD_SPI"),("38","GPIO33 (PSRAM)"),("39","GPIO34 (PSRAM)"),("40","GPIO35 (PSRAM)"),("41","GPIO36 (PSRAM)"),("42","GPIO37 (PSRAM)"))]
   +[(n,"NC",NC) for n in ("30","31","32","33","34","35","53","54")], 17.78)
mk("CS43131-CNZ",
   [("31","VL",PI),("4","VD",PI),("7","VA",PI),("25","VCP",PI),("26","VP",PI),None,("37","XTI/MCLK",I),("36","XTO",O),("33","CLKOUT",O),None,
    ("34","SCLK1",B),("38","LRCK1",B),("2","SDIN1",I),("32","DSDCLK/SCLK2",B),("29","DSDB/LRCK2",B),("40","DSDA/SDIN2",I),None,("39","SDA",B),("1","SCL",I),("30","ADR",I),("28","~{RESET}",I),("27","~{INT}",OC)],
   [("5","FILT+",P),("6","FILT-",P),("9","-VA",P),("10","FLYP_VA",P),("11","FLYN_VA",P),None,("21","VCP_FILT+",P),("18","VCP_FILT-",P),("24","FLYP_VCP",P),("23","FLYC_VCP",P),("20","FLYN_VCP",P),None,
    ("14","HPOUTA",O),("13","HPREFA",P),("16","HPOUTB",O),("17","HPREFB",P),("22","HP_DETECT",P),("12","HPINA",P),("15","HPINB",P),("3","TSO",P),None,("8","GNDA",PI),("19","GNDCP",PI),("35","GNDD",PI),("41","EP",PI)], 15.24)
mk("BQ25185DLHR",[("10","IN",PI),None,("7","ILIM/VSET",P),("8","ISET",P),("6","TS/MR",P),("4","~{CE}",I)],[("1","SYS",PO),("2","BAT",P),None,("9","STAT1",OC),("3","STAT2",OC),None,("5","GND",PI),("11","EP",PI)],10.16)
mk("TPS63031DSKR",[("5","VIN",PI),("8","VINA",PI),("6","EN",I),("7","PS/SYNC",I),None,("4","L1",P),("2","L2",P)],[("1","VOUT",PO),("10","FB",P),None,("3","PGND",PI),("9","GND",PI),("11","EP",PI)],10.16)
mk("TPS7A2018PDQNR",[("4","IN",PI),("3","EN",I)],[("1","OUT",PO),("2","GND",PI),("5","EP",P)],7.62)
mk("SN74AXC4T774RSVR",[("14","VCCA",PI),("1","A1",B),("2","A2",B),("3","A3",B),("4","A4",B),None,("15","DIR1",I),("16","DIR2",I),("5","DIR3",I),("6","DIR4",I)],[("13","VCCB",PI),("12","B1",B),("11","B2",B),("10","B3",B),("9","B4",B),None,("7","~{OE}",I),("8","GND",PI)],7.62)
mk("PCA9306DQER",[("2","VREF1",P),("3","SCL1",B),("4","SDA1",B),("1","GND",PI)],[("7","VREF2",P),("8","EN",P),("6","SCL2",B),("5","SDA2",B)],7.62)
mk("USB4105-GF-A-060",[(p,"GND",P) for p in ("A1","A12","B1","B12")]+[("SH","SHELL",P)],[("A4","VBUS",P),("A9","VBUS",P),("B4","VBUS",P),("B9","VBUS",P),None,("A5","CC1",P),("B5","CC2",P),("A6","D+",P),("B6","D+",P),("A7","D-",P),("B7","D-",P),("A8","SBU1",P),("B8","SBU2",P)],10.16)
mk("USBLC6-2P6",[("1","I/O1",P),("2","GND",P),("3","I/O2",P)],[("6","I/O1",P),("5","VBUS",P),("4","I/O2",P)],7.62)
mk("MEM2075-00-140-01-A",[("4","VDD",P),("6","VSS",P),("SH","SHELL",P)],[("5","CLK",P),("3","CMD",P),("7","DAT0",P),("8","DAT1",P),("1","DAT2",P),("2","CD/DAT3",P),("CD","DETECT",P)],10.16)
mk("SJ-43516-SMT-TR",[("1","SLEEVE",P),("4","RING2",P)],[("2","TIP",P),("5","TIP_SW",P),("3","RING1",P),("6","RING_SW",P)],10.16)
_o="NC(GND) C2N C2P C1P C1N VBAT NC VSS VDD BS0 BS1 BS2 CS# RES# D/C# R/W# E/RD# D0/SCLK D1/SDIN D2 D3 D4 D5 D6 D7 IREF VCOMH VCC VLSS NC(GND)".split()
mk("WEO012864DWPP3N00006",[(str(i+1),_o[i],P) for i in range(15)],[(str(i+1),_o[i],P) for i in range(15,30)],12.7)
mk("SWT0005-015516SSA",[("1","1",P)],[("2","2",P),("SH","TABS",P)],7.62)
mk("TPS22919DCKR",[("1","IN",PI),("3","ON",I)],[("6","VOUT",PO),("5","QOD",P),("2","GND",PI),("4","NC",NC)],7.62)
mk("Battery_Pads",[("1","BAT+",P),("2","BAT-",P)],[],7.62)

STD = {k: std(*k.split(":")) for k in ("Device:R","Device:C","Device:L","Device:Crystal_GND24","Device:Thermistor_NTC","Device:NetTie_2","Device:D_TVS","Connector:TestPoint","power:GND","power:PWR_FLAG")}
def pinpos(txt):
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) \d+\).*?\(number "([^"]+)"', txt, re.S): out[m[3]] = (float(m[1]), float(m[2]))
    return out
SP = {k: pinpos(v) for k, v in STD.items()}

# ---------- sheets ----------
ROOT = uid("root")
class Sheet:
    def __init__(s, name, file, title):
        s.name, s.file, s.title = name, file, title; s.id = uid("sheet" + name); s.body = []; s.used = set(); s.pwr = 0
    def path(s): return f"/{ROOT}/{s.id}"
    def wire(s, a, b, c, d): s.body.append(f'(wire (pts (xy {a:.2f} {b:.2f}) (xy {c:.2f} {d:.2f})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    def label(s, net, x, y, ang=0):
        s.body.append(f'(global_label {Q(net)} (shape passive) (at {x:.2f} {y:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {"right" if ang==180 else "left"})) (uuid "{uid()}"))')
    def nc(s, x, y): s.body.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid "{uid()}"))')
    def text(s, t, x, y, size=1.8): s.body.append(f'(text {Q(t)} (exclude_from_sim no) (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left top)) (uuid "{uid()}"))')
    def inst(s, lib, ref, val, x, y, fp="", mpn="", rx=0, ry=0, vx=0, vy=0, just="", rot=0, pins=(), dnp=False):
        s.count = getattr(s, "count", 0) + (not ref.startswith("#")); s.used.add(lib); hid = ref.startswith("#")
        j = f" (justify {just})" if just else ""
        t = f'(symbol (lib_id "{lib}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) (in_bom {"no" if hid or ref[:2] in ("TP","NT") else "yes"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{uid(ref+"sym")}")\n'
        t += f'(property "Reference" "{ref}" (at {x+rx:.2f} {y+ry:.2f} 0) (effects (font (size 1.27 1.27)){j}){" (hide yes)" if hid else ""})\n'
        t += f'(property "Value" {Q(val)} (at {x+vx:.2f} {y+vy:.2f} 0) (effects (font (size 1.27 1.27)){j}))\n'
        t += f'(property "Footprint" {Q(fp)} (at {x:.2f} {y:.2f} 0) {HID})\n(property "Datasheet" "" (at {x:.2f} {y:.2f} 0) {HID})\n'
        if mpn: t += f'(property "MPN" {Q(mpn)} (at {x:.2f} {y:.2f} 0) {HID})\n'
        for p in pins: t += f'(pin "{p}" (uuid "{uid()}"))\n'
        s.body.append(t + f'(instances (project "{PROJ}" (path "{s.path()}" (reference "{ref}") (unit 1)))))')
    def gnd(s, x, y):
        s.pwr += 1; s.inst("power:GND", f"#PWR{s.name[0]}{s.pwr:02d}", "GND", x, y, vy=3.8, pins=("1",))
    def flag(s, net, x, y):
        x, y = snap(x), snap(y)
        s.pwr += 1; s.inst("power:PWR_FLAG", f"#FLG{s.name[0]}{s.pwr:02d}", "PWR_FLAG", x, y, vy=-3.8, pins=("1",)); s.wire(x, y, x, y+G); s.gnd(x, y+G) if net == "GND" else s.label(net, x, y+G)
    def ic(s, ref, name, x, y, nets, fp, mpn=""):
        """nets: pin -> net name, or None for deliberate no-connect. Every pin must be listed."""
        x, y = snap(x), snap(y)
        _, pins, h = LIB[name]; assert set(nets) == set(pins), (ref, set(nets) ^ set(pins))
        s.inst("TinyDAP:" + name, ref, name, x, y, fp, mpn or name, ry=-h-1.6, vy=h+1.8, pins=pins)
        for n, (px, py, side, ty) in pins.items():
            X, Y = x + px, y - py
            if nets[n] is None:
                s.nc(X, Y); continue
            s.wire(X, Y, X + side * G, Y); s.label(nets[n], X + side * G, Y, 180 if side < 0 else 0)
    def two(s, lib, ref, val, x, y, a, b, fp, mpn="", dnp=False):
        """Vertical two-pin part: a = top net, b = bottom net."""
        x, y = snap(x), snap(y)
        pp = SP[lib]; s.inst(lib, ref, val, x, y, fp, mpn, 2.8, -1.1, 2.8, 1.1, "left", pins=("1", "2"), dnp=dnp)
        t = max(pp.values(), key=lambda v: v[1])[1]
        s.wire(x, y - t, x, y - t - 1.27); s.label(a, x, y - t - 1.27)
        s.wire(x, y + t, x, y + t + 1.27); s.gnd(x, y + t + 1.27) if b == "GND" else s.label(b, x, y + t + 1.27)
    def row(s, x, y, items, dx=27.94):
        for k, (ref, val, a, b, *r) in enumerate(items):
            kind = {"R": "Device:R", "C": "Device:C", "L": "Device:L"}.get(re.match("[A-Z]+", ref)[0], None)
            size = r[0] if r else "0402"; mpn = r[1] if len(r) > 1 else ""
            fp = {"R": f"Resistor_SMD:R_{size}_{ {'0402':'1005','0603':'1608','0201':'0603'}.get(size)}Metric", "C": f"Capacitor_SMD:C_{size}_{ {'0402':'1005','0603':'1608','0201':'0603'}.get(size)}Metric"}.get(ref[0], size)
            s.two(kind, ref, val, x + k * dx, y, a, b, fp, mpn)
    def tp(s, ref, net, x, y):
        x, y = snap(x), snap(y)
        s.inst("Connector:TestPoint", ref, net, x, y, "TestPoint:TestPoint_Pad_D1.0mm", rx=2.5, ry=-3.6, vx=2.5, vy=-1.4, just="left", pins=("1",)); s.wire(x, y, x, y+G); s.label(net, x, y+G)
    def write(s):
        libs = ""
        for u in sorted(s.used): libs += (STD[u] if u in STD else LIB[u.split(":")[1]][0].replace('"@', '"TinyDAP:', 1)) + "\n"
        open(f"{HERE}/{s.file}", "w").write(f'(kicad_sch (version 20250114) (generator "tinydap_generator") (generator_version "10.0") (uuid "{uid("file"+s.name)}") (paper "A3")\n(title_block (title {Q(s.title)}) (rev "A-draft") (company "TinyDAP") (comment 1 "Not reviewed. Not for manufacture."))\n(lib_symbols\n{libs})\n' + "\n".join(s.body) + "\n(embedded_fonts no))\n")

n = lambda **k: {a.lstrip("_"): v for a, v in k.items()}
# ===== 1. Power =====
p = Sheet("Power", "power.kicad_sch", "USB-C, charger, 3.3 V and 1.8 V supplies")
p.text("USB-C in", 20, 18, 2.5)
p.ic("J2","USB4105-GF-A-060",62,52,{**{k:"GND" for k in ("A1","A12","B1","B12","SH")},**{k:"VBUS" for k in ("A4","A9","B4","B9")},"A5":"CC1","B5":"CC2","A6":"USB_DP","B6":"USB_DP","A7":"USB_DM","B7":"USB_DM","A8":None,"B8":None},"Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal")
p.ic("D1","USBLC6-2P6",62,96,n(_1="USB_DP",_2="GND",_3="USB_DM",_4="USB_DM",_5="VBUS",_6="USB_DP"),"Package_TO_SOT_SMD:SOT-666")
p.row(24,126,[("R1","5.1k 1%","CC1","GND"),("R2","5.1k 1%","CC2","GND"),("C1","1uF 25V X5R","VBUS","GND","0603")])
p.text("Charger: 200 mA, 4.2 V, input limited to 500 mA.\nR3 = 18k sets 4.2 V + 500 mA (datasheet table 6-1).\nR4: charge current = 300 / R4. Change R4 to suit the exact cell bought.\nRT1 sits against the battery and stops charging when hot or cold.\nCharging works even if the firmware has crashed (CE tied low).",125,18)
p.ic("U3","BQ25185DLHR",160,66,n(_10="VBUS",_7="CHG_VSET",_8="CHG_ISET",_6="BAT_NTC",_4="GND",_1="SYS",_2="VBAT",_9="CHG_STAT1",_3="CHG_STAT2",_5="GND",_11="GND"),"Package_DFN_QFN:Texas_DLH0010A_WSON-10-1EP_2.2x2mm_P0.4mm_EP0.9x1.5mm")
p.row(120,126,[("R3","18k 1%","CHG_VSET","GND"),("R4","1.5k 1%","CHG_ISET","GND")])
p.two("Device:Thermistor_NTC","RT1","10k B25/85=3435K",176,126,"BAT_NTC","GND","Resistor_SMD:R_0402_1005Metric","NCP15XH103F03RC")
p.row(212,126,[("C2","10uF 10V X5R","SYS","GND","0603"),("C3","1uF 10V X5R","VBAT","GND"),("R5","10k","3V3","CHG_STAT1"),("R6","10k","3V3","CHG_STAT2")])
p.text("Battery: 1S LiPo with its own protection board.\nCheck polarity before soldering.",225,18)
p.ic("J5","Battery_Pads",262,46,n(_1="VBAT",_2="GND"),"TinyDAP:Battery_Pads","solder pads")
p.text("Battery level: half of VBAT",225,66)
p.row(230,84,[("R7","1M 1%","VBAT","BAT_SENSE"),("R8","1M 1%","BAT_SENSE","GND"),("C4","100nF","BAT_SENSE","GND")])
p.text("3.3 V buck-boost for the ESP32, display, SD card.\nPWR_MODE low = power-save, high = fixed frequency (compare both for noise).",20,158)
p.ic("U4","TPS63031DSKR",70,196,n(_5="SYS",_8="SYS",_6="SYS",_7="PWR_MODE",_4="SW_L1",_2="SW_L2",_1="3V3",_10="3V3",_3="GND",_9="GND",_11="GND"),"Package_SON:WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm")
p.two("Device:L","L1","1.5uH",118,196,"SW_L1","SW_L2","TinyDAP:LPS3015","LPS3015-152MRC")
p.row(24,240,[("C5","10uF 10V X5R","SYS","GND","0603"),("C6","100nF","SYS","GND"),("C7","10uF 6.3V X5R","3V3","GND","0603"),("C8","10uF 6.3V X5R","3V3","GND","0603"),("R9","100k","PWR_MODE","GND")])
p.text("Quiet 1.8 V for the audio chip only.\nAUD_EN low = audio off. Off by default.",190,158)
p.ic("U5","TPS7A2018PDQNR",240,192,n(_4="3V3",_3="AUD_EN",_1="1V8",_2="GND",_5="GND"),"Package_SON:Texas_X2SON-4_1x1mm_P0.65mm")
p.row(190,240,[("C9","1uF 10V X7R","3V3","GND"),("C10","4.7uF 6.3V X5R","1V8","GND","0603")])
for k,(net) in enumerate(("GND","VBUS","VBAT")): p.flag(net,270+k*24,236)
for k,(net) in enumerate(("VBUS","SYS","3V3","1V8","GND")): p.tp(f"TP{k+1}",net,300+k*20,190)
# ===== 2. Processor =====
m = Sheet("Mcu", "mcu.kicad_sch", "ESP32-S3-PICO-1")
m.ic("U1","ESP32-S3-PICO-1-N8R8",150,90,{**{k:"3V3" for k in ("2","3","20","46","55","56")},"57":"GND","4":"ESP_EN","5":"BTN_PLAY","6":"SD_PWR_EN","7":"SD_CMD","8":"CHG_STAT2","9":"BTN_VOLDN","10":"SD_D2","11":"BTN_VOLUP","12":"SD_D3","13":"I2C_SCL","14":"I2C_SDA","15":"BAT_SENSE","16":"CHG_STAT1","17":"BTN_NEXT","18":"BTN_PREV","19":"AUD_EN","1":None,
 "21":"I2S_WS","22":"SD_CLK_MCU","23":"I2S_BCLK","24":"DAC_RESET","25":"USB_DM","26":"USB_DP","27":"OLED_RES","43":"OLED_MOSI","44":"OLED_SCK","45":"SD_DET","47":"SD_D1","48":"SD_D0","49":"DAC_INT","50":"I2S_DOUT","51":"I2S_DIR","52":"PWR_MODE","37":"OLED_DC","36":"OLED_CS",
 **{k:None for k in ("28","29","38","39","40","41","42","30","31","32","33","34","35","53","54")}},"TinyDAP:ESP32-S3-PICO-1")
m.text("Pins differ from the breadboard: they were chosen so the board could be routed.\nThe firmware pin map is board_reva.h.\nPLAY is on GPIO0: hold it during a reset to force USB download mode.\nGPIO45 and GPIO46 must be low at reset. R20 and R9 pull them low.\nNo antenna: LNA_IN is left open and the radio stays off.\nPower off = deep sleep. Hold PLAY to turn off, press PLAY to wake (GPIO0 can wake it).\nBefore sleep: AUD_EN, SD_PWR_EN and PWR_MODE low, display off, all SD pins low or floating.\nTP8 also carries the ESP32 boot log. DAC_INT is open-drain and quiet then.",225,30)
m.row(30,180,[("C11","22uF 6.3V X5R","3V3","GND","0603"),("C12","1uF","3V3","GND"),("C13","100nF","3V3","GND"),("C14","100nF","3V3","GND"),("C15","100nF","3V3","GND"),("C16","100nF","3V3","GND")])
m.text("SW6: reset, pressed through a pinhole in the case.",225,196)
m.ic("SW6","SWT0005-015516SSA",262,214,n(_1="ESP_EN",_2="GND",SH="GND"),"TinyDAP:SWT0005")
m.row(30,215,[("R10","10k","3V3","ESP_EN"),("C17","1uF","ESP_EN","GND"),("R11","10k","3V3","BTN_PLAY")])
for k,net in enumerate(("ESP_EN","BTN_PLAY","DAC_INT")): m.tp(f"TP{k+6}",net,130+k*26,214)
# ===== 3. Audio =====
a = Sheet("Audio", "audio.kicad_sch", "CS43131 headphone DAC")
a.ic("U2","CS43131-CNZ",190,72,{"31":"1V8","4":"1V8","7":"1V8","25":"1V8","26":"SYS","37":"XTI","36":"XTO","33":"DAC_CLKOUT","34":"DAC_SCLK","38":"DAC_LRCK","2":"DAC_SDIN","32":None,"29":None,"40":None,"39":"DAC_SDA","1":"DAC_SCL","30":"GND","28":"DAC_RESET","27":"DAC_INT",
 "5":"FILT_P","6":"FILT_N","9":"VA_N","10":"FLYP_VA","11":"FLYN_VA","21":"VCP_P","18":"VCP_N","24":"FLYP_VCP","23":"FLYC_VCP","20":"FLYN_VCP","14":"HP_L","13":"HPREF_L","16":"HP_R","17":"HPREF_R","22":"HP_DETECT","12":None,"15":None,"3":None,"8":"GND","19":"GND","35":"GND","41":"GND"},"Package_DFN_QFN:QFN-40-1EP_5x5mm_P0.4mm_EP3.6x3.6mm")
a.text("Circuit follows Cirrus DS1155F2 figure 2-1 (EXT_VCPFILT = 0).\nC26 goes from FILT+ to VA and C27 from FILT- to -VA, not to ground.\nVP must come up before 1.8 V: SYS is always on, so it does.\nKeep DAC_RESET low until 1.8 V is stable (R19 holds it low).\nHigh-voltage output needs SYS above 3.3 V: stop playback before then.",20,18)
a.row(20,146,[("C20","100nF X7R","1V8","GND"),("C21","100nF X7R","1V8","GND"),("C22","2.2uF X5R","1V8","GND"),("C23","2.2uF X5R","1V8","GND"),("C24","100nF X7R","SYS","GND"),("C25","4.7uF 10V X5R","SYS","GND","0603"),("C26","15uF 6.3V X5R","FILT_P","1V8","0603"),("C27","15uF 6.3V X5R","VA_N","FILT_N","0603"),("C28","2.2uF X5R","VA_N","GND"),("C29","2.2uF X5R","FLYP_VA","FLYN_VA")])
a.text("C20 at VL, C21 at VD, C22 at VA, C23 at VCP, C24+C25 at VP",20,130,1.5)
a.row(20,180,[("C30","2.2uF 10V X5R","VCP_P","GND"),("C31","2.2uF 10V X5R","VCP_N","GND"),("C32","2.2uF 10V X5R","FLYP_VCP","FLYC_VCP"),("C33","2.2uF 10V X5R","FLYC_VCP","FLYN_VCP"),("R19","100k","DAC_RESET","GND"),("R21","10k","3V3","DAC_INT")])
# crystal
a.text("Clock: 22.5792 MHz. The DAC makes 24.576 MHz\nwith its PLL for 48/96 kHz music.\nLoad capacitors are a starting value: tune on the board.",20,48)
xp = SP["Device:Crystal_GND24"]; X, Y = snap(62), snap(82)
a.inst("Device:Crystal_GND24","Y1","22.5792MHz",X,Y,"Crystal:Crystal_SMD_2016-4Pin_2.0x1.6mm","NX2016SA 22.5792M EXS00A-CS09116",0,-10,0,-7.5,pins=("1","2","3","4"))
for pn,(px,py) in xp.items():
    x0,y0=X+px,Y-py
    if pn=="1": a.wire(x0,y0,x0-G,y0); a.label("XTI",x0-G,y0,180)
    elif pn=="3": a.wire(x0,y0,x0+G,y0); a.label("XTO",x0+G,y0)
    elif py<0: a.gnd(x0,y0)
    else: a.wire(x0,y0,x0+G*2,y0); a.label("GND",x0+G*2,y0)
a.row(38,110,[("C34","12pF C0G","XTI","GND"),("C35","12pF C0G","XTO","GND")])
# level shifters
a.text("3.3 V to 1.8 V. I2S_DIR low = the DAC drives the clocks (normal).\nHigh = the ESP32 drives them (fallback). Never set both to drive.",262,163)
a.ic("U6","SN74AXC4T774RSVR",345,190,n(_14="3V3",_1="I2S_BCLK_A",_2="I2S_WS_A",_3="I2S_DOUT",_4="GND",_15="I2S_DIR",_16="I2S_DIR",_5="3V3",_6="3V3",_13="1V8",_12="DAC_SCLK",_11="DAC_LRCK",_10="DAC_SDIN",_9=None,_7="GND",_8="GND"),"Package_DFN_QFN:UQFN-16_1.8x2.6mm_P0.4mm")
a.row(20,214,[("R17","33R","I2S_BCLK","I2S_BCLK_A"),("R18","33R","I2S_WS","I2S_WS_A"),("R20","100k","I2S_DIR","GND"),("C36","100nF","3V3","GND"),("C37","100nF","1V8","GND")])
a.ic("U7","PCA9306DQER",345,236,n(_2="1V8",_3="DAC_SCL",_4="DAC_SDA",_1="GND",_7="I2C_VREF2",_8="I2C_VREF2",_6="I2C_SCL",_5="I2C_SDA"),"Package_SON:X2SON-8_1.4x1mm_P0.35mm")
a.row(20,250,[("R12","200k","3V3","I2C_VREF2"),("C38","100pF","I2C_VREF2","GND"),("C39","100nF","1V8","GND"),("R13","4.7k","1V8","DAC_SCL"),("R14","4.7k","1V8","DAC_SDA"),("R15","4.7k","3V3","I2C_SCL"),("R16","4.7k","3V3","I2C_SDA")])
# headphone
a.text("Headphones (wired only). HPREF_L and HPREF_R run\nseparately and meet ground only at the jack.\nThe jack's switch OPENS when a plug goes in, so the\nfirmware must set HPDETECT_INV = 1.",300,18)
a.ic("J1","SJ-43516-SMT-TR",345,58,n(_1="GND",_4="GND",_2="HP_L",_5="HP_DETECT",_3="HP_R",_6=None),"TinyDAP:SJ-43516-SMT")
for k,(r,net) in enumerate((("D2","HP_L"),("D3","HP_R"))):
    # Library TVS is horizontal: pins left and right
    x0,y0=snap(310+k*50),snap(86); a.inst("Device:D_TVS",r,"PESD5V0S1BL",x0,y0,"Diode_SMD:D_SOD-882","PESD5V0S1BL",0,-5.4,0,-3.2,pins=("1","2"))
    q=SP["Device:D_TVS"]; l=min(q.values())[0]; a.wire(x0+l,y0,x0+l-1.27,y0); a.label(net,x0+l-1.27,y0,180); a.gnd(x0-l,y0)
for k,(r,net) in enumerate((("NT1","HPREF_L"),("NT2","HPREF_R"))):
    x0,y0=snap(314+k*50),snap(104); a.inst("Device:NetTie_2",r,"at jack",x0,y0,"NetTie:NetTie-2_SMD_Pad0.5mm","",0,-4.6,0,-2.4,pins=("1","2"))
    q=SP["Device:NetTie_2"]; l=min(q.values())[0]; a.wire(x0+l,y0,x0+l-1.27,y0); a.label(net,x0+l-1.27,y0,180); a.gnd(x0-l,y0)
for k,net in enumerate(("DAC_CLKOUT","DAC_SCLK","DAC_LRCK","DAC_SDIN")): a.tp(f"TP{k+9}",net,290+k*30,126)
# ===== 4. Display, card, buttons =====
i = Sheet("Io", "io.kicad_sch", "Display, microSD card, buttons")
i.text("Display (SSD1306, 4-wire SPI: BS0-2 low, D3-D7 low, D2 open)\nCapacitors follow the Winstar built-in DC-DC circuit.",20,18)
nets={1:"GND",2:"OLED_C2N",3:"OLED_C2P",4:"OLED_C1P",5:"OLED_C1N",6:"3V3",7:None,8:"GND",9:"3V3",10:"GND",11:"GND",12:"GND",13:"OLED_CS",14:"OLED_RES",15:"OLED_DC",16:"GND",17:"GND",18:"OLED_SCK",19:"OLED_MOSI",20:None,21:"GND",22:"GND",23:"GND",24:"GND",25:"GND",26:"OLED_IREF",27:"OLED_VCOMH",28:"OLED_VCC",29:"GND",30:"GND"}
i.ic("J4","WEO012864DWPP3N00006",80,60,{str(k):v for k,v in nets.items()},"TinyDAP:WEO012864D_HotBar")
i.row(24,112,[("C40","1uF 10V X5R","OLED_C1P","OLED_C1N"),("C41","1uF 10V X5R","OLED_C2P","OLED_C2N"),("C42","2.2uF 16V X5R","OLED_VCC","GND","0603"),("C43","2.2uF 16V X5R","OLED_VCOMH","GND","0603")])
i.row(24,146,[("C44","1uF","3V3","GND"),("C45","1uF","3V3","GND"),("R22","150k 1%","OLED_IREF","GND"),("R23","100k","OLED_RES","GND")])
i.text("microSD (4-bit wiring; firmware uses 1-bit until that fault is solved)",205,18)
i.ic("J3","MEM2075-00-140-01-A",265,50,n(_4="SD_3V3",_6="GND",SH="GND",_5="SD_CLK",_3="SD_CMD",_7="SD_D0",_8="SD_D1",_1="SD_D2",_2="SD_D3",CD="SD_DET"),"TinyDAP:MEM2075-00-140-01-A")
i.row(205,96,[("R24","10k","SD_3V3","SD_CMD"),("R25","10k","SD_3V3","SD_D0"),("R26","10k","SD_3V3","SD_D1"),("R27","10k","SD_3V3","SD_D2"),("R28","10k","SD_3V3","SD_D3"),("R29","10k","SD_3V3","SD_DET")])
i.row(205,130,[("R30","22R","SD_CLK_MCU","SD_CLK"),("C46","10uF 6.3V X5R","SD_3V3","GND","0603"),("C47","100nF","SD_3V3","GND")])
i.text("SD power switch: off when SD_PWR_EN is low.\nAll card pull-ups use SD_3V3, so they can't feed\nthe card or drain the battery while it is off.",310,18)
i.ic("U8","TPS22919DCKR",350,50,n(_1="3V3",_3="SD_PWR_EN",_6="SD_3V3",_5="SD_3V3",_2="GND",_4=None),"Package_TO_SOT_SMD:SOT-363_SC-70-6")
i.row(300,130,[("C48","1uF 10V X5R","3V3","GND"),("R31","100k","SD_PWR_EN","GND")])
i.tp("TP13","SD_3V3",372,130)
i.text("Buttons: press connects to ground. PLAY has its pull-up on the processor sheet; the rest use the ESP32's own.",20,178)
for k,(r,net) in enumerate((("SW1","BTN_PREV"),("SW2","BTN_PLAY"),("SW3","BTN_NEXT"),("SW4","BTN_VOLDN"),("SW5","BTN_VOLUP"))):
    i.ic(r,"SWT0005-015516SSA",52+k*72,204,n(_1=net,_2="GND",SH="GND"),"TinyDAP:SWT0005")
sheets=[p,m,a,i]
for s in sheets: s.write()
# ---------- root ----------
r=f'(kicad_sch (version 20250114) (generator "tinydap_generator") (generator_version "10.0") (uuid "{ROOT}") (paper "A4")\n(title_block (title "TinyDAP Rev A") (rev "A-draft") (company "TinyDAP") (comment 1 "Not reviewed. Not for manufacture."))\n(lib_symbols)\n'
for k,s in enumerate(sheets):
    x,y=30+(k%2)*110,40+(k//2)*55
    r+=f'(sheet (at {x} {y}) (size 90 35) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0)) (uuid "{s.id}")\n(property "Sheetname" "{s.name}" (at {x} {y-1} 0) (effects (font (size 2 2)) (justify left bottom)))\n(property "Sheetfile" "{s.file}" (at {x} {y+36} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n(instances (project "{PROJ}" (path "/{ROOT}" (page "{k+2}")))))\n(text {Q(s.title)} (exclude_from_sim no) (at {x+4} {y+16} 0) (effects (font (size 2 2)) (justify left)) (uuid "{uid()}"))\n'
r+='(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n'
open(f"{HERE}/{PROJ}.kicad_sch","w").write(r)
open(f"{HERE}/TinyDAP.kicad_sym","w").write('(kicad_symbol_lib (version 20241209) (generator "tinydap_generator") (generator_version "10.0")\n'+"\n".join(v[0].replace('"@','"',1) for v in LIB.values())+"\n)\n")
open(f"{HERE}/sym-lib-table","w").write('(sym_lib_table\n  (version 7)\n  (lib (name "TinyDAP")(type "KiCad")(uri "${KIPRJMOD}/TinyDAP.kicad_sym")(options "")(descr "TinyDAP Rev A symbols"))\n)\n')
pad=lambda k,x:f'(pad "{k}" smd roundrect (at {x} 0) (size 1.5 2) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.2))'
open(f"{HERE}/TinyDAP.pretty/Battery_Pads.kicad_mod","w").write(f'(footprint "Battery_Pads" (version 20241229) (generator "tinydap_generator") (layer "F.Cu") (descr "Two solder pads for battery leads: 1 = +, 2 = -")\n(property "Reference" "REF**" (at 0 -2 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n(property "Value" "Battery_Pads" (at 0 2.2 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n(attr smd exclude_from_pos_files)\n(fp_text user "+" (at -2.2 0 0) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.15))))\n(fp_rect (start -2.8 -1.3) (end 2.1 1.3) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n{pad(1,-1.1)}\n{pad(2,1.1)}\n)\n')
print("parts written:", sum(s.count for s in sheets))
