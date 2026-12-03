# -*- coding: utf-8 -*-
# T13 page 59 builder part c: components, connectors, tables, paths -> data/manual/schematic-p59.json
import json
P=59; MP="71"
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
D=json.load(open(ROOT+'work/tmp/T13-p59-part1.json'))
OPA=[(1,"OUT1"),(2,"-IN1"),(3,"+IN1"),(4,"-VCC"),(5,"+IN2"),(6,"-IN2"),(7,"OUT2"),(8,"+VCC")]
D["ics"]=[
 {"ref":"IC801","type":"NJM2068LD","function":"dual low-noise op-amp: tone amplifiers front L (pins 5/6/7) and front R (pins 3/2/1)","package":"SIP-8 (8-pin single-in-line; the sheet's pin-out inset 'IC801, 803 : NJM2068L' draws contacts 1-8 in one row)","bbox":[1195,2600,160,620],"region":"tc1-tone-amp-l",
  "units":[{"unit":"L","pins":"5/6/7","at":[1246,2680],"region":"tc1-tone-amp-l"},{"unit":"R","pins":"3/2/1","at":[1255,3149],"region":"tc1-tone-amp-r"}],
  "pins":[{"pin":1,"label":"OUT1","net":"R tone-amp output -> C813 -> RO1","voltage":"0"},{"pin":2,"label":"-IN1","net":"R816/C811 feedback, C812 -> R-","voltage":"0"},{"pin":3,"label":"+IN1","net":"R808 390k bias, from C806 (R+2 path)","voltage":"0"},{"pin":4,"label":"-VCC","net":"-15 via R838","voltage":"-14.3"},
          {"pin":5,"label":"+IN2","net":"R801 390k bias, from C803 (L+2 path)","voltage":"0"},{"pin":6,"label":"-IN2","net":"R811/C809 feedback, C810 -> L-","voltage":"0"},{"pin":7,"label":"OUT2","net":"L tone-amp output -> C808 -> LO1","voltage":"0"},{"pin":8,"label":"+VCC","net":"+15 via R839","voltage":"14.4"}],"src":src([1195,2600,160,620])},
 {"ref":"IC803","type":"NJM2068LD","function":"dual op-amp: centre tone amplifier (pins 3/2/1) and centre post-amplifier x3.2 (pins 5/6/7)","package":"SIP-8 (8-pin single-in-line, same NJM2068L inset as IC801)","bbox":[1200,3440,140,110],"region":"tc1-tone-amp-center",
  "units":[{"unit":"centre tone amp","pins":"3/2/1","at":[1255,3502],"region":"tc1-tone-amp-center"},{"unit":"centre post-amp","pins":"5/6/7","at":[2165,3489],"region":"tc1-center-post-amp"}],
  "pins":[{"pin":1,"label":"OUT1","net":"C814 -> CO1","voltage":"0"},{"pin":2,"label":"-IN1","net":"R817/C815, C816 -> C-","voltage":"0"},{"pin":3,"label":"+IN1","net":"TIC (DC-coupled), R809 180k to E","voltage":"0"},{"pin":4,"label":"-VCC","net":"-15","voltage":"-14.3"},{"pin":5,"label":"+IN2","net":"CO2 via C821, R834 47k"},{"pin":6,"label":"-IN2","net":"R871 3.3k // C854 to pin 7; R872 1.5k + C853 to E"},{"pin":7,"label":"OUT2","net":"TOC (CB801 pin 7)"},{"pin":8,"label":"+VCC","net":"+15","voltage":"14.4"}],
  "note":"bbox is the first (tone-amp) unit; the second unit is drawn at about (2165,3489).","src":src([1200,3440,140,110])},
 {"ref":"IC802","type":"uPC4570HA","function":"dual op-amp as unity-gain buffers L (4/3/2) and R (6/7/8)","package":"SIP-9 (pin-out inset on sheet)","bbox":[2120,2560,130,680],"region":"tc1-buffer-lr",
  "units":[{"unit":"L","pins":"4/3/2","at":[2165,2622]},{"unit":"R","pins":"6/7/8","at":[2178,3175]}],
  "pins":[{"pin":1,"label":"Vcc","net":"+15","voltage":"14.4"},{"pin":2,"label":"Vo1","net":"TOL; to pin 3; C831 to headphone branch"},{"pin":3,"label":"-Vin1","net":"pin 2 (follower)"},{"pin":4,"label":"+Vin1","net":"LO2 via C824, R836 47k"},{"pin":5,"label":"VEE","net":"-15","voltage":"-14.3"},{"pin":6,"label":"+Vin2","net":"RO2 via C827, R837 47k"},{"pin":7,"label":"-Vin2","net":"pin 8 (follower)"},{"pin":8,"label":"Vo2","net":"TOR; C834 to headphone branch"},{"pin":9,"label":"Vcc","net":"+15","voltage":"14.4"}],"src":src([2120,2560,130,680])},
 {"ref":"IC804","type":"NJM4556AL","function":"dual high-current op-amp: headphone amplifier L/R, gain 8.5","package":"SIP-8 per the inset title 'NJM4556AL' (inset shows the 8-pin dual op-amp pin-out shared with NJM2068L)","bbox":[3200,2680,140,460],"region":"tc1-phones-amp",
  "units":[{"unit":"L","at":[3270,2735]},{"unit":"R","at":[3270,3080]}],
  "pins":[],"note":"Pin numbers are not printed at the IC804 symbols; inputs and outputs are marked 'O' (0 V). Supply +11.8 V / -11.7 V.","src":src([3200,2680,140,460])},
 {"ref":"IC302","type":"LB1641","function":"bidirectional DC motor driver for the motorised VOLUME pot","package":"SIP-10","bbox":[5319,2352,62,296],"region":"tc4-motor-drive",
  "pins":[{"pin":1,"label":"GND","net":"G","voltage":"0"},{"pin":2,"label":"OUT1","net":"VUO","voltage":"0.5"},{"pin":3,"label":"P1","net":"C303 to pin 9","voltage":"0.7"},{"pin":4,"label":"VZ","net":"D302 MTZJ5.1B to G","voltage":"0.7"},{"pin":5,"label":"IN1","net":"VUP","voltage":"4.4"},{"pin":6,"label":"IN2","net":"VDN","voltage":"4.4"},{"pin":7,"label":"VCC1","net":"+10","voltage":"9.1"},{"pin":8,"label":"VCC2","net":"+10","voltage":"9.1"},{"pin":9,"label":"P2","net":"C303 to pin 3","voltage":"0.7"},{"pin":10,"label":"OUT2","net":"VDO","voltage":"0.5"}],"src":src([5319,2352,62,296])}]
D["transistors"]=[
 {"ref":"Q801","type":"D1915F(S/T)","fullType":"2SD1915F","polarity":"NPN","role":"AUDIO MUTE shunt L (-20 dB via R844 110 ohm), base from AMT","at":[2607,2837],"region":"tc1-audio-mute","voltages":{"B":"-13.8","C":"0","E":"0"}},
 {"ref":"Q802","type":"D1915F(S/T)","fullType":"2SD1915F","polarity":"NPN","role":"AUDIO MUTE shunt R","at":[2607,2966],"region":"tc1-audio-mute","voltages":{"B":"-13.8","C":"0","E":"0"}},
 {"ref":"Q803","type":"D1915F(S/T)","fullType":"2SD1915F","polarity":"NPN","role":"H.P. MUTE shunt L, base from /HMT","at":[2862,2804],"region":"tc1-hp-mute","voltages":{"B":"0.7","C":"0","E":"0"}},
 {"ref":"Q804","type":"D1915F(S/T)","fullType":"2SD1915F","polarity":"NPN","role":"H.P. MUTE shunt R","at":[2862,3008],"region":"tc1-hp-mute","voltages":{"B":"0.7","C":"0","E":"0"}}]
for t in D["transistors"]:
    t["note"]="'(S/T)' is the printed hFE rank (S or T acceptable). Polarity NPN from the 2SD prefix and the symbol."
def pins(lst): return [{"pin":p,"signal":s} for p,s in lst]
cb802=["G","REC","E","CO2","CO1","C-","E","RO2","RO1","R-","R+2","R+1","E","LO2","LO1","L-","L+1","L+2"]
D["connectors"]=[
 {"ref":"W805","at":[502,1462],"bbox":[485,1385,40,155],"pinCount":5,"label":"DA140KR  #85  VIDEO(3) P-E72/J70 J-5","toBoard":"VIDEO (3)","toSheet":{"pdfPage":60,"grid":"J-5"},"pins":pins([(1,"+15"),(2,"-15"),(3,"-5V"),(4,"+5D2"),(5,"+5D1")]),"region":"tc1-power-and-function-connectors","src":src([480,1370,120,190])},
 {"ref":"CB801","at":[504,2202],"bbox":[488,1912,33,580],"pinCount":19,"label":"52044  #8  FUNCTION P-E69/J67 K-2","toBoard":"FUNCTION","toRef":"CB8","toSheet":{"pdfPage":57,"grid":"K-2"},
  "pins":pins(list(enumerate(["REC","/HPI","/HMT","G","AMT","E","TOC","TOR","TOL","E","TIC","TIR","TIL","E","-5V","+5D2","+5D1","-15","+15"],1))),
  "note":"Pin 1 (double circle) = REC at the top. The FUNCTION mate CB8 (52045) is numbered from the other end (its pin 1 = +15) and prints HMT without the slash.","region":"tc1-power-and-function-connectors","src":src([470,1900,120,600])},
 {"ref":"CB802","at":[2050,1056],"bbox":[2034,780,32,552],"pinCount":18,"label":"53290","toBoard":"TONECON (2)","toRef":"CB803","pins":pins(list(enumerate(cb802,1))),"note":"pin 1 (double circle) = G at the bottom; pin 18 = L+2 at the top","region":"tc2-board-link","src":src([2000,760,80,600])},
 {"ref":"CB803","at":[2177,1056],"bbox":[2161,780,32,552],"pinCount":18,"label":"52418","toBoard":"TONECON (1)","toRef":"CB802","pins":pins(list(enumerate(cb802,1))),"region":"tc2-board-link","src":src([2140,760,80,600])},
 {"ref":"W804A","at":[3804,2920],"bbox":[3788,2860,32,120],"pinCount":4,"label":"DA100KR  #84","toBoard":"TONECON (7)","toRef":"CB805","pins":pins([(1,"/HPI"),(2,"HR"),(3,"HE"),(4,"HL")]),"region":"tc1-phones-amp","src":src([3700,2840,140,150])},
 {"ref":"CB805","at":[4073,2920],"bbox":[4057,2860,32,120],"pinCount":4,"label":"PHI","toBoard":"TONECON (1)","toRef":"W804A","pins":pins([(1,"/HPI"),(2,"HR"),(3,"HE"),(4,"HL")]),"note":"type text printed as 'PHI' (reading uncertain; the TONECON (4) connector CB302 carries 'PHL')","uncertain":True,"region":"tc7-phones-jack","src":src([4040,2840,80,160])},
 {"ref":"CB302","at":[4923,2858],"bbox":[4907,2797,32,122],"pinCount":4,"label":"PHL  #23  VIDEO(3) P-E72/J70 J-5","toBoard":"VIDEO (3)","toSheet":{"pdfPage":60,"grid":"J-5"},"pins":pins([(1,"PRV2"),(2,"+10"),(3,"G"),(4,"+5V")]),"region":"tc4-motor-drive","src":src([4740,2700,200,240])},
 {"ref":"CB301","at":[4925,3272],"bbox":[4909,3120,32,305],"pinCount":10,"label":"52044  #3  FUNCTION P-E69/J67 A-5","toBoard":"FUNCTION","toRef":"CB3","toSheet":{"pdfPage":57,"grid":"A-5"},"pins":pins([(1,"+5V"),(2,"VDO"),(3,"VUO"),(4,"VDN"),(5,"VUP"),(6,"G"),(7,"PRV2"),(8,"IPA"),(9,"IPB"),(10,"+10")]),
  "note":"The mating-cable symbol beside CB301 is drawn with only nine rows (numbered 9 at IPB .. 1 at +5V); the FUNCTION sheet shows CB3 with 10 pins, pin 1 = +10. Doubt recorded.","uncertain":True,"region":"tc4-input-selector","src":src([4740,3100,200,340])}]
def tcon(ref,y,xs,labels,pin1,to,toSheet,label):
    n=len(xs)
    order=list(range(1,n+1)) if pin1=="left" else list(range(n,0,-1))
    return {"ref":ref,"at":[(xs[0]+xs[-1])//2,y],"bbox":[xs[0]-16,y-16,xs[-1]-xs[0]+32,32],"pinCount":n,"label":label,"toBoard":to,"toSheet":toSheet,
            "pins":sorted([{"pin":order[i],"signal":labels[i]} for i in range(n)],key=lambda p:p["pin"]),"note":"pin 1 at the %s end"%pin1,"region":"tc5-interconnect","src":src([xs[0]-20,y-200 if y<1000 else y-20,xs[-1]-xs[0]+40,220])}
D["connectors"]+= [
 tcon("CB504",783,[3953,3985,4015,4045,4076,4107,4137,4167,4199,4229],["E","V3RL","V2RL","V3L","V2L","V1L","LDL","TVL","V1RL","E"],"left","DSP (5)",{"pdfPage":54,"grid":"D-8"},"52418  DSP(5) P-E66/J64 D-8"),
 tcon("CB501",783,[4380,4412,4441,4471,4501,4532,4562,4593,4623,4654],["E","V3RR","V2RR","V3R","V2R","V1R","LDR","V1RR","TVR","E"],"left","DSP (5)",{"pdfPage":54,"grid":"E-8"},"52418  DSP(5) P-E66/J64 E-8"),
 tcon("CB505",1636,[3893,3924,3954,3985,4015,4046,4076,4108,4138,4169],["E","V3RL","V3RR","V2RL","V2RR","V3L","V2L","V1L","LDL","E"],"right","VIDEO (4)",{"pdfPage":60,"grid":"J-9"},"52418  VIDEO(4) P-E72/J70 J-9"),
 tcon("CB502",1636,[4382,4413,4443,4472,4502,4533,4562,4593,4624,4655],["E","V1RL","V1RR","V3R","V2R","V1R","LDR","TVL","TVR","E"],"right","VIDEO (4)",{"pdfPage":60,"grid":"K-9"},"52418  VIDEO(4) P-E72/J70 K-9")]
D["connectors"]+=[
 {"ref":"W801","at":[5626,722],"bbox":[5610,676,32,92],"pinCount":3,"label":"PH6002SYE  #81  VIDEO(1) P-E72/J70 C-6","toBoard":"VIDEO (1)","toSheet":{"pdfPage":60,"grid":"C-6"},"pins":pins([(1,"AXC"),(2,"VE"),(3,"AXY")]),"region":"tc6-video-aux-jacks","src":src([5560,660,700,120])},
 {"ref":"W802","at":[5626,848],"bbox":[5610,820,32,58],"pinCount":2,"label":"PH6501SYE  #82  VIDEO(2) P-E72/J70 B-2","toBoard":"VIDEO (2)","toSheet":{"pdfPage":60,"grid":"B-2"},"pins":pins([(1,"VE"),(2,"AXV")]),"region":"tc6-video-aux-jacks","src":src([5560,800,700,100])},
 {"ref":"W803","at":[5626,975],"bbox":[5610,930,32,92],"pinCount":3,"label":"PH7002SRE  #83  DSP(5) P-E66/J64 E-1","toBoard":"DSP (5)","toSheet":{"pdfPage":54,"grid":"E-1"},"pins":pins([(1,"AXR"),(2,"AXE"),(3,"AXL")]),"region":"tc6-video-aux-jacks","src":src([5560,910,700,130])},
 {"ref":"J881-J884","at":[3318,1312],"bbox":[3290,1185,60,255],"pinCount":4,"label":"J883, J884, J881, J882 (wire jumpers)","toBoard":"TONECON (3)","pins":[{"pin":"J883","signal":"REC"},{"pin":"J884","signal":"REC"},{"pin":"J881","signal":"G"},{"pin":"J882","signal":"G"}],"note":"Jumper wires linking TONECON (2) to TONECON (3) (pairs in parallel).","region":"tc3-recout-selector","src":src([3290,1185,60,255])}]
D["jacks"]=[
 {"ref":"PJ801","label":"VIDEO AUX L","type":"YKC21 series RCA (3-way)","at":[5626,1189],"region":"tc6-video-aux-jacks"},
 {"ref":"PJ801","label":"VIDEO AUX R","at":[5626,1392],"region":"tc6-video-aux-jacks"},
 {"ref":"PJ801","label":"VIDEO AUX V (composite)","at":[5626,1596],"region":"tc6-video-aux-jacks"},
 {"ref":"JK801","label":"VIDEO AUX S (S-video)","type":"YKF51-53XX","at":[5628,1817],"region":"tc6-video-aux-jacks"},
 {"ref":"JK802","label":"PHONES","type":"HLJ5307-01-4160","at":[4520,2955],"region":"tc7-phones-jack","note":"tip HL, ring HR, sleeve HE, switch contact /HPI (plug detect)"}]
D["trimmers"]=[
 {"ref":"VR801","value":"16KSX3","kind":"front-panel control","purpose":"BASS (3 gangs: L, R, C)","at":[2758,965],"gangs":[{"gang":"L","at":[2758,648]},{"gang":"R","at":[2758,965]},{"gang":"C","at":[2758,1288]}],"region":"tc2-tone-network-lr"},
 {"ref":"VR802","value":"20KSX3","kind":"front-panel control","purpose":"TREBLE (3 gangs, centre-tapped; 'MIN' marked)","at":[3000,979],"gangs":[{"gang":"L","at":[3000,639]},{"gang":"R","at":[3000,979]},{"gang":"C","at":[3000,1302]}],"region":"tc2-tone-network-lr"},
 {"ref":"VR803","value":"30KMN","kind":"front-panel control","purpose":"BALANCE (printed 'BALLANCE'), L and R gangs","at":[3198,880],"gangs":[{"gang":"L","at":[3198,825]},{"gang":"R","at":[3198,937]}],"region":"tc2-balance"}]
D["switches"]=[
 {"ref":"SW801","type":"push switch, 2-pole","purpose":"BASS EXTENSION (drawn in the OFF / bypass position)","at":[2545,790],"sections":[{"ch":"L","at":[2551,638]},{"ch":"R","at":[2538,945]}],"region":"tc2-bass-extension"},
 {"ref":"SW803","type":"rotary switch","purpose":"REC OUT selector (positions VIDEO AUX, DVD/VCR3, VCR2, TV/DBS, LD, SOURCE, CD; an eighth DUMMY position is crossed out)","at":[3612,1320],"region":"tc3-recout-selector"},
 {"ref":"SW301","type":"EC16B12202 rotary encoder","purpose":"INPUT SELECTOR (PHONO, CD, TUNER, MD/TAPE1, LD, TV/DBS, VCR1, VCR2, DVD/VCR3, V-AUX)","at":[5678,3508],"region":"tc4-input-selector"}]
D["diodes"]=[
 {"ref":"D801","type":"1SR139-400T32","purpose":"+ supply diode for IC804 (12.5 V -> 11.8 V)","at":[3162,2599],"region":"tc1-phones-amp"},
 {"ref":"D802","type":"1SR139-400T32","purpose":"- supply diode for IC804 (-12.4 V -> -11.7 V)","at":[3162,3207],"region":"tc1-phones-amp"},
 {"ref":"D302","type":"MTZJ5.1B","purpose":"5.1 V zener on IC302 VZ pin (output voltage reference)","at":[5503,2588],"region":"tc4-motor-drive"}]
D["resistorLadders"]=[{"id":"recout-ladder","switch":"SW803","line":"REC (CB801 pin 1)","pullUp":"10 k on FUNCTION (per the FUNCTION sheet, pdfPage 57)",
 "positions":[
  {"position":"VIDEO AUX","rToG":"0","fraction":"0 %","diagValue":0},
  {"position":"DVD/VCR3","rToG":"1.2 k (R825)","fraction":"10.7 %","diagValue":10},
  {"position":"VCR2","rToG":"2.4 k (+R824)","fraction":"19.4 %","diagValue":20},
  {"position":"TV/DBS","rToG":"4.2 k (+R823)","fraction":"29.6 %","diagValue":30},
  {"position":"LD","rToG":"6.9 k (+R822)","fraction":"40.8 %","diagValue":40},
  {"position":"SOURCE","rToG":"10.2 k (+R821)","fraction":"50.5 %","diagValue":50},
  {"position":"CD","rToG":"14.9 k (+R820)","fraction":"59.8 %","diagValue":60,"note":"DIAG names this 'TAPE1-CD'"},
  {"position":"DUMMY","rToG":"(crossed out on the sheet)","diagValue":None}],
 "kind":"derived","confidence":"high","basis":"ladder values read on this sheet; 'Standard value of REC OUT position' table in DIAG (pdfPage 21); 10 k pull-up on pdfPage 57. Fraction = R/(R+10k).",
 "src":src([3290,760,470,820])}]
D["insets"]=[
 {"id":"njm2068-njm4556-pinout","title":"IC801, 803 : NJM2068L / IC804 : NJM4556AL  Dual OP-Amp","bbox":[870,960,480,360],"kind":"pin-out drawing","pins":[{"pin":p,"name":n} for p,n in OPA],"src":src([870,960,480,360])},
 {"id":"upc4570ha-pinout","title":"IC802 : uPC4570HA  Dual OP-Amp","bbox":[870,1370,480,300],"kind":"pin-out drawing","pins":[{"pin":p,"name":n} for p,n in [(1,"Vcc"),(2,"Vo1"),(3,"-Vin1"),(4,"+Vin1"),(5,"VEE"),(6,"+Vin2"),(7,"-Vin2"),(8,"Vo2"),(9,"Vcc")]],"src":src([870,1370,480,300])},
 {"id":"lb1641-pinout","title":"IC302 : LB1641  Motor Driver","bbox":[5985,1720,560,540],"kind":"block diagram with pin-out","pins":[{"pin":p,"name":n} for p,n in [(1,"GND"),(2,"OUT1"),(3,"P1"),(4,"VZ"),(5,"IN1"),(6,"IN2"),(7,"VCC1"),(8,"VCC2"),(9,"P2"),(10,"OUT2")]],"blocks":["PRE DRIVER","INPUT LOGIC"],"src":src([5985,1720,560,540])}]
D["tables"]=[
 {"title":"NOTICE (model)","bbox":[6030,2365,340,310],"columns":["code","model"],"rows":[["(J)","JAPANESE"],["(U)","U.S.A"],["(C)","CANADIAN"],["(R)","GENERAL"],["(A)","AUSTRALIAN"],["(B)","BRITISH"],["(G)","EUROPEAN"],["(T)","CHINA"],["(L)","SINGAPORE"]],"explains":"Market codes. No market-dependent part is marked on this sheet.","src":src([6030,2365,340,310])},
 {"title":"RESISTOR","bbox":[6000,2735,675,340],"columns":["REMARKS","PARTS NAME"],"rows":[["NO MARK","CARBON FILM RESISTOR (P=5)"],["square with diagonal line","CARBON FILM RESISTOR (P=10)"],["open triangle","METAL OXIDE FILM RESISTOR"],["hatched triangle","METAL FILM RESISTOR"],["crossed square","METAL PLATE RESISTOR"],["half-filled square","FIRE PROOF CARBON FILM RESISTOR"],["open square","CEMENT MOLDED RESISTOR"],["circle with diagonal line","SEMI VARIABLE RESISTOR"],["filled square","CHIP RESISTOR"]],"explains":"Legend for resistor marks. On this sheet the fire-proof mark appears on R838, R839 (3.3 ohm rail feeds), R852, R859 (220 ohm phones-amp supply) and R860, R861 (100 ohm phones outputs).","src":src([6000,2735,675,340])},
 {"title":"CAPACITOR","bbox":[6005,3190,750,330],"columns":["REMARKS","PARTS NAME"],"rows":[["NO MARK","ELECTROLYTIC CAPACITOR"],["circle with cross","TANTALUM CAPACITOR"],["NO MARK","CERAMIC CAPACITOR"],["circle with filled centre","CERAMIC TUBULAR CAPACITOR"],["double circle","POLYESTER FILM CAPACITOR"],["open circle","POLYSTYRENE FILM CAPACITOR"],["circle with vertical line","MICA CAPACITOR"],["circle with P","POLYPROPYLENE FILM CAPACITOR"],["filled circle","SEMICONDUCTIVE CERAMIC CAPACITOR"]],"explains":"Legend for capacitor marks (nine rows on this sheet; the POLYPHENYLENE SULFIDE row printed on pdfPage 58 is absent). The first two rows use the polarised symbol, the rest the plain symbol. The semiconductive-ceramic mark is used on C302, C303, C305 (TONECON (4)).","src":src([6005,3190,750,330])}]
D["notes"]=[
 {"text":"All voltages are measured with a 10MΩ/DC electric volt meter.","plain":"Every voltage printed on this sheet was measured on the DC range of a meter with 10 MΩ input (a normal digital multimeter).","bbox":[3880,4600,940,40],"src":src([3880,4600,940,40])},
 {"text":"Components having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.","plain":"Parts marked with the warning triangle are safety-critical: replace them only with the exact original type. (No part on this sheet was seen to carry the triangle; the fire-proof resistors should still be replaced like for like.)","bbox":[3880,4630,1110,95],"src":src([3880,4630,1110,95])},
 {"text":"Schematic diagram is subject to change without notice.","plain":"Yamaha may have changed the circuit during production; a real board can differ slightly.","bbox":[3880,4720,940,40],"src":src([3880,4720,940,40])},
 {"text":"(Japanese text at [5590,4600,1200,180] repeats the three notes above.)","kind":"derived","bbox":[5590,4600,1200,180],"src":src([5590,4600,1200,180])}]
D["symbols"]=[
 {"symbol":"O beside a pin","meaning":"DC reading 0 V (recorded as '0')","kind":"derived","confidence":"high","src":src()},
 {"symbol":"double circle on a connector contact","meaning":"pin 1 of the connector","kind":"derived","confidence":"medium","src":src()},
 {"symbol":"#3, #8, #23, #81-#85","meaning":"cable/connection numbers, repeated at the other end of the cable on the mating sheet","kind":"derived","confidence":"medium","src":src()},
 {"symbol":"P-E69/J67, P-E66/J64, P-E72/J70 + boxed grid ref","meaning":"cross-reference to another sheet by printed sheet code (E-69 FUNCTION = pdfPage 57; E-66 DSP (5) = pdfPage 54; E-72 VIDEO = pdfPage 60) and the grid square there","kind":"derived","confidence":"high","src":src()},
 {"symbol":"grey shaded wide lines with arrows","meaning":"signal path of the front L (main) and CENTER channels, highlighted by the manual; arrows show direction","kind":"derived","confidence":"high","src":src()},
 {"symbol":"chain-dotted frames labelled TONECON (n)","meaning":"outline of each separate printed circuit board","kind":"derived","confidence":"high","src":src()},
 {"symbol":"E / G","meaning":"E = audio (signal) earth; G = control/digital ground","kind":"derived","confidence":"medium","src":src()},
 {"symbol":"'l5' / 't5' mark above D801 and D802","meaning":"not explained on the sheet (doubt)","uncertain":True,"src":src()}]
D["signalPaths"]=[
 {"id":"front-l-audio","name":"Front left: FUNCTION -> tone controls -> FUNCTION","beginner":"The left sound comes from the FUNCTION board, goes through the bass-extension switch, gets amplified with the bass/treble knobs in the loop, passes the balance knob and a buffer, and returns to the FUNCTION board on its way to the power amplifier.",
  "steps":[{"region":"tc1-power-and-function-connectors","what":"TIL in on CB801 pin 13","refs":["CB801"]},{"region":"tc1-tone-amp-l","what":"C807 coupling, out on L+1","refs":["C807"]},{"region":"tc2-bass-extension","what":"through SW801 (or the bass-extension network) back on L+2","refs":["SW801"]},{"region":"tc1-tone-amp-l","what":"IC801 non-inverting amp, output via C808 on LO1","refs":["IC801"]},{"region":"tc2-tone-network-lr","what":"VR801/VR802 in feedback (L-)","refs":["VR801","VR802"]},{"region":"tc2-balance","what":"VR803 -> LO2","refs":["VR803"]},{"region":"tc1-buffer-lr","what":"IC802 follower -> TOL on CB801 pin 9","refs":["IC802"]}]},
 {"id":"front-r-audio","name":"Front right","beginner":"Same route as the left channel using the R sections of the same parts.","steps":[{"region":"tc1-tone-amp-r","what":"TIR -> IC801 (R) -> RO1","refs":["IC801"]},{"region":"tc2-tone-network-lr","what":"R gangs","refs":["VR801","VR802"]},{"region":"tc2-balance","what":"RO2","refs":["VR803"]},{"region":"tc1-buffer-lr","what":"TOR","refs":["IC802"]}]},
 {"id":"center-audio","name":"Centre: tone amp, tone network, x3.2 post-amp","beginner":"The centre sound gets bass and treble (but no balance or bass extension) and is amplified about three times before it returns.",
  "steps":[{"region":"tc1-tone-amp-center","what":"TIC -> IC803 pin 3 -> CO1","refs":["IC803"]},{"region":"tc2-tone-network-center","what":"C gangs of VR801/VR802 -> CO2","refs":["VR801","VR802"]},{"region":"tc1-center-post-amp","what":"IC803 pins 5/6/7 -> TOC","refs":["IC803"]}]},
 {"id":"headphones","name":"Headphones","beginner":"A copy of the buffered left/right sound goes through two mute stages to the headphone amplifier and the PHONES socket. A switch in the socket tells the computer a plug is in.",
  "steps":[{"region":"tc1-buffer-lr","what":"tapped from IC802 outputs via C831/C834","refs":["C831","C834"]},{"region":"tc1-audio-mute","what":"-20 dB mute Q801/Q802 (AMT)","refs":["Q801","Q802"]},{"region":"tc1-hp-mute","what":"full mute Q803/Q804 (/HMT)","refs":["Q803","Q804"]},{"region":"tc1-phones-amp","what":"IC804 x8.5, 100 ohm out -> W804A","refs":["IC804","R860","R861"]},{"region":"tc7-phones-jack","what":"JK802; /HPI plug detect back to the CPU","refs":["JK802","CB805"]}]},
 {"id":"recout-sense","name":"REC OUT knob position","beginner":"The REC OUT knob sets a voltage that the main computer reads.","steps":[{"region":"tc3-recout-selector","what":"SW803 taps the ladder","refs":["SW803"]},{"region":"tc2-board-link","what":"REC via J883/J884 and CB803/CB802","refs":["CB802"]},{"region":"tc1-power-and-function-connectors","what":"CB801 pin 1 -> FUNCTION CPU","refs":["CB801"]}]},
 {"id":"input-select","name":"INPUT SELECTOR knob","beginner":"Encoder pulses to the main computer.","steps":[{"region":"tc4-input-selector","what":"SW301 A/B -> IPA/IPB -> CB301","refs":["SW301","CB301"]}]},
 {"id":"volume-motor","name":"Remote volume motor","beginner":"The computer's up/down commands are turned into motor current.","steps":[{"region":"tc4-input-selector","what":"VUP/VDN in on CB301","refs":["CB301"]},{"region":"tc4-motor-drive","what":"IC302 drives VUO/VDO back out through CB301 to the motor","refs":["IC302"]}]}]
D["crossSheet"]=[
 {"signal":"TIL/TIR/TIC in, TOL/TOR/TOC out, REC, /HPI, /HMT, AMT, rails","leavesVia":"CB801","goesTo":"FUNCTION CB8 - FUNCTION sheet (pdfPage 57, E-69/J-67) grid K-2"},
 {"signal":"+15, -15, -5V, +5D1, +5D2","leavesVia":"W805 (#85)","goesTo":"VIDEO (3) - VIDEO sheet (pdfPage 60, E-72/J-70) grid J-5"},
 {"signal":"VUP, VDN, VUO, VDO, IPA, IPB, +10, +5V, PRV2, G","leavesVia":"CB301 (#3)","goesTo":"FUNCTION CB3 - pdfPage 57 grid A-5"},
 {"signal":"+10, +5V, PRV2, G","leavesVia":"CB302 (#23)","goesTo":"VIDEO (3) - pdfPage 60 grid J-5"},
 {"signal":"video-source play/rec audio (V1-V3, LD, TV)","leavesVia":"CB504, CB501","goesTo":"DSP (5) - pdfPage 54 (E-66/J-64) grids D-8, E-8"},
 {"signal":"video-source audio","leavesVia":"CB505, CB502","goesTo":"VIDEO (4) - pdfPage 60 grids J-9, K-9"},
 {"signal":"AXY, AXC (front S-video)","leavesVia":"W801 (#81)","goesTo":"VIDEO (1) - pdfPage 60 grid C-6"},
 {"signal":"AXV (front composite video)","leavesVia":"W802 (#82)","goesTo":"VIDEO (2) - pdfPage 60 grid B-2"},
 {"signal":"AXL, AXR (front AUX audio)","leavesVia":"W803 (#83)","goesTo":"DSP (5) - pdfPage 54 grid E-1"}]
for c in D["crossSheet"]:
    c.update({"src":src(),"kind":"derived","confidence":"medium","basis":"connector labels printed on this sheet; FUNCTION mates checked on pdfPage 57"})
json.dump(D,open(ROOT+'data/manual/schematic-p59.json','w'),ensure_ascii=False,indent=2)
print({k:len(v) for k,v in D.items() if isinstance(v,list)})
