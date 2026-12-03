#!/usr/bin/env python3
"""T18: write data/manual/parts-c.json"""
import json, collections, importlib.util, sys
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
spec=importlib.util.spec_from_file_location('b',f'{ROOT}/work/tmp/T18-build.py'); b=importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
rows,stats_pc,problems=b.main()
for pr in problems: print('PROBLEM',pr)
PROOF=collections.OrderedDict([
 ('pass1','Full transcription typed directly from 36 image crops (each table column read in 3 bands at 1.4x), not from the OCR text. 631 rows.'),
 ('pass1Corrections','n/a - the first pass was read from the image, not corrected from an OCR draft. For scale: an OCR-built draft would have needed fixing in 37 part numbers, 29 refs and 73 description cells (the cells where no Apple-Vision OCR token agrees with the image reading).'),
 ('machineChecks',[
   'Row count: every 50-px row slot of every column tested for ink - 631 inked slots = 631 rows; 5 blank slots (pdfPage 75 left rows 6-8, pdfPage 77 right rows 51-52).',
   'Marks: margin ink left of each row tested against the transcribed * and safety marks, separately for the triangle zone and the asterisk zone - 0 disagreements over 631 rows.',
   'Apple-Vision OCR cross-check of every ref, part number, value, rating and type number: no agreeing OCR token for 37 part numbers, 29 refs and 73 description cells (OCR noise - second OCR pass read upside-down, T read as I, i read as 1, u/µ). All 37 part numbers and the non-trivial refs/descriptions were re-read at 2-3x zoom: transcription stood in every case.',
   'Tesseract (second OCR engine) on every ref cell and part-number cell (1251 cells): 961 exact, 81 differing only in O/0, I/1/l, 209 different - all engine glyph noise on this typeface (2 read as Z, 5 as 9, T as I, U as V, iC as 10); the 18 cases where it read a different plausible digit or letter were re-read at 2.4x zoom: transcription stood in every case.',
   'Internal consistency: each of the 208 distinct part numbers always carries the same type and description; refs are in ascending order within each prefix group on each board; every repeated ref is explained by different market codes (except the third C38 row, see its note); 31 part numbers shared with the other parts-list files already written agree in type and value.']),
 ('machineCheckCorrections',0),
 ('pass2','Independent proofreading pass: 24 proof sheets pairing each native-resolution row image with the text rendered from this JSON file, read row by row for all 631 rows and the 5 blank slots; plus 3x zooms of the five shaded VIDEO assembly rows and of every market-coded fuse / fuse-holder / transformer / relay / crystal / switch row.'),
 ('pass2Corrections',0),
 ('correctionsPerPage',{'72':0,'73':0,'74':0,'75':0,'76':0,'77':0}),
 ('remark','No pass changed a part number, value, rating, mark or market code after the first transcription. Changes made after pass 1 were to derived fields only (model / function / rating splitting, notes, row boxes).')
])

doc=("Electrical parts list, part C: pdfPages 72-77 (manual pages 84-89) = P.C.B. DSP (continued from pdfPage 71; no DSP assembly row "
"falls on these pages), the five shaded P.C.B. VIDEO assembly rows on pdfPage 75 (one per market variant) and the whole P.C.B. VIDEO list. "
"`rows` is in printed order: page by page, left column top-to-bottom then right column. One printed row = one object, fields per "
"work/tasks/PARTS_SCHEMA.md: board (DSP until the shaded VIDEO assembly rows on pdfPage 75, VIDEO after), ref (null when the Schm Ref. cell "
"is empty: assembly rows and the un-referenced hardware rows PIN / SCR.TERM / SUPRT / SHEET), partNo, type (abbreviation column), desc "
"(everything printed after the type EXCEPT a trailing market restriction, which is in `remarks`/`markets`), value/rating when the row has "
"them, new (* = New Parts), safety (triangle-! mark), notInAssy (# - none on these pages), isAssembly, src = [pdfPage, x, y, w, h] in "
"300-dpi page pixels (tight ink box of the row including its margin marks). "
"Transcription conventions: part numbers are exactly as printed, including the manual's lower-case 'i' (e.g. Vi845600, iC241200, Xi110D00) "
"which is how this typeface prints the capital letter I so it cannot be mistaken for the digit 1 - upper-case it when searching a parts "
"database; the manual prints micro as 'u' (0.1uF, 68uH, uPC4570G2) and it is stored as 'µ'; the typeface pads '.' and ',' to full width "
"('0. 1uF', 'C. CE. M. CHP', 'Q, R, S') and that padding is removed; letter O and digit 0 look the same in this typeface and are resolved "
"from context (transistor hFE ranks 'O,Y' / 'O,P,Y' and relay 'DH12D1-O/M' are letters). "
"Fields added beyond the schema: `col` ('L'/'R' table column on the page) and `row` (0-based row slot from the top of that column; the "
"tables have 53 slots per column, 50 px pitch) for traceability; `model` = manufacturer type number when the description carries one "
"(semiconductors, and single-token descriptions such as switch/relay/fuse-holder types); `rank` = the transistor hFE rank letters printed "
"after the type number; `pins` = pole count for connector rows printed as 'nP'; `note` = transcriber's remark on an oddity of the print "
"(kind: derived); `function` = the function word(s) the manual prints beside an IC or relay type (CPU, SRAM, NAND, OP AMP, MPX, FLD, DC...); `size` = a bare dimension description (SCR.TERM 8.3x13); `decoded` = value/rating decoded from a maker type code when the manual prints only the type code (kind: general, with basis). Diode rows put the zener voltage / bridge current+voltage in `rating`; regulator ICs printed with '5V1A' carry that in `rating`. `types` lists every type abbreviation used on these pages with its row count, the manual's meaning from the abbreviation list on pdfPage 62 (checked against that page image; the part that owns pdfPage 62 holds the authoritative full list) and a plain-language gloss (plainKind: general, or derived with a basis where it leans on the schematic). "
"Top level also has `pages` (pdfPage, manualPage, printed header, per-column row counts and blank slots), `pageNotes`, `markets` (code "
"legend from the extraction guide), `crossChecks` (kind: derived - places elsewhere in the manual, mainly the schematics' CIRCUIT CHANGES BY "
"MARKET tables, that independently confirm the market-coded rows) and `stats`.")


TYPES={
 # type: (manual meaning from the pdfPage-62 abbreviation list or None, plain gloss)
 'C.CE':('CERAMIC CAP','Ceramic capacitor.'),
 'C.CE.M.CHP':('CHIP MULTILAYER CERAMIC CAP','Surface-mount multilayer ceramic capacitor (a tiny leadless block soldered flat to the board).'),
 'C.CE.SMI':('SEMI CONDUCTIVE CERAMIC CAP','Semiconductive ceramic capacitor (a leaded ceramic type).'),
 'C.CE.TUBLR':('CERAMIC TUBULAR CAP','Small tubular (axial, resistor-shaped) ceramic capacitor.'),
 'C.EL':('ELECTROLYTIC CAP','Aluminium electrolytic capacitor - polarised, and the type that wears out with age and heat.'),
 'C.MICA':('MICA CAP','Mica capacitor - a small, very stable capacitor.'),
 'C.MYLAR':('MYLAR FILM CAP','Mylar (polyester) film capacitor.'),
 'C.MYLAR.ML':('MULTILAYER MYLAR FILM CAP','Stacked (multilayer) polyester film capacitor; the description gives the maker type number instead of a value.'),
 'C.POL':('POLYESTER FILM CAP','Polyester film capacitor.'),
 'C.POLY':('POLYETHYLENE FILM CAP','Polyethylene film capacitor.'),
 'C.PP':('POLYPROPYLENE FILM CAP','Polypropylene film capacitor - low-loss film type.'),
 'C.TRIM':('TRIMMER CAP','Trimmer capacitor. Here it is printed against D12 (KV1851-TL), a variable-capacitance diode that does that job electronically.'),
 'CLIP.FUSE':(None,'Spring clip that holds one end of a cartridge fuse.'),
 'CN.BS.PIN':('CONNECTOR, BASE PIN','Board-mounted pin header (the plug half that a wiring harness pushes onto); nP = number of pins.'),
 'CN.DIN':('CONNECTOR, DIN','DIN-style socket; on the VIDEO board these are most likely the S-video jacks (mini-DIN), nP = number of jacks in the block.'),
 'CN.OUTLET':(None,'AC outlet block on the rear panel (mains sockets for other equipment); listed for U, C, R, T models only.'),
 'COIL':(None,'Inductor (coil).'),
 'DIODE':(None,'Small-signal diode.'),
 'DIODE.BRG':('DIODE BRIDGE','Bridge rectifier - four diodes in one package that turn the transformer AC into DC.'),
 'DIODE.SHOT':(None,'Schottky diode (low forward-voltage rectifier).'),
 'DIODE.ZENR':('ZENER DIODE','Zener diode - sets a fixed reference voltage (the voltage is printed after the type).'),
 'FET':(None,'Field-effect transistor.'),
 'FL.DSPLY':('FLUORESCENT DISPLAY','The vacuum-fluorescent front-panel display tube (V901).'),
 'FLTR.LC':(None,'LC filter block (the list on pdfPage 62 only has FLTR.LC.RF = LC FILTER, EMI).'),
 'FUSE':(None,'Fuse. Rating and type differ by market - fit only the one listed for the model.'),
 'HOLDER.FUS':('FUSE HOLDER','Fuse holder.'),
 'IC':(None,'Integrated circuit.'),
 'JACK.PIN':(None,'RCA (phono/pin) jack block; nP = number of jacks in the block.'),
 'JUMPER.TST':('JUMPER, TEST POINT','Wire-loop test point.'),
 'L.DTCT':('LIGHT DETECTING MODULE','Infra-red remote-control receiver module (U901).'),
 'P.C.B.':(None,'Complete printed-circuit-board assembly (the board with its parts fitted).'),
 'PIN':(None,'Terminal pin (no schematic reference).'),
 'POSISTOR':(None,'PTC thermistor - its resistance rises sharply above the stated temperature; used as an over-temperature sensor.'),
 'R.CAR.FP':('FLAME PROOF CARBON RESISTOR','Flame-proof carbon resistor - must be replaced with the same flame-proof type.'),
 'R.FUS':('FUSABLE RESISTOR','Fusible resistor - a resistor designed to open safely like a fuse when overloaded; never substitute an ordinary resistor.'),
 'R.MTL.FLM':('METAL FILM RESISTOR','Metal-film resistor.'),
 'R.MTL.OXD':('METAL OXIDE FILM RESISTOR','Metal-oxide film resistor (power type).'),
 'R.MTL.PLAT':('METAL PLATE RESISTOR','Metal-plate low-value power resistor (here a dual 0.22 Ω emitter resistor).'),
 'RELAY':(None,'Relay - an electrically operated switch. RY101 is the power relay: its contact sits in the mains feed that leaves the VIDEO board for the main power transformer, so the set only powers up fully when the control circuit pulls this relay in.','schematic pdfPage 60 (SUB POWER SUPPLY block: RY101 contact in the AC line to CB103, coil driven by Q101/Q102 from the PRY line) and block diagram pdfPage 41'),
 'RESONATOR':(None,'Clock source for the DTS decoder DSP (XL301). The schematic draws it with three pins (supply, ground, output), i.e. a packaged oscillator.','schematic pdfPage 55 (XL301 pin 1 = VCC, pin 2 = G, pin 3 to SCLK via R304)'),
 'RSNR.CE':('CERAMIC RESONATOR','Ceramic resonator - sets a clock frequency, less precisely than a crystal.'),
 'RSNR.CRYS':('CRYSTAL RESONATOR','Quartz crystal - sets a precise clock frequency.'),
 'SCR.TERM':('SCREW TERMINAL','Screw terminal.'),
 'SHEET':(None,'Insulating / shielding sheet.'),
 'SUPRT':(None,'Support (the list on pdfPage 62 has SUPRT.PCB = SUPPORT, P.C.B.).'),
 'SW.SLIDE':('SLIDE SWITCH','Slide switch.'),
 'SW.TACT':('TACT SWITCH','Tactile push-button switch (the front-panel keys).'),
 'TERM.GND':(None,'Ground (earth) terminal (the list on pdfPage 62 has GND.TERM = GROUND TERMINAL).'),
 'TERM.WRAP':('WRAPPING TERMINAL','Wire-wrap terminal post.'),
 'TR':(None,'Transistor (leaded). The letters after the type number are the allowed gain (hFE) ranks.'),
 'TR.CHP':('CHIP TRANSISTOR','Surface-mount transistor.'),
 'TR.DGT':('DIGITAL TRANSISTOR','"Digital" transistor - a transistor with its bias resistors built in.'),
 'TRANS':('TRANSFORMER','Transformer. Printed here for the B/G version of T101 (the standby transformer).','schematic pdfPage 60'),
 'TRANS.PWR':("POWER TRANSFORMER ASS'y",'Power transformer assembly. On these pages it is T101, the small "sub" (standby) transformer on the VIDEO board that keeps the control circuits and the power relay supplied; it differs by market because mains voltage differs. The large main transformer is a separate part and is not on these pages.','schematic pdfPage 60 (T101 inside the block titled SUB POWER SUPPLY, AC 11.3 V secondary into bridge D101)'),
 'VR.TRIM':('TRIMMER POTENTIOMETER','Preset (trimmer) potentiometer, adjusted with a screwdriver.'),
}
tcount=collections.Counter(r['type'] for r in rows)
assert set(tcount)==set(TYPES),(set(tcount)^set(TYPES))
types=[]
for t in sorted(tcount):
    m,g=TYPES[t][:2]; basis=TYPES[t][2] if len(TYPES[t])>2 else None
    e=collections.OrderedDict(); e['type']=t; e['rows']=tcount[t]
    if m: e['meaning']=m; e['meaningSrc']={'pdfPage':62,'manualPage':74}
    else: e['meaning']=None; e['meaningNote']='not in the abbreviation list on pdfPage 62'
    e['plain']=g; e['plainKind']='derived' if basis else 'general'
    if basis: e['basis']=basis; e['confidence']='high'
    else: e['confidence']='medium' if 'most likely' in g else 'high'
    types.append(e)

pages=[]
for p in range(72,78):
    cols={}
    for c in 'LR':
        rs=[r for r in rows if r['src'][0]==p and r['col']==c]
        used=sorted(r['row'] for r in rs)
        blank=[k for k in range(53) if k not in used]
        cols[c]={'rows':len(rs),'slots':53,'blankSlots':blank,'firstRef':next((r['ref'] for r in rs if r['ref']),None),'lastRef':next((r['ref'] for r in reversed(rs) if r['ref']),None)}
    pages.append({'pdfPage':p,'manualPage':b.MANUAL[p],'header':b.HEADER[p],'columns':cols})

pageNotes=[]
for p in range(72,78):
    pageNotes.append({'pdfPage':p,'manualPage':b.MANUAL[p],'text':'*New Parts','where':'footer under each of the two table columns',
                      'plain':'A star (*) to the left of a reference marks a part that was new at the time this manual was issued.'})
pageNotes.append({'pdfPage':75,'manualPage':87,'kind':'derived','confidence':'high',
  'basis':'layout of pdfPage 75 left column',
  'text':'The P.C.B. DSP list ends at row 5 of the left column (XL301 and four un-referenced hardware rows), three blank rows follow, then five shaded rows start the P.C.B. VIDEO list: VZ802000 (UC), VZ802200 (RT), VZ802300 (A), VZ802400 (B), VZ884800 (G).'})

rpp=collections.OrderedDict(); rpc=collections.OrderedDict(); rpb=collections.OrderedDict(); rpbp=collections.OrderedDict()
for r in rows:
    p=str(r['src'][0]); rpp[p]=rpp.get(p,0)+1
    rpc.setdefault(p,collections.OrderedDict()); rpc[p][r['col']]=rpc[p].get(r['col'],0)+1
    rpb[r['board']]=rpb.get(r['board'],0)+1
    rpbp.setdefault(r['board'],collections.OrderedDict()); rpbp[r['board']][p]=rpbp[r['board']].get(p,0)+1
stats=collections.OrderedDict()
stats['rows']=len(rows); stats['rowsPerPage']=rpp; stats['rowsPerPageColumn']=rpc; stats['rowsPerBoard']=rpb; stats['rowsPerBoardPage']=rpbp
stats['assemblyRows']=sum(r['isAssembly'] for r in rows); stats['newParts']=sum(r['new'] for r in rows); stats['safetyParts']=sum(r['safety'] for r in rows)
stats['notInAssy']=sum(r['notInAssy'] for r in rows); stats['marketRestrictedRows']=sum('markets' in r for r in rows); stats['rowsWithoutRef']=sum(r['ref'] is None for r in rows)
stats['rowsPerPageColumnCheckedAgainstImage']=True
stats['imageRowCountCheck']="Row slots were located on the page image (50 px pitch, 53 per column) and every slot's ink was tested: 631 inked slots = 631 rows; blank slots are 75L rows 6-8 and 77R rows 51-52. Margin ink was also tested per row and agrees with every * and safety mark."
if PROOF: stats['proofreading']=PROOF
out=collections.OrderedDict()
out['_doc']=doc; out['_task']='T18'; out['_pages']=[72,73,74,75,76,77]
out['pages']=pages
out['markets']={'U':'U.S.A.','C':'Canada','R':'General','T':'China','A':'Australia','B':'British','G':'European','J':'Japan'}
out['types']=types
out['crossChecks']=[
 {"kind":"derived","confidence":"high","src":{"pdfPage":60,"manualPage":"schematic"},
  "basis":"'CIRCUIT CHANGES BY MARKET' table printed on the VIDEO schematic sheet (pdfPage 60). It gives 7-character part numbers (the parts list's 8 characters without the final 0) per market J / U / C / R,T / A / B / G.",
  "text":"Every market-coded VIDEO row of this parts list agrees with that table: P.C.B. VZ80200 (U, C), VZ80220 (R,T), VZ80230 (A), VZ80240 (B), VZ88480 (G); XL1 VD98090 14.3MHz (U, C, R,T) / VV94990 17.7MHz (A, B, G); C37 20P / 2.2P; C38 15P / 3.3P; T101 XC116 (U, C), XC115 (R,T), XC117 (A), XK354 (B, G); F102 VU23830 12A250V (U, C, R,T) / KB00078 T5AL250V (A, B, G); F101 KB00078 T5AL250V (R,T) / VT94290 T2.5AH250V (G); RY101 VK53920 (R,T) / VV95000 (others); CB104 VS99610 (U, C, R,T); CB105 VP20650 (A, B, G); CB106 VS99610 (U, C, R,T) / VP20650 (A, B, G); CB107, CB108 VP20650 (R,T and G); CB109 LA00214 (R,T, A, B, G); TE101 VU10700 (U, C, R,T); C102 47/63, C108 10/16, D103 MTZ11B, R103 100, Q103 2SK246[Y], Q104 2SD2396[J/K] on R,T only. The un-coded rows JK1 VU24520, JK2-4 VP11360, JK5 VT97300, PJ401-404 VR11010, PJ405 VN13460, PJ501 VM72590, PJ502/503 VM72600, CB101 VG87990 also agree.",
  "notInThisList":"The table's J (Japan) column lists parts this parts list does not carry (e.g. T101 XC332, F102 VU23840 12A125V, PCB VZ80190, CB102 LA00387), and it lists wires W103, W110-112, W601 and jumpers J101-J106 that are not parts-list rows on these pages."},
 {"kind":"derived","confidence":"high","src":{"pdfPage":54,"manualPage":"schematic"},
  "basis":"'CIRCUIT CHANGES BY MARKET' table on the DSP schematic sheet (pdfPage 54), columns J / U,C,R,T / A,B,G.",
  "text":"Agrees with the DSP rows: L401, L402 220µH and D401, D402 1SS133 on A,B,G only; C405, C407 100P/100 UP65210 on U,C,R,T only; C406, C408 220P/100 UP65222 (U,C,R,T) / 390P/100 UP65239 (A,B,G); C440, C443 100P/100 (U,C,R,T) / 220P/100 (A,B,G); PJ401 VK42160, PJ402 VM75060, PJ403 VJ69630, PJ404 VV57780."},
 {"kind":"derived","confidence":"high","src":{"pdfPage":56,"manualPage":"schematic"},
  "basis":"'CIRCUIT CHANGES BY MARKET' table on the DSP schematic sheet (pdfPage 56), columns J / U,R,T / C / A,B,G.",
  "text":"Agrees with the DSP rows: PJ1 VZ72620, PJ2 VZ53750; C261-C263 0.1/25 fitted on U, R, T, C and not on A, B, G."},
 {"kind":"derived","confidence":"high","src":{"pdfPage":58,"manualPage":"schematic"},
  "basis":"'CIRCUIT CHANGES BY MARKET' table beside block DSP(6) (pdfPage 58), columns J / U,R,T / C / A,B,G.",
  "text":"SW701 VZ07550 is fitted on the C (Canada) model only - matches the row SW701 VZ075500 SW.SLIDE SL14-22AM5F (C)."},
 {"kind":"derived","confidence":"high","src":{"pdfPage":10,"manualPage":8},
  "basis":"Idling-current adjustment table (pdfPage 10).",
  "text":"VR301 / VR302 are listed there as '(VIDEO P.C.B.)' with test points across R339 / R350 'at the center and one end' - matches rows VR301, VR302 (VJ692800 B470Ω) and R339, R350 (VJ787600 0.22Ω+0.22 5W) of the VIDEO board."},
 {"kind":"derived","confidence":"high","src":{"pdfPage":23,"manualPage":21},
  "basis":"Display data page (pdfPage 23) heading 'V901 : 32-BT-04G'.",
  "text":"Matches row V901 VZ524400 FL.DSPLY 32-BT-04G."}
]
out['rows']=rows; out['pageNotes']=pageNotes; out['stats']=stats
json.dump(out,open(f'{ROOT}/data/manual/parts-c.json','w'),ensure_ascii=False,indent=2)
print('wrote',len(rows)); print(json.dumps(stats,ensure_ascii=False)[:900])
