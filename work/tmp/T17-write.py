import json,collections
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
rows=json.load(open(ROOT+'work/tmp/T17-rows.json'))['rows']
notes=json.load(open(ROOT+'work/tmp/T17-notes.json'))
manual={67:79,68:80,69:81,70:82,71:83}
heading={67:'P.C.B. MAIN',68:'P.C.B. MAIN',69:'P.C.B. MAIN & DSP',70:'P.C.B. DSP',71:'P.C.B. DSP'}
# key order per row
ORDER=['board','ref','refBase','refSuffix','partNo','type','desc','value','rating','model','rank','pins','size','taper','remarks','markets','new','safety','notInAssy','isAssembly','manualPage','pageCol','rowInCol','src','note','noteKind','noteConfidence','xref','manualErratum']
out=[]
for r in rows:
    assert set(r)<=set(ORDER),set(r)-set(ORDER)
    out.append({k:r[k] for k in ORDER if k in r})
rows=out
# ---- verification fixes (astra-A-003 / astra-A-004, 2026-12-03): MAIN F101/F102 fuse specifications by market.
# The printed text stays in desc / ratingPrinted; usable fields carry the confirmed values with both sources cited.
P61_FUSE_ROW={"pdfPage":61,"manualPage":"73","bbox":[6925,390,1335,280],"what":"MAIN schematic 'CIRCUIT CHANGES BY MARKET' table, row 4 (F101,102)"}
for r in rows:
    if r['board']!='MAIN' or r['ref'] not in ('F101','F102') or r['type']!='FUSE': continue
    if r['partNo']=='VU079100':   # (UC) rows: printed '4A 125A'
        r['ratingPrinted']=r['rating']
        r['rating']='125V'
        r['current']='4A'; r['voltage']='125V'
        r['note']=("The rating is printed \"125A\" on this (UC) row. The MAIN schematic's market table (pdf 61, row 4) prints \"4A125V\" "
                   "with code [VU07910] for U,C (and J), so the usable rating is 4 A / 125 V; \"125A\" is a misprint. Printed text kept in desc and ratingPrinted.")
        r['manualErratum']={"printed":"125A","corrected":"125V","kind":"derived","confidence":"high",
            "basis":"MAIN schematic market table pdf 61 row 4 prints 4A125V [VU07910] for U,C; the voltage column of the RTABG row prints 250V; a 4 A fuse cannot have a 125 A rating.",
            "src":P61_FUSE_ROW}
        r['schematicMarking']={"text":"4A125V","code":"VU07910","markets":["J","U","C"],"src":P61_FUSE_ROW,
            "note":"The schematic table prints 7-character codes; VU07910 corresponds to this row's part number VU079100."}
        r['replacement']={"plain":"Fit Yamaha part VU079100, or a fuse verified to match every safety-critical characteristic of the original (current, voltage, time characteristic, breaking capacity, size and approvals). The list does not print the time characteristic for this row.",
            "kind":"derived","confidence":"high","basis":"Safety mark on this row; WARNING text pdf 62 and page 3: replace with parts having specifications equal to those originally installed."}
    elif r['partNo']=='VT943100':  # (RTABG) rows: printed '4A 250V'
        r['current']='4A'; r['voltage']='250V'
        r['schematicMarking']={"text":"T4.0AL250","code":"KB00079","markets":["R","T","A","B","G"],"src":P61_FUSE_ROW,
            "meaning":"T = time-delay (slow-blow), 4.0 A, L = low breaking capacity, 250 V (IEC 60127 marking convention).",
            "meaningKind":"general","meaningConfidence":"high"}
        r['fuseCharacteristics']={"current":"4A","voltage":"250V","timeCharacteristic":"T (time-delay)","breakingCapacity":"L (low)",
            "kind":"derived","confidence":"high","basis":"Marking T4.0AL250 in the MAIN schematic market table (pdf 61, row 4) for R,T,A,B,G; the parts list row prints only 4A 250V."}
        r['partNoConflict']={"partsList":{"partNo":"VT943100","src":{"pdfPage":67,"manualPage":79,"bbox":r['src'][1:5]}},
            "schematic":{"code":"KB00079","src":P61_FUSE_ROW},
            "note":"The parts list and the schematic market table give different Yamaha codes for this fuse. Both are kept. Confirm the current service part with Yamaha before ordering.",
            "kind":"derived","confidence":"high"}
        r['replacement']={"plain":"Fit the Yamaha service part (confirm VT943100 vs KB00079 with Yamaha), or a fuse verified to match every safety-critical characteristic: 4 A, 250 V, time-delay (T), low breaking capacity (L), same size and approvals. An arbitrary 4 A / 250 V fuse is not a verified replacement.",
            "kind":"derived","confidence":"high","basis":"T4.0AL250 on pdf 61; safety mark; WARNING text pdf 62 and page 3."}
for k in ('ratingPrinted','current','voltage','schematicMarking','fuseCharacteristics','partNoConflict','replacement'):
    if k not in ORDER: ORDER.append(k)
rows=[{k:r[k] for k in ORDER if k in r} for r in rows]
doc=("Electrical parts list, part B: pdf pages 67-71 (manual pages 79-83, read from the printed page numbers). `rows` holds every printed row in printed order "
"(page, then left column top-to-bottom, then right column): the rest of the P.C.B. MAIN list (pdf 67, 68 and 69 up to row 39 of the right column; MAIN starts in parts-a.json, "
"whose last row is the (RTABG) variant of C563 - this file opens with the (UC) variant of the same C563) and the first part of the P.C.B. DSP list (from the three shaded assembly rows in the right column of pdf 69, "
"through C200 at the end of pdf 71; DSP continues with C201 in parts-c.json). Each row follows PARTS_SCHEMA.md: board, ref (null for the shaded P.C.B. assembly rows and for the three un-referenced hardware rows "
"that close the MAIN list), partNo, type (the abbreviation column), desc (everything after it, single-spaced), value/rating when the row has them, remarks/markets for a trailing market list, the three mark flags "
"(new = '*', safety = the warning triangle, notInAssy = '#'), isAssembly, and src = [pdfPage, x, y, w, h] in 300-dpi page pixels (tight ink box of the row including its margin marks; for the shaded assembly rows the row's slice of the shaded band, "
"extended left to the '*' when there is one). Spelling: the list is a fixed-pitch printout with no micro sign - it prints 'u' (0.1uF, 0.95uH); this file stores µ as the schema asks. Ω is printed as a real omega. "
"Part numbers containing a lower-case 'i' (iF004600, iC1815C0, iA097000, iX637430, Vi845900) are printed that way and kept exactly; every character after the letter prefix is a digit zero, never a letter O (checked by glyph width: digit 0 is 17-18 px wide, letter O 20-21 px). "
"Transistor rank letters are kept exactly as printed after the type number ('2SA970 GR,BL', '2SC2705 O,Y', '2SA1943 O,R', '2SD1915F S,T', '2SC1846 S'); the 'O' rank is the letter O. The printout puts a wide gap after a decimal point ('0. 1uF', 'MTZJ2. 0B'); that gap is not a space and is not stored. "
"A market restriction is printed tight against the preceding text ('50V(RTABG)', '8P(BG)', 'DSP(URT)') and kept that way in desc. Capital K in '4.7KΩ' is as printed. "
"Fields added beyond the schema (same names as parts-a.json where they overlap): manualPage; pageCol ('L'/'R' table column on the page); rowInCol (1-based printed position in that column); model (manufacturer type number when the description is one: "
"transistors, diodes, bridge rectifiers, relays, slide switches, optical modules, IC socket, C.MYLAR.ML ECQ type, the TP00385 ground terminal); rank (transistor hFE rank letters); pins (pin count parsed from 'nP'); size (SCR.TERM / SCR.BND.HD dimension, "
"TERM.GND 'D3.5'); taper (the leading 'B' of VR.TRIM 'B330Ω', with value holding the resistance); for DIODE.ZENR model is the type and rating the printed zener voltage; for DIODE.BRG rating is the printed '4A 200V'; for FUSE value is the current and rating the second printed figure. "
"refBase/refSuffix split the paired transistor references (Q364A/Q364C ...): the manual gives the PNP and NPN halves of a complementary pair the same number with suffix A (a 2SA type) and C (a 2SC type). "
"note = extractor's remark on that row; xref = a derived cross-reference to another page (kind/basis/confidence/src); manualErratum = a place where the print itself is evidently wrong (the printed text is kept in desc). "
"MAIN F101/F102 fuse rows (verification fixes 2026-12-03): current / voltage = usable ratings; ratingPrinted = the printed second figure where it was a misprint ('125A' on the UC rows, rating now '125V', confirmed by the pdf 61 market table); schematicMarking = the marking and 7-character code printed for those markets in the MAIN schematic's CIRCUIT CHANGES BY MARKET table (pdf 61, row 4); "
"fuseCharacteristics = time characteristic and breaking capacity decoded from that marking (RTABG: T4.0AL250); partNoConflict = the parts list and schematic give different codes (VT943100 vs KB00079), both kept; replacement = what may be fitted. "
"Top-level extras: `pages` (page map), `assemblies` (index of the shaded P.C.B. rows in this file), `marketVariantRefs` (references printed more than once with different market remarks, and references fitted in some markets only), "
"`markLegend` (what the three margin marks mean, quoting pdf pages 62 and 67-71), `typesNotInAbbreviationTable` (Description-column types used on these pages that the printed abbreviation table on pdf page 62 does not list; the table itself is in parts-a.json), "
"`pageNotes` (every other printed text on the five pages: running header, edge tab, board heading, column headers, the '* New Parts' footnote under each column, page number; text verbatim, plain = rewrite), "
"`stats` (row counts per page, per page column, per board, mark counts, type counts) and `verification` (how the rows were checked and how many corrections each pass made).")
pages=[{"pdfPage":p,"manualPage":manual[p],"heading":heading[p],
        "boards":sorted(set(r['board'] for r in rows if r['src'][0]==p),key=['MAIN','DSP'].index)} for p in range(67,72)]
assemblies=[{"board":r['board'],"partNo":r['partNo'],"desc":r['desc'],"markets":r['markets'],"new":r['new'],"src":r['src']} for r in rows if r['isAssembly']]
# market variants
byref=collections.defaultdict(list)
for r in rows:
    if r['ref'] and r.get('markets'): byref[(r['board'],r['ref'])].append(r)
mv=[]
for (b,ref),rs in byref.items():
    mv.append({"board":b,"ref":ref,"kind":"alternatives" if len(rs)>1 else "someMarketsOnly",
               "variants":[{"partNo":x['partNo'],"type":x['type'],"desc":x['desc'],"markets":x['markets']} for x in rs]})
ALL=['U','C','R','T','A','B','G']
for m in mv:
    if m['ref']=='C563':
        m['kind']='alternatives'
        m['variants'].insert(0,{"partNo":"FG244220","type":"C.CE","desc":"0.022µF 50V(RTABG)","markets":["R","T","A","B","G"],
                                "inFile":"parts-a.json","src":[66,1380,3123,896,41],
                                "note":"This variant is the last row of pdf page 66 (right column), i.e. the last row of parts-a.json; the pair is split by the page break. Checked against the page-66 image."})
for m in mv:
    cov=[k for v in m['variants'] for k in v['markets']]
    assert len(cov)==len(set(cov))
    m['marketsNotListed']=[k for k in ALL if k not in cov]
markLegend=[
 {"mark":"*","field":"new","text":"* New Parts","src":{"pdfPage":67,"manualPage":79,"bbox":[217,3206,156,22]},
  "plain":"A \"*\" in the margin left of a row marks a \"New Part\": a part number newly registered for this model when the manual was issued, so older Yamaha parts catalogues will not list it.",
  "plainKind":"derived","basis":"the footnote under every table column says only \"New Parts\"; the explanation is the usual meaning of this mark in Yamaha service manuals","confidence":"medium"},
 {"mark":"△","field":"safety","text":"■ WARNING Components having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.",
  "src":{"pdfPage":62,"manualPage":74,"bbox":[1054,307,1205,123]},
  "plain":"A warning triangle left of a row means the part is safety-critical (fuses, fusible and flame-proof resistors, the mains bridge rectifiers, the power-amplifier output and driver transistors and their emitter resistors). Fit only the exact Yamaha part or one with identical specifications - never a \"near enough\" substitute - because these parts are what stops a fault from becoming a fire or a shock hazard.",
  "plainKind":"derived","basis":"WARNING text on pdf page 62 (transcribed in parts-a.json) plus the kinds of rows that carry the mark on pdf pages 67-69","confidence":"high",
  "note":"Printed as a small triangle containing an exclamation mark. 121 rows of this file carry it, all on the MAIN board."},
 {"mark":"#","field":"notInAssy","text":"Note) Those parts marked with \"#\" are not included in the P.C.B. ass'y.","src":{"pdfPage":62,"manualPage":74,"bbox":[241,3116,1145,44]},
  "plain":"A part marked \"#\" does not come with the replacement circuit-board assembly. If you order a complete MAIN board you must order these parts separately or move them over from the old board.",
  "plainKind":"derived","basis":"the note on pdf page 62","confidence":"high",
  "note":"17 rows of this file carry it, all transistors on the MAIN board: the five 2SC1846 (Q325, Q326, Q372, Q390, Q391), the ten output transistors 2SA1943/2SC5200 (Q369, Q374, Q378, Q380, Q382, A and C) and the driver pair Q371A/Q371C. The other four driver pairs (Q364, Q377, Q379, Q381) are printed with the triangle only."}]
tnt=[
 {"abbr":"P.C.B.","explain":"Printed circuit board assembly: the complete board with its parts fitted, orderable as one item (shaded rows). The letters in brackets say which market versions use that assembly."},
 {"abbr":"TR","explain":"Transistor. The letters after the type number (e.g. \"GR,BL\" or \"O,Y\") are the allowed gain (hFE) ranks: a replacement must carry one of those rank letters."},
 {"abbr":"DIODE","explain":"Diode (small-signal or switching diode)."},
 {"abbr":"DIODE.SHOT","explain":"Schottky barrier diode (the list abbreviates \"Schottky\" as SHOT): a diode with a low forward voltage drop."},
 {"abbr":"FUSE","explain":"Fuse. The description gives the current rating and the voltage rating; always replace with the same type and rating."},
 {"abbr":"TERM.GND","explain":"Ground terminal (a metal earth lug / screw terminal on the board). The printed abbreviation table has it the other way round, as GND.TERM."},
 {"abbr":"COIL","explain":"Inductor (coil). Here small air-core output coils of a few µH in series with the speaker outputs."},
 {"abbr":"JACK.PIN","explain":"Pin jack: the RCA/phono socket block on the rear panel. \"4P\" / \"2P\" is the number of sockets in the block."},
 {"abbr":"RELAY","explain":"Relay: an electrically operated switch. On the MAIN board these connect and disconnect the speaker outputs."},
 {"abbr":"HEAT.SINK","explain":"Heat sink: the finned aluminium block that carries heat away from the power transistors."},
 {"abbr":"SOCKET.IC","explain":"IC socket: a holder soldered to the board so an integrated circuit can be plugged in rather than soldered."}]
for t in tnt:
    t.update({"kind":"general","confidence":"high" if t['abbr'] not in('COIL','RELAY','JACK.PIN') else "medium",
              "note":"Used in the Description column of pdf pages 67-71 but absent from the printed abbreviation table on pdf page 62."})
cnt=collections.Counter
stats={
 "rowsPerPage":{str(p):sum(1 for r in rows if r['src'][0]==p) for p in range(67,72)},
 "rowsPerPageColumn":{f"{p}{c}":sum(1 for r in rows if r['src'][0]==p and r['pageCol']==c) for p in range(67,72) for c in 'LR'},
 "rowsPerBoard":dict(cnt(r['board'] for r in rows)),
 "rowsPerBoardPerPage":{b:{str(p):n for p in range(67,72) if (n:=sum(1 for r in rows if r['src'][0]==p and r['board']==b))} for b in('MAIN','DSP')},
 "totalRows":len(rows),
 "assemblyRows":sum(r['isAssembly'] for r in rows),
 "newPartRows":sum(r['new'] for r in rows),
 "safetyRows":sum(r['safety'] for r in rows),
 "notInAssyRows":sum(r['notInAssy'] for r in rows),
 "markCombinations":{k:v for k,v in sorted(cnt(('△' if r['safety'] else '')+('*' if r['new'] else '')+('#' if r['notInAssy'] else '') or 'none' for r in rows).items())},
 "rowsWithoutRef":sum(1 for r in rows if r['ref'] is None and not r['isAssembly']),
 "rowsWithMarketRemark":sum(1 for r in rows if r.get('markets')),
 "distinctPartNos":len(set(r['partNo'] for r in rows)),
 "blankRowsInTable":{"69R":2},
 "typesUsed":dict(sorted(cnt(r['type'] for r in rows).items())),
 "typesUsedPerBoard":{b:dict(sorted(cnt(r['type'] for r in rows if r['board']==b).items())) for b in('MAIN','DSP')}}
verification={
 "method":"The Apple-Vision OCR of these pages contains many mirrored/duplicated readings, so the rows were not parsed from it. Pass 1 transcribed every row by eye from 300-dpi image crops (four crops per page). Pass 2 re-read every row against a fresh set of crops with different boundaries (three to four per page column), with the pass-1 text beside it. Three machine cross-checks ran between the passes.",
 "pass1":{"what":"transcription from image crops, all 10 page columns","rows":527},
 "pass2":{"what":"independent row-by-row proofreading against new crops, all 10 page columns","corrections":0,"correctionsPerPage":{"67":0,"68":0,"69":0,"70":0,"71":0}},
 "machineChecks":[
  {"check":"row count per column measured from the image (text bands in the PART NO. column)","result":"53 rows in every column except 69R = 50 (47 plain + 3 shaded, with a 2-row blank gap before the shaded rows); matches the transcription","corrections":0},
  {"check":"every transcribed ref / part number / type / description token looked up among the OCR tokens of its row","result":"122 of 527 rows flagged; every flag was OCR damage (mirrored text, MIZJ for MTZJ, Cyrillic look-alikes, split '0. 1uF'), none a transcription error","corrections":0},
  {"check":"image nearest-neighbour test: each PART NO. / type / description cell compared bitmap-to-bitmap with every other cell; a cell whose closest match carries a different transcribed string is flagged","result":"29 flags (near-identical strings such as HV453470/HV456470, VQ044600/VQ044900, VJ900100/VJ900700, Vi841300/Vi841800, DH24D2-OT/M vs /M2); each re-read at 1.4-4x zoom and confirmed as transcribed","corrections":0},
  {"check":"ink test of the margin left of every row against the transcribed marks, plus glyph-width classification of the marks","result":"136 rows with marks, 391 without; triangle 26-28 px, '*' 16 px, '#' 17-18 px; all agree","corrections":0},
  {"check":"letter O vs digit 0 by glyph width in rank letters, relay type, TORX/TOTX, TP00385, CLC3064-0101 and the 'i' part numbers","result":"rank 'O' and the O of DH24D2-OT/M are letters (20-21 px); all others digits (17-18 px)","corrections":0}],
 "crossChecksAgainstOtherPages":"MAIN schematic (pdf 61) FAN CONTROL / -VP REGULATOR blocks agree with the list for Q101/Q103 (B1375), Q102 (C1815 Y), D103 (MTZJ27B), D104 (MTZJ30D), R105 4.7K, R109 10 ohm 1W, R110 8.2K, R111 100, R112 2.2, R113 33 ohm 1W, R114 3.3K, with the safety triangle on the same parts. The idling-current adjustment table (pdf 10) names R333/R334/R393/R394 and VR301-VR305 on the MAIN P.C.B., all present here.",
 "srcBoxes":"row boxes computed from the image and checked with overlay.py on pdf 68 (left column) and pdf 69 (right column); pageNotes boxes checked on pdf 68."}
data={"_doc":doc,"_task":"T17","_pages":[67,68,69,70,71],"pages":pages,"rows":rows,"assemblies":assemblies,"marketVariantRefs":mv,"markLegend":markLegend,
      "typesNotInAbbreviationTable":tnt,"pageNotes":notes,"stats":stats,"verification":verification}
json.dump(data,open(ROOT+'data/manual/parts-b.json','w'),ensure_ascii=False,indent=2)
print(json.dumps(stats,ensure_ascii=False,indent=1))
print(len(mv)); 
for m in mv: print(m['board'],m['ref'],m['kind'],[(''.join(v['markets']),v['partNo']) for v in m['variants']],m['marketsNotListed'])
print(assemblies)
