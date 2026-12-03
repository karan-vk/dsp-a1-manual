# -*- coding: utf-8 -*-
import json
P=58; MP="70"
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
D=json.load(open(ROOT+'work/tmp/T13-p58-part1.json'))
# fix FAN direction in cpu-interface
for r in D["regions"]:
    if r["id"]=="dsp3-cpu-interface":
        r["signalsIn"]=[{"name":"CEL1, SCK, CEL2, SDT, /FLR, FAN, +5M, +5V, G","from":"CB901 (FUNCTION (1))"},{"name":"PRV1","from":"W901 (MAIN (3))"}]
        r["signalsOut"]=[{"name":"PSW, REM, KEY, PRV1","to":"CB901 (FUNCTION (1))"},{"name":"FAN","to":"W901 (MAIN (3))"},{"name":"CELA, SCK, SDT, /FLR","to":"dsp3-fl-driver-a"},{"name":"CELB, SCK, SDT, /FLR","to":"dsp3-fl-driver-b"}]

# ---------------------------------------------------------------- display tube pin map
A_IND={14:"dts (left)",15:"dts (right)",16:"▷ (PHONO)",17:"▷ (CD)",18:"▷ (TUNER)",19:"▷ (MD/TAPE1)",20:"▷ (LD)",21:"◁ (TV/DBS)",22:"◁ (VCR 1)",23:"◁ (VCR 2)",24:"◁ (DVD/VCR3)",25:"◁ (V-AUX)",
       26:"S1",27:"TAPE 2 MON",28:"SLEEP",29:"DTS",30:"DOLBY DIGITAL",31:"DOLBY PRO LOGIC",32:"DSP",33:"DIGITAL SOURCE",34:"AC-3",35:"PCM"}
BUF={"16GA":"Q908","P14A":"Q909","P15A":"Q910","P26A":"Q901","P27A":"Q916","P28A":"Q915","P30A":"Q914","P31A":"Q913","P32A":"Q912","P33A":"Q911"}
top=[(138,"F1","-25.1"),(137,"F1","-25.1"),(136,"F1","-25.1"),(133,"1GA","-30.0"),(132,"2GA","-30.0"),(131,"3GA","-30.0"),(130,"4GA","-30.0"),(129,"IC",None),(127,"Fd","-25.0"),(126,"Fd","-25.0"),(124,"IC",None),
 (123,"5GA","-30.0"),(122,"6GA","-30.0"),(121,"7GA","-30.0"),(120,"8GA","-30.0"),(119,"9GA","-30.0"),(118,"10GA","-30.0"),(117,"11GA","-30.0"),(116,"12GA","-30.0"),(115,"13GA","-30.0"),(114,"14GA","-30.0"),(113,"15GA","-30.0"),(112,"16GA","-30.2"),
 (111,"P35A","~"),(110,"P34A","~"),(109,"P33A","~"),(108,"P32A","~"),(107,"P31A","~"),(106,"P30A","~"),(105,"P29A","~"),(104,"P28A","-29.1"),(103,"P27A","-31.3"),(102,"P26A","~"),
 (101,"P1A","~"),(100,"P2A","~"),(99,"P3A","~"),(98,"P4A","~"),(97,"P5A","-30.8"),(96,"P6A","~"),(95,"P7A","-30.8"),(94,"P8A","~"),(93,"P9A","-30.8"),(92,"P10A","~"),(91,"P11A","~"),(90,"P12A","-30.8"),(89,"P13A","-28.3"),(88,"P14A","-31.4"),
 (87,"P15A","~"),(86,"P16A","~"),(85,"P17A","~"),(84,"P18A","~"),(82,"P19A","~"),(81,"P20A","~"),(79,"P21A","~"),(78,"P22A","-30.9"),(77,"P23A","~"),(76,"P24A","-30.9"),(75,"P25A","~"),(72,"F2","-25.1"),(71,"F2","-25.1"),(70,"F2","-25.1")]
bot=[(1,"F1","-25.1"),(2,"F1","-25.1"),(3,"F1","-25.1"),(6,"P26B","~"),(7,"P27B","~"),(8,"P28B","-30.5"),(9,"P29B","~"),(10,"IC",None),(12,"Fd","-25.0"),(13,"Fd","-25.0"),(15,"IC",None),
 (16,"P30B","~"),(17,"P31B","~"),(18,"P32B","~"),(19,"P33B","~"),(20,"P34B","~"),(21,"P35B","~"),(22,"P25B","~"),(23,"P24B","~"),(24,"P23B","~"),(25,"P22B","~"),(26,"P21B","~"),(27,"P20B","~"),(28,"P19B","~"),(29,"P18B","~"),(30,"P17B","~"),(31,"P16B","~")]
bot+=[(31+i,"%dGB"%i,"-29.9") for i in range(1,17)]
bot+=[(48,"P15B","-28.1"),(49,"P14B","~"),(50,"P13B","~"),(51,"P12B","~"),(52,"P11B","~"),(53,"P10B","-28.1"),(54,"P9B","-30.7"),(55,"P8B","-30.7"),(57,"P7B","-30.7"),(58,"P6B","~"),(60,"P5B","-25.6"),(61,"P4B","-28.1"),(62,"P3B","-28.1"),(63,"P2B","-28.1"),(64,"P1B","~"),
 (67,"F2","-25.1"),(68,"F2","-25.1"),(69,"F2","-25.1")]
def drv(label):
    # which driver pin feeds this tube line
    if label.endswith("GA"):
        n=int(label[:-2]); pin = 55-n if n<=6 else 55-n  # G1..G16 = pins 54..39
        return "IC902 pin %d"%(55-n)
    if label.endswith("GB"):
        n=int(label[:-2]); return "IC901 pin %d"%(55-n)
    if label.startswith("P") and label.endswith("A"): return "IC902 pin %s"%label[1:-1]
    if label.startswith("P") and label.endswith("B"): return "IC901 pin %s"%label[1:-1]
    return None
pins=[]
for row,lst in (("top",top),("bottom",bot)):
    for (n,lab,v) in lst:
        e={"pin":n,"label":lab,"row":row}
        if v is not None: e["voltage"]=v
        d=drv(lab)
        if d: e["drivenBy"]=d
        if lab in BUF: e["via"]=BUF[lab]+" (emitter follower)"
        if lab=="F1": e["net"]="FL1 (W901 pin 2), filament"
        if lab=="F2": e["net"]="FL2 (W901 pin 1), filament"
        if lab=="Fd": e["net"]="pins 126/127: to VP through R920 47K // C903 0.1; pins 12/13: linked to each other only" 
        if lab=="IC": e["net"]="internal connection - nothing wired on the sheet"
        if lab.startswith("P") and lab.endswith("A"):
            k=int(lab[1:-1]); c=(k-1)%5+1; rr=(k-1)//5+1
            e["dot"]="%d-%dA (column %d, row %d of each upper-line character, grids 1GA-15GA)"%(c,rr,c,rr)
            if k in A_IND: e["indicatorOn16GA"]=A_IND[k]
        if lab.startswith("P") and lab.endswith("B"):
            k=int(lab[1:-1]); c=(k-1)%5+1; rr=(k-1)//5+1
            e["dot"]="%d-%dB (column %d, row %d of each lower-line character, grids 1GB-16GB)"%(c,rr,c,rr)
        if lab.endswith("GA"):
            n_=int(lab[:-2]); e["meaning"]=("upper line, character %d"%n_) if n_<16 else "all indicators (both ends of the display)"
        if lab.endswith("GB"):
            e["meaning"]="lower line, character %s"%lab[:-2]
        pins.append(e)
pins.sort(key=lambda e:e["pin"])
D["display"]={"ref":"V901","type":"32-BT-04G","partNo":"VZ524400 (from the DISPLAY DATA heading on pdfPage 23)","bbox":[1918,2157,2153,62],"labelBbox":[1880,2040,2260,300],"region":"dsp3-fl-tube",
 "pinNumbering":"Symbol top row = pins 138 (left) down to 70 (right); bottom row = pins 1 (left) up to 69 (right). Pin positions not listed are not drawn (the table on pdfPage 24 calls them NP = no pin).",
 "legend":{"F1, F2":"Filament","Fd":"not explained in the manual (see doubts in data/notes/T13.md)","IC":"Internal Connection","nGA / nGB":"Grid n of half A / half B","PnA / PnB":"anode ('datum line') n of half A / half B","~":"no DC voltage printed; the sheet marks the line with a wave sign"},
 "pins":pins,
 "crossRef":"Pin table and anode/indicator assignment are printed on pdfPage 24 (manual page 22), grid layout and segment naming on pdfPage 23 (manual page 21). The 'dot' and 'indicatorOn16GA' fields here are copied from those tables (kind: derived).",
 "src":src([1880,2040,2260,300])}
D["bufferedLines"]=[
 {"line":"16GA","from":"IC902 pin 39","buffer":"Q908","pullDown":"R921 82K","to":"V901 pin 112","drives":"indicator grid (everything at both ends of the display)","printed":{"icPin":"-29.9","tubePin":"-30.2"}},
 {"line":"P14A","from":"IC902 pin 14","buffer":"Q909","pullDown":"R927 82K","to":"V901 pin 88","drives":"dts (left)","printed":{"icPin":"-30.6","tubePin":"-31.4"}},
 {"line":"P15A","from":"IC902 pin 15","buffer":"Q910","pullDown":"R928 82K","to":"V901 pin 87","drives":"dts (right)"},
 {"line":"P26A","from":"IC902 pin 26","buffer":"Q901","pullDown":"R913 82K","to":"V901 pin 102","drives":"S1"},
 {"line":"P27A","from":"IC902 pin 27","buffer":"Q916","pullDown":"R934 82K","to":"V901 pin 103","drives":"TAPE 2 MON","printed":{"icPin":"-30.5","tubePin":"-31.3"}},
 {"line":"P28A","from":"IC902 pin 28","buffer":"Q915","pullDown":"R933 82K","to":"V901 pin 104","drives":"SLEEP","printed":{"icPin":"-28.1","tubePin":"-29.1"}},
 {"line":"P30A","from":"IC902 pin 30","buffer":"Q914","pullDown":"R932 82K","to":"V901 pin 106","drives":"DOLBY DIGITAL"},
 {"line":"P31A","from":"IC902 pin 31","buffer":"Q913","pullDown":"R931 82K","to":"V901 pin 107","drives":"DOLBY PRO LOGIC"},
 {"line":"P32A","from":"IC902 pin 32","buffer":"Q912","pullDown":"R930 82K","to":"V901 pin 108","drives":"DSP"},
 {"line":"P33A","from":"IC902 pin 33","buffer":"Q911","pullDown":"R929 82K","to":"V901 pin 109","drives":"DIGITAL SOURCE"}]
for b in D["bufferedLines"]:
    b["kind"]="derived"; b["basis"]="wire tracing on this sheet; indicator names from the ANODE CONNECTION table on pdfPage 24"; b["confidence"]="high"

# ---------------------------------------------------------------- key ladder
D["keyLadder"]={
 "explain":"All front-panel keys except POWER share the single analogue line KEY. Idle, a 10 kΩ pull-up on the FUNCTION board holds KEY at about 4.9 V (=100). A pressed key connects KEY to G through the resistance below; the main CPU reads the divided voltage with an A/D input. DIAG menu 9 'REC KEY THM' shows the reading in 10 % steps; the manual (pdfPage 21) says it must be within ±4 % of the standard value.",
 "pullUp":{"value":"10 kΩ","ref":"R11 on FUNCTION (1), to AVCC, at MAIN CPU pin 32 'KEY' (4.9 V printed)","src":{"pdfPage":57},"kind":"derived","confidence":"medium","basis":"read from the FUNCTION sheet around CB4/MAIN CPU; consistent with every step of the DIAG table"},
 "keys":[
  {"sw":"SW908","board":"DSP (3)","printedLegend":"TAPE2 MON.","path":"direct","ohms":0,"percentCalc":0,"diagName":"TAPE2 MONITOR","diagStandard":"0"},
  {"sw":"SW903","board":"DSP (4)","printedLegend":"SET MENU","path":"R909","ohms":4300,"percentCalc":30.1,"diagName":"NEXT","diagStandard":"30"},
  {"sw":"SW902","board":"DSP (4)","printedLegend":"+ (INPUT TRIM)","path":"R908","ohms":6800,"percentCalc":40.5,"diagName":"SET MENU +","diagStandard":"---"},
  {"sw":"SW901","board":"DSP (4)","printedLegend":"- (INPUT TRIM)","path":"R908+R907","ohms":10100,"percentCalc":50.2,"diagName":"SET MENU -","diagStandard":"50"},
  {"sw":"SW907","board":"DSP (4)","printedLegend":"INPUT MODE","path":"R908+R907+R905","ohms":14800,"percentCalc":59.7,"diagName":"INPUT MODE","diagStandard":"60"},
  {"sw":"SW906","board":"DSP (4)","printedLegend":"EFFECT","path":"R908+R907+R905+R904","ohms":23000,"percentCalc":69.7,"diagName":"EFFECT","diagStandard":"70"},
  {"sw":"SW905","board":"DSP (4)","printedLegend":"+ (PROGRAM)","path":"R908+R907+R905+R904+R903","ohms":41000,"percentCalc":80.4,"diagName":"PROGRAM +","diagStandard":"80"},
  {"sw":"SW904","board":"DSP (4)","printedLegend":"- (PROGRAM)","path":"R908+R907+R905+R904+R903+R902","ohms":88000,"percentCalc":89.8,"diagName":"PROGRAM -","diagStandard":"90"},
  {"sw":None,"printedLegend":None,"path":"no key","ohms":None,"percentCalc":100,"diagName":"KEY OFF state","diagStandard":"100"}],
 "labelMismatch":"The legends printed beside SW901-SW903 on this sheet read 'INPUT TRIM -/+' and 'SET MENU'. The DSP-A1 DIAG table (pdfPage 21) and front panel name the keys with these three resistance steps NEXT (30), SET MENU + (40, shown as '---' because pressing it steps the DIAG menu) and SET MENU - (50). The resistor values fit the DIAG table exactly, so the 'diagName' column is the working assignment; the sheet legends look like a carry-over from an earlier model. Treat as derived, confidence medium.",
 "kind":"derived","basis":"ladder topology traced on this sheet + 'Standard value of KEY' table on pdfPage 21 + pull-up on pdfPage 57","confidence":"medium","src":src([5404,3434,917,507])}

# ---------------------------------------------------------------- ICs
lc_pins=[(i,"AM%d"%i) for i in range(1,33)]+[(33,"AA33"),(34,"AA34"),(35,"AA35"),(36,"AA1"),(37,"AA2"),(38,"AA3"),(39,"AA4/G16"),(40,"AA5/G15"),(41,"AA6/G14"),(42,"AA7/G13"),(43,"AA8/G12"),
 (44,"G11"),(45,"G10"),(46,"G9"),(47,"G8"),(48,"G7"),(49,"G6"),(50,"G5"),(51,"G4"),(52,"G3"),(53,"G2"),(54,"G1"),(55,"VFL"),(56,"TEST"),(57,"VSS"),(58,"OSCO"),(59,"OSCI"),(60,"VDD"),(61,"/RES"),(62,"CE"),(63,"CL"),(64,"DI")]
def ic_pins(half):
    drvref="IC902" if half=="A" else "IC901"
    out=[]
    volt902={49:"-30.0",50:"-30.0",51:"-30.0",52:"-30.0",53:"-30.0",54:"-30.0",55:"-31.4",56:"0",57:"0",59:"2.6",60:"5.1",61:"4.8",62:"0",63:"0.1",64:"0.1",48:"-30.0",47:"-30.0",46:"-30.0",45:"-30.0",44:"-30.0",43:"-30.0",42:"-30.0",41:"-30.0",40:"-30.0",39:"-29.9",28:"-28.1",27:"-30.5",24:"-30.9",22:"-30.9",5:"-30.8",7:"-30.8",9:"-30.8",12:"-30.8",13:"-28.3",14:"-30.6"}
    volt901={i:"-29.9" for i in range(39,55)}; volt901.update({55:"-31.4",56:"0",57:"0",58:"2.6",59:"2.6",60:"5.1",61:"4.8",62:"0",63:"0.1",64:"0.1",28:"-30.5",15:"-28.1",10:"-28.1",9:"-30.7",8:"-30.7",7:"-30.7",5:"-25.6",4:"-28.1",3:"-28.1",2:"-28.1"})
    volt=volt902 if half=="A" else volt901
    for n,name in lc_pins:
        e={"pin":n,"icPinName":name}
        if n<=35:
            e["label"]="P%d%s"%(n,half)
            lab="P%d%s"%(n,half)
            e["net"]=("base of %s, then V901 %s"%(BUF[lab],lab)) if lab in BUF else "V901 %s"%lab
        elif 36<=n<=38:
            e["label"]=None; e["net"]="not connected"
        elif 39<=n<=54:
            g=55-n; lab="%dG%s"%(g,half); e["label"]=lab
            e["net"]=("base of %s, then V901 %s"%(BUF[lab],lab)) if lab in BUF else "V901 %s"%lab
        elif n==55: e["label"]="VP"; e["net"]="VP (-31.4 V) from W901 pin 3"
        elif n in (56,57): e["label"]="DG"; e["net"]="DG (digital ground)"
        elif n==58:
            if half=="B": e["label"]="OSCO"; e["net"]="R906 10K to pin 59; also clock out to IC902 pin 59"
            else: e["label"]=None; e["net"]="not connected (no label printed)"
        elif n==59:
            e["label"]="OSCI"; e["net"]="R906 / C905 oscillator" if half=="B" else "clock from IC901 pin 58 (OSCO)"
        elif n==60: e["label"]="+5D"; e["net"]="+5D rail (CB901 pin 2 '+5V')"
        elif n==61: e["label"]="/FLR"; e["net"]="/FLR reset from CB901 pin 9 (R910 220K, C907, C904 to DG)"
        elif n==62:
            e["label"]="CEL"+half; e["net"]=("CEL1 (CB901 pin 13) via R925 470" if half=="A" else "CEL2 (CB901 pin 11) via R926 470")
        elif n==63: e["label"]="SCK"; e["net"]="SCK (CB901 pin 12) via R923 470"
        elif n==64: e["label"]="SDT"; e["net"]="SDT (CB901 pin 10) via R924 470"
        if n in volt: e["voltage"]=volt[n]
        out.append(e)
    return out
D["ics"]=[
 {"ref":"IC902","type":"LC75710NE","marking":"A","function":"FL Display Driver (as printed): dot-matrix vacuum-fluorescent display controller/driver with character generator; drives half A of V901 (upper text line 1GA-15GA and indicator grid 16GA)","package":"64-pin flat package (16 pins per side, drawn on the sheet)",
  "bbox":[3060,812,528,530],"region":"dsp3-fl-driver-a","pins":ic_pins("A"),"src":src([2920,690,790,760])},
 {"ref":"IC901","type":"LC75710NE","marking":"B","function":"FL Display Driver (as printed): drives half B of V901 (lower text line 1GB-16GB); carries the RC oscillator that clocks both drivers","package":"64-pin flat package",
  "bbox":[2340,3070,528,530],"region":"dsp3-fl-driver-b","pins":ic_pins("B"),"src":src([2180,2960,890,790])},
 {"ref":"U901","type":"SPS-424-1","function":"infrared remote-control receiver module","package":"3-terminal module",
  "bbox":[1171,4127,62,125],"region":"dsp3-remote-sensor","pins":[{"pin":None,"label":"VO","net":"REM -> CB901 pin 7"},{"pin":None,"label":"VC","net":"+5M (CB901 pin 4); C910 10/16 to G; also SW909"},{"pin":None,"label":"G","net":"DG"}],
  "note":"pin numbers are not printed, only the names VO / VC / G","src":src([1150,4100,110,170])}]

# ---------------------------------------------------------------- transistors
tr=[("Q908",[2327,1540],"16GA"),("Q909",[3977,1545],"P14A"),("Q910",[4072,1545],"P15A"),("Q901",[4165,1545],"P26A"),("Q916",[4260,1545],"P27A"),("Q915",[4354,1545],"P28A"),("Q914",[4509,1545],"P30A"),("Q913",[4602,1545],"P31A"),("Q912",[4696,1545],"P32A"),("Q911",[4788,1545],"P33A")]
D["transistors"]=[{"ref":r,"type":"C2412K (Q/R/S)","fullType":"2SC2412K (hFE rank Q, R or S)","polarity":"NPN","role":"emitter follower buffering display line %s (collector +5D, emitter to V901 with 82K to VP)"%l,"at":a,"region":"dsp3-anode-buffers","src":src()} for r,a,l in tr]

# ---------------------------------------------------------------- connectors
D["connectors"]=[
 {"ref":"W901","at":[838,2368],"bbox":[822,2275,36,190],"pinCount":6,"label":"#91  MAIN(3)  P-E73/J71  C-9","toBoard":"MAIN (3)","toRef":"CB109","toSheet":{"pdfPage":61,"grid":"C-9"},
  "pins":[{"pin":1,"signal":"FL2"},{"pin":2,"signal":"FL1"},{"pin":3,"signal":"VP"},{"pin":4,"signal":"PRV1"},{"pin":5,"signal":"DG"},{"pin":6,"signal":"FAN"}],
  "note":"Pin 1 is the FL2 end (filled triangle; '1' printed on the mating symbol). toRef CB109 is read from the MAIN sheet (pdfPage 61), which lists the same six signals and points back here as 'DSP(3) P-E70/J68 A-4'.","region":"dsp3-filament-supply","src":src([500,2260,360,220])},
 {"ref":"CB901","at":[5094,2908],"bbox":[5077,2706,33,404],"pinCount":13,"label":"52044  #4  FUNCTION(1)  P-E69/J67  A-6","toBoard":"FUNCTION (1)","toRef":"CB4","toSheet":{"pdfPage":57,"grid":"A-6"},
  "pins":[{"pin":13,"signal":"CEL1"},{"pin":12,"signal":"SCK"},{"pin":11,"signal":"CEL2"},{"pin":10,"signal":"SDT"},{"pin":9,"signal":"/FLR"},{"pin":8,"signal":"PSW"},{"pin":7,"signal":"REM"},{"pin":6,"signal":"PRV1"},{"pin":5,"signal":"KEY"},{"pin":4,"signal":"+5M"},{"pin":3,"signal":"G"},{"pin":2,"signal":"+5V"},{"pin":1,"signal":"FAN"}],
  "note":"Pin numbers follow the mating symbol: '13' at the CEL1 end and '1' at the FAN end on the DSP (3) side (FAN carries the double-circle pin-1 mark); the FUNCTION side is numbered the other way round (1 at CEL1). On the FUNCTION sheet the mate is CB4 (type 52045) and the line called '+5V' here is labelled '+FL' there. A mark that reads 'T2I' is printed under the connector at [5170,3160,45,25] (meaning not given).",
  "region":"dsp3-cpu-interface","src":src([4990,2680,560,470])},
 {"ref":"CB902","at":[5093,3738],"bbox":[5076,3707,34,63],"pinCount":2,"label":"PHL","toBoard":"DSP (4)","toRef":"W902","pins":[{"pin":2,"signal":"KEY"},{"pin":1,"signal":"G"}],"region":"dsp3-tape2-key","src":src([5020,3690,230,110])},
 {"ref":"W902","at":[5404,3738],"bbox":[5387,3707,33,63],"pinCount":2,"label":"(2-wire lead from CB902)","toBoard":"DSP (3)","toRef":"CB902","pins":[{"pin":2,"signal":"KEY"},{"pin":1,"signal":"G"}],"region":"dsp4-key-ladder","src":src([5210,3700,260,110])},
 {"ref":"CB701","at":[5671,2730],"bbox":[5640,2714,63,31],"pinCount":2,"label":"TRANS  P-E72/J70  K-3","toBoard":"TRANS (power transformer)","toSheet":{"pdfPage":60,"grid":"K-3"},"pins":[{"pin":1,"signal":"RE transformer lead -> SW701 upper pole (W701 in the 8 Ω position drawn)"},{"pin":2,"signal":"RE transformer lead -> SW701 lower pole (W702 in the 8 Ω position drawn)"}],
  "note":"C model only (circuit change s703). Pin 1 = right-hand contact (double circle). pdfPage 42 shows the two red (RE) leads on CB701 = 8 Ω tap pair.","region":"dsp6-transformer-tap-switch","src":src([5600,2500,140,250])},
 {"ref":"CB702","at":[5931,2730],"bbox":[5900,2714,63,31],"pinCount":2,"label":"TRANS  P-E72/J70  K-3","toBoard":"TRANS (power transformer)","toSheet":{"pdfPage":60,"grid":"K-3"},"pins":[{"pin":1,"signal":"BE transformer lead -> SW701 lower pole (W702 in the 4 Ω position)"},{"pin":2,"signal":"BE transformer lead -> SW701 upper pole (W701 in the 4 Ω position)"}],
  "note":"C model only (circuit change s703). Pin 1 = right-hand contact (double circle). pdfPage 42 shows the two blue (BE) leads on CB702 = 4 Ω tap pair.","region":"dsp6-transformer-tap-switch","src":src([5860,2500,140,250])},
 {"ref":"W701","at":[5800,2729],"pinCount":1,"label":"MAIN (3)  P-E73/J71  A-6","toBoard":"MAIN (3)","toSheet":{"pdfPage":61,"grid":"A-6"},"pins":[{"pin":1,"signal":"SW701 upper-pole common"}],"note":"C model only (circuit change s702). White (WH) lead to MAIN (3); electrically separate from W702.","region":"dsp6-transformer-tap-switch","src":src([5755,2500,90,250])},
 {"ref":"W702","at":[5800,3052],"pinCount":1,"label":"MAIN (3)  P-E73/J71  A-6","toBoard":"MAIN (3)","toSheet":{"pdfPage":61,"grid":"A-6"},"pins":[{"pin":1,"signal":"SW701 lower-pole common"}],"note":"C model only (circuit change s702). Second white (WH) lead to MAIN (3); NOT the same conductor as W701 - joining them would short the selected transformer winding.","region":"dsp6-transformer-tap-switch","src":src([5755,3040,90,230])}]

# ---------------------------------------------------------------- switches
D["switches"]=[
 {"ref":"SW901","type":"tact switch","purpose":"printed '-' of INPUT TRIM; DIAG name SET MENU - (see keyLadder)","at":[5582,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW902","type":"tact switch","purpose":"printed '+' of INPUT TRIM; DIAG name SET MENU + (see keyLadder)","at":[5676,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW903","type":"tact switch","purpose":"printed 'SET MENU'; DIAG name NEXT (see keyLadder)","at":[5770,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW904","type":"tact switch","purpose":"PROGRAM -","at":[5863,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW905","type":"tact switch","purpose":"PROGRAM +","at":[5956,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW906","type":"tact switch","purpose":"EFFECT","at":[6050,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW907","type":"tact switch","purpose":"INPUT MODE","at":[6144,3662],"region":"dsp4-key-ladder"},
 {"ref":"SW908","type":"tact switch","purpose":"TAPE2 MON. (KEY straight to G)","at":[4444,3503],"region":"dsp3-tape2-key"},
 {"ref":"SW909","type":"tact switch","purpose":"POWER SW (PSW to +5M while pressed)","at":[1084,3899],"region":"dsp3-power-switch"},
 {"ref":"SW701","type":"2-pole changeover slide switch SL14-22AM5F, part VZ075500 (VZ07550 in the market table), C model only","purpose":"IMPEDANCE SELECTOR, MAIN 4 Ω / 8 Ω: the two isolated poles connect W701 and W702 to the two RE leads at CB701 (8 Ω, position drawn) or the two BE leads at CB702 (4 Ω)","safety":True,"safetyNote":"Safety-marked part in the parts list (pdfPage 74, VZ075500).","at":[5785,2879],"region":"dsp6-transformer-tap-switch"}]
for s in D["switches"]: s["src"]=src()

D["diodes"]=[
 {"ref":"D901","type":"MTZJ5.1B","function":"5.1 V zener across +5D (cathode +5D, anode DG)","at":[2920,4235],"region":"dsp3-logic-supply","src":src()},
 {"ref":"D902","type":"MTZJ6.8B","function":"6.8 V zener from the filament centre node (cathode, -25.3 V) to VP (anode, -31.4 V): filament cut-off bias","at":[1018,2192],"region":"dsp3-filament-supply","src":src()}]

pas=[("R901","2.2","chip",[1303,928],"in series with C901, DG to EARTH"),("R902","47K","chip",[5910,3581],"key ladder"),("R903","18K","chip",[6002,3581],"key ladder"),("R904","8.2K","chip",[6097,3581],"key ladder"),("R905","4.7K","chip",[6189,3581],"key ladder"),
 ("R906","10K","chip",[2655,3912],"IC901 OSCO-OSCI"),("R907","3.3K","chip",[5632,3515],"key ladder"),("R908","6.8K","chip",[5727,3515],"key ladder"),("R909","4.3K","chip",[5770,3600],"key ladder, SW903"),("R910","220K","chip",[2775,4243],"/FLR to DG"),
 ("R913","82K","chip",[4150,1632],"Q901 emitter to VP"),("R920","47K","chip",[2278,2065],"V901 Fd (pins 126/127) to VP"),("R921","82K","chip",[2310,1895],"Q908 emitter to VP"),
 ("R923","470","chip",[4283,2750],"SCK series"),("R924","470","chip",[4283,2813],"SDT series"),("R925","470","chip",[4222,2720],"CEL1 series"),("R926","470","chip",[4222,2780],"CEL2 series"),
 ("R927","82K","chip",[3962,1632],"Q909 emitter to VP"),("R928","82K","chip",[4056,1632],"Q910 emitter to VP"),("R929","82K","chip",[4773,1632],"Q911 emitter to VP"),("R930","82K","chip",[4680,1632],"Q912 emitter to VP"),
 ("R931","82K","chip",[4586,1632],"Q913 emitter to VP"),("R932","82K","chip",[4493,1632],"Q914 emitter to VP"),("R933","82K","chip",[4338,1632],"Q915 emitter to VP"),("R934","82K","chip",[4244,1632],"Q916 emitter to VP"),
 ("R935","100","no mark (carbon film)",[966,2185],"FL1 to filament centre node"),("R936","100","no mark (carbon film)",[914,2185],"FL2 to filament centre node"),
 ("C901","0.1","polyester film",[1303,858],"DG to EARTH (with R901)"),("C902","0.1/25","no mark (ceramic)",[1406,1140],"+5D to DG"),("C903","0.1","ceramic tubular",[2312,2065],"Fd to VP, across R920"),("C904","0.1/25","no mark (ceramic)",[1345,1218],"/FLR to DG"),
 ("C905","33PCH","no mark (ceramic)",[2612,3972],"IC901 OSCI to DG"),("C906","0.1/25","no mark (ceramic)",[2712,4243],"+5D to DG"),("C907","0.1/25","no mark (ceramic)",[2837,4243],"/FLR to DG"),("C909","330/6.3","electrolytic",[2628,4243],"+5D to DG"),
 ("C910","10/16","electrolytic",[1558,4230],"+5M to G at U901"),("C911","0.1","ceramic tubular",[1111,2495],"FL1 to DG"),("C912","0.1","ceramic tubular",[1226,2495],"VP to DG"),("C913","0.1/25","no mark (ceramic)",[2280,1385],"+5D to DG"),
 ("C914","0.1","ceramic tubular",[1084,2052],"filament centre node to DG"),("C915","0.1","ceramic tubular",[1175,2195],"FL1 to DG")]
D["passives"]=[{"ref":r,"value":v,"mark":m,"at":a,"connects":c} for r,v,m,a,c in pas]
D["passivesNote"]={"text":"Complete list of resistors and capacitors drawn on this sheet (values as printed; capacitors in µF unless marked P = pF, the number after '/' is the voltage rating). 'mark' is this task's reading of the legend symbol printed next to the part. No R911, R912, R914-R919, R922, C908 are drawn.","kind":"derived","confidence":"medium","src":src()}

# ---------------------------------------------------------------- insets (IC data printed on the sheet)
D["insets"]=[
 {"id":"lc75710ne-pinout","title":"IC901, 902 : LC75710NE  FL Display Driver","bbox":[5500,400,720,830],"kind":"pin-out drawing",
  "pins":[{"pin":n,"name":nm} for n,nm in lc_pins],
  "note":"Pins 33-35 are printed 'AA33', 'AA34', 'AA35' on the drawing; the block diagram beside it names the anode outputs AM1-AM35, so these are AM33-AM35 (and they carry P33-P35 on the schematic). Pin 61 is printed RES with an overbar.","src":src([5500,400,720,830])},
 {"id":"lc75710ne-block","title":"LC75710NE block diagram","bbox":[5235,1290,1200,725],"kind":"block diagram",
  "pinsLeft":["DI","CL","CE","VDD","VSS","VFL","RES (overbar)","TEST","OSC I","OSC O"],
  "pinsRight":["AM1","AM2","AM35","AA1","AA2","AA3","AA4/G16","AA5/G15","AA6/G14","AA7/G13","AA8/G12","G11","G10","G2","G1"],
  "blocks":["CONTROL","SHIFT REGISTER","DC RAM","LATCH","CG ROM","CG ROM (second box; see note)","LATCH","ANODE DRIVER","ADDRESS REGISTER","ADDRESS COUNTER","AD RAM","BLINKCYCLE REGISTER","BLINK GENERATOR","DISPLAY REGISTER","DISPLAY CONTROL","DUTYCYCLE REGISTER","DUTY GENERATOR","GRID REGISTER","GRID CONTROL","INSTRUCTION DECODER","CONTROL","OSC","DIVIDER","TIMING GENERATOR","DECODER","GRID DRIVER"],
  "note":"Both character-generator boxes read 'CG ROM' on this scan; in the device one of them is normally the user-definable CG RAM. Marked uncertain.","uncertain":True,
  "beginner":"Inside each driver chip: serial data (DI, clocked by CL while CE is high) is shifted in; character codes are stored in a small display memory (DC RAM); a built-in table (CG ROM) turns each code into a 5x7 dot pattern; a clock (OSC, divider, timing generator) steps through the grids one at a time while the anode driver puts out the dot pattern for that position. Extra registers set blinking, brightness (duty cycle) and how many grids are scanned.",
  "src":src([5235,1290,1200,725])}]

# ---------------------------------------------------------------- tables / notes / symbols
D["tables"]=[
 {"title":"CIRCUIT CHANGES BY MARKET.","bbox":[5385,4040,1130,512],"legend":"X : NOT USED",
  "columns":["s","Parts Number","J","U, R, T","C","A, B, G"],
  "rows":[["701","SW701","X","X","VZ07550","X"],["702","W701, 702","X","X","V206760","X"],["703","CB701, 702","X","X","LA00239","X"],["","PWB","XU338","XU338","XU338","XU338"],["","PCB","VZ80160","VZ80170","V206750","VZ80180"]],
  "explains":"Which parts differ between market versions. The numbers 701-703 match the small marks 's701', 's702', 's703' printed next to SW701, W701/W702 and CB701/CB702 on DSP (6): those parts exist only on the Canadian (C) model. The last two rows give the bare board (PWB) and assembled board (PCB) part numbers per market. Three blank rows are printed between row 703 and the PWB row. Part numbers are printed without their final digit (the parts list on pdfPage 82 prints e.g. V2067500, VZ801700).",
  "src":src([5385,4040,1130,512])},
 {"title":"RESISTOR","bbox":[5255,2075,635,345],"columns":["REMARKS","PARTS NAME"],
  "rows":[["NO MARK","CARBON FILM RESISTOR (P=5)"],["square with diagonal line","CARBON FILM RESISTOR (P=10)"],["open triangle","METAL OXIDE FILM RESISTOR"],["hatched triangle","METAL FILM RESISTOR"],["crossed square","METAL PLATE RESISTOR"],["half-filled square","FIRE PROOF CARBON FILM RESISTOR"],["open square","CEMENT MOLDED RESISTOR"],["circle with diagonal line","SEMI VARIABLE RESISTOR"],["filled square","CHIP RESISTOR"]],
  "explains":"Legend for the small symbols printed next to resistor reference numbers. The REMARKS column contains drawn symbols; they are described in words here.","src":src([5255,2075,635,345])},
 {"title":"CAPACITOR","bbox":[6015,2075,720,410],"columns":["REMARKS","PARTS NAME"],
  "rows":[["NO MARK","ELECTROLYTIC CAPACITOR"],["circle with cross","TANTALUM CAPACITOR"],["NO MARK","CERAMIC CAPACITOR"],["circle with filled centre","CERAMIC TUBULAR CAPACITOR"],["double circle","POLYESTER FILM CAPACITOR"],["open circle","POLYSTYRENE FILM CAPACITOR"],["circle with vertical line","MICA CAPACITOR"],["circle with P","POLYPROPYLENE FILM CAPACITOR"],["hatched/filled circle","SEMICONDUCTIVE CERAMIC CAPACITOR"],["circle with S","POLYPHENYLENE SULFIDE FILM CAPACITOR"]],
  "explains":"Legend for the symbols printed next to capacitor reference numbers. The first two rows share the polarised capacitor symbol drawn at the right of the table, the remaining rows the plain capacitor symbol.","src":src([6015,2075,720,410])},
 {"title":"NOTICE (model)","bbox":[6300,2725,335,325],"columns":["code","model"],
  "rows":[["(J)","JAPANESE"],["(U)","U.S.A"],["(C)","CANADIAN"],["(R)","GENERAL"],["(A)","AUSTRALIAN"],["(B)","BRITISH"],["(G)","EUROPEAN"],["(T)","CHINA"],["(L)","SINGAPORE"]],
  "explains":"Market codes used in value tables and circuit-change tables on the schematic sheets.","src":src([6300,2725,335,325])}]
D["notes"]=[
 {"text":"All voltages are measured with a 10MΩ/DC electric volt meter.","plain":"Every voltage printed on the sheet was measured with a digital multimeter (10 MΩ input) on its DC range. Use the same kind of meter: an old low-impedance analogue meter will read low on the high-resistance display lines.","bbox":[860,4588,1010,45]},
 {"text":"Components having special characteristics are marked △ and must be replaced with parts having specifications equal to those originally installed.","plain":"Parts marked with a warning triangle are safety-critical. Replace them only with the exact original type and rating. (No part on this particular sheet carries the triangle.)","bbox":[860,4630,1040,130]},
 {"text":"Schematic diagram is subject to change without notice.","plain":"Yamaha may have changed the circuit during production, so a real board can differ slightly from this drawing.","bbox":[860,4750,860,45]},
 {"text":"(Japanese text at [2740,4590,1300,180] repeats the three notes above.)","kind":"derived","bbox":[2740,4590,1300,180]}]
for n in D["notes"]: n["src"]=src(n["bbox"])
D["symbols"]=[
 {"symbol":"~ (wave sign beside a pin)","meaning":"No DC voltage is printed for this line; it carries display pulses whose average depends on what is shown.","kind":"derived","confidence":"medium"},
 {"symbol":"filled triangle / double circle on a connector contact","meaning":"marks pin 1 of the connector","kind":"derived","confidence":"medium"},
 {"symbol":"#91, #4","meaning":"cable/connection numbers; the same number is printed at the other end of the cable on the mating sheet","kind":"derived","confidence":"medium"},
 {"symbol":"P-E73/J71, P-E69/J67, P-E72/J70 + boxed letter-number","meaning":"cross-reference to another schematic sheet by its printed sheet code (E-73/J-71 = MAIN, pdfPage 61; E-69/J-67 = FUNCTION, pdfPage 57; E-72/J-70 = VIDEO, pdfPage 60) and the grid square on that sheet","kind":"derived","confidence":"high"},
 {"symbol":"s701, s702, s703","meaning":"circuit-change marks keyed to the 'CIRCUIT CHANGES BY MARKET' table","kind":"derived","confidence":"high"},
 {"symbol":"filled square next to a resistor reference","meaning":"CHIP RESISTOR (from the RESISTOR legend on this sheet)"},
 {"symbol":"circle with filled centre next to a capacitor reference","meaning":"CERAMIC TUBULAR CAPACITOR (from the CAPACITOR legend on this sheet)"},
 {"symbol":"EARTH (ground symbol outside the board frame)","meaning":"connection to the metal chassis","kind":"derived","confidence":"high"}]
for s in D["symbols"]: s["src"]=src()

D["signalPaths"]=[
 {"id":"display-data","name":"Text and indicators: main computer to the glowing dots",
  "beginner":"The main computer decides what the display should say and sends it as a stream of bits. Each of the two driver chips listens only when its own 'enable' wire is raised. The chips then redraw the display continuously by themselves until new data arrives.",
  "steps":[{"region":"dsp3-cpu-interface","what":"SCK (clock), SDT (data), CEL1/CEL2 (chip enables) and /FLR (reset) arrive on CB901 and pass through 470 Ω series resistors","refs":["CB901","R923","R924","R925","R926"]},
   {"region":"dsp3-fl-driver-a","what":"IC902 stores the upper-line characters and indicator bits and scans grids 1GA-16GA","refs":["IC902"]},
   {"region":"dsp3-fl-driver-b","what":"IC901 stores the lower-line characters and scans grids 1GB-16GB; its RC oscillator times both chips","refs":["IC901","R906","C905"]},
   {"region":"dsp3-anode-buffers","what":"grid 16GA and nine indicator anodes get extra drive from emitter followers","refs":["Q901","Q908","Q909","Q910","Q911","Q912","Q913","Q914","Q915","Q916"]},
   {"region":"dsp3-fl-tube","what":"a dot glows when its grid and its anode are both pulled up to about +5 V while the filament emits electrons; otherwise both rest at VP (-31.4 V), below the filament (-25 V), and the dot is dark","refs":["V901"]}]},
 {"id":"display-power","name":"Display supplies: filament heating and negative VP",
  "beginner":"Three things must be present for any light at all: the filament heater voltage, the negative VP supply and the 5 V logic supply.",
  "steps":[{"region":"dsp3-filament-supply","what":"FL1/FL2 (AC from the transformer via MAIN (3)) heat the filament; R935/R936/D902 hold the filament about 6 V above VP","refs":["W901","R935","R936","D902"]},
   {"region":"dsp3-filament-supply","what":"VP (-31.4 V from the -VP regulator on MAIN (3)) feeds pin 55 of both drivers and every 82 kΩ pull-down","refs":["W901","C912"]},
   {"region":"dsp3-logic-supply","what":"+5D (5.1 V from FUNCTION via CB901 '+5V') feeds pin 60 of both drivers and the buffer collectors","refs":["C909","C906","D901"]}]},
 {"id":"key-input","name":"Front keys to the main computer",
  "beginner":"Each key puts a different resistance between the KEY wire and ground; the computer measures the resulting voltage.",
  "steps":[{"region":"dsp4-key-ladder","what":"a pressed key selects a tap on the resistor chain R902-R909","refs":["SW901","SW902","SW903","SW904","SW905","SW906","SW907"]},
   {"region":"dsp3-tape2-key","what":"KEY and G cross to DSP (3) on the 2-wire lead; TAPE 2 MON adds the 0 Ω position","refs":["W902","CB902","SW908"]},
   {"region":"dsp3-cpu-interface","what":"KEY leaves on CB901 pin 5 for the A/D input of the main CPU on FUNCTION (pull-up there)","refs":["CB901"]}]},
 {"id":"remote-and-power-key","name":"Remote sensor and POWER key to the main computer",
  "beginner":"Both work from the standby 5 V supply (+5M), which is present whenever the mains plug is in, so the amplifier can be woken up.",
  "steps":[{"region":"dsp3-remote-sensor","what":"U901 turns infrared flashes into pulses on REM","refs":["U901","C910"]},
   {"region":"dsp3-power-switch","what":"SW909 pulls PSW up to +5M while pressed","refs":["SW909"]},
   {"region":"dsp3-cpu-interface","what":"REM (pin 7) and PSW (pin 8) go to the main CPU on FUNCTION","refs":["CB901"]}]}]
D["crossSheet"]=[
 {"signal":"FL1, FL2 (display filament AC)","leavesVia":"W901 pins 2, 1","goesTo":"MAIN (3) CB109 - MAIN sheet (pdfPage 61, E-73/J-71): transformer filament winding through R112 2.2 Ω; 'AC6.9V' printed there"},
 {"signal":"VP (-31.4 V here; -31.7 V printed on the MAIN sheet)","leavesVia":"W901 pin 3","goesTo":"MAIN (3) '-VP REGULATOR' (Q103 B1375, D104 MTZJ30D) - MAIN sheet (pdfPage 61)"},
 {"signal":"DG","leavesVia":"W901 pin 5","goesTo":"MAIN (3) CB109 - MAIN sheet (pdfPage 61)"},
 {"signal":"PRV1 (power-supply voltage detection, passes through DSP (3))","leavesVia":"W901 pin 4 -> CB901 pin 6","goesTo":"from MAIN (3) (pdfPage 61) to the main CPU 'PRV' A/D input on FUNCTION (pdfPage 57)"},
 {"signal":"FAN (fan control, passes through DSP (3))","leavesVia":"CB901 pin 1 -> W901 pin 6","goesTo":"from the main CPU 'FAN' output on FUNCTION (pdfPage 57) to the fan drive on MAIN (3) (pdfPage 61)"},
 {"signal":"CEL1, CEL2, SCK, SDT, /FLR (display serial bus and reset)","leavesVia":"CB901 pins 13, 11, 12, 10, 9","goesTo":"FUNCTION (1) CB4 - FUNCTION sheet (pdfPage 57, E-69/J-67), main CPU HD64F3337YF16"},
 {"signal":"PSW (POWER key), REM (remote pulses), KEY (analogue key level)","leavesVia":"CB901 pins 8, 7, 5","goesTo":"FUNCTION (1) CB4 - FUNCTION sheet (pdfPage 57); KEY = main CPU pin 32 with 10 kΩ pull-up R11"},
 {"signal":"+5M (standby 5 V), +5V (display logic 5 V; called '+FL' on the FUNCTION sheet), G","leavesVia":"CB901 pins 4, 2, 3","goesTo":"FUNCTION (1) CB4 - FUNCTION sheet (pdfPage 57)"},
 {"signal":"transformer tap pair(s), C model","leavesVia":"CB701, CB702","goesTo":"TRANS - referenced as P-E72/J70 K-3 (VIDEO sheet, pdfPage 60)"},
 {"signal":"selected transformer tap pair (one end on each lead), C model","leavesVia":"W701, W702 (two separate wires)","goesTo":"MAIN (3) - MAIN sheet (pdfPage 61), grid A-6"},
 {"signal":"display pin map / anode and indicator assignment","leavesVia":"-","goesTo":"DISPLAY DATA, pdfPage 23-24 (manual pages 21-22)"},
 {"signal":"KEY standard values","leavesVia":"-","goesTo":"DIAG menu 9 'REC KEY THM', pdfPage 21"}]
for c in D["crossSheet"]: c["src"]=src(); c["kind"]="derived"; c["confidence"]="medium"; c["basis"]="connector labels on this sheet, checked against the mating sheet where named"
json.dump(D,open(ROOT+'data/manual/schematic-p58.json','w'),ensure_ascii=False,indent=2)
print('written',len(D["regions"]),len(D["ics"]),len(D["connectors"]),len(D["display"]["pins"]),len(D["passives"]))
