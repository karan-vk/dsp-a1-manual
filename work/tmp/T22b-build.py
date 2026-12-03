import json
import re
from pathlib import Path

scratch = Path('work/tmp')
output = Path('data/research/semiconductors.json')
data = json.loads((scratch / 'T22b-original.json').read_text())
urls = json.loads((scratch / 'T22b-urls.json').read_text())
parts = {part['type']: part for part in data['parts']}
legacy = 'Legacy part. Current production status is unverified.'
unknown = 'Production status is unverified.'
bce = 'Marked face toward you, leads down, left to right: base, collector, emitter.'
ecb = 'Marked face toward you, leads down, left to right: emitter, collector, base.'
dip = 'Top view with notch up, pin 1 is upper left. Count anticlockwise.'
sanken = 'https://www.semicon.sanken-ele.co.jp/ctrl/en/product/category/Transistor/detail/?product='

def source(key, title, kind='datasheet'):
    return dict(url=urls.get(key, key), title=title, type=kind)

def sub(part, caveats, *sources, relation='functional substitute'):
    return dict(type=part, relation=relation, caveats=caveats, sources=list(sources))

def add(part, category, maker, used, beginner, technical, ds=None, ratings=None, package=None, pins=None,
        status=legacy, replacements=(), sources=(), confidence='high', **extra):
    entry = dict(type=part, category=category, maker=maker, usedFor=used,
                 summary=dict(beginner=beginner, technician=technical), status=status,
                 replacements=list(replacements), sources=([ds] if ds else []) + list(sources),
                 confidence=confidence, **extra)
    for key,value in (('ratings', ratings), ('package', package), ('pinout', pins)):
        if value:
            entry[key] = value
    parts[part] = entry
    return entry

def transistor(part, maker, pol, used, ds, values, package, pins, **kwargs):
    return add(part, 'transistor ('+pol+')', maker, used,
               'This transistor controls current in the '+used.split(' (')[0]+'.',
               kwargs.pop('technical', 'Use the pin diagram and compare the installed gain rank before fitting a replacement.'),
               ds, dict(zip(('VCEO','IC','PC','hFE','fT'),values)), package, pins, **kwargs)

def manual(page, note):
    return dict(kind='manual', src=dict(pdfPage=page), note=note)

nrnd = source('https://www.nisshinbo-microdevices.co.jp/en/design-support/discon/', 'Nisshinbo NRND list', 'manufacturer')
st78 = source('st78','ST L78 datasheet and package drawings')
st79 = source('st79','ST L79 datasheet and package drawings')
st78cat = source('https://www.st.com/en/power-management/l78.html','ST L78 order codes and status','manufacturer')
st79cat = source('https://www.st.com/en/power-management/l79.html','ST L79 order codes and status','manufacturer')
for name,device,ref,voltage,ic,vin,pc,pkg,order,ds,status,more in [
    ('AN78N05','Panasonic','FUNCTION IC2','+5 V relative to COMMON','300 mA','35 V absolute maximum','8 W absolute maximum, subject to datasheet derating','TO-126','1 input, 2 common, 3 output',source('an78n','Panasonic AN78N00 series datasheet'),legacy,[]),
    ('NJM78M15FA','New Japan Radio / Nisshinbo','VIDEO IC201','+15 V','500 mA','35 V absolute maximum','7.5 W at TC ≤85 °C with infinite heat sink','TO-220F','1 IN, 2 GND, 3 OUT',source('njm78m','Nisshinbo NJM78M00 datasheet'), 'NRND for FA package per Nisshinbo.',[nrnd]),
    ('NJM79M05FA','New Japan Radio / Nisshinbo','VIDEO IC204','−5 V','500 mA','−35 V negative input limit','7.5 W at TC ≤75 °C','TO-220F','1 COMMON, 2 IN, 3 OUT',source('njm79m','New Japan Radio NJM79M00 datasheet'),unknown,[]),
    ('NJM79M15FA','New Japan Radio / Nisshinbo','VIDEO IC202','−15 V','500 mA','−35 V negative input limit','7.5 W at TC ≤75 °C','TO-220F','1 COMMON, 2 IN, 3 OUT',source('njm79m','New Japan Radio NJM79M00 datasheet'),unknown,[]),
]:
    positive = not name.startswith('NJM79')
    candidate = {'AN78N05':'L7805CP','NJM78M15FA':'L7815CP','NJM79M05FA':'L7905CP','NJM79M15FA':'L7915CP'}[name]
    caution = 'Same terminal functions. Check headroom at full load, required input/output bypassing, and heat sinking against the replacement datasheet.'
    tech = 'Fixed linear regulator. Check input and output relative to its common pin and verify the load is free of shorts.'
    notes = []
    if name == 'AN78N05':
        caution += ' TO-220FP is larger than TO-126 and has 2.54 mm lead spacing instead of 2.3 mm. Check fit and the lifted common node.'
        tech += ' FUNCTION IC2 common is lifted by a diode, so the schematic shows about 5.5 V output relative to board ground.'
        notes.append(manual(57,'FUNCTION schematic shows IC2 COMMON about 0.6 V above ground and OUT about 5.5 V.'))
    if not positive:
        tech += ' The Yamaha pin chart appears mirrored. Follow the JRC outline and confirm board pads against the schematic before powering.'
        notes.append(manual(53,'The regulator drawing appears to reverse 1 and 3 relative to the JRC front view.'))
        caution += ' Old JRC example uses 2.2 µF input and 1 µF output. Compare ST’s bypass values and capacitor types with the actual board. Do not ground the negative input.'
    add(name,'voltage regulator',device,ref,'This part supplies a steady '+voltage+' to nearby circuits.',tech,
        ds,dict(output=voltage,current=ic,inputLimit=vin,dissipation=pc),pkg,order+' from left to right with marked face forward and leads down.',
        status,replacements=[sub(candidate,caution,st78 if positive else st79,st78cat if positive else st79cat)],sources=more,manualEvidence=notes)

sharp = source('q_pq05rf1','Sharp PQ05RF1 series datasheet, outline and electrical tables')
add('PQ05RF1','switched low-dropout voltage regulator','Sharp','VIDEO IC203, IC205, IC206',
    'Makes a steady 5 V supply that the amplifier can turn on or off.',
    'Check VIN, VOUT and VC against ground. A low control voltage can explain a missing output. Preserve the enable function.',
    sharp,dict(output='5.0 V nominal, 4.75–5.25 V at stated test conditions',current='1 A',inputLimit='35 V absolute maximum',
               dropout='0.5 V maximum at IO = 0.5 A (note 5)',control='ON at ≥2.0 V, OFF at ≤0.8 V at stated conditions'),
    '4-lead resin full-mold package, 2.54 mm pitch',
    'Marked face forward, leads down, left to right: 1 VIN, 2 VOUT, 3 GND, 4 ON/OFF control.',
    replacements=[sub('PQ05RF11','Same Sharp family, 5 V / 1 A with tighter output tolerance and the same four pins. Sourcing is legacy. The PQ05RF1V variant uses pin 4 for trim.',sharp,relation='same-family equivalent')])

lc = source('lc78213','onsemi/Sanyo LC78211, LC78212, LC78213 datasheet ENA4817A, pp. 1–6')
lc_eol = source('lc_eol','onsemi product discontinuance notice 20301','manufacturer')
lc_dist = source('https://www.mouser.com/en/ProductDetail/onsemi/LC78213-E?qs=dchgzKpACvLZip956stBTw%3D%3D','Mouser LC78213-E lifecycle','distributor')
for t,refs,n,l,r,address in [
    ('LC78213','IC4, IC5',7,'L1, L2, LCOM1, L3, L4, LCOM2, L5, L6, LCOM3, L7, LCOM4',
     'RCOM4, R7, RCOM3, R6, R5, RCOM2, R4, R3, RCOM1, R2, R1','0111 / 1111'),
    ('LC78211','IC3',8,'L1, L2, L3, L4, LCOM1, L5, L6, LCOM2, L7, L8, LCOM3',
     'RCOM3, R8, R7, RCOM2, R6, R5, RCOM1, R4, R3, R2, R1','0101 / 1101')
]:
    original = f'{t}-E'
    add(t,'serial analog audio switch','Sanyo / onsemi','FUNCTION '+refs,
        'Routes incoming sound to the path selected by the front-panel controls.',
        f'Two banks of {n} analog switches under Sanyo CCB serial control. Address bits A0 through A3 with S low/high are {address}. '
        'The LC78211, LC78212 and LC78213 differ in internal routing, pin functions and address. '
        'Compare with a known-working switch channel before condemning the IC.',
        lc,dict(VDD='+6 to +18.5 V relative to VSS',VEE='−18.5 to 0 V relative to VSS',supplyConditions='VDD − VEE ≥12 V and |VDD| ≥ |VEE|',
                analogInput='VEE through VDD',PD='100 mW at TA ≤75 °C',logicHigh='DI, CL, CE ≥4 V and S, RES ≥0.7 × VDD'),
        'DIP30S / DIP30SD, 400 mil',
        dip+f' Pins 1–11: {l}. 12 VEE, 13 CE, 14 DI, 15 CL, 16 VSS, 17 S, 18 active-low RES, 19 VDD. Pins 20–30: {r}.',
        'Obsolete −E order code per Mouser.' if n==7 else 'Legacy Sanyo/onsemi series. Verify the exact order code against the discontinuance notice.',
        replacements=[sub(original,'Same switch type ordered as the lead-free 400 mil DIP in the manufacturer datasheet. Check the marking and source. A verified same-number donor is a repair option.',lc,relation='same-device ordering variant')],
        sources=[lc_dist,lc_eol] if n==7 else [lc_eol],
        benchTest='A technician can verify VDD, VEE, reset and S, then check whether CL, DI and CE carry the correct address and switch bits before tracing each audio path.')

capref = source('panasonic_f','Panasonic Gold Capacitor F series, EEC-F5R5H473 and EEC-F5R5H104')
kc = source('kemet','KEMET FR series datasheet, FR0H473ZF')
kw = source('https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-kw-supercapacitors-coin-cells-data-sheet.pdf','Eaton KW coin cell supercapacitor datasheet')
el = source('elna','ELNA electric double-layer capacitor CH1 catalog')
add('0.047 F 5.5 V memory-backup capacitor','electric double-layer capacitor', 'Original maker unconfirmed',
    'FUNCTION C21, Yamaha VU545000','Stores enough energy to keep saved settings when the amplifier is unplugged.',
    'Yamaha lists 47,000 µF at 5.5 V. The circuit feeds the hold-up node through a diode. A tired or leaky capacitor can shorten retention, and leakage elsewhere on that node can look the same.',
    status='Original vendor and order code are unconfirmed. Panasonic discontinued the same-value EEC-F5R5H473 in 2014.',
    sources=[capref],aka=['C21 (FUNCTION)','VU545000','47000µF 5.5V','47 mF 5.5 V'],
    manualEvidence=[manual(63,'Parts list gives 47,000 µF, 5.5 V and Yamaha VU545000.'),manual(57,'C21 positive faces the diode-fed backup node. Negative returns through R31.')],
    replacements=[
        sub('KEMET FR0H473ZF','Same nominal 0.047 F and 5.5 V. The maker drawing specifies 5.08 mm pitch and a 21.5 mm diameter. Measure clearance and lead orientation first. Compare leakage/hold-up with service needs.',kc,source('https://www.digikey.com/en/products/detail/kemet/FR0H473ZF/4290865','DigiKey FR0H473ZF status','distributor')),
        sub('Eaton KW-5R5C104H-R','0.1 F, 5.5 V horizontal backup cell. Higher capacitance changes recharge time. Check lead pitch, height, polarity, leakage and hold-up in the actual circuit.',kw,source('https://www.eaton.com/us/en-us/skuPage.KW-5R5C104H-R.html','Eaton part specification','manufacturer')),
        sub('Panasonic EEC-F5R5H473','Same value, 5.0 mm lead pitch, 13.5 mm diameter and 9.5 mm maximum body height. Discontinued. Confirm whether this footprint fits the installed part position.',capref,relation='parametric equivalent')],
    benchTest='Let the backup node charge, unplug the unit, then have a technician monitor its voltage decay using a high-impedance meter. Compare decay with an isolated capacitor test if board leakage is suspected.')

sanken_alt = source('https://www.ame.cz/Elektronika/Aktivni-soucastky-IC-diody/Tranzistory/NF-pary-komplementarni-dvojice-tranzistoru/2SC4468-2SA1695-Sanken-par-pro-NF-vykonove-zesilovace-d114974','KTS-AME lists the pair as a replacement','distributor')
for original,alternate in [('2SC4467','2SC4468'),('2SA1694','2SA1695')]:
    old = parts[original]
    origsrc = source(sanken+original,'Sanken '+original+' product and lifecycle','manufacturer')
    old['sources'].append(origsrc)
    old['status'] = 'Active per Sanken product page. Check channel availability separately.'
    old['replacements'].append(sub(alternate,
        'Evaluate 2SA1695/2SC4468 together as a complementary pair. Sanken rates the replacements at 140 V magnitude VCEO, 10 A magnitude IC and 100 W PC. '
        'Compare gain rank and safe operating area, retain collector isolation, and verify heat-sink fit, bias and stability after fitting.',
        source(alternate.lower(),'Sanken '+alternate+' datasheet'),source(sanken+alternate,'Sanken active product','manufacturer'),sanken_alt))
for original,alternate,dskey in [('2SC4488','KSC2690A','ksc2690a'),('2SA1708','KSA1220A','ksa1220a')]:
    parts[original]['replacements'].append(sub(alternate+' (evaluation candidate)',
        'Engineering comparison only. Evaluate KSA1220A/KSC2690A as a pair. The onsemi parts use different lead assignments and have higher output capacitance, with gain specified at a different current. '
        'Verify each PCB pad, drive current, safe operating area, bias and stability before return to service.',
        parts[original]['sources'][0],source(dskey,'onsemi '+alternate+' datasheet')))

rohm1740=source('q_2sc1740s','ROHM 2SC2412K family datasheet including 2SC1740S')
c2603=source('2sc2603','Mitsubishi 2SC2603 databook page 4-34')
c3311=source('3311','Panasonic 2SC3311A datasheet')
transistor('2SC1740S','ROHM','NPN','power relay switching and speaker-relay control (VIDEO Q102, MAIN Q361)',rohm1740,
    ('50 V','150 mA','300 mW','R 180–390, S 270–560 at VCE = 6 V, IC = 1 mA','180 MHz typical'), 'SPT through-hole',
    'ROHM outline identifies emitter, collector and base. Confirm orientation against the package drawing and the PCB nets before fitting.',
    manualEvidence=[manual(60,'Q102 switches the RY101 coil. Q101 drives Q102 and D102 clamps coil flyback.'),manual(61,'Q361 buffers SRY into Q362/Q363. Alternate-use table item 8 is specific to Q361.')],
    replacements=[sub('2SC2603 (E/F)','Yamaha permits this at MAIN Q361. Check application separately at VIDEO Q102, where the transistor switches the relay coil. Confirm orientation using the Mitsubishi drawing.',c2603,relation='Yamaha factory alternate at MAIN Q361'),
                  sub('2SC3311A (Q/R)','Yamaha permits this at MAIN Q361. Compare lead layout and use the factory gain ranks.',c3311,relation='Yamaha factory alternate at MAIN Q361')])
transistor('2SC2603','Mitsubishi Electric','NPN','video switching and relay-control alternate (MAIN Q361)',c2603,
    ('50 V','200 mA','300 mW at TA = 25 °C','E 150–300, F 250–500 at VCE = 6 V, IC = 1 mA','200 MHz typical'),
    '3-lead through-hole, 1.25 mm nominal pitch','Manufacturer terminal-end view with flat edge at the top: 1 emitter, 2 collector, 3 base, left to right. Verify the board against this drawing.',
    manualEvidence=[manual(61,'Yamaha alternate-use table item 8 includes C2603 E/F for MAIN Q361.')],
    replacements=[sub('2SC1740S (R/S)','Factory alternate at Q361. The 2SC1740S has a lower current limit. This cross-reference is specific to MAIN Q361.',rohm1740,relation='Yamaha factory alternate at MAIN Q361')])
transistor('2SA933S','ROHM','PNP','muting and small-signal switching (FUNCTION and MAIN)',source('2sa933s','ROHM 2SA933/2SA933S databook page'),
    ('−40 V','−100 mA','300 mW at TA = 25 °C','Q 120–270, R 180–390 at VCE = −6 V, IC = −1 mA','140 MHz typical'),
    'SPT through-hole','Datasheet terminals 1 emitter, 2 collector, 3 base in the terminal-view drawing. Confirm physical orientation on the board.')
transistor('2SD1915F','Panasonic','NPN','small-signal switching and muting on multiple boards',source('xn1504','Panasonic XN1504 datasheet, identifies each element as 2SD1915F'),
    ('20 V (element)','300 mA (element)','See note','500–2500 at VCE = 2 V, IC = 4 mA (paired device specification)','80 MHz typical (paired device)'),
    '3-lead through-hole per Yamaha','Yamaha PDF page 53 gives B, C, E in the illustrated orientation. The composite Panasonic datasheet cannot establish the single-part lead order.',
    confidence='medium',technical='The Panasonic sheet is for two 2SD1915F elements in another package. It supports element ratings. The paired device’s power limit cannot be assigned to a single-package transistor.',
    manualEvidence=[manual(53,'See the grouped leaded transistor drawing for original package and pin orientation.')])
tb=source('pl_2SB1375','Toshiba 2SB1375 datasheet')
transistor('2SB1375','Toshiba','PNP','main power supply (MAIN Q101, Q103)',tb,
    ('−60 V','−3 A','2 W at TA = 25 °C, 25 W at TC = 25 °C','100–320 at VCE = −5 V, IC = −0.5 A','9 MHz typical'),
    'Toshiba 2-10R1A, molded collector fin',bce,aka=['2SBM'],
    manualEvidence=[manual(67,'Parts list truncates the type to 2SBM. The MAIN schematic and PDF page 53 identify 2SB1375.')])

parts['2SC1740S']['pinout'] = 'ROHM front outline and terminal view show 1 emitter, 2 collector, 3 base with the package drawn upright. Yamaha’s grouped chart puts the outer leads the other way around. Identify the installed leads using pad connectivity before powering.'
parts['2SC1740S']['sources'].append(source('https://www.rohm.co.jp/products/transistors/bipolar-transistors/standard-bipolar-transistors/2SC1740S-product','ROHM 2SC1740STP product page','manufacturer'))
parts['PQ05RF1']['ratings']['control'] += '. Open pin 4 enables output (Sharp note 6).'
parts['0.047 F 5.5 V memory-backup capacitor']['replacements'][0]['caveats'] = (
    'KEMET lists 0.047 F in its charge system and 0.060 F in its discharge system, at 5.5 V. The maker drawing specifies 14.5 mm diameter, 14.0 mm height and 5.08 mm pitch for FR0H473ZF. '
    'Verify the actual case and board clearance because distributor dimensions differ. Confirm polarity and hold-up after fitting.')
for name in ('2SC4488','2SA1708'):
    parts[name]['replacements'][-1]['caveats'] = parts[name]['replacements'][-1]['caveats'].replace(
        'use different lead assignments and have higher', 'have higher')
if 'lc_eol' not in urls:
    for name in ('LC78211','LC78213'):
        parts[name]['sources'] = [s for s in parts[name]['sources'] if s['url']!='lc_eol']
parts['LC78211']['status'] = legacy

ret = source('q_dtc143xs','ROHM DTA/DTC series databook pp. 802–803, original SPT and SMT outlines and ratings')
nxref = source('rohm_dtc_old','Nexperia/Philips semiconductor cross-reference guide, ROHM rows','manufacturer')
nx143 = source('https://assets.nexperia.com/documents/data-sheet/PDTC143X_SER.pdf','Nexperia PDTC143X series datasheet')
for t,pol,r1,r2,vi,i,pc,g,used,alt in [
    ('DTC143XS','NPN',4.7,10,'−7 to +20 V','100 mA',300,'30 min at IO = 10 mA, VO = 5 V','speaker and mains relay control (MAIN Q362/Q363 and VIDEO Q101)','PDTC143XS'),
    ('DTC114ES','NPN',10,10,'−10 to +40 V','50 mA, 100 mA maximum',300,'30 min at IO = 5 mA, VO = 5 V','video-board switching (Q11)','PDTC114ES'),
    ('DTC144ES','NPN',47,47,'−10 to +40 V','30 mA, 100 mA maximum',300,'68 min at IO = 5 mA, VO = 5 V','function-board switching (Q3)','PDTC144ES'),
    ('DTA143ES','PNP',4.7,4.7,'−30 to +10 V','−100 mA',300,'20 min at IO = −10 mA, VO = −5 V','video-board switching (Q4)','PDTA143ES'),
    ('DTA144EK','PNP',47,47,'−40 to +10 V','−30 mA, −100 mA maximum',200,'68 min at IO = −5 mA, VO = −5 V','DSP-board switching (Q3–Q10)','PDTA144EK'),
]:
    smd=t.endswith('K')
    caveat = ('Select the same footprint and terminal functions. Verify the candidate package drawing, current, dissipation and gain at the load current before fitting. '
              'The Nexperia document is a cross-reference, with current production for this exact order code unverified.')
    alternatives=[sub(alt,caveat,nxref,ret,relation='manufacturer cross-reference')]
    if t=='DTC143XS':
        alternatives[0]['sources'].append(nx143)
        alternatives.append(sub('ROHM DTC143XCA (SMT adaptation)',
            'Same 4.7 kΩ series and 10 kΩ shunt and same NPN switching sense. SOT-23 requires adaptation. '
            'Check power dissipation and output voltage at the actual coil load. Map terminals by function and retain the flyback diode.',
            ret,source('https://www.rohm.com/products/transistors/digital-transistors/standard/dtc143xca-product','ROHM DTC143XCA product and specifications','manufacturer')))
    add(t,'resistor-equipped transistor ('+pol+')','ROHM',used,
        'A small electronic switch with two resistors already built in.',
        'R1 is in series with the input. R2 connects the base to the emitter. Check both values and switching polarity when substituting. Ordinary BJT diode checks can be misleading.',
        ret,dict(supplyLimit='50 V' if pol=='NPN' else '−50 V',inputLimit=vi,outputCurrent=i,power=f'{pc} mW at TA = 25 °C',
                 R1=f'{r1} kΩ',R2=f'{r2} kΩ',gain=g),'SMT' if smd else 'SPT through-hole',
        'Use the ROHM top-view SMT diagram, Fig. 5: 1 emitter/common, 2 collector/output, 3 input.' if smd else
        'ROHM SPT outline, leads down, flat face toward the viewer: 1 emitter/common, 2 collector/output, 3 input through R1.',
        replacements=alternatives,manualEvidence=(
            [manual(60,'Q101 interfaces PRY to coil-switch transistor Q102.'),manual(61,'Q362 and Q363 sink the speaker relay coils. Check D311/D312 flyback diodes and series feeds before blaming a driver.')]
            if t=='DTC143XS' else [manual(53,'Yamaha groups DTA143ES with surface-mount devices. The ROHM catalog assigns the S suffix to leaded SPT.')] if t=='DTA143ES' else []))

transistor('2SD2396','ROHM','NPN','VIDEO supply circuit (Q104)',source('rohm2396','ROHM 2SD2396 datasheet scanned by DigiKey'),
    ('60 V','3 A continuous, 6 A single 100 ms pulse','2 W unmounted, 30 W at TC = 25 °C',
     'J 600–1200, K 1000–2000 at VCE = 4 V, IC = 0.5 A, single pulse','40 MHz typical'),
    'TO-220FN, molded collector fin',bce,
    sources=[source('https://www.rohm.com/products/transistors/bipolar-transistors/standard-bipolar-transistors/2sd2396-product','ROHM 2SD2396J product page','manufacturer')],
    technical='High-gain, low-saturation power transistor. Check the original case isolation and exact gain rank. Match saturation and available base drive before substitution.',
    replacements=[sub('2SD2396 (Secos, J-range evaluation)',
        'Same type number from a different manufacturer. Secos gives gain 600–1200, 60 V VCEO and 3 A IC with the same terminal functions. '
        'Its datasheet provides a 2 W ambient dissipation limit, so establish heat-sunk dissipation and safe operating area before using it. Match to the J rank only.',
        source('dsq_2sd2396','Secos 2SD2396 datasheet'),relation='same-number second source')])

transistor('2SC2412K','ROHM','NPN','DSP-board switching (Q1 and display section Q9xx)',
    source('q_2sc2412k','ROHM 2SC2412K family datasheet'),('50 V','150 mA','200 mW','Q 120–270, R 180–390 at VCE = 6 V, IC = 1 mA','180 MHz typical'),
    'SMT3 / SC-59 / SOT-346','Top-view figure: 1 emitter, 2 base, 3 collector (single lead).',
    manualEvidence=[manual(53,'Yamaha also permits rank S. This edition of the ROHM sheet gives the Q and R ranges. Verify any S-grade marking against an appropriate sheet.')])
for t,used,key,pkg,pin,watts in [
    ('2SC2878','VIDEO analog muting (Q2)','pl_2SC2878','Toshiba 2-5F1B',ecb,'400 mW'),
    ('2SC3326','DSP analog muting (Q11–Q18)','q_2sc3326','Toshiba 2-3F1A','Toshiba outline: 1 base, 2 emitter, 3 collector (single lead), from the package diagram.','150 mW')
]:
    transistor(t,'Toshiba','NPN',used,source(key,'Toshiba '+t+' datasheet'),
        ('20 V','300 mA',watts,'A 200–700, B 350–1200, reverse gain typical 150','30 MHz typical'),pkg,pin,
        technical='Low-saturation muting transistor. Its specified reverse gain matters when switching both halves of a small AC signal.')
transistor('2SC535','Hitachi','NPN','video-board small-signal stage (Q15)',source('q_2sc535','Hitachi 2SC535 datasheet'),
    ('20 V','20 mA','100 mW','60–200 at VCE = 6 V, IC = 1 mA','See admittance curves in datasheet'),
    '3-lead through-hole', 'Identify the terminal positions using the manufacturer drawing and Yamaha PDF page 53.')
add('2SA1037K','PNP surface-mount transistor','ROHM','DSP Q2 (parts list shortens the type to 2SA1037)',
    'Switches a small current on the DSP board.','Verify the installed marking and gain rank. The ROHM 2SA1037AK datasheet describes the later A-suffix type.',
    sources=[source('q_2sa1037ak','ROHM 2SA1037AK family datasheet, A-suffix variant')],confidence='medium',
    manualEvidence=[manual(53,'Yamaha gives 2SA1037K (Q/R/S), with collector on the single-lead side. Manufacturer limits shown in the 2SA1037AK sheet apply to that suffix.')])
add('2SK246','N-channel JFET','Toshiba','VIDEO Q103','Controls current with a voltage on its gate.',
    'The Y rank controls the zero-gate-bias drain current. Match that range and the terminal arrangement.',
    source('q_2sk246','Toshiba 2SK246 datasheet'),
    dict(IDSS='Y rank 1.2–3.0 mA at VDS = 10 V, VGS = 0',VGSoff='−0.7 to −6 V at VDS = 10 V, ID = 0.1 mA'),
    'Toshiba leaded 3-pin package','Use the manufacturer package diagram to identify source, gate and drain before fitting.')

def save():
    data['parts'] = list(parts.values())
    data['_doc'] = ('External component research keyed by type. Sources identify the actual manufacturer documents or lifecycle listings. '
                    'manualEvidence cites local factory evidence separately from manufacturer ratings. Replacements describe their relationship and fit limits. '
                    'An empty replacement list indicates no fit was established. deadEnds lists unresolved evidence gaps. '
                    '`aka` holds a part\'s own markings and ordering aliases only; replacement candidates are separate devices in `replacements`, and the transistor candidates carry maker / package / leadMap / limits / distinctDevice. '
                    'Where two makers number the same terminals differently a replacement carries pinCrosswalk (e.g. DTA144EK to PDTA144EK).')
    data['searchedOn']='2026-12-03'
    output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

save()

def diode(part,maker,used,ds,ratings,package,pin='The body band marks the cathode.', category='diode',**kwargs):
    beginner = 'Lets electrical current flow mainly in one direction.'
    tech = 'Compare the fitted polarity and the ratings at the actual operating current.'
    if category=='bridge rectifier':
        beginner='Turns AC from a transformer into DC for the amplifier.'
        tech='The two AC terminals feed four diodes. Confirm terminal order, surge capacity and thermal mounting.'
    elif category=='Zener diode':
        beginner='Helps hold a voltage near a set level.'
        tech='Match the breakdown voltage rank at the stated test current and compare the power rating, leakage and dynamic resistance.'
    return add(part,category,maker,used,beginner,tech,ds,ratings,package,pin,**kwargs)

v4148=source('1n4148','Vishay 1N4148 fast switching diode datasheet')
r133=source('https://www.rohm.com/products/diodes/switching-diodes/standard/1ss133-product','ROHM 1SS133T-77 product page','manufacturer')
diode('1SS133','ROHM','signal switching, clamps and relay flyback (including VIDEO D102 and MAIN D311/D312)',
      source('q_1ss133','ROHM 1SS133 datasheet'),
      dict(VRM='90 V',VR='80 V DC',IO='130 mA average',IFM='400 mA',trr='4 ns max at stated test circuit'),'DO-34',sources=[r133],
      replacements=[sub('Vishay 1N4148 (evaluation candidate)',
                          'Compare exact part limits and physical fit. The DO-35 body and rated surge conditions differ. Evaluate the actual clamp or flyback pulse before use, especially for the relay coils.',
                          v4148,source('q_1ss133','ROHM original ratings'))])
diode('1SS270A','Hitachi','VIDEO D302–D305',
      source('q_1ss270a','Hitachi 1SS270A datasheet'),dict(VRM='70 V',VR='60 V',IO='150 mA',IFM='450 mA'),
      'MHD axial glass',replacements=[sub('Vishay 1N4148 (evaluation candidate)','Compare the maximum forward current, capacitance, recovery time and body dimensions in the actual circuit.',v4148,source('q_1ss270a','Hitachi original ratings'))])
diode('1SR139-400','ROHM','TONE CONTROL D801/D802',source('q_1sr139','ROHM 1SR139-400 datasheet'),
      dict(VR='400 V repetitive',IO='1 A average under stated conditions',IFSM='40 A, one 60 Hz cycle'),'Axial leaded rectifier')
diode('MA185','Panasonic','MAIN D324–D333',source('q_ma185','Panasonic MA2C185 (MA185) datasheet'),
      dict(VR='200 V',VRM='250 V',IO='200 mA',IFRM='625 mA'),'DO-34-A1',aka=['MA2C185'])
diode('RB441Q-40','ROHM','VIDEO D208/D209 and MAIN D323',source('q_rb441q','ROHM RB441Q-40 datasheet'),
      dict(VRM='40 V',IO='100 mA',IFSM='1 A, one 60 Hz cycle'),'DO-34',category='Schottky diode')
diode('AK04','Sanken','VIDEO D204/D205',source('https://www.semicon.sanken-ele.co.jp/sk_content/ak%2004_ds_en.pdf','Sanken AK04 datasheet'),
      dict(VRM='40 V',IFAV='1 A',VF='0.55 V max at 1 A',IFSM='25 A at datasheet test pulse'),'Axial, 2.4 × 2.9 mm body',
      category='Schottky diode',status='Obsolete per Sanken.',
      sources=[source('https://www.semicon.sanken-ele.co.jp/ctrl/en/product/category/SBD/detail/?product=AK04','Sanken lifecycle and specifications','manufacturer')])
rohm355=source('https://www.rohm.com/products/diodes/switching-diodes/standard/1ss355-product','ROHM 1SS355TE-17 product specifications','manufacturer')
diode('1SS355','ROHM','small-signal switching across several boards',rohm355,
      dict(VR='80 V',IF='100 mA',trr='4 ns max'),'UMD2 / SOD-323',
      'Use the cathode mark in the ROHM package drawing.',status='1SS355TE-17 is listed on the ROHM product page.')
mtz=source('rohm1994','ROHM 1994 short form catalog, printed pp. 200–201, MTZJ voltage ranks')
for t,alias,vr in [
    ('MTZJ2.0B',None,'2.020–2.200'),('MTZJ5.1B',None,'4.94–5.20'),('MTZJ6.8B',None,'6.49–6.83'),
    ('MTZJ11.0B','MTZJ11B','10.50–11.05'),('MTZJ12.0C','MTZJ12C','11.74–12.35'),
    ('MTZJ15.0B','MTZJ15B','13.89–14.62'),('MTZJ27.0B','MTZJ27B','24.97–26.26'),
    ('MTZJ30.0D','MTZJ30D','29.02–30.51')
]:
    diode(t,'ROHM','bias, regulation or voltage clamping according to the board schematic',mtz,
          dict(VZ=vr+' V at 5 mA',PD='500 mW, see package derating'),'DO-34 axial',
          category='Zener diode',aka=[alias] if alias else [])
for t,v,key,als in [
    ('UDZ4.7BTE-17','4.550–4.750','q_udz',['UDZ 4.7BTE-17']),
    ('UDZS5.1BTE-17','4.980–5.200','udzs68',['UDZ 5.1BTE-17']),
    ('UDZS6.8BTE-17','6.650–6.930','udzs68',['UDZ 6.8BTE-17']),
]:
    diode(t,'ROHM','FUNCTION board voltage clamping',source(key,'ROHM '+('UDZ' if key=='q_udz' else 'UDZS')+' family datasheet'),
          dict(VZ=v+' V at 5 mA'), 'UMD2 / SOD-323',
          'Cathode corresponds to the package mark shown in the ROHM drawing.',category='Zener diode',aka=als,
          manualEvidence=[manual(53,'Verify actual suffix and footprint. Yamaha parts rows may omit the S in the UDZS series code.')])
for t,maker,used,key,vr,io,surge,pkg,alts in [
    ('S1NB20','Shindengen','VIDEO D101 and D201','q_s1nb20','200 V','1 A at TA = 25 °C on stated board','30 A','4-pin DIL bridge',[]),
    ('D3SBA20','Shindengen','MAIN D102','q_d3sba20','200 V','4 A at TC = 108 °C with heat sink','80 A','4-pin single-in-line bridge',[]),
    ('D15XB20','Shindengen','MAIN D101 (R/T/A/B/G)','q_d15xb20','200 V','15 A at TC = 100 °C with heat sink','200 A','4-pin single-in-line bridge',[]),
    ('RBV1306','Sanken','MAIN D101 (U/C)','v7_RBV_1306_Sanken','600 V','13 A with heat sink','80 A','4-pin RBV bridge',['RBV-1306']),
    ('RBA-406B','Sanken','VIDEO D202','q_rba406b','60 V','4 A with heat sink','40 A','4-pin Schottky bridge',[])
]:
    diode(t,maker,used,source(key,maker+' '+t+' manufacturer sheet'),dict(VRM=vr,IO=io,IFSM=surge+' at manufacturer test conditions'),
          pkg,'Locate the marked +, − and two AC terminals against the datasheet outline and board. Check the exact physical order before fitting.',
          category='bridge rectifier',aka=alts)
add('KV1851-TL','varactor diode','TOKO (KV1851 family)','DSP D12',
    'Changes capacitance with voltage so the oscillator can be tuned.','Match the capacitance versus voltage curve and actual body. The available E/K sheets cover other case and tape codes.',
    sources=[source('q_kv1851e','TOKO KV1851E datasheet'),source('q_kv1851k','TOKO KV1851K datasheet')],
    confidence='medium',manualEvidence=[manual(53,'The factory chart identifies KV1851-TL. See also DSP parts list and oscillator schematic.')])

vs=source('https://datasheets.ibselectronics.com/VS-12MB-NR-Fujitsu-datasheet-141892887.pdf#page=1','Fujitsu Components VS-NR series, order code, contacts, coil and bottom-view drawing')
for t,used,tech,pages in [
    ('DH24D2-OT/M','MAIN RY301, RY302, RY304','Preserve the coil configuration, contact form, footprint and contact ratings. Yamaha uses a separate parts-list code for RY303.',[69,61]),
    ('DH24D2-OT/M2','MAIN RY303','The parts list gives /M2. The schematic alternate-use table names DH24D2-OT(M) and JR2AD-DC24V for RY303. Verify the installed footprint and terminal positions.',[69,61]),
    ('DH12D1-O/M','VIDEO RY101','Mains relay. The factory lists VS-12MB-NR as another RY101 fitment. Compare actual pin positions, contact approvals, isolation and inrush rating before any interchange.',[77,60]),
]:
    add(t,'relay','Original maker unverified',used,
        'Uses a small coil to move contacts that connect or disconnect part of the amplifier.',
        tech,status='Legacy relay. Exact manufacturer drawing and lifecycle remain unverified.',
        sources=[vs] if t.startswith('DH12') else (),
        replacements=[sub('VS-12MB-NR','Yamaha lists this for the same RY101 position. Confirm market variant, PCB hole pattern, mains approvals and contact ratings from installed hardware.',vs,relation='Yamaha parts-list alternate')] if t.startswith('DH12') else [],
        manualEvidence=[manual(p,'Factory parts list or schematic identifies the type and position.') for p in pages],confidence='medium')
parts['DH24D2-OT/M2']['manualEvidence'].append(manual(61,'Alternate-use table item 9 shows JR2AD-DC24V for RY303. Exact relay datasheet unverified.'))
add('VS-12MB-NR','mains relay','Fujitsu Components','VIDEO RY101 variant',
    'Connects power to the main transformer when the amplifier turns on.','Compare the coil, contact form, terminal arrangement, clearances and safety approvals with the installed relay.',
    vs,dict(coil='12 V DC nominal, standard coil',contacts='1 form A (SPST normally open), series rated 15 A at specified loads'),
    'Through-hole power relay','Use the manufacturer bottom-view terminal layout and verify coil and contact pads before fitting.',
    'VS-NR series discontinued in March 2019 per Fujitsu datasheet.',manualEvidence=[manual(77,'Yamaha lists VS-12MB-NR as an alternative RY101 part.')])

save()

def chip(part,maker,used,beginner,tech,ds,ratings=None,package=None,pins=None,category='integrated circuit',**kwargs):
    return add(part,category,maker,used,beginner,tech,ds,ratings,package,pins,**kwargs)

dualpins = 'Top view, count from the pin-1 mark: 1 OUT A, 2 IN− A, 3 IN+ A, 4 V−, 5 IN+ B, 6 IN− B, 7 OUT B, 8 V+.'
ren = source('https://www.renesas.com/en/document/dst/upc4570-datasheet?r=496056','Renesas UPC4570 datasheet, current G2 and GR variants')
for t,used,ds,pkg,supply,pin,st,other in [
    ('NJM2068L-D','DSP and TONE CONTROL audio',source('njm2068','Nisshinbo NJM2068 datasheet'),'8-pin SIP','±4 to ±18 V',
     'Front leads down, 1 through 8 have the same functions as the top-view dual-amplifier numbering: 1 OUT A, 2 IN− A, 3 IN+ A, 4 V−, 5 IN+ B, 6 IN− B, 7 OUT B, 8 V+.','SIP8 discontinued per datasheet.',[]),
    ('NJM2068MD-T1','FUNCTION surface-mount audio stages',source('njm2068','Nisshinbo NJM2068 datasheet'),'DMP8','±4 to ±18 V',dualpins,
     'DMP8 remains in the maker datasheet. Check exact D rank and packing order code.',[]),
    ('NJM4556AL','TONE CONTROL IC804',source('njm4556a','Nisshinbo NJM4556A datasheet'),'8-pin SIP','±2 to ±18 V',
     'SIP package drawing, front leads down: 1 OUT A, 2 IN− A, 3 IN+ A, 4 V−, 5 IN+ B, 6 IN− B, 7 OUT B, 8 V+.','NJM4556AL is NRND per Nisshinbo.',[nrnd]),
    ('NJM2904M-T1','DSP IC19 and IC27',source('njm2904','Nisshinbo NJM2904 datasheet'),'DMP8','3 to 32 V total',dualpins,
     'M package listed in the current datasheet. Exact historical tape suffix status unverified.',[]),
    ('µPC4570HA','TONE CONTROL IC802',source('q_upc4570b','NEC µPC4570 datasheet, HA and G2 connection diagrams'),
     '9-pin slim SIP','Use NEC electrical characteristics',
     'NEC HA face view, leads down: 1 V−, 2 OUT1, 3 IN−1, 4 IN+1, 5 V+, 6 IN+2, 7 IN−2, 8 OUT2, 9 V−.',
     'HA appears in legacy NEC datasheet. Current Renesas sheet lists G2 and GR packages.',[ren]),
    ('µPC4570G2','FUNCTION and DSP audio',ren,'8-pin SOP, NEC 225 mil body','±4 to ±16 V recommended',dualpins,
     'G2-AP appears in Renesas ordering information.',[]),
    ('µPC4574G2','FUNCTION and DSP audio',source('q_upc4574b','NEC µPC4574 datasheet'),'14-pin SOP, 225 mil body','±4 to ±16 V recommended',
     'Top view, 4 V+, 11 V−. See the maker connection diagram for the four op amp sections.',legacy,[]),
]:
    replacements = []
    if t=='µPC4570G2':
        replacements = [sub('UPC4570G2-AP','Same G2 SOP ordering variant in current Renesas sheet. Confirm body width and lead pitch against the board.',ren,relation='same-device ordering variant')]
    if t=='µPC4570HA':
        replacements = [sub('UPC4570G2-AP (adapter required)','Same amplifier family. G2 has eight pins in two rows. An adapter must map both HA negative-supply pins and all channel and supply terminals. Verify noise and stability after fitting.',ds,ren)]
    tech='Select the actual package and part suffix. Compare rail voltage, input/output range and capacitive-load stability before substitution.'
    if t=='NJM4556AL':
        tech+=' This is a high-current dual amplifier. Compare available output current into the actual load.'
    chip(t,'NEC / Renesas' if t.startswith('µ') else 'New Japan Radio / Nisshinbo',used,
         'Amplifies or conditions a signal before it goes to the next circuit.',tech,ds,
         dict(supply=supply) if not supply.startswith('Use ') else None,pkg,pin,
         category='operational amplifier',status=st,sources=other,replacements=replacements)
add('NJM2904G-T1','operational amplifier','New Japan Radio','DSP-board option in Yamaha pin chart',
    'Conditions a signal on the DSP board.',
    'The modern NJM2904 datasheet covers M/E/V and other packages. Check the actual marking and footprint before applying those package details to G.',
    sources=[source('njm2904','Nisshinbo NJM2904 family datasheet, current package variants')],confidence='medium',
    manualEvidence=[manual(53,'NJM2904G-T1 appears in the grouped SOP pin chart. Parts list chiefly specifies NJM2904M.')])

hcu=source('https://akizukidenshi.com/goodsaffix/TC74HCU04AF_datasheet_ja_20140301.pdf','Toshiba TC74HCU04AP/AF/AFT datasheet')
hcup=source('https://toshiba.semicon-storage.com/eu/semiconductor/product/general-purpose-logic-ics/detail.TC74HCU04AF.html','Toshiba TC74HCU04AF product','manufacturer')
for t,pkg,used,alt in [
    ('TC74HCU04AP','DIP14-P-300-2.54','VIDEO IC13/IC14','SN74HCU04N'),
    ('TC74HCU04AF-TP1','SOP14-P-300-1.27A','DSP oscillator/interface logic','SN74HCU04D')
]:
    chip(t,'Toshiba',used,'Helps make or shape the timing signals used by digital circuits.',
         'Six unbuffered CMOS inverters. Oscillator stages rely on the single-stage transfer characteristic.',
         hcu,{'VCC':'2–6 V operating'},pkg,dip+' 7 GND, 14 VCC. Gate pins are in the manufacturer’s top view.',
         category='CMOS logic',sources=[hcup] if t.endswith('TP1') else [],
         replacements=[sub(alt,'Use the unbuffered HCU device. Check exact package and pad dimensions. The TI SOP body can differ from Toshiba AF. Verify oscillator start-up and amplitude in the actual circuit.',
                           hcu,source('hcu04ti','Texas Instruments SN74HCU04 datasheet'))])
for t,desc,use,key,pkg,supply in [
    ('TC74HC00AF','quad two-input NAND','DSP gate logic','q_tc74hc00','SOP14-P-300-1.27A','2–6 V'),
    ('TC74HC02AF-TP1','quad two-input NOR','DSP IC29','q_tc7402','SOP14-P-300-1.27A','2–6 V'),
    ('TC74HC151AF','8-to-1 selector with complementary outputs','DSP IC25','c74151','SOP16-P-300-1.27A','2–6 V'),
    ('TC74HC153AF','dual 4-to-1 selector','DSP IC26','https://toshiba.semicon-storage.com/info/TC74HC253AP_datasheet_en_20140301.pdf?did=10324&prodName=TC74HC253AP','SOP16-P-300-1.27A','2–6 V'),
    ('TC74HC157AF','quad 2-to-1 selector','DSP IC30','q_tc74157','SOP16-P-300-1.27A','2–6 V'),
]:
    n=14 if '14' in pkg else 16
    chip(t,'Toshiba',use,'Combines or routes digital control signals.',
        'High-speed CMOS '+desc+'. Verify the logic function, thresholds, output behavior and package when comparing a substitute.',
        source(key,'Toshiba '+t+' datasheet'),dict(VCC=supply+' recommended'),pkg,
        dip+f' {n//2} GND, {n} VCC. Use the manufacturer top-view pin map for signal pins.',category='CMOS logic',
        aka=['TC74HC157AF-TP1'] if '157' in t else [])
cd4=source('cd4051','Texas Instruments CD4051B, CD4052B and CD4053B datasheet')
chip('TC4052BF','Toshiba','DSP IC14','Routes one of four pairs of signals.',
     'Dual four-channel CMOS analog multiplexer. Digital select bits A and B control both switch banks.',
     source('c4052','Toshiba TC4051/4052/4053 BP/BF/BFT datasheet'),
     dict(VDDminusVSS='3–18 V recommended',VDDminusVEE='3–18 V recommended'),'16-pin Toshiba SOP',
     dip+' 16 VDD, 8 VSS, 7 VEE, 6 INH, 10 A, 9 B, 13 X common, 3 Y common.',
     replacements=[sub('CD4052BM (fit and circuit check)','Compare the SOP body width and footprint, logic levels, on-resistance and bandwidth. TI and Toshiba package outlines can differ.',
                       cd4,source('c4052','Toshiba original datasheet'))])
for t,desc,alt in [('µPD4051BC','single eight-channel multiplexer','CD4051BE'),('µPD4053BC','triple two-channel multiplexer','CD4053BE')]:
    chip(t,'NEC','VIDEO analog signal routing','Uses digital signals to choose which analog signal goes through.',
         'Yamaha identifies a 16-lead DIP '+desc+'. Verify power pins, channel assignments and analog bandwidth against PCB before substituting.',
         None,sources=[cd4],confidence='medium',manualEvidence=[manual(53,'Yamaha lists a 16-lead DIP. The TI family sheet gives function and candidate ratings only.')],
         replacements=[sub(alt,'Evaluate the PDIP alternative against the Yamaha schematic and the installed NEC part. Confirm per-channel wiring, pin positions, logic thresholds, signal swing and switching bandwidth.',cd4)])
chip('LC7824','Sanyo','VIDEO IC8','Selects a video or audio signal path under digital control.',
     'Serially controlled analog function switch. Compare its internal switch map and protocol against the application.',
     source('q_lc7824','Sanyo LC7824 datasheet ENN3641'),dict(VDD='4.5 to 9 V',VEE='−9 to 0 V',PD='100 mW max'),
     '16-pin DIP',dip+' Use the top-view pin assignment in ENN3641.')
chip('TC9162AN','Toshiba','DSP IC404','Routes analog signals under digital control.',
     'Sixteen analog switches arranged for high-voltage signal routing with serial control. Adjacent family types have different switch maps.',
     source('q_tc9162','Toshiba TC9162/TC9163/TC9164 AN/AF datasheet'),
     {'analogSwitchClass':'30 V high-voltage switch family per Toshiba feature summary'},'SDIP28-P-400-1.78',
     dip+' Use the TC9162-specific connection map in the manufacturer sheet.')
tc9273=source('https://www.alldatasheet.com/html-pdf/32129/TOSHIBA/TC9273N/246/1/TC9273N.html','Toshiba TC9273 family datasheet scan')
chip('TC9273N-004','Toshiba','DSP IC403/IC405','Routes audio between different amplifier circuits.',
     'Preserve the -004 suffix. Use the Yamaha schematic to verify switch positions and control codes. Family listings do not establish interoperation of other suffixes.',
     None,sources=[tc9273],confidence='medium',manualEvidence=[manual(53,'Yamaha gives a 28-lead shrink DIP.'),manual(58,'See the DSP switch circuit for pin connections.')])
chip('LC7535','Sanyo','FUNCTION IC6–IC9','Turns audio up or down in steps and supports loudness compensation.',
     'The 22-pin LC7535P sheet matches the package class in Yamaha. Compare signal routing and serial commands before replacing. LC7535M is a surface-mount part.',
     source('v2_LC7535P_SANYO','Sanyo LC7535P datasheet EN3887, 22-pin DIP'),
     dict(supplies='5 V logic and ±10 V analog (LC7535P)',attenuation='1 dB steps over 80 dB, 98 dB maximum (LC7535P)'),
     '22-pin DIP',dip+' LC7535P: 8 VEE, 10 VDD, 11 VSS, 12 CLK, 13 DI, 14 CE, 15 VCC.',
     aka=['LC7535P'],sources=[source('q_lc7535m','Sanyo LC7535M datasheet, separate outline')])
chip('LB1641','Sanyo','TONE CONTROL IC302','Runs the volume knob motor in either direction.',
     'Bidirectional motor driver with brake. The external Zener sets motor drive voltage. Check the motor and supply before replacing the driver.',
     source('q_lb1641','Sanyo LB1641 datasheet EN2575B'),dict(VCC1='7–18 V operating',VCC2='5–18 V operating',IOUT='±1.6 A absolute maximum'),
     '10-pin SIP','Use the front-view application/connection diagram for the two motor outputs, rail and input pins.')
chip('LC75710NE','Sanyo','DSP IC901/IC902','Lights the characters and symbols on the front display.',
     'Vacuum fluorescent display controller and driver. Companion types differ in character ROM content, which matters for correct display text.',
     source('q_lc75710','Sanyo LC75710NE, LC75711NE and LC75712E datasheet EN4907'),
     dict(VDD='4.5–5.5 V',VFL='VDD − 50 V to VDD operating'),'64-pin QFP',
     'Top view per manufacturer. VFL pin 1. See pin-functions table for grid, segment and serial input pins.')

chip('AK4324-VF','Asahi Kasei Microsystems','DSP IC10–IC13','Turns digital audio into analog audio for the amplifiers.',
     'Stereo 24-bit delta-sigma DAC with differential analog outputs. Check power-down, clock format, MCLK and mute before substituting.',
     source('ak4324','Asahi Kasei AK4324 datasheet 0168-E-01'),dict(supply='4.5–5.5 V',sampleRate='Up to 96 kHz',dynamicRange='105 dB typical'),
     '24-pin VSOP, 0.65 mm pitch',dip+' 1 DVSS, 2 DVDD, 4 MCLK, 5 PD, 6 BICK, 7 SDATA, 8 LRCK, 9 SMUTE, 16/17 right −/+, 18/19 left −/+, 20 AVSS, 21 VREF, 22 AVDD.',
     aka=['AK4324-VF-E2'])
ak5392=source('q_ak5392','AKM AK5392 datasheet p. 2, compatibility comparison with AK5391')
chip('AK5391-VS','Asahi Kasei Microsystems','DSP IC9','Turns analog inputs into digital audio for processing.',
     'Use the Yamaha schematic for actual supply and wiring. AKM documents differences in the reference and format pins and a 24-bit-only output for the AK5392. Compare hardware and serial format before evaluating that part.',
     None,sources=[ak5392],aka=['AK5391-VS-E2'],
     replacements=[sub('AK5392-VS (circuit adaptation only)',
         'AKM comparison on p. 2 identifies changed pins and reference connections. Confirm every change against the board and confirm acceptance of its 24-bit output. Same general function does not establish repair compatibility.',
         ak5392)],confidence='medium',manualEvidence=[manual(53,'AK5391-VS is a 28-lead SOP in the pin chart.'),manual(56,'See DSP schematic IC9 for AK5391 in-circuit connections.')])
chip('YM3436DK','Yamaha','DSP IC8','Receives the digital audio stream and recovers its clock.',
     'The Yamaha YM3436D family sheet covers the 44-pin DIR2. Use the service manual for the exact DK package wiring in this unit.',
     source('v33_YM3436D_Yamaha','Yamaha YM3436D DIR2 catalog LSI-213436D2'),dict(supply='5 V nominal',PLLfs='32–48 kHz per family feature summary'),
     '44-pin QFP','Top view, pin 1 at the chamfered corner. Number anticlockwise. See the Yamaha pin diagram.',
     manualEvidence=[manual(38,'Exact DK option pin table and circuit role.')])
dsp=source('dsps','Motorola/Freescale DSP56009 datasheet, pin assignment and ordering table')
chip('DSPI56009FJ81','Motorola / NXP','DSP IC301','Decodes DTS surround sound.',
     'The I code is Motorola’s DTS factory ROM variant. Generic and Dolby ROMs have other order codes. Keep the exact ROM variant and verify the companion EPROM.',
     dsp,dict(VCC='4.75–5.25 V',clockGrade='81 MHz core frequency'), '80-pin QFP, 14 × 14 mm, 0.65 mm pitch',
     'Top view, use pin-1 index and the Motorola package illustration. See datasheet section 1 for multi-function pins.',
     'NXP marks DSP56009 NRND and archives the datasheet.',aka=['DSP56009','DSP56009I'],
     sources=[source('https://www.nxp.com/products/DSP56009','NXP DSP56009 product lifecycle','manufacturer')])
h8=source('h83337','Hitachi H8/3337 series hardware manual, package and ordering table')
chip('HD64F3337YF16','Hitachi / Renesas','FUNCTION IC1','Runs the main controls and remembers settings.',
     'H8/3337Y dual-supply programming F-ZTAT type. A donor or blank device needs the correct Yamaha firmware and revision. The normal run supply is distinct from the flash programming rail.',
     h8,dict(VCC='5 V nominal'), '80-pin FP-80A QFP','Use the chip’s index corner and the Hitachi FP-80A diagram. PDF pages 25–26 show which functions Yamaha used.',
     manualEvidence=[manual(25,'Main CPU pin diagram. Parts list uses programmed CPU order code.')])
h825=source('h8325guide','Hitachi H8 family selection guide, H8/3257 entry')
chip('HD6473257P10','Hitachi','DSP IC1','Runs the digital audio control circuits.',
     'H8/3257 OTP microcontroller. The exact Yamaha program and revision matter. A blank OTP part needs the original firmware.',
     h825,dict(ROM='60 KiB OTP',RAM='2 KiB'),'64-pin shrink DIP',
     dip+' Yamaha PDF pages 27–28 give package pin numbers and signal assignments.',
     manualEvidence=[manual(27,'Yamaha identifies the P10 shrink-DIP part and provides package drawing.')])
chip('UM61256FS-15Q','UMC','DSP IC7 and IC303','Holds working data for the digital audio processors.',
     'High-speed 32K × 8 SRAM. Match the 15 ns speed class, voltage, full pin map and SOP body before substitution.',
     source('um61256f','UMC UM61256F SRAM family datasheet'),dict(supply='5 V nominal',organization='32,768 × 8',access='15 ns grade as marked'),
     '28-pin SOP',dip+' 14 GND, 20 CE#, 22 OE#, 27 WE#, 28 VCC.',
     manualEvidence=[manual(53,'UM61256FS-15Q shown in the 28-pin SOP drawing.')])
chip('M5M51008BFP-55','Mitsubishi Electric','DSP IC3, IC4, IC37','Holds temporary digital audio data.',
     '128K × 8 SRAM in the BFP SOP footprint. The available -VL/-VLL datasheet confirms the family and pin map. Verify the exact -55 supply and timing from the grade sheet or installed circuit.',
     source('q_m5m51008','Mitsubishi M5M51008 BFP family datasheet, -VL/-VLL grade'),dict(organization='131,072 × 8 family'),
     '32-pin SOP, 525 mil',dip+' Family map gives 16 GND, 32 VCC. Check the complete BFP pin map and exact grade.',
     confidence='medium')
chip('MSM27C131ZB','OKI','DSP IC302 (see EPROM CPU row and Yamaha pin chart)','Stores code used by the DSP.',
     'Use the existing Yamaha program image or a programmed donor with matching revision and package. Confirm the exact fitted marking before ordering.',
     None,sources=[source('https://en.wikichip.org/w/images/3/3e/OKI_Datasheet_%28July%2C_1999%29.pdf#page=62','OKI 1999 memory databook listing, exact full spec unverified','manufacturer')],
     manualEvidence=[manual(53,'Yamaha lists MSM27C131ZB in the 32-pin SOP cell.'),manual(74,'DSP parts list describes IC302 as EPROM CPU.')],confidence='medium')
for t,used,maker,plain,tech,pages,ss in [
    ('YSS214','DSP IC2','Yamaha','Creates the spatial effects and mixes digital audio channels.',
     'CDSP with a Yamaha-specific host interface. The ProMix 01 manual uses the same YSS214-F designation. Verify the exact chip marking and package if sourcing a donor.',
     [29,30,31],[source('https://civade.com/AudioPro/Yamaha/yamaha_pro_mix_01.pdf#page=23','Yamaha ProMix 01 service manual, YSS214-F pinout','manufacturer')]),
    ('YSS249','DSP IC5','Yamaha','Decodes Dolby Digital and Pro Logic audio for the surround channels.',
     'AC3PLav. Factory pin table and block diagram describe the host interface and serial I/O. Use a verified same-number donor if available.',
     [32,33,34],[]),
    ('PM4007A','DSP IC6','Pioneer','Recovers Dolby Digital from the RF output of a LaserDisc player.',
     'AC-3 RF demodulator. Pioneer documents it in the RFD-1 and lists it in the VSX-D906S. Verify marking and package when evaluating donor hardware.',
     [35,36,37],[source('https://www.manualslib.com/manual/370800/Pioneer-Rfd-1.html','Pioneer RFD-1 service manual, demodulator block diagram','manufacturer'),
                 source('https://www.manualslib.com/manual/4231406/Pioneer-Vsx-D906s.html?page=61','Pioneer VSX-D906S service parts list, IC9071','manufacturer')]),
    ('M35013-076SP','VIDEO IC12','Mitsubishi Electric','Adds on-screen text to the video picture.',
     'Match the full -076SP code. Use Yamaha’s pin table and circuit voltages to diagnose the overlay path. Exact manufacturer grade document remains unverified.',
     [39],[]),
    ('MC14576CP','VIDEO IC1/IC2/IC3/IC401','Motorola','Conditions video between switching stages.',
     'Yamaha groups this part with MC14577CP in the DIP8 pin drawing. Use the VIDEO schematic to determine wiring at each location.',
     [53,60],[]),
    ('MC14577CP','DSP IC17','Motorola','Conditions the incoming RF signal for the digital audio decoder.',
     'Pioneer uses the MC14577CF family variant in its AC-3 RF band-pass stage. Verify package and circuit values for the Yamaha CP version.',
     [53,56],[source('https://www.manualslib.com/manual/370800/Pioneer-Rfd-1.html','Pioneer RFD-1 service manual, MC14577CF RF filter','manufacturer')]),
]:
    chip(t,maker,used,plain,tech,None,sources=ss,confidence='medium',
         status='Legacy type. Exact public device datasheet and current production status are unverified.',
         manualEvidence=[manual(p,'Original Yamaha device data or schematic.') for p in pages],
         aka=[t+'-F'] if t.startswith('YSS') else [])

for t,maker,used,category,plain,tech,p in [
    ('TORX178A','Toshiba','DSP optical inputs','optical receiver','Turns light from an optical cable into a digital audio signal.',
     'Match optical connector, mounting and output format. TORX178S sheets cover a different suffix.',69),
    ('TOTX178','Toshiba','DSP CB3','optical transmitter','Sends digital audio as light to an optical cable.',
     'Check the exact module and metal locating tabs as well as supply and signal pad functions.',69),
    ('PTH9M04 BE','Murata (series attribution unverified)','VIDEO TH601','PTC thermistor','Changes resistance as the amplifier heats up.',
     'Confirm the resistance curve and mechanical contact with the original mounting. Yamaha specifies the 90 °C variant.',77),
]:
    add(t,category,maker,used,plain,tech,status=unknown,confidence='medium',
        manualEvidence=[manual(p,'Yamaha parts-list designation and location.')])

parts['2SC1740S']['status']='ROHM lists 2SC1740STP as obsolete.'
parts['2SC1740S']['replacements'].append(sub('2SC4081U3',
    'ROHM lists this as its replacement with similar characteristics. It is surface-mount, has lower dissipation and covers a reduced gain range. '
    'At VIDEO Q102 verify base drive and coil voltage before proving the repair. Map emitter, base and collector separately.',
    parts['2SC1740S']['sources'][-1],rohm1740,relation='manufacturer-suggested substitute'))
parts['2SD2396']['status']='ROHM lists 2SD2396J as last time buy. K rank status unverified.'

fluke = source('https://www.fluke.com/en-gb/learn/blog/digital-multimeters/how-to-test-diodes','Fluke DMM diode test and interpretation','manufacturer')
data['general'] = [
    dict(topic='Basic diode and bipolar transistor checks',kind='external',sources=[fluke],
         text='Remove mains power and confirm the large filter capacitors are discharged. Check an isolated silicon diode both ways. A healthy silicon junction normally conducts in one direction and reads OL in reverse. '
         'For an ordinary silicon BJT, use the base as the common probe. An NPN conducts from positive probe at base to emitter and collector. A PNP conducts with the negative probe at base. A low collector–emitter reading in both directions with the device isolated suggests a short. '
         'Lift a leg if parallel circuitry affects the reading. Resistor-equipped or compound transistors need their own circuit diagrams.'),
    dict(topic='Zener diode checks',kind='external',sources=[mtz,fluke],
         text='Diode mode can detect a short or open junction. It generally supplies too little voltage to verify the reverse breakdown. To verify the Zener voltage, isolate the part and use a current-limited test at the datasheet current, then compare with the exact voltage rank.'),
    dict(topic='Power transistor selection',kind='external',sources=[source('aki_2sc5200','Toshiba 2SC5200 ratings and SOA'),source('aki_2sa1943','Toshiba 2SA1943 ratings and SOA')],
         text='Compare both polarities, gain ranks at comparable currents, case isolation, lead order, safe operating area and thermal fit. Yamaha PDF page 10 gives the idling-current procedure. After a repair a technician can use a current-limited initial start and verify idle current, DC offset and stability before connecting speakers.'),
]
data['deadEnds'] = [
    'No exact public manufacturer datasheet verified for YSS214, YSS249, PM4007A, M35013-076SP, MC14576CP or MC14577CP. Use factory circuit data for these.',
    'Exact suffix documents or full electrical limits are still unverified for AK5391-VS, TC9273N-004, MSM27C131ZB, M5M51008BFP-55, NJM2904G-T1, 2SA1037K, KV1851-TL, TORX178A, TOTX178 and PTH9M04 BE.',
    'Panasonic documents 2SD1915F elements inside XN1504. Single-device dissipation, package orientation from its own datasheet, and hFE ranges for S/T remain unverified.',
    'No exact DH-series relay manufacturer datasheet verified. RY303 schematic cross-reference JR2AD-DC24V has no confirmed manufacturer drawing. Keep these application-specific.',
    'No currently produced universal drop-in confirmed for LC78213 or PQ05RF1. Same-device LC78213-E is obsolete and the same-family PQ05RF11 is legacy.',
    '2SC1145 is a Yamaha pin-chart misprint for circuit and parts-list type 2SA1145. It is excluded as a fitted type.',
]

save()

p79 = source('https://www.alldatasheet.com/html-pdf/13523/PANASONIC/AN79M12F/407/1/AN79M12F.html',
             'Panasonic AN79M00F negative regulator family datasheet, package and ordering')
p78 = source('https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Semiconductors%20ICs%20PDFs/AN78Mxx%28F%29%20Series.pdf',
             'Panasonic AN78Mxx/AN78MxxF positive regulator family datasheet')
for name,alt,ref,ds in [
    ('NJM79M05FA','AN79M05F','IC204',p79),
    ('NJM79M15FA','AN79M15F','IC202',p79),
    ('NJM78M15FA','AN78M15F','IC201',p78)
]:
    parts[name]['manualEvidence'].append(manual(60,f'VIDEO factory interchange table pairs {name} with {alt} for {ref}.'))
    parts[name]['replacements'].insert(0,sub(alt,
        f'Yamaha factory interchange option for VIDEO {ref}. Legacy supply. Consult the maker pin drawing and preserve the full-mold mounting, polarity and bypass components.',
        ds,relation='Yamaha factory alternate'))

parts['PQ05RF1']['replacements'].append(sub('TPS7A4701-Q1 (board-level candidate)',
    'Active TI 1 A adjustable LDO with enable and adequate nominal voltage class. QFN requires a thermally designed adaptation. '
    'Set the output to 5 V and verify enable thresholds, default-on behavior with an open control line, stability capacitors, dropout, startup and dissipation in each circuit.',
    source('tps7a47','Texas Instruments TPS7A47-Q1 datasheet'),
    source('https://www.ti.com/product/TPS7A47-Q1','Texas Instruments lifecycle and package','manufacturer')))
parts['LC7824']['status']='The Sanyo datasheet is stamped discontinued.'
parts['1SS355']['status']='ROHM marks 1SS355TE-17 NRND.'
parts['1SS355']['package']='UMD2 / SC-90A'
parts['1SS355']['ratings']={'VRM':'90 V', 'VR':'80 V', 'IO':'100 mA average', 'IFM':'225 mA peak', 'trr':'4 ns maximum at stated test conditions'}
parts['1SS355']['replacements'].append(sub('1SS355VMTE-17',
    'ROHM lists this as a same-pinout replacement in UMD2, with matching reverse voltage, average forward current and reverse recovery. Fit with the original polarity.',
    rohm355,source('https://www.rohm.com/products/diodes/switching-diodes/standard/1ss355vm-product','ROHM 1SS355VM product page','manufacturer'),
    relation='manufacturer-suggested substitute'))
parts['2SC1740S']['manualEvidence'].append(manual(60,'Interchange table for Q102 includes 2SC2603 E/F and prints 2SC3311 Q/R/S without an A. MAIN’s table prints 2SC3311A.'))
parts['2SC1740S']['replacements'][0].update(relation='Yamaha factory alternate at MAIN Q361 and VIDEO Q102',
    caveats='Yamaha lists Mitsubishi 2SC2603 E/F for both positions. Check actual board nets and lead orientation in the Mitsubishi outline before fitting.')
parts['2SC1740S']['replacements'][1]['type']='2SC3311A (Q/R/S)'
parts['2SC2603']['manualEvidence'].append(manual(60,'VIDEO interchangeable-parts table also lists 2SC2603 E/F for Q102.'))
parts['2SC2603']['replacements'][0].update(relation='Yamaha factory alternate at MAIN Q361 and VIDEO Q102',
    caveats='2SC1740S is the standard Yamaha fitment at these two references. Confirm the pin orientation from the data sheet and PCB.')
parts['2SC535'].update(package='TO-92 (2)',pinout='Hitachi perspective drawing shows the rounded side facing forward, leads down, left to right: 3 base, 2 collector, 1 emitter.')
parts['2SK246'].update(package='TO-92 / SC-43 / Toshiba 2-5F1C',
   pinout='Toshiba package drawing, body upright, leads down: 1 source, 2 gate, 3 drain from left to right.')
parts['2SK246']['ratings'].update(VGDS='−50 V absolute maximum',PD='300 mW at TA = 25 °C')
parts['2SK246']['ratings']['VGSoff']='−0.7 to −6 V at VDS = 10 V, ID = 0.1 µA'
parts['AK5391-VS']['ratings']={'resolution':'20 or 24 bit per AKM AK5392 compatibility table','dynamicRange':'113 dB per AKM comparison'}
parts['0.047 F 5.5 V memory-backup capacitor']['ratings']={
    'capacitance':'0.047 F nominal (Yamaha parts list, also a specified Panasonic F-series option)',
    'voltage':'5.5 V DC (Yamaha parts list and Panasonic F-series datasheet)'}
parts['0.047 F 5.5 V memory-backup capacitor']['pinout']='Polarized. Positive goes to the diode-fed hold-up node, negative toward R31 per PDF page 57. Verify lead pitch on the board.'
parts['µPD4051BC']['replacements'].insert(0,sub('TC4051BP','Listed by Yamaha for VIDEO IC4–IC7, IC402 and IC403. Use the BP through-hole package. Confirm the terminal map and analog range.',source('c4052','Toshiba TC4051/4052/4053 datasheet'),relation='Yamaha factory alternate'))
parts['µPD4053BC']['replacements'].insert(0,sub('TC4053BP','Listed by Yamaha for VIDEO IC9–IC11 and IC404. Use the BP through-hole package. Confirm the terminal map and analog range.',source('c4052','Toshiba TC4051/4052/4053 datasheet'),relation='Yamaha factory alternate'))
for t in ('µPD4051BC','µPD4053BC','TC74HCU04AP'):
    parts[t]['manualEvidence'] = parts[t].get('manualEvidence',[])+[manual(60,'VIDEO schematic factory interchange table documents alternate fitments.')]
parts['TC74HCU04AP']['replacements'][0]['relation']='Yamaha factory alternate'
parts['TC74HCU04AP']['replacements'].append(sub('MC74HCU04AN',
    'Yamaha lists the 14-pin DIP onsemi/Motorola HCU device for VIDEO IC13 and IC14. Use the unbuffered type and verify oscillator function after fitting.',
    source('hcu04on','onsemi MC74HCU04A datasheet'),relation='Yamaha factory alternate'))
for t,key,alias in [
    ('NJM2068MD-T1','NJM2068MD',None),('NJM2068L-D','NJM2068LD',None),('NJM2904M-T1','NJM2904M',None),
    ('2SA1037K','2SA1037',None),('MTZJ5.1B','MTZJ5.1B 5.1V',None),('RB441Q-40','RB441Q-40 T-77',None),
    ('2SD1915F','2SD1915F S,T',None),('MSM27C131ZB','EPROM CPU',None)
]:
    parts[t].setdefault('aka',[]).append(key)
for original,repl,u in [
    ('2SA1145','TTA004B','https://toshiba.semicon-storage.com/info/TTA004B_datasheet_ja_20170109.pdf?did=14369&prodName=TTA004B'),
    ('2SC4793','TTC011B','https://toshiba.semicon-storage.com/info/TTC011B_datasheet_ja_20141010.pdf?did=15598&prodName=TTC011B'),
    ('2SA1837','TTA006B','https://toshiba.semicon-storage.com/info/TTA006B_datasheet_en_20230606.pdf?did=35776&prodName=TTA006B')
]:
    for entry in parts[original]['replacements']:
        if entry['type']==repl:
            entry['sources'].append(source(u,'Toshiba '+repl+' datasheet'))
            if repl=='TTC011B':
                entry['sources']=[s for s in entry['sources'] if 'TTC004B' not in s['url']]
for t in ('2SC4793','2SA1837','2SC2705','2SA1145','2SC2240','2SA970','2SC1815','2SA1015'):
    parts[t]['status'] = 'Legacy Toshiba type. An official production or discontinuance notice for the original was not verified.'
data['deadEnds'][-3] = ('No exact DH-series relay manufacturer datasheet verified. RY303 schematic cross-reference JR2AD-DC24V has no confirmed manufacturer drawing. '
                        'VIDEO Q102 lists 2SC3311 without A, whereas MAIN Q361 lists 2SC3311A. No exact 2SC3311 sheet was verified.')
save()

# ---- astra-C review fixes (033, 034, 047) -------------------------------------------------------------------
# 034: `aka` holds the part's own markings and ordering aliases only. Replacement candidates are separate devices
# and live in `replacements`, each now carrying maker / package / lead map / operating limits (all read from the
# saved manufacturer data sheets in work/tmp/T22b-datasheets, or from the entry's existing sourced caveat).
CANDIDATE_NAMES = {'TTC5200','FJL4315','TTA1943','FJL4215',
                   'KSC3503 (common substitute)','TTC004B (Toshiba catalogue alternative)',
                   'KSA1381 (common substitute)','TTA004B (Toshiba catalogue alternative)',
                   'KSC1845 (common substitute)','KSA992 (common substitute)'}
for t in ('2SC5200','2SA1943','2SC2705','2SA1145','2SC2240','2SA970'):
    parts[t]['aka'] = [a for a in parts[t].get('aka',[]) if a not in CANDIDATE_NAMES]

CAND = {
 ('2SC5200','TTC5200'): dict(maker='Toshiba', package='TO-3P(L) (2-21F1A)', leadMap='1 base, 2 collector, 3 emitter', limits='230 V, 15 A, 150 W; hFE 80–160'),
 ('2SC5200','onsemi 2SC5200OTU / FJL4315OTU'): dict(maker='onsemi', package='TO-264-3LD', leadMap='1 base, 2 collector, 3 emitter (onsemi FJL4315 data sheet)', limits='250 V, 17 A headline ratings, 150 W; hFE O grade 80–160'),
 ('2SC5200','2SC5200N'): dict(maker='Toshiba', package='TO-3P(N)', leadMap='not re-checked here; read the Toshiba drawing', limits='230 V, 15 A, 150 W; hFE 80–160'),
 ('2SA1943','TTA1943'): dict(maker='Toshiba', package='TO-3P(L) (2-21F1A)', leadMap='1 base, 2 collector, 3 emitter (Toshiba TTA1943 data sheet)', limits='−230 V, −15 A, 150 W; hFE 80–160'),
 ('2SA1943','onsemi 2SA1943OTU / FJL4215OTU'): dict(maker='onsemi', package='TO-264-3LD', leadMap='1 base, 2 collector, 3 emitter (onsemi FJL4215 data sheet)', limits='−250 V, −17 A headline ratings; O grade; discontinued by onsemi'),
 ('2SC2705','KSC3503 (onsemi, ex-Fairchild; the 2SC3503 type)'): dict(maker='onsemi', package='TO-126-3LD', leadMap='1 emitter, 2 collector, 3 base (onsemi KSC3503 data sheet)', limits='300 V, 100 mA, 7 W (case); hFE 60–120 (D grade)'),
 ('2SC2705','TTC004B'): dict(maker='Toshiba', package='TO-126N', leadMap='1 emitter, 2 collector, 3 base (Toshiba TTC004B data sheet)', limits='160 V, 1.5 A; hFE 140–280'),
 ('2SA1145','KSA1381 (onsemi, ex-Fairchild; the 2SA1381 type)'): dict(maker='onsemi', package='TO-126-3LD', leadMap='1 emitter, 2 collector, 3 base (onsemi KSA1381 data sheet)', limits='−300 V, −100 mA, 7 W (case); hFE 100–200 (E grade)'),
 ('2SA1145','TTA004B'): dict(maker='Toshiba', package='TO-126N', leadMap='not re-checked here; read the Toshiba drawing', limits='160 V class, complement of TTC004B'),
 ('2SC2240','KSC1845 (onsemi, ex-Fairchild; the 2SC1845 type)'): dict(maker='onsemi', package='TO-92 (leadformed TO-92 3)', leadMap='1 emitter, 2 collector, 3 base (onsemi KSC1845 data sheet)', limits='120 V, 50 mA (the original is 100 mA), 500 mW; hFE 300–600 (F grade)'),
 ('2SA970','KSA992 (onsemi, ex-Fairchild; the 2SA992 type)'): dict(maker='onsemi', package='TO-92 (leadformed TO-92 3)', leadMap='1 emitter, 2 collector, 3 base (onsemi KSA992 data sheet)', limits='−120 V, −50 mA (the original is −100 mA), 500 mW; hFE 300–600 (F)'),
}
for (orig, rep), fields in CAND.items():
    hit = [r for r in parts[orig]['replacements'] if r['type'] == rep]
    assert len(hit) == 1, (orig, rep)
    hit[0].update(fields)
    hit[0]['distinctDevice'] = True   # a separately identified part, not a marking of the original

# 034: the onsemi FJL4315 / 2SC5200OTU sheet is a different device from the Toshiba original, say so in its relation.
for r in parts['2SC5200']['replacements']:
    if r['type'].startswith('onsemi 2SC5200OTU'):
        r['relation'] = ('different-maker part, not the Toshiba device: onsemi sells 2SC5200OTU and its own FJL4315OTU in TO-264 with 250 V / 17 A headline '
                         'ratings, against 230 V / 15 A in TO-3P(L) for the Toshiba original')
for r in parts['2SA1943']['replacements']:
    if r['type'].startswith('onsemi 2SA1943OTU'):
        r['relation'] = ('different-maker part, not the Toshiba device (TO-264, −250 V / −17 A headline ratings against −230 V / −15 A in TO-3P(L)), now discontinued')

# 033: KSC3503 capacitance. The onsemi Rev. 3 electrical-characteristics table (p2) prints TWO rows labelled Cob at
# VCB = 30 V, f = 1 MHz: 2.6 pF typ and 1.8 pF typ; the Features line says Cre = 1.8 pF. So 1.8 pF is most likely the
# reverse-transfer capacitance carrying a second 'Cob' label, and neither value should be quoted without that note.
for r in parts['2SC2705']['replacements']:
    if r['type'].startswith('KSC3503'):
        old = 'fT 150 MHz, Cob 2.6 pF, hFE 60–120'
        assert old in r['caveats']
        r['caveats'] = r['caveats'].replace(old,
            'fT 150 MHz, hFE 60–120')
        r['caveats'] += (' Capacitance: the onsemi Rev. 3 data sheet (p2, electrical characteristics) prints two rows both labelled Cob (VCB = 30 V, f = 1 MHz), '
                         'typ 2.6 pF and typ 1.8 pF, while its Features list gives Cre = 1.8 pF at VCB = 30 V; the 1.8 pF row is most likely the reverse-transfer '
                         'capacitance carrying a second Cob label (our reading, medium confidence), so do not quote either as one settled output capacitance. '
                         'The original 2SC2705 is 1.8 pF typ Cob; compare on the actual circuit. The same onsemi data sheet is stamped DISCONTINUED / not recommended for new design.')
        r['capacitance'] = dict(
            printedRows=[dict(symbol='Cob', conditions='VCB = 30 V, f = 1 MHz', typ='2.6 pF'),
                         dict(symbol='Cob', conditions='VCB = 30 V, f = 1 MHz', typ='1.8 pF')],
            featuresLine='Cre = 1.8 pF at VCB = 30 V',
            reading='second Cob row is probably Cre mislabelled (inference)', confidence='medium',
            sourceRevision='onsemi KSC3503/D Rev. 3, April 2025, page 2', kind='external')
        r['pinoutPrinted'] = '1 emitter, 2 collector, 3 base'

# 047: DTA144EK -> PDTA144EK terminal-number crosswalk (the two makers number the same three functions differently).
parts['DTA144EK']['pinout'] = ('ROHM databook Fig. 5 (SMT): 1 common (emitter), 2 output (collector), 3 input (base). '
                               'This is ROHM numbering; Philips/Nexperia numbers the same functions differently (see the PDTA144EK crosswalk).')
for r in parts['DTA144EK']['replacements']:
    if r['type'] == 'PDTA144EK':
        r['pinout'] = 'Philips/NXP PDTA144E series data sheet (2004 Aug 05), top view, SOT346: 1 base (input), 2 emitter (common), 3 collector (output).'
        r['pinCrosswalk'] = [
            dict(function='common / emitter', original='pin 1', candidate='pin 2'),
            dict(function='output / collector', original='pin 2', candidate='pin 3'),
            dict(function='input / base', original='pin 3', candidate='pin 1')]
        r['pinCrosswalkNote'] = ('The numbers differ but the functions are the same: a one-to-one number mapping (1→1, 2→2, 3→3) would swap input, common and output. '
                                 'Match by function, view both package drawings from the same side, and compare the two top-view outlines before fitting. '
                                 'The different numbering alone does not show that the part must be rotated or rewired; whether the pads line up depends on each maker\'s outline, which this record does not establish.')
        r['pinCrosswalkSource'] = dict(url='https://media.digikey.com/pdf/Data%20Sheets/NXP%20PDFs/PDTA144EE.pdf', title='NXP/Philips PDTA144E series product data sheet, 2004 Aug 05 (pinning table; PDTA144EK = SOT346)', type='datasheet')
        r['sources'].append(r['pinCrosswalkSource'])
        r['caveats'] += ' Pin numbers differ between ROHM and Philips; use the crosswalk, not the numbers.'
        r['distinctDevice'] = True
        r['maker'] = 'Nexperia (ex-Philips/NXP)'; r['package'] = 'SOT346 (SC-59)'
        r['leadMap'] = '1 base (input), 2 emitter (common), 3 collector (output)'

save()
