import json, re, unicodedata
from pathlib import Path

root = Path('data')
manual = {p.stem: json.loads(p.read_text()) for p in (root/'manual').glob('*.json')}
diag = manual['diag']
written_pages = set()
page_labels = {2:'cover', 40:'38-39', 41:'40-41', 54:66, 55:67, 56:68, 57:69, 58:70, 59:71, 60:72, 61:73, 62:74, 78:'90-91', 86:100, 87:101, 88:102}
chapters = []

def source(page, bbox=None):
    if isinstance(page, dict):
        return source(page['pdfPage'], page.get('bbox')) | {'manualPage': page.get('manualPage', page_labels.get(page['pdfPage'], page['pdfPage']-2))}
    written_pages.add(page)
    manual_page = page_labels.get(page)
    if manual_page is None:
        manual_page = page + 12 if 63 <= page <= 77 else page - 2
    return {'pdfPage':page, 'manualPage':manual_page, **({'bbox':bbox} if bbox else {})}

def provenance(src, basis, confidence='high', additional=()):
    return dict(src=src, kind='derived', basis=basis, confidence=confidence, **({'sources':list(additional)} if additional else {}))

def claim(src, basis, beginner, technician, *additional, confidence='high'):
    return dict(beginner=beginner, technician=technician, **provenance(src,basis,confidence,additional))

def fig(label, src):
    return dict(label=label, **src, src=src, kind='manual')

def part(board, ref, role, src, pcb=None):
    return dict(board=board, ref=ref, role=role, **({'pcbBoard':pcb} if pcb else {}), **provenance(src,'Component label and surrounding circuit or parts-list row.'))

def failure(symptomId, label, beginner, technician, src, basis, diagNo=None):
    return dict(label=label, symptomId=symptomId, href=f'/troubleshoot?symptom={symptomId}',
                beginner=beginner, technician=technician, **provenance(src,basis,'medium'),
                **({'diagMenu':diagNo,'diagHref':f'/diag/{diagNo}'} if diagNo else {}))

def chapter(id, title, claims, figures, keyParts, faults, **extra):
    chapters.append(dict(id=id,title=title, beginner='\n\n'.join(x['beginner'] for x in claims),
                         technician='\n\n'.join(x['technician'] for x in claims),claims=claims,figures=figures,
                         keyParts=keyParts,whatGoesWrong=faults,
                         **provenance(claims[0]['src'],'See the locally sourced claims below.', 'medium'), **extra))

def region(page,id):
    return source(next(r['src'] for r in manual[f'schematic-p{page}']['regions'] if r['id']==id))

def menu(no, sub=None):
    m=diag['menus'][no-1]
    return source(next(r['src'] for r in m['subMenus'] if isinstance(r,dict) and r['name']==sub) if sub else m['src'])

def row(f, board, ref):
    r=next(r for r in manual[f]['rows'] if r['board']==board and r['ref']==ref)
    return source(r['src'][0],r['src'][1:])

flow=source(40,[655,450,4050,2640])
outputs=source(41,[715,440,2570,1905])
digital=source(40,[675,480,1990,1100])
control=source(40,[2700,445,625,535])
analog=source(40,[685,1575,1070,1515])
conversion=source(40,[2090,1200,580,1285])
amplifiers=source(41,[2220,460,1070,1870])
power=source(41,[3260,1045,1210,1010])
video=source(41,[695,2330,3690,970])
cpu=region(57,'main-cpu')
subcpu=source(56,[3060,2115,1270,510])
bus=region(58,'dsp3-cpu-interface')
pwrreg=source(60,[4415,1100,1530,1620])
standby=source(60,[5825,2910,1080,1080])
mainpower=source(61,[485,3080,990,870])
fan=source(61,[770,3960,750,635])
vp=source(61,[740,4585,750,465])
backup=region(57,'standby-5v-regulator-and-backup')
dac=source(56,[4460,2700,2260,2320])
cdsp=source(56,[2890,2750,1560,2250])
ad=source(56,[4490,1680,2240,990])
tone=source(59,[2150,470,1170,1180])
vfd=region(58,'dsp3-fl-tube')
fronteffect=source(60,[2470,1040,1740,1860])
mainamp=source(61,[3490,460,3110,4560])
rlay=source(61,[1050,900,1010,830])
osd=source(60,[2680,3900,1780,1850])
rf=source(56,[760,405,3600,1530])
dird=source(56,[2100,2530,720,740])
fd=source(23,[195,1570,1930,1655])
settings=source(manual['set-menu']['tableSrc'])
history=source(diag['protection']['history']['src'])
open_diag=source(diag['opening']['src'])
gnd=source(3)
main_link=source(56,[6560,730,810,485])

chapter('big-picture','From input to speakers',[
 claim(flow,'Signal order on the two block-diagram sheets and the DIAG MAIN BYPASS route.',
       'Think of the DSP-A1 as a switchboard, a sound studio and seven power amplifiers in one case. You choose a source. The switchboard sends it down the listening path, the sound studio can unpack or reshape it, and the power amplifiers give the speakers the energy to play. A small computer coordinates your choices.',
       'Analog selection and digital input selection converge at the processing and analog changeover stages. Selected stereo analog can feed the main L/R bypass or enter the AK5391 A/D converter. Processed audio leaves the CDSP via the AK4324s, reaches the analog master volume and routing, and goes to the line outputs and seven speaker amplifiers.', outputs, menu(1,'MAIN BYPASS'), control),
 claim(outputs,'Speaker and subwoofer destinations on the output sheet.',
       'On this Yamaha, MAIN means the ordinary left and right speakers. FRONT means an extra pair for front effects. The subwoofer jacks send a small audio signal to a powered subwoofer or separate amplifier.',
       'Powered paths are MAIN L/R, CENTER, FRONT effect L/R and REAR L/R. SW L, SW M and SW R are split and mono line-level outputs. MAIN and CENTER coupler links expose the preamp-to-power-amp boundary.')
], [fig('Audio and control block diagram',flow),fig('Outputs and power amplifiers',outputs)], [
 part('FUNCTION','IC1','Main control microcomputer',cpu), part('DSP','IC2','Sound-field processor',cdsp,'DSP (1)'),
 part('FUNCTION','VR101','Master volume',region(57,'master-volume'))
], [failure('other','Speakers are quiet but a PRE OUT has sound',
            'The source reached the line output. The next stretch to check is the link and the speaker amplifier.',
            'Split the fault at the affected PRE OUT. On MAIN/CENTER, confirm the correct OUT-to-IN coupler link before tracing the corresponding amplifier and relay.',
            outputs,'Separate OUT and IN jacks and relay positions on the output sheet.',7)])

chapter('power','Mains, standby and supply rails',[
 claim(standby,'Standby transformer, bridge and PRY-to-RY101 wiring; FUNCTION regulator around IC2.',
       'The amplifier has a small always-ready supply and a much bigger switched supply. Think of the small one as a doorbell circuit. It keeps the power button and remote awake. When you ask for sound, an electrically operated switch connects the main transformer.',
       'VIDEO (6) T101 and D101 make the standby supply. +MB enters FUNCTION and feeds IC2. The R-model standby inset adds a regulator between +SUB and +MB. Its parts rows specify R/T. FUNCTION IC1 sends PRY to VIDEO (6) Q101/Q102, which energize RY101 to switch the main transformer primary. The secondary windings feed separate rectifier and regulator circuits.', backup,power,region(60,'standby-regulator')),
 claim(mainpower,'Rectifiers, reservoir capacitors and rail names on MAIN (3), and the separate low-voltage branches on VIDEO (3).',
       'A supply rail is a shared power line. The speaker amplifiers need larger supplies to move the speaker cones. Audio circuits use smaller positive and negative supplies so signals can swing in either direction. The digital circuits use their own low-voltage feeds. Keeping these jobs on separate feeds helps keep power-amplifier demands and digital switching away from small audio signals.',
       'MAIN (3) D101/C111–C112 make ±B1 and D102/C113–C114 make ±B2. The E-73 drawing annotates the nodes about +47.7/−47.6 V and +27.2/−27.3 V, respectively. VIDEO (3) IC201/202 make the ±15 V analog rails, IC203/204 the ±5 V pair, IC205 +5D2 and IC206 +5D1. Both digital feeds reach DSP (1) via CB8. +5D1 also has a direct feed from VIDEO (3) W204. These names are nominal supplies. The printed circuit annotations are reference readings.', pwrreg, main_link),
 claim(vp,'MAIN (3) VP regulator and transformer-fed FL pair; VFD filament and logic wiring on DSP (3).',
       'The display has two special needs. Its heater warms a wire inside the glass, and a separate negative supply lets the drivers turn the tiny glowing areas on and off.',
       'MAIN (3) Q103 supplies VP, drawn near −32 V. FL1/FL2 are the separate AC filament feed. DSP (3) has a 5 V-class logic supply as well. VP and the filament feed serve different functions.', region(58,'dsp3-filament-supply'),region(58,'dsp3-logic-supply')),
 dict(beginner='Standby leaves part of the mains circuit energized. Unplug the amplifier before opening it. Large power-supply capacitors can hold charge after unplugging.',
      technician='The standby primary is connected upstream of RY101. Verify stored charge has been safely discharged before handling or cold checks.',
      kind='general',confidence='high',src=standby,sources=[mainpower,gnd])
], [fig('Power supply overview',power),fig('Standby transformer and mains relay',standby),fig('Low-voltage supply and rail labels',pwrreg),fig('Power amplifier supplies',mainpower),fig('Display supply',vp)], [
 part('VIDEO','T101','Standby transformer',standby,'VIDEO (6)'),part('VIDEO','RY101','Mains relay',standby,'VIDEO (6)'),
 part('MAIN','D101','±B1 bridge rectifier',mainpower,'MAIN (3)'),part('MAIN','D102','±B2 bridge rectifier',mainpower,'MAIN (3)'),
 part('MAIN','Q103','Negative display rail regulator',vp,'MAIN (3)'),
 *[part('VIDEO', f'IC{n}', role, pwrreg,'VIDEO (3)') for n,role in enumerate(['+15 V regulator','−15 V regulator','+5 V regulator','−5 V regulator','+5D2 regulator','+5D1 regulator'],201)]
], [
 failure('other','No sign of life','The power button and remote both depend on the small standby supply.',
         'A dead unit can lose +MB, +5BU, reset or clock before PRY ever asserts. Separate a wake-up fault from a missing switched secondary.',standby,'Standby and PRY topology plus FUNCTION CPU supply on pdfPage 57.'),
 failure('shuts-off','PS PRT appears','The computer received a power-supply warning. The display may go dark if its own supply drops out.',
         'Use DIAG history and PRV to separate a missing monitored rail or transformer feed from a sensing fault. The code gives a combined reading.',source(diag['protection']['displays'][1]['src']),'PS PRT cause and timing; DIAG 9 scale.',9)
])

chapter('microcomputers','Two microcomputers and shared control lines',[
 claim(cpu,'Main and sub-CPU pin tables, schematic bus headers and #6 interconnect.',
       'Two small computers share the work. One listens to the controls and looks after the whole amplifier. The second manages the digital sound chips. They talk over a separate link, much like a front desk passing instructions to an audio booth.',
       'FUNCTION IC1 HD64F3337YF16 handles keys, remote, relays, protection and control peripherals. DSP (1) IC1 HD6473257P10 supervises DIR, decoders and CDSP. Inter-CPU #6 carries CLK, MTS (main to sub), STM (sub to main), /MRQ, /SRQ and /SBR (sub reset).',source(25),source(27),main_link),
 claim(bus,'FUNCTION control outputs and DSP (3) LC75710NE pin and chip-enable routing.',
       'Several chips listen to the same two command wires. One wire beats time, one carries the message, and a third wire tells selected chips when to listen. Each line of display text has its own driver chip. Losing the commands to one driver can leave that row dark. A chip that holds a shared wire at one voltage can disrupt other functions too.',
       'FUNCTION IC1 outputs SCK on pin 74 and SDT on pin 75. Enables CET, CEL1, CEL2 and CES select groups of peripherals. On DSP (3), CEL1 via R925 becomes CELA at IC902 for the upper row and icons. CEL2 via R926 becomes CELB at IC901 for the lower row. The drivers share SCK, SDT, /FLR and the scan clock from IC901. A chip or interconnect loading a shared net can resemble a controller fault.', source(26),region(58,'dsp3-fl-driver-b'))
], [fig('Controller relationships',control),fig('Inter-CPU connector and supply feeds',main_link),fig('Display serial interface',bus)], [
 part('FUNCTION','IC1','Main CPU',cpu),part('DSP','IC1','Digital-audio sub CPU',subcpu,'DSP (1)'),
 part('DSP','CB901','Display and front-controls connection',bus,'DSP (3)'),
 part('DSP','IC902','Upper display driver',region(58,'dsp3-fl-driver-a'),'DSP (3)'),
 part('DSP','IC901','Lower display driver and shared scan oscillator',region(58,'dsp3-fl-driver-b'),'DSP (3)')
], [
 failure('other','One line of the front display is blank','A whole row has one driver and one command-enable path. One missing dot is a different pattern.',
         'Compare the two CE feeds, shared serial activity, reset and scan oscillator before assigning the fault to a driver or tube.',bus,'Separate row enables and common nets on DSP (3).',6),
 failure('no-digital','Digital functions disappear together','The sound chips need their small computer and the instructions it receives from the main one.',
         'Correlate M:/S: firmware suffixes in menu 11 and link/status bits in menu 10 with reset and supply at the sub CPU.',menu(11),'CPU-version compatibility rule and STATUS link fields on pdfPage 22.',10)
])

chapter('analog-inputs','Analog inputs and source selection',[
 claim(analog,'DSP (5) input and REC OUT selectors and the TONE CON (6)/VIDEO (4) socket routing.',
       'Analog audio is a changing voltage that follows the sound. The source selector is like a patch panel operated from the front knob. The PHONO jack has a special first stage for a turntable cartridge. CD, tuner and tape use stronger line-level signals. Video sources also have separate left and right audio jacks.',
       'DSP (5) IC401 is the MM phono equalizer/amplifier. IC403/405 select analog sources including stereo audio from VIDEO (4) and front VIDEO AUX. IC404 handles TAPE 2 MONITOR and separately participates in record-out routing. IC402 buffers the selected L/R feed. TONE CON (5) interconnects the video-audio jack paths.',region(54,'dsp5-phono-eq-amp'),region(54,'dsp5-input-selector'),source(60,[4770,2900,2200,2910])),
 claim(region(54,'dsp5-main-buffer'),'Analog MAIN bypass and processed routes on pdfPages 14, 40 and 57.',
       'The amplifier can send stereo straight toward the main volume control or turn it into numbers for surround and sound effects. It can also send a recording feed while you listen through a separately selected path.',
       'L/R reaches the FUNCTION bypass and DSP (1) A/D path. The six-channel EXT. DECODER IN has separate buffers IC406–IC408 and enters FUNCTION at the analog changeover downstream of decoding. TAPE 1 and VCR 1 record selectors are branches of the signal path.',menu(1,'MAIN BYPASS'),region(54,'dsp5-6ch-buffer'))
], [fig('Analog and external-decoder input flow',analog),fig('Source selector on DSP (5)',region(54,'dsp5-input-selector'))], [
 *[part('DSP', r, role, region(54,box),'DSP (5)') for r,role,box in [
 ('IC401','Phono equalizer','dsp5-phono-eq-amp'),('IC403','Analog input switch','dsp5-input-selector'),('IC405','Analog input switch','dsp5-input-selector'),('IC404','Tape monitor and record switching','dsp5-tape2-monitor'),('IC402','Selected audio buffer','dsp5-main-buffer')]]
], [failure('other','Only one analog source is quiet or distorted',
            'Try another input of the same type. PHONO needs a turntable signal and tape playback uses the PLAY jacks.',
            'Separate source-specific input or routing faults from the common IC402 output and FUNCTION changeover. Check TAPE 2 MONITOR before diagnosing the selected source.',analog,'Shared buffer and separate tape monitor route.',1)])

chapter('digital-inputs','Optical, coaxial and LaserDisc RF inputs',[
 claim(digital,'Input selection and receiver clock recovery on the diagram and the YM3436DK pin table.',
       'Coaxial cable carries electrical pulses. Optical cable carries flashes of light. Both carry the rhythm and the audio data together. The digital receiver follows that rhythm so the rest of the machine knows when to read each bit.',
       'The selected coaxial/optical S/PDIF path enters DSP (1) IC8 YM3436DK (DIR) at DDIN pin 37. The PLL recovers timing. DOUT pin 3 carries serial data, with clock outputs including MCA, MCC and WC. The DIR can also provide crystal-derived timing for analog conversion.',dird,source(38)),
 claim(rf,'RF amplifier, PM4007A, IC7 RAM and digital-source selector shown on DSP (1).',
       'The LaserDisc AC-3 RF jack carries Dolby Digital wrapped inside a higher-frequency signal. An extra chip unwraps it before the regular digital receiver can read it. A LaserDisc RF problem can therefore leave your other digital sources working.',
       'The RF front end feeds IC6 PM4007A at CPIN pin 82. The circuit uses its VCXO and IC7 memory and forwards DAOUT pin 70 to the selector ahead of the DIR. MUTO pin 66 reaches the sub CPU and appears in DIAG STATUS (1), byte 2, bit 7.',source(35),source(36),menu(10,'STATUS (1)'))
], [fig('Digital inputs and block routing',digital),fig('RF input, demodulator and RAM',rf),fig('Digital interface receiver',dird)], [
 part('DSP','IC8','Digital interface receiver',dird,'DSP (1)'),part('DSP','IC6','LaserDisc RF demodulator',rf,'DSP (1)'),part('DSP','IC7','Demodulator work RAM',rf,'DSP (1)')
], [
 failure('no-digital','All digital sources are silent','A shared receiver or timing problem can affect every coaxial and optical input.',
         'Confirm the selected source reaches DDIN, then correlate DOUT and clocks with STATUS (1) byte 2 bit 0 (DIR2 unlock/error).',menu(10,'STATUS (1)'),'DIR unlock/error bit and signal flow.',10),
 failure('no-ac3','Only LaserDisc AC-3 RF is silent','The special RF input adds a stage the other digital jacks skip.',
         'Check RF selection and compare the demodulator MUTO status and output against a working PCM input path.',menu(10,'STATUS (1)'),'RF mute bit and the separate upstream RF path.',10)
])

chapter('decoders','Dolby Digital, Pro Logic and DTS decoding',[
 claim(source(32),'YSS249 internal diagram and DIAG AC3/DTS and PRO LOGIC routes, with the DTS daughterboard schematic.',
       'A decoder is like an unpacker. Dolby Digital and DTS can carry several channels in one stream. Pro Logic instead steers sounds from a two-channel mix toward the center and surround speakers. The amplifier uses different chips for the two digital formats.',
       'DSP (1) IC5 YSS249, called AC3PLav in DIAG, handles AC-3, Pro Logic and PCM pass-through. DSP (2) IC301 DSP56009 handles DTS using IC302 program ROM and IC303 work SRAM. The decoder paths feed the YSS214 through digital data selection; format handling and sound-field processing are separate stages.', source(40,[1980,475,690,540]),region(55,'dsp2-dts-decoder-ic301'),menu(3),menu(4)),
 claim(menu(3),'Input selection text, status display and IEC958 data-flag exception in menu 3.',
       'A player can send plain stereo even when a disc has a surround soundtrack. That can make stereo work while the surround decoder never starts.',
       'Check the incoming stream type and data flag. Menu 3 can decode AC-3 with digital-data flag clear in cases where normal operation will not. STATUS (8) distinguishes DTS board presence and decode activity.')
], [fig('Dolby and DTS paths',source(40,[1980,475,690,540])),fig('DTS decoder, oscillator and local memory',source(55,[365,375,4435,2160]))], [
 part('DSP','IC5','Dolby Digital and Pro Logic decoder',source(56,[1250,3600,1290,1240]),'DSP (1)'),
 part('DSP','IC301','DTS decoder',region(55,'dsp2-dts-decoder-ic301'),'DSP (2)'),
 part('DSP','IC302','DTS program ROM',region(55,'dsp2-program-rom'),'DSP (2)'),
 part('DSP','IC303','DTS working RAM',region(55,'dsp2-work-ram'),'DSP (2)')
], [
 failure('no-ac3','Stereo works but Dolby Digital does not decode','Check the stream the source is actually sending before suspecting a decoder.',
         'Compare AC-3 status with a known Dolby Digital bitstream, then split between receiver status, selection and decoder.',menu(3),'Forced decode and status in DIAG 3.',3),
 failure('other','DTS alone fails with a known DTS source','DTS has its own decoder board. Its presence and its decoding activity are separate clues.',
         'Check STATUS (8) for board presence and activity, then the DSP (2) power, reset and clock if the board appears inactive.',menu(10,'STATUS (8)'),'DTS status fields and PCB connections on pdfPage 55.',10),
 failure('no-pro-logic','A two-channel source plays but Pro Logic steering is missing','A working stereo path still leaves the surround steering path to check.',
         'Use menu 4 and its expected output routing to compare CENTER LARGE with EFFECT OFF.',menu(4),'Pro Logic route and EFFECT OFF comparison.',4)
])

chapter('sound-field','Sound-field processing and delay memory',[
 claim(cdsp,'YSS214 pins and RAM buses, and the Yamaha DSP parameter table.',
       'Imagine clapping in a hall. You hear the clap, quick reflections from nearby walls and then a fading tail. Yamaha programs recreate some of those arrivals with copies of the sound at different levels and delays. Fast memory gives the processor a place to keep the copies until it needs them.',
       'DSP (1) IC2 YSS214 takes serial digital audio on SI lines and sends four stereo streams SO0–SO3 to the DACs. External SRAM IC3, IC4 and IC37 on the CA/CD buses provides delay storage. The program table lists parameters such as initial delay, room size, liveness and, where used, reverberation settings. The processor also generates the DIAG channel test noise.',source(29),source(31),source(manual['dsp-programs']['tableSrc']),menu(7)),
 claim(menu(2),'DIAG 2 flow comparisons and the DIAG trouble-cause table.',
       'A comparison can tell you whether the sound disappears only when the processor uses its delay memory.',
       'Compare AC3→CDSP→SRAM with AC3PLav→CDSP using a known analog or PCM source. CDSP DIRECT also skips the decoder and can emit undecoded noise from compressed input. Check both sides of YSS214 because DIAG does not identify a failed CDSP by itself.', menu(2,'CDSP DIRECT'),source(diag['troubleCauses'][3]['src']))
], [fig('CDSP and external SRAM',cdsp),fig('DSP program parameters (sideways in scan)',source(manual['dsp-programs']['tableSrc']))], [
 part('DSP','IC2','Yamaha sound-field processor',cdsp,'DSP (1)'),
 *[part('DSP',r,'CDSP delay memory',source(56,[2900,4110,1390,870]),'DSP (1)') for r in ['IC3','IC4','IC37']]
], [failure('no-effect','Main sound works but sound-field effects are missing',
            'A straight-through source can play while the sound effects path is quiet.',
            'Compare the delay-memory and no-delay-memory routes. If both fail, use test noise and compare CDSP input/output activity before assigning the fault to memory.',menu(2),'Menu 2 comparisons and the test-noise origin.',2)])

chapter('converters','From voltage to numbers and back',[
 claim(ad,'Separate A/D path on DSP (1) and analog routing in DIAG MAIN BYPASS.',
       'The analog-to-digital converter is like taking a rapid series of snapshots of the changing audio voltage. The sound processor can work with those numbers. The main stereo bypass can keep the voltage in analog form throughout.',
       'AK5391 IC9 digitizes selected analog L/R. MAIN BYPASS leaves main L/R analog while other outputs can exercise the A/D, processing and D/A path. DSP 0dB also routes main L/R through conversion.',menu(1,'MAIN BYPASS'),menu(1,'DSP 0dB')),
 claim(dac,'Four AK4324 symbols, serial stream labels, paired outputs and signal conditioning on DSP (1).',
       'A digital-to-analog converter turns the stream of numbers back into a changing voltage. Each chip handles two channels. After conversion, small audio circuits smooth and prepare the outputs for the analog volume and routing.',
       'AK4324 IC10 takes SO0 for MAIN L/R, IC11 SO1 for C/LFE, IC12 SO2 for FRONT L/R and IC13 SO3 for REAR L/R. They share MCLK, BCK, WCK, and DMT (SMUTE). Differential outputs feed analog filter/buffer stages, then #7 via CB10 to FUNCTION.',conversion,source(56,[6615,1850,690,515]))
], [fig('A/D converter and input buffers',ad),fig('DACs and output filters',dac)], [
 part('DSP','IC9','AK5391 analog-to-digital converter',ad,'DSP (1)'),
 *[part('DSP',f'IC{n}',f'AK4324 for {label}',dac,'DSP (1)') for n,label in enumerate(['MAIN L/R','CENTER/LFE','FRONT L/R','REAR L/R'],10)]
], [failure('no-effect','One processed pair is silent or distorted',
            'Two outputs share each converter. If the built-in test also loses that pair, follow the path from the noise generator to those outputs.',
            'Use menu 7 to bypass the selected source and decoder. Compare SO data, common clocks and mute, and both analog outputs at DSP #7. A shared converter or an adjacent stage can affect a pair.',menu(7),'Test noise starts in the CDSP and traverses the DAC and analog output path.',7)])

chapter('volume-tone','Volume, tone and analog routing',[
 claim(region(57,'master-volume'),'FUNCTION master volume, changeover and channel trims; TONE CON motor driver.',
       'The big knob moves several volume controls together, like one handle pulling several faders. The remote turns the same knob with a motor. Behind that, the amplifier can fine-tune individual speaker levels.',
       'FUNCTION VR101 is an eight-gang motorized analog potentiometer. TONE CON (4) IC302 drives its motor. FUNCTION IC3 LC78211 switches DSP/bypass/external decoder feeds where wired. IC6–IC9 LC7535 provide electronic trims for center, subwoofer and effect routes.',region(57,'source-select-main-center-lfe'),region(57,'level-control-center-swm'),source(59,[4910,2150,1020,1650])),
 claim(region(57,'switch-ic-control-pins'),'LC78213 switch diagrams on FUNCTION and discrete tone controls on TONE CON.',
       'Speaker setup is like changing the route on a map. If a speaker is SMALL, some low bass can go by a different route. The bass and treble knobs change the tone on main left, main right and center. Balance changes the two main channels relative to each other.',
       'FUNCTION IC4 and IC5 are LC78213 analog switch ICs for filter and bass-routing choices. The TONE CONTROL assembly carries the separate analog tone stages, VR801 BASS and VR802 TREBLE for L/R/C, VR803 BALANCE for L/R, and SW801 BASS EXTENSION. DIAG 5 forces speaker-size and bass-routing choices.',tone,menu(5),settings)
], [fig('Master volume and post-volume routing',source(40,[2530,1170,2160,1600])),fig('Tone controls on TONE CON (2)',tone),fig('LC78213 control and supplies',region(57,'switch-ic-control-pins'))], [
 part('FUNCTION','VR101','Eight-gang master volume',region(57,'master-volume')),
 part('FUNCTION','IC3','Analog source changeover',region(57,'source-select-main-center-lfe')),
 *[part('FUNCTION',r,'LC78213 analog routing switch',region(57,'switch-ic-control-pins')) for r in ['IC4','IC5']],
 part('TONE CONTROL','IC302','Volume motor driver',source(59,[4910,2150,1020,1650]),'TONE CON (4)'),
 *[part('TONE CONTROL',r,role,tone,'TONE CON (2)') for r,role in [('VR801','Bass control'),('VR802','Treble control'),('VR803','Main L/R balance')]]
], [failure('other','Bass or center audio changes with speaker setup',
            'A setup change can send sound to a different speaker or to the subwoofer output.',
            'Review SPEAKER SET, then compare with the forced DIAG 5 paths. Signal at DSP #7 with loss later points downstream toward FUNCTION routing, volume, tone or output stages.',menu(5),'Forced analog routing and speaker setup combinations.',5)])

chapter('power-amplifiers','The seven power amplifiers',[
 claim(amplifiers,'Seven power-stage blocks, coupler jacks and schematic board outlines.',
       'Think of each power amplifier as an engine controlled by the same small audio signal that came from the volume section. It makes a stronger copy that can move a loudspeaker. The five main, center and rear engines share one board. The two front-effect engines sit on another.',
       'MAIN (1) carries MAIN L/R, CENTER and REAR L/R on ±B1. VIDEO (5) carries FRONT effect L/R on ±B2 via the MAIN path. MAIN and CENTER have accessible OUT-to-IN couplers. FRONT/REAR PRE OUT and the subwoofer jacks operate at line level.',mainamp,fronteffect,mainpower),
 claim(source(10,[270,420,1820,1280]),'Adjustment text and test points, with discrete output stages on the amplifier schematics.',
       'A small amount of current keeps each channel ready even when it is quiet. Too little can spoil quiet sounds. Too much can make the output parts run hot.',
       'The discrete class-AB output stages use channel-specific bias networks and emitter resistors. Idle-current adjustment uses the specified millivolt drop at the channel test points and the manual’s conditions. The PCB and schematic callouts identify the trim and test point for each power stage.',mainamp,fronteffect)
], [fig('Seven power stages and relay groups',amplifiers),fig('Main, center and rear output stages',mainamp),fig('Front effect amplifier pair',fronteffect)], [
 part('MAIN','VR301','REAR L idling-current adjustment',region(61,'rear-l-power-amp'),'MAIN (1)'),
 part('VIDEO','Q310A','Front effect output device',fronteffect,'VIDEO (5)'),
 part('VIDEO','Q314A','Front effect output device',fronteffect,'VIDEO (5)')
], [failure('other','Good PRE OUT but the matching speaker is silent',
            'The signal made it through the volume and processing circuits. Check the speaker path from there.',
            'Verify the MAIN or CENTER coupler first where applicable. Compare the affected power-stage input/output and inspect the corresponding relay channel and terminal path.',amplifiers,'The block drawing locates each boundary from PRE OUT to speaker.',7)])

protection_messages = []
protection_sources = {
    'I PROTECTION':region(61,'protection-current-combiner'),
    'DC PRT':region(61,'relay-contacts-dc-detect'),
    'PS PRT':region(60,'ps-voltage-detect'),
    'TMP PRT':region(60,'heatsink-sensor'),
}
for item, plain, tech in zip(diag['protection']['displays'], [
    'The amplifier detected too much current in a power stage and switched off immediately. The message appears in the stored history.',
    'A monitored voltage was outside the expected range. The amplifier switches off after 2 seconds. A fault in the display supply can leave the display dark.',
    'The common DC detector that watches all the power-amplifier outputs gave an abnormal reading. The amplifier switches off after about 3 seconds. Usually one output has a steady (DC) voltage on it, but the reading does not say which channel, and a fault in the detector itself can give the same message.',
    'The temperature circuit reported an overheating condition. A disconnected or faulty sensor circuit can also give an abnormal reading.'
], [
    'PRI, FUNCTION IC1 pin 65, is a shared digital alarm from channel current sensing. The MAIN (1) Q356 stage combines the detector feeds. No percentage is displayed.',
    'PRV, FUNCTION IC1 pin 30, is a combined analog monitor. DIAG 9 normal range is 3–20%. The code alone cannot identify the affected rail.',
    'PRD, FUNCTION IC1 pin 31, is the DC detector reading. DIAG 9 normal range is 1–13%. The percentage describes the detector input and cannot identify the affected channel.',
    'THM, FUNCTION IC1 pin 34, reads the temperature circuit. DIAG 9 lists 6–40% normal and shutdown below 5%. Above 40% suggests a temperature detection fault. The manual locates sensing at the rectifier heat sink for J/U/C and at the power-amplifier heat sink for R/T/A/B/G.'
]):
    id=item['id']
    protection_messages.append(dict(label=id, href='/protection#'+id.lower().replace(' ','-'),
        text=' '.join(x for x in [item['cause'],item.get('behaviour')] if x),
        **claim(source(item['src']),'Protection-message meaning, main CPU pin table and DIAG 9 reference bands.',
                plain,tech,cpu,menu(9),protection_sources[id])))

chapter('protection','Speaker relays and protection messages',[
 claim(rlay,'MAIN relay control and p41 channel-to-relay diagram.',
       'A speaker relay is an electrically operated switch between the amplifier and the speaker. The computer can disconnect the speakers when it sees a dangerous condition. The click from the switch can be one clue. The amplifier also has a separate mute circuit.',
       'FUNCTION IC1 commands SRY (pin 68) and /FMT (pin 66). On MAIN (1), RY301 serves MAIN L/R, RY302 CENTER, RY303 FRONT L/R and RY304 REAR L/R. The power relay RY101 is on VIDEO (6).',outputs,cpu,standby),
 claim(open_diag,'DIAG opening, protection history box, and AD DATA CHK scale.',
       'The computer keeps a note of the last protection trip. The note shown when you enter DIAG can be from an earlier incident. Write down the message while it is visible.',
       'DIAG initially shows model/checksum and either DIAGNOSTIC MODE or stored protection history. PS PRT and DC PRT report the abnormal CPU A/D reading. TMP PRT also has a percentage in the example. For these readings, 100% represents 5 V at the CPU input.',history,menu(9))
], [fig('Speaker relay drivers',rlay),fig('Protection message examples',source(11,[325,1860,1950,1125]))], [
 *[part('MAIN',f'RY{n}',role,rlay,'MAIN (1)') for n,role in enumerate(['MAIN L/R speaker relay','CENTER speaker relay','FRONT L/R speaker relay','REAR L/R speaker relay'],301)],
 part('FUNCTION','IC1','Protection monitoring and relay commands',cpu),
 part('MAIN','Q356','Common overcurrent alarm stage',region(61,'protection-current-combiner'),'MAIN (1)')
], [
 failure('shuts-off','The amplifier shuts itself off','Read the stored message to find out which warning the computer received.',
         'Record history before any reset. Menu 9 shows current detector readings and typically cannot identify the specific rail or channel by itself.',open_diag,'Opening history behavior and AD DATA CHK.',9),
 failure('other','Headphones work but the speakers are quiet','The headphone path branches before the speaker relays. A fault after that split can silence the speakers alone.',
         'Follow SRY and /FMT, then compare the line outputs, amplifier outputs and relay path for the affected channels.',outputs,'Separate headphone path on pdfPage 40 and speaker relay groups on pdfPage 41.')
], messages=protection_messages)

chapter('front-display','The fluorescent front display',[
 claim(vfd,'VFD grid, pin and anode maps, and DSP (3) driver/filament circuit.',
       'The fluorescent display is a glass tube with tiny patches that glow. A warm wire supplies electrons. A grid controls one group of patches, and each anode is a patch that lights when selected. Think of the drivers as scanning a row of windows quickly enough for the whole line to look steady.',
       'V901 32-BT-04G has 15 upper characters, 16 lower characters and an upper-bank indicator grid 16GA. Each character is 5×7. IC902 scans bank A and IC901 scans bank B. Their oscillator is shared. The logic feed, VP and FL1/FL2 all participate in tube operation.',fd,source(24,[185,400,2150,2750]),bus,region(58,'dsp3-filament-supply')),
 claim(source(24,[185,400,2150,2750]),'Grid/anode mappings and the DISPLAY CHK procedure.',
       'A dead character position, the same missing dot in many letters and a dead whole line tell different stories. The display test makes those patterns easier to spot.',
       'A repeated missing dot suggests a common anode path in that bank. A single absent position suggests its grid path. A dark bank suggests its enable, driver or associated wiring. Both banks dark calls for shared supplies, filament, reset, serial lines and scan clock checks.',menu(6),bus)
], [fig('V901 electrode connections',vfd),fig('FL display grid and segment drawing',fd),fig('Display test patterns',menu(6,'DISPLAY CHECK'))], [
 part('DSP','V901','Vacuum fluorescent display tube',vfd,'DSP (3)'),
 part('DSP','IC902','Upper text and indicator driver',region(58,'dsp3-fl-driver-a'),'DSP (3)'),
 part('DSP','IC901','Lower text driver and common oscillator',region(58,'dsp3-fl-driver-b'),'DSP (3)'),
 part('DSP','D902','Filament bias zener',region(58,'dsp3-filament-supply'),'DSP (3)')
], [failure('other','Dark display, missing dots or missing characters',
            'The shape of the missing area can point to the affected wire or chip.',
            'Compare the symptom against DIAG 6 and the grid/anode map. If the display is completely dark, check shared logic and display supplies before interpreting segment faults.',menu(6),'Display test pattern and DSP (3) wiring.',6)])

chapter('video','Video switching and on-screen display',[
 claim(video,'Separate video switch paths, recording and monitor branches on the block diagram and VIDEO schematic.',
       'The amplifier can act as a video switchboard for the TV. Composite video carries the picture on one signal. S-video uses separate brightness and color signals. The source selector and the recorder feed each have their own routing.',
       'VIDEO (2) carries composite selection around IC402. VIDEO (1) carries S-video selection around IC4/IC5 and the OSD circuitry. The signal/sync detector and record/monitor switches determine the path to the monitor and VCR outputs. VIDEO (4) carries the separate stereo audio jacks.',source(60,[660,920,3780,4840])),
 claim(osd,'M35013-076SP internal diagram and pin table; DIAG opening and monitor menu.',
       'The on-screen display chip adds letters to the picture, like a subtitle layer. The main computer sends the words to show while the video circuitry supplies the timing.',
       'VIDEO (1) IC12 M35013-076SP is addressed by clock, data and CES. Its CVIN and CVIDEO pins carry the composite overlay path, and sync and switching logic support the monitor outputs. The DIAG menu is one example of the OSD.',source(39),open_diag)
], [fig('S-video and composite monitor routing',video),fig('On-screen overlay and sync circuits',osd)], [
 part('VIDEO','IC402','Composite input selector',source(60,[660,1110,1470,1860]),'VIDEO (2)'),
 part('VIDEO','IC4','S-video input selector section',source(60,[705,3260,2040,1390]),'VIDEO (1)'),
 part('VIDEO','IC12','Monitor overlay generator',osd,'VIDEO (1)')
], [failure('other','Video passes but the on-screen text is missing',
            'The video switch can still work if the circuit that adds text has a problem.',
            'Compare background video and OSD at MONITOR OUT. Use the DIAG menu overlay to isolate the IC12 sync, reset, clocks, control and overlay signal path.',osd,'Separate overlay and selector circuits, IC12 pin table and DIAG monitor screen.',6)])

chapter('memory','Backup capacitor and settings',[
 claim(backup,'FUNCTION IC2/D9 +5BU circuit and C21 value on the sheet and in the parts list.',
       'The memory capacitor works like a small rechargeable store for the controller. With the mains unplugged, it can keep settings alive for a while. The charge gradually runs down.',
       'FUNCTION C21 is 47,000 µF (0.047 F), 5.5 V. It supports +5BU, the CPU backup branch fed through D9 from IC2. The diode isolates the backup branch as the supply falls. +5M is the separate branch via D10.',row('parts-a','FUNCTION','C21'),history),
 claim(menu(8),'DIAG PRESET menu, protection history and SET MENU settings table.',
       'SET MENU holds choices such as speaker size and where bass goes. DIAG is the service test menu. Its PRESET option decides whether your settings are kept when you leave the tests.',
       'With PRESET set to INHIBIT, DIAG exits without RAM initialization. RESERVED schedules backup RAM initialization at the next power-on after leaving DIAG, clearing user values and protection history. SET MENU MEMORY GUARD is a user setting.',settings,history)
], [fig('Backup rail and C21',backup),fig('DIAG PRESET options',menu(8))], [
 part('FUNCTION','C21','Memory hold-up capacitor',backup),
 part('FUNCTION','D9','Backup branch isolation diode',backup),
 part('FUNCTION','IC2','Standby 5 V regulator',backup)
], [failure('other','Settings disappear after a short unplug',
            'The backup circuit may be losing its stored charge too quickly. A scheduled memory reset can also erase the settings.',
            'Confirm PRESET was INHIBIT. Consider charge, leakage and isolation on the +5BU branch before identifying C21 as the cause.',backup,'Backup topology plus the documented initialization conditions in menu 8.',8)])

chapter('cooling','Heat sinks, fan and temperature sensing',[
 claim(fan,'MAIN (3) fan control, FUNCTION FAN and THM pins, and chassis view.',
       'The metal fins spread heat out so air can carry it away. The fan moves air when the controller calls for cooling. A separate temperature reading tells the controller when the heat is too high.',
       'FUNCTION IC1 pin 37 outputs FAN. MAIN (3) Q101 and Q102 drive the fan at CB108 from the +B2 side. IC1 pin 34 reads THM. The PDF 11 text describes different heat-sink sensing locations by market.',cpu,source(8),source(diag['protection']['displays'][3]['src'])),
 claim(menu(9),'THM reference band and separate high-reading sensor warning in DIAG 9.',
       'A temperature warning can mean the amplifier is too hot, or that the temperature circuit is reporting a bad reading.',
       'DIAG 9 gives THM 6–40% as normal, below 5% as shutdown and above 40% as a possible detection fault. The published circuit gives no fan speed schedule. A stationary fan at a single operating point does not establish a motor fault.',fan)
], [fig('Fan control and motor connector',fan),fig('Internal view and fan location',source(8,[395,390,1580,1160]))], [
 part('MAIN','Q101','Fan power-control transistor',fan,'MAIN (3)'),
 part('MAIN','Q102','Fan driver transistor',fan,'MAIN (3)'),
 part('MAIN','CB108','Fan unit connector',fan,'MAIN (3)'),
 part('VIDEO','TH601','Temperature-sensing element on VIDEO (9)',region(60,'heatsink-sensor'),'VIDEO (9)')
], [failure('shuts-off','Shutdown after warming up',
            'Compare the temperature warning with the unit’s airflow and how warm it has become.',
            'Record TMP PRT, then compare THM with the thermal condition. Check the separate airflow, motor/drive and sensor paths as indicated.',menu(9),'Thermal trip and sensor fault windows plus separate fan wiring.',9)])

pcb_sources = {}
for fname in ('pcb-a','pcb-b'):
    for p in manual[fname]['pages']:
        for v in p['views']:
            pcb_sources.setdefault(v['board'], source(p['pdfPage'],v['bbox']) | {'manualPage':p['manualPage']})

def board(name, sheet, role, extra=None):
    src = pcb_sources.get(name) or extra
    sheet_src = extra or source(sheet)
    return dict(board=name, role=role, schematicPdfPage=sheet,
                **provenance(src,'Board outline/title and the circuit functions shown on the corresponding sheet.',additional=[sheet_src] if src != sheet_src else []))

boards = [
 board('FUNCTION',57,'Main CPU, backup supply, analog changeover, master volume, bass routing and channel trims.'),
 board('DSP (1)',56,'Digital sockets and selection, RF demodulator, DIR, sub CPU, Dolby decoder, CDSP, ADC and DACs.'),
 board('DSP (2)',55,'DTS daughterboard with local program and work memory.'),
 board('DSP (3)',58,'Front tube, display drivers, infrared receiver and power and tape-monitor switches.'),
 board('DSP (4)',58,'Front-panel key ladder.'),
 board('DSP (5)',54,'Analog inputs, phono preamp, record selectors and external-decoder buffers.'),
 board('DSP (6)',58,'Canadian-model transformer tap switch.'),
 board('MAIN (1)',61,'Five power amps, signal muting, coupler and pre-out jacks, and all four speaker relays.'),
 board('MAIN (2)',61,'Speaker terminals and center-speaker A/B switch.'),
 board('MAIN (3)',61,'Power-amplifier rectifiers and reservoir capacitors, fan drive and negative display rail.'),
 board('MAIN (4)',61,'Small connector bridge for MAIN (1).'),
 board('VIDEO (1)',60,'S-video selection, video detection and monitor OSD.'),
 board('VIDEO (2)',60,'Composite video input and record routing.'),
 board('VIDEO (3)',60,'Regulated low-voltage supplies and their sensing.'),
 board('VIDEO (4)',60,'Rear stereo analog audio jacks for the video sources.'),
 board('VIDEO (5)',60,'Two front-effect power amplifiers.'),
 board('VIDEO (6)',60,'Mains input, standby transformer and power relay.',standby),
 board('VIDEO (7)',60,'AC outlet connection board on the J/U/C/R/T drawing.',source(60,[5880,4280,680,325])),
 board('VIDEO (8)',60,'Standby regulator between +SUB and +MB. The inset says R MODEL and the parts table includes R/T.',region(60,'standby-regulator')),
 board('VIDEO (9)',60,'Temperature sensor routed to FUNCTION.',region(60,'heatsink-sensor')),
 board('TONE CON (1)',59,'Tone amplifier, buffer, muting and headphone amplifier.'),
 board('TONE CON (2)',59,'Bass extension, bass, treble and balance controls.'),
 board('TONE CON (3)',59,'REC OUT selector.'),
 board('TONE CON (4)',59,'Input encoder and motor driver.'),
 board('TONE CON (5)',59,'Connector bridge for video-source audio.'),
 board('TONE CON (6)',59,'Front VIDEO AUX audio and video sockets.'),
 board('TONE CON (7)',59,'Front headphone socket.')
]
chassis=source(8,[395,390,1580,1160])
chapter('board-map','Where the circuits live',[
 claim(chassis,'Internal-view key cross-referenced to PCB artwork and schematic board labels.',
       'The board names work like addresses. Some share an assembly name even when their jobs differ. For example, the VIDEO group includes the front-effect speaker amps. Use the number in parentheses to find the individual board.',
       'Parts-list families are FUNCTION, DSP, MAIN, VIDEO and TONE CONTROL. PCB and schematic names distinguish sub-boards within those assemblies. Pair every designator with its family and, where given, its numbered PCB before locating or ordering a part.',source(42),source(47),source(60),source(61))
], [fig('Internal chassis and board locations',chassis)], [
 part('FUNCTION','IC1','Main CPU',cpu),
 part('DSP','IC1','Sub CPU with the same designator on a different board',subcpu,'DSP (1)'),
 part('MAIN','Q101','Fan drive',fan,'MAIN (3)'),
 part('VIDEO','Q101','Mains relay drive',standby,'VIDEO (6)')
], [failure('other','A symptom starts after a board was moved',
            'Trace the plugs between the boards involved. Similar board names can lead you to the wrong socket or part.',
            'Use the numbered PCB layout, connector labels and schematic mate references. Disconnect the mains and account for stored charge before handling internal plugs.',chassis,'Chassis key and schematic connection conventions.')], boards=boards)

def write(path, payload):
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')

write(root/'synth/how-it-works.json', {
    '_doc':'Ordered theory chapters. Each chapter exposes beginner and technician text assembled from individually sourced claims. Render claims when a source chip is needed per paragraph. src is the primary source and sources lists supporting scans. Figures also expose pdfPage and bbox directly for the crop viewer. keyParts use the parts-list board family and ref, with pcbBoard for the numbered physical board. whatGoesWrong uses the app’s existing symptom IDs and optional DIAG links. The protection chapter adds message records with exact strings and interpretations. The board map adds numbered PCB entries.',
    '_task':'SYNTH-howitworks', '_pages':sorted(written_pages), 'chapters':chapters
})

def slug(label):
    normalized = unicodedata.normalize('NFKD',label.lower())
    return re.sub(r'-+', '-', re.sub(r'[\s_]+','-',re.sub(r'[^\w\s-]','',normalized,flags=re.ASCII).strip()))

terms = []
def term(label, short, related, technician=None, src=None, aka=(), text=None, category='concept'):
    terms.append(dict(id=slug(label),term=label,short=short,related=[slug(x) for x in related],
        **({'aka':list(aka)} if aka else {}),**({'technician':technician} if technician else {}),
        **({'text':text} if text else {}),category=category,
        **(provenance(src,'Manual label, table entry or circuit cited at src, with an explanatory definition.') if src
           else {'kind':'general','confidence':'high'})))

general = """AC|Current that changes direction repeatedly.|DC,Mains,Transformer|Household AC and audio signals alternate at very different rates.|alternating current
DC|Current that flows in one direction. A steady voltage is also called DC.|AC,DC offset,Rail|A DC reading on a speaker output represents its steady component.|direct current
Voltage|The electrical difference between two points that can drive current.|Current,Ground,Volt
Volt|The unit used to measure voltage.|Voltage,Millivolt|V is the unit symbol.
Millivolt|One thousandth of a volt.|Volt,Idling current|mV is the unit symbol.
Current|How much electric charge flows past a point per second.|Voltage,Ampere,Resistance
Ampere|The unit used to measure electric current.|Current,Watt|A is the unit symbol.|amp
Resistance|How strongly a component opposes the flow of current.|Resistor,Ohm,Impedance
Ohm|The unit of resistance or impedance.|Resistance,Impedance|Ω is the unit symbol.
Watt|A unit that measures how fast energy is used or delivered.|Ampere,Volt|W is the unit symbol.
Frequency|How often a repeating signal goes through a complete cycle.|Hertz,Clock,Sample rate
Hertz|One cycle per second.|Frequency,Clock|Hz is the unit symbol.
Impedance|A measure of how much a component opposes changing current.|Resistance,Ohm,Speaker load|Impedance can vary with frequency and includes the effect of capacitors and coils.
Speaker load|The electrical demand a speaker and its wiring place on an amplifier output.|Impedance,Power amplifier
Resistor|A component that limits current or sets a voltage in a circuit.|Resistance,Ohm,Emitter resistor
Capacitor|A part that stores charge. It can smooth power or pass changing signals.|Capacitance,Electrolytic capacitor,Reservoir capacitor
Capacitance|How much charge a capacitor stores for a given voltage.|Capacitor,Microfarad
Microfarad|One millionth of a farad, a unit of capacitance.|Capacitance,Capacitor|µF is the unit symbol.
Electrolytic capacitor|A capacitor that uses an electrolyte and can store a lot of charge for its size. Most aluminum types have a marked positive and negative end.|Capacitor,ESR,Polarity|Check for a marked polarity or a bipolar specification.|electrolytic,electrolytic cap
ESR|The small internal resistance that makes a capacitor lose energy as current changes.|Capacitor,Electrolytic capacitor,Ripple|Equivalent series resistance depends on frequency and temperature.|equivalent series resistance
Reservoir capacitor|A large capacitor that stores energy and smooths the pulses from a rectifier.|Capacitor,Rectifier,Ripple|It may retain charge after mains power is removed.|filter capacitor,bulk capacitor
Ripple|The unwanted repeating rise and fall on a DC supply.|Reservoir capacitor,Rectifier,Rail
Inductor|A coil that resists quick changes in current.|Ferrite,Transformer,Filter|It stores energy in a magnetic field.|coil
Ferrite|A magnetic ceramic used in cores and beads to control high-frequency currents.|Inductor,EMI
Transformer|Coils linked by a magnetic field that transfer AC energy and can change its voltage.|AC,Mains,Inductor
Mains|The AC electricity supplied at the wall socket.|AC,Transformer,Fuse|Standby circuits may remain connected to mains while the amplifier is in standby.
Fuse|A safety part that opens the circuit if too much current flows for too long.|Current,Mains,Short circuit
Diode|A part that normally lets current flow more easily in one direction.|Rectifier,Zener diode,LED
Rectifier|A circuit that changes AC into DC that pulses in one direction.|Diode,Bridge rectifier,Reservoir capacitor
Bridge rectifier|A four-diode circuit that uses both halves of the AC cycle to make DC pulses.|Rectifier,Diode,Reservoir capacitor
Zener diode|A diode designed to conduct backwards at a specified voltage.|Diode,Regulator,Clamp
LED|A diode that gives off light when current flows through it in the forward direction.|Diode,Optical input|Light-emitting diode.
Clamp|A circuit that limits how far a voltage can rise or fall.|Zener diode,Diode
Polarity|Which end or direction is positive and which is negative.|Voltage,Diode,Electrolytic capacitor
Ground|The point used as zero volts for a circuit or as its shared return connection.|Voltage,Chassis,Protective earth|Circuit ground, chassis and protective earth are different designations. Where they connect depends on the circuit.|GND
Protective earth|A safety connection to earth intended to carry fault current away from exposed metal.|Ground,Chassis,Mains|Also called PE.
Chassis|The metal frame that holds the amplifier’s parts.|Ground,Protective earth,Heat sink
Rail|A shared wire or board trace that distributes a supply voltage.|Voltage,Regulator,Ground|Rail voltages are measured against their corresponding return.|supply rail,power rail
Regulator|A circuit that keeps a supply voltage near a set value as the load or input changes.|Rail,Voltage,Zener diode
Decoupling|Using local parts to keep changes in one circuit’s supply from spreading to another.|Capacitor,Rail,Ripple|A bypass capacitor near the supply pin provides a short path for fast changing currents.|decoupling capacitor
Transistor|A part that uses one electrical signal to control another. It can work as a switch or an amplifier.|BJT,FET,Power amplifier
BJT|A transistor with terminals called base, emitter and collector.|Transistor,Emitter resistor,Bias|Bipolar junction transistor.
FET|A transistor with a gate voltage that controls the path between source and drain.|Transistor,Analog switch,FET.CHP|Field-effect transistor.
Emitter resistor|A resistor in an output transistor’s emitter path that helps share current and provides a voltage that can be measured.|BJT,Idling current,Resistor|The voltage drop indicates emitter current through Ohm’s law.
Bias|A steady voltage or current that sets a part’s operating point.|Transistor,Idling current,DC
Idling current|The current a power amplifier draws through its output stage while it is quiet.|Bias,Emitter resistor,Power amplifier|Also called quiescent current. It can be inferred from the DC drop at the specified test points.|idle current,quiescent current
DC offset|A steady voltage riding on a signal that should average near zero.|DC,DC PRT,Power amplifier
Power amplifier|The stage that gives the audio signal enough current and voltage to drive a speaker.|Preamp,Speaker load,Relay
Preamp|The small-signal stage that selects or prepares audio before the speaker amplifier.|Line level,PRE OUT,Power amplifier|Short for preamplifier.|preamplifier
Op-amp|A small amplifier chip used for jobs such as filtering, buffering or boosting signals.|Buffer,Filter,Gain|An operational amplifier is usually used with feedback.|operational amplifier
Buffer|A circuit that passes a signal along while reducing the load on the previous circuit.|Op-amp,Line level,Impedance
Gain|How much a circuit increases or reduces the level of a signal.|Decibel,Attenuation,Op-amp
Attenuation|A reduction in signal level.|Gain,Decibel,Potentiometer
Decibel|A unit that compares two levels, such as how much a circuit raises or lowers sound.|Gain,Attenuation|dB is a logarithmic ratio. Units such as dBV specify a reference.|dB
Filter|A circuit or calculation that changes some frequencies more than others.|High-pass filter,Low-pass filter,Frequency
High-pass filter|A filter that passes higher frequencies and reduces lower ones.|Filter,Low-pass filter,Bass management|Often marked H.P.F. or HPF.|HPF,H.P.F.
Low-pass filter|A filter that passes lower frequencies and reduces higher ones.|Filter,High-pass filter,Bass management|Often marked L.P.F. or LPF.|LPF,L.P.F.
Relay|A switch operated by an electrical signal, usually through a coil.|Speaker relay,Mains relay,Contact
Contact|A metal surface in a switch or relay that makes or breaks the electrical connection.|Relay,Continuity
Potentiometer|A knob- or slider-operated part that varies a resistance or divides a voltage.|Resistor,Trimmer,Master volume|Often called a pot.|pot
Trimmer|A small adjustable part used to set a circuit value during service or assembly.|Potentiometer,Idling current|Can be a resistor or capacitor.
Analog signal|A changing voltage or current that represents the original sound or picture directly.|Digital signal,ADC,Line level
Digital signal|A set of distinct states that represents information as numbers or commands.|Bit,ADC,Clock
Analog switch|An electrically controlled switch that routes a changing signal.|Analog signal,Chip enable,LC78213
ADC|A circuit that measures an analog signal at regular intervals and expresses it as numbers.|DAC,Sample rate,Analog signal|Analog-to-digital converter.|A/D,A/D converter,analog-to-digital converter
DAC|A circuit that converts numbers into a changing analog signal.|ADC,Analog signal,Sample rate|Digital-to-analog converter.|D/A,D/A converter,digital-to-analog converter
Bit|A single 0 or 1 in digital information.|Byte,Digital signal,Bit clock
Byte|A group of eight bits.|Bit,STATUS
Bitstream|A sequence of digital bits carried one after another.|Bit,PCM,Serial bus
Sample rate|How many audio measurements are taken or played back each second.|ADC,DAC,Word clock|Often written fₛ and measured in hertz.
Clock|A repeating timing signal that lets circuits work in step.|Frequency,Crystal,PLL
Bit clock|The timing signal that tells a chip when to read each digital audio bit.|Clock,Word clock,Bit|BCK or BICK on the drawings.|BCK,BICK
Word clock|The timing signal that marks audio sample words or left/right slots.|Clock,Sample rate,Bit clock|WCK or LRCK on the drawings.|WCK,LRCK
Master clock|The faster reference clock used to time audio chips.|Clock,Sample rate,Bit clock|Often marked MCLK.|MCLK
PLL|A circuit that adjusts its own clock until it follows the timing of an incoming signal.|Clock,DIR,Crystal|Phase-locked loop.|phase-locked loop
Crystal|A quartz part that helps an oscillator keep steady time at a specific frequency.|Oscillator,Clock,Ceramic resonator|Crystals commonly use an XL designator in this manual.
Ceramic resonator|A ceramic timing part used with an oscillator to generate a clock.|Oscillator,Crystal,Clock
Oscillator|A circuit that produces a regular repeating signal.|Clock,Crystal,Ceramic resonator
VCXO|A crystal oscillator whose frequency can be nudged by a voltage.|Crystal,PLL,AC-3 RF|Voltage-controlled crystal oscillator.
Serial bus|A set of signal wires that sends data one bit at a time.|Bit,Clock,Chip enable|The display bus uses clock, data and select lines.
Chip enable|The signal that tells a particular chip or group of chips to accept a command.|Serial bus,IC|Also called CE or chip select in some circuits.|CE,chip select
IC|Several electronic components built into a single chip.|Transistor,PCB,Microcontroller|IC stands for integrated circuit.|integrated circuit
Microcontroller|A small computer on a chip that runs a device and reads or drives its connections.|IC,Clock,Serial bus|Often called a microcomputer or µ-COM.|microcomputer,microprocessor
Reset|A signal or action that starts a circuit from a known state.|Microcontroller,Clock,Active low
Active low|A signal that does its named job when the voltage is low.|Reset,Chip enable|A slash or bar often marks this convention.
RAM|Memory a chip can read and write while it operates.|SRAM,ROM,Backup memory|Random-access memory.
SRAM|Working memory that holds data as long as it has power, without periodic refresh.|RAM,CDSP,Backup memory|Static random-access memory.
ROM|Memory used to hold program or other fixed data a circuit can read.|RAM,Microcontroller|Read-only memory.
PCB|The flat board that holds parts and has copper paths that connect them.|Trace,Solder joint,Reference designator|Printed circuit board.|P.C.B.,printed circuit board
Trace|A copper strip on a board that acts as a wire.|PCB,Pad,Via
Via|A plated hole that links copper paths on different layers of a board.|PCB,Trace,Pad
Pad|An exposed metal spot on a board where a part or wire is soldered.|PCB,Solder joint,Via
Reference designator|A short printed label identifying a part on a board, such as C21 or IC1.|PCB,Schematic,Parts list|Use the board name with the designator because numbers repeat.|ref,refdes
Schematic|A drawing that shows how the electrical connections and components work together.|Block diagram,PCB,Reference designator
Block diagram|A simplified drawing showing which groups of circuits pass signals, power or commands to each other.|Schematic,Signal path,PCB
Signal path|The route sound, picture or command information follows through a device.|Block diagram,Analog signal,Digital signal
Parts list|The manual table that identifies components by reference, description and part number.|Reference designator,PCB,P.C.B. assembly
P.C.B. assembly|A circuit board supplied with parts installed, sometimes covering several connected board sections.|PCB,Parts list
Test point|A marked place in a circuit intended for a service measurement.|Multimeter,Oscilloscope,Idling current
Solder joint|A spot where melted solder has cooled to join a wire or component lead to metal on the board.|Pad,Cold joint,Reflow
Cold joint|A solder connection that formed poorly and may conduct intermittently.|Solder joint,Reflow,Continuity|An aged cracked joint can cause similar symptoms.
Reflow|Heating solder until it melts again to form or renew a connection.|Solder joint,Cold joint,Pad
ESD|A sudden discharge of static electricity that can damage electronic parts.|IC,Ground,FET|Electrostatic discharge.|electrostatic discharge
Multimeter|An instrument that measures common electrical quantities such as voltage, resistance and current.|Voltage,Continuity,Test point|A digital multimeter is often called a DMM.|DMM
Continuity|A test of whether two points have an electrical connection.|Multimeter,Open circuit,Contact
Oscilloscope|An instrument that plots voltage against time so you can see its shape and timing.|Clock,Test point,Frequency|Often shortened to scope.|scope
Short circuit|An unintended, very low resistance connection between two points.|Open circuit,Current,Fuse|A short can cause excessive current.|short
Open circuit|A broken or disconnected path that cannot carry current normally.|Short circuit,Continuity,Contact|Often described as open.
Dim-bulb tester|A bench current limiter that puts an incandescent lamp in series with the equipment’s mains supply.|Mains,Fuse,Variac|The lamp drops voltage under load. The tester provides current limiting and does not provide mains isolation.|DBT,dim bulb tester
Variac|A knob-adjustable transformer commonly used to vary AC voltage on a bench.|Mains,Transformer,Dim-bulb tester|Usually a variable autotransformer with a shared winding, so a typical unit provides no mains isolation. A plain variac only lowers the voltage; it does not limit the current into a fault, so for a first switch-on it is used only together with a current limiter (dim-bulb tester) or a variac with its own current limit.
Heat sink|A metal part, often with fins, that spreads heat out so air can carry it away.|Transistor,Fan,Thermistor|The manual’s “radiator” generally refers to a heat sink.|heatsink
Fan|A motor and blades that move air through or over hot parts.|Heat sink,THM,TMP PRT
Thermistor|A resistor whose resistance changes with temperature.|Resistance,Heat sink,THM
FL tube|A glass display whose small coated areas glow when struck by electrons.|Grid,Anode,Filament|FL refers to the vacuum fluorescent display in this manual.|VFD,vacuum fluorescent display,fluorescent display
Grid|An electrode that controls which group of dots or symbols can glow.|FL tube,Anode,Filament|The VFD is scanned one grid group at a time.
Anode|In the display, the electrode bearing the coating that lights up to make a dot or symbol.|Grid,FL tube,Filament|In a diode, anode names the terminal through which conventional forward current enters.
Filament|A fine wire heated so it emits electrons inside the display tube.|FL tube,Grid,Anode|The VFD filament also acts as the cathode.
Line level|A small audio signal meant for another audio input or amplifier.|Preamp,PRE OUT,Phono|Different connections can specify different nominal levels.
PCM|A stream of numbers representing samples of the sound wave.|ADC,DAC,Sample rate|Pulse-code modulation.
Coaxial input|A digital audio input that receives electrical pulses over a cable with a center conductor and an outer shield.|Optical input,S/PDIF,DIR|The connector’s resemblance to an analog audio jack does not make the signals interchangeable.
Optical input|A digital audio input that receives pulses of light over a fiber.|Coaxial input,S/PDIF,DIR|TOSLINK is a common optical connector format.
S/PDIF|A digital audio link that carries timing and audio on one electrical or optical signal.|Coaxial input,Optical input,DIR|Sony/Philips Digital Interface. DIAG refers to channel status using IEC958.|SPDIF
LFE|A soundtrack channel for dedicated low-frequency effects such as rumbles.|Bass management,Subwoofer,Dolby Digital|Low-frequency effects. The subwoofer path can also carry bass redirected from other channels.
Subwoofer|A speaker for deep bass, often with its own amplifier.|LFE,Bass management,PRE OUT
Bass management|The process of sending deep bass to speakers or a subwoofer suited to playing it.|LFE,Subwoofer,High-pass filter
Composite video|A video signal carrying brightness, color and timing together on one line.|S-video,OSD,Video sync|Often called CVBS.
S-video|A video connection that carries brightness and color on separate lines.|Composite video,OSD,Video sync|The components are Y (luma) and C (chroma).
Video sync|Timing information that tells video circuits where each line and field starts.|Composite video,S-video,OSD
NTSC|An analog television timing and color standard used by some market versions.|PAL,Composite video,Video sync
PAL|An analog television color standard used by some market versions.|NTSC,Composite video,Video sync
AM|A way to carry information by varying a carrier wave’s strength.|FM,RF
FM|A way to carry information by varying a carrier wave’s frequency.|AM,RF
RF|A high-frequency electrical signal that can carry other information.|Frequency,AC-3 RF,Demodulator|Radio frequency.
Demodulator|A circuit that extracts information carried on another wave.|RF,AC-3 RF,DIR
Modulator|A circuit that places information onto a carrier wave.|Demodulator,RF
EMI|Electrical noise that disturbs another circuit or device.|Ferrite,Filter,Decoupling|Electromagnetic interference.
Connector|A removable connection between parts, boards or cables.|PCB,Contact,Jumper
Jumper|A short link that connects two circuit points.|Connector,Trace,COUPLER
Rotary encoder|A control that sends pulses as its shaft is turned so the computer can detect movement.|Microcontroller,Clock,Input selector
Optocoupler|A part that sends a signal using light across a gap between two circuits.|LED,Optical input|Also called a photocoupler.|photocoupler,opto-isolator
Switch|A part that opens, closes or changes an electrical connection.|Relay,Contact,Analog switch
RCA connector|A round plug and socket often used for analog audio, composite video or coaxial digital audio.|Connector,Line level,Composite video|Another name is phono plug. Identify the signal by the equipment’s label.|RCA,phono plug"""
for line in general.splitlines():
    label,short,links,*extra=line.split('|')
    term(label,short,links.split(','),extra[0] if extra else None,aka=extra[1].split(',') if len(extra)>1 else ())

def model(label,short,links,src,tech=None,aka=()):
    term(label,short,links,tech,src,aka,category='manual usage')

model('DIR','The receiver chip that reads the selected digital input and recovers its timing.', ['PLL','S/PDIF','YM3436'],source(38),'Yamaha calls it a Digital Format Interface Receiver. DIAG uses DIR2.',('DIR2','digital interface receiver'))
model('YM3436','The DSP-A1’s digital input receiver chip.', ['DIR','S/PDIF','PLL'],dird,'DSP (1) IC8, type YM3436DK.',('YM3436DK',))
model('DSP','Digital signal processing changes sound using calculations. DSP is also the name of a board family in this amplifier.', ['CDSP','DSP program','Digital signal'],flow,'The same abbreviation can denote the processing function, the processor, or a PCB assembly.',('digital signal processor','digital signal processing'))
model('CDSP','The Yamaha sound-field chip that builds effects and can generate diagnostic noise.', ['DSP','YSS214','SRAM'],cdsp,'CDSP is the manual’s label for DSP (1) IC2. It has four stereo serial outputs.',('sound-field processor',))
model('YSS214','The Yamaha chip that applies sound-field processing.', ['CDSP','DSP program','SRAM'],source(29),'DSP (1) IC2. External SRAM holds delay data.')
model('YSS249','The chip that handles Dolby Digital and Pro Logic and can pass stereo PCM.', ['AC3PLav','Dolby Digital','Pro Logic'],source(32),'DSP (1) IC5.')
model('AC3PLav','The diagnostic and IC-data name for the Yamaha Dolby Digital and Pro Logic decoder.', ['YSS249','Dolby Digital','Pro Logic'],source(32))
model('PM4007A','The chip that recovers a digital stream from the LaserDisc AC-3 RF signal.', ['AC-3 RF','DIR','Demodulator'],source(35),'DSP (1) IC6.',('PM4007',))
model('DSP56009','The decoder chip for DTS sound.', ['DTS','DSP','ROM'],region(55,'dsp2-dts-decoder-ic301'),'DSP (2) IC301, marked DSPI56009FJ81 in the schematic.',('DSPI56009','DSPI56009FJ81'))
model('Dolby Digital','A digital sound format that can carry several channels in one compressed stream.', ['AC-3 RF','YSS249','Bitstream'],menu(3),'Also labeled AC-3.',('AC-3','AC3'))
model('AC-3 RF','A LaserDisc output that carries Dolby Digital on a radio-frequency signal.', ['Dolby Digital','Demodulator','PM4007A'],digital,'The LD RF jack uses the PM4007A before the standard digital receiver.',('Dolby Digital RF',))
model('Pro Logic','A decoding mode that steers sounds in a two-channel mix toward main, center and surround speakers.', ['YSS249','CENTER','REAR'],menu(4),'Selects direction from the encoded matrix rather than receiving independent compressed channels.',('Dolby Pro Logic',))
model('DTS','A compressed digital surround format handled by its own decoder board in the DSP-A1.', ['DSP56009','Bitstream','DIAG'],menu(3))
model('AK5391','The converter chip that turns selected stereo analog audio into digital data.', ['ADC','Analog signal','DSP'],ad,'DSP (1) IC9, AK5391-VS.')
model('AK4324','A converter chip that turns two channels of digital samples back into analog audio.', ['DAC','CDSP','Analog signal'],dac,'Four AK4324 devices, DSP (1) IC10–IC13, serve the eight processed streams.')
model('DSP program','A listening mode that chooses a sound field and its settings, such as room size or reflection timing.', ['DSP','CDSP','SRAM'],source(manual['dsp-programs']['tableSrc']))
model('Phono','The input for the very small signal made by a turntable’s cartridge.', ['MM','Line level','RIAA equalization'],region(54,'dsp5-phono-eq-amp'),'This input is designed for a moving-magnet cartridge.')
model('MM','Moving magnet, the type of cartridge the PHONO input is designed for.', ['Phono','RIAA equalization','Line level'],source(5),'See the PHONO MM input sensitivity and impedance.',('moving magnet',))
model('RIAA equalization','Tone correction that reverses the bass and treble changes made when a record was cut.', ['Phono','MM','Filter'],region(54,'dsp5-phono-eq-amp'),'Implemented by the phono preamp feedback network around IC401.')
model('Input selector','The control that chooses which source you hear.', ['Rotary encoder','TAPE 2 MONITOR','REC OUT'],analog,'The panel encoder reports position changes to the main CPU.')
model('TAPE 2 MONITOR','A switch that lets you listen to TAPE 2 playback while a recording feed can still go to the deck.', ['Input selector','REC OUT','Line level'],region(54,'dsp5-tape2-monitor'),aka=('TAPE 2 MON',))
model('REC OUT','The signal sent to a recorder. Its selector can choose a recording feed separately from listening.', ['Input selector','TAPE 2 MONITOR','Line level'],analog,aka=('record out',))
model('EXT. DECODER IN','A group of six analog inputs for an external multichannel decoder.', ['Line level','Analog switch','Decoder'],region(54,'dsp5-6ch-buffer'),aka=('EXT. DECODER','external decoder input'))
model('Decoder','A circuit that turns encoded audio into the channels the rest of the amplifier can use.', ['Dolby Digital','DTS','Pro Logic'],source(40,[1980,475,690,540]))
model('PRE OUT','A line-level output taken before the built-in speaker amplifier.', ['MAIN IN','COUPLER','Preamp'],outputs,aka=('pre-out',))
model('MAIN IN','The input that feeds the main speaker power amplifier.', ['PRE OUT','COUPLER','Power amplifier'],outputs)
model('COUPLER','The linked output and input jacks that join parts of the amplifier on its rear panel.', ['PRE OUT','MAIN IN','Jumper'],outputs,'The MAIN L/R and CENTER OUT-to-IN links join the line path to the corresponding power stages.')
model('MAIN','The main left and right listening channels. MAIN is also used as a board-family name.', ['FRONT','REAR','Power amplifier'],outputs)
model('FRONT','The DSP-A1’s extra left and right front-effect channels.', ['MAIN','REAR','DSP program'],outputs,aka=('front effect','front effects'))
model('REAR','The left and right surround speaker channels on the DSP-A1.', ['MAIN','FRONT','DTS'],outputs,aka=('rear surround',))
model('CENTER','The channel for the speaker at the center of the soundstage.', ['MAIN','Pro Logic','LFE'],outputs,aka=('centre',))
model('Master volume','The main knob that raises or lowers the listening levels together.', ['Potentiometer','VR.MTR','LC7535'],region(57,'master-volume'),'VR101 is an eight-gang motorized potentiometer.')
model('LC78213','An analog routing chip used to direct signals through filters and bass paths.', ['Analog switch','Bass management','Chip enable'],region(57,'switch-ic-control-pins'),'FUNCTION IC4 and IC5.')
model('LC7535','An electronically controlled volume chip for channel-level trims.', ['Master volume','Chip enable','Bass management'],region(57,'level-control-center-swm'),'FUNCTION IC6–IC9.')
model('BASS EXTENSION','A front-panel switch that changes the low-frequency response of the main tone path.', ['Filter','MAIN','Bass management'],tone)
model('FRONT MIX','A setting that can send the front-effect sound to the main left/right outputs.', ['FRONT','MAIN','SET MENU'],outputs,aka=('front-effect mix',))
model('SMALL','A speaker-size setting that redirects some deep bass away from the selected channel.', ['LARGE','SET MENU','Bass management'],menu(5))
model('LARGE','A speaker-size setting that allows the channel to retain low-frequency content.', ['SMALL','SET MENU','Bass management'],menu(5))
model('Speaker relay','The switch that connects a power amplifier’s output to the speaker terminals.', ['Relay','SRY','Mains relay'],rlay,'RY301–RY304 are on MAIN (1).')
model('Mains relay','The switch that turns on power to the large transformer.', ['Relay','PRY','Standby'],standby,'RY101 is on VIDEO (6).')
model('Standby','The state in which the amplifier waits for the power button or remote, with the small supply still active.', ['Mains relay','PRY','Backup memory'],standby)
model('PRY','The main controller’s command for the relay that turns on the large transformer.', ['Mains relay','Standby','SRY'],cpu,'Main CPU pin 69.')
model('SRY','The controller’s command for the speaker relays.', ['Speaker relay','PRY','Mute'],cpu,'Main CPU pin 68.')
model('Mute','An action that quiets an audio path electronically.', ['Attenuation','SRY','DMT'],source(40,[3610,1000,1000,495]),'The DSP-A1 has distinct soft mute, attenuation, analog mute and speaker relay control.')
model('DMT','A command that tells the audio converters to quiet their outputs.', ['Mute','DAC','AK4324'],dac,'DMT is connected to the AK4324 SMUTE inputs.')
model('PRI','The main controller’s warning input for too much power-amplifier current.', ['I PROTECTION','Current','PRD'],source(26),'Main CPU pin 65, a logic input.')
model('PRD','The main controller’s reading from the speaker-output DC detector.', ['DC PRT','DC offset','AD DATA CHK'],menu(9),'Main CPU pin 31. Normal DIAG reading 1–13%.')
model('PRV','The main controller’s combined reading from the supply-voltage monitors.', ['PS PRT','Rail','AD DATA CHK'],menu(9),'Main CPU pin 30. Normal DIAG reading 3–20%.')
model('THM','The main controller’s reading from the temperature detector.', ['TMP PRT','Heat sink','Thermistor'],menu(9),'Main CPU pin 34. Normal DIAG reading 6–40%.')
for m, short, links in [
 ('I PROTECTION','A shutdown message for excess current in a power-amplifier stage.', ['PRI','Short circuit','Protection history']),
 ('PS PRT','A shutdown message for an abnormal supply-voltage reading.', ['PRV','Rail','Protection history']),
 ('DC PRT','A shutdown message given when the common DC detector on the power-amplifier outputs reads outside its normal window: usually a steady voltage on one output, though the message does not say which, and a detector fault can cause it too.', ['PRD','DC offset','Protection history']),
 ('TMP PRT','A shutdown message for a temperature warning from the heat-sink sensing circuit.', ['THM','Heat sink','Protection history'])
]:
    d=next(x for x in protection_messages if x['label']==m)
    model(m,short,links,d['src'])
model('Protection history','The saved cause of a previous automatic shutdown, shown when DIAG opens.', ['DIAG','Backup memory','PRESET'],history)
model('DIAG','A built-in service mode for testing the display and signal paths and reading status or protection data.', ['STATUS','AD DATA CHK','SET MENU'],open_diag,aka=('diagnostic mode','self-diagnosis'))
model('STATUS','DIAG menu 10, which shows coded information about the source and digital circuits.', ['DIAG','Bit','Byte'],menu(10))
model('AD DATA CHK','DIAG menu 9, which shows the voltages the controller reads as percentages of 5 V.', ['PRV','PRD','THM'],menu(9),aka=('A/D data check',))
model('SET MENU','The settings menu for speaker setup, listening options, display brightness and other preferences.', ['SMALL','MEMORY GUARD','DIAG'],settings)
model('PRESET','The DIAG menu that decides whether to clear saved settings during the next startup after leaving DIAG.', ['Backup memory','INHIBIT','RESERVED'],menu(8))
model('INHIBIT','In DIAG PRESET, the option that keeps the user’s stored settings.', ['PRESET','RESERVED','Backup memory'],menu(8,'INHIBIT'))
model('RESERVED','In DIAG PRESET, the option that schedules a memory reset.', ['PRESET','INHIBIT','Backup memory'],menu(8,'RESERVED'))
model('MEMORY GUARD','A SET MENU setting that restricts changes to protected settings.', ['SET MENU','Backup memory','PRESET'],settings)
model('Backup memory','Memory the amplifier keeps powered for a time so it can remember settings and protection history.', ['C21','RAM','Protection history'],backup,'The FUNCTION +5BU branch is supported by C21.')
model('C21','On FUNCTION, the capacitor that keeps the controller’s backup supply alive after unplugging.', ['Backup memory','Capacitor','Rail'],backup,'47,000 µF, 5.5 V. Identify FUNCTION before using this reference.')
model('OSD','Text or graphics the amplifier adds to the picture going to the TV.', ['Composite video','Video sync','S-video'],osd,'On-screen display. VIDEO (1) IC12 is labeled SUPERIMPOSE.',('on-screen display','superimpose'))
model('VP','The negative supply used by the fluorescent display drivers.', ['Rail','FL tube','Filament'],vp,'The DSP (3) driver VFL pins are drawn near −31 V.',('negative display rail','-VP'))
model('+5D1','One of the amplifier’s two regulated digital supplies near 5 V.', ['+5D2','Rail','Regulator'],pwrreg,'VIDEO (3) IC206 feeds +5D1.')
model('+5D2','A separately regulated supply near 5 V for circuits in the digital section.', ['+5D1','Rail','Regulator'],pwrreg,'VIDEO (3) IC205 feeds +5D2.')
model('Learning remote','A remote that can store commands received from another remote.', ['LED','Microcontroller','Macro'],source(87,[228,415,1076,1050]))
model('Macro','A stored sequence that sends several remote commands from one button press.', ['Learning remote','Microcontroller','LED'],source(88,[1250,2382,835,855]))
model('Main CPU','The computer that runs the controls, display, relays and protection logic.', ['Microcontroller','Sub CPU','Serial bus'],cpu,'FUNCTION IC1, HD64F3337YF16.')
model('Sub CPU','The second computer, which manages the digital-audio inputs and sound chips.', ['Main CPU','DIR','CDSP'],subcpu,'DSP (1) IC1, HD6473257P10.')
model('LC75710NE','One of two controller chips that light the front display’s characters and indicators.', ['FL tube','Chip enable','Grid'],bus,'IC902 is the upper/indicator driver and IC901 is the lower driver.')

model('LD','The jack or source setting for a LaserDisc player.', ['AC-3 RF','Input selector','Composite video'],digital,aka=('LaserDisc',))
model('TV/DBS','The source name for a television or direct-broadcast satellite receiver.', ['Input selector','Composite video','Coaxial input'],digital,aka=('DBS',))
model('VCR','A videocassette recorder. Yamaha uses this label for several audio and video connections.', ['REC OUT','Composite video','S-video'],video)
model('MD','MiniDisc, a recorder that can be connected to the MD/TAPE 1 input and output.', ['REC OUT','TAPE 2 MONITOR','Optical input'],analog,aka=('MiniDisc',))
model('IEC958','The name used in DIAG for the standard associated with digital audio link status fields.', ['S/PDIF','STATUS','DIR'],menu(10,'STATUS (2)'),'DIAG STATUS (2) displays selected channel-status bytes.',('IEC 958',))
model('BSI','Information in a Dolby Digital bitstream that describes its contents or how it is coded.', ['Bitstream','Dolby Digital','STATUS'],menu(10,'STATUS (3)'),'BSI stands for bitstream information.')
model('CRC','An error check that compares a calculated value against a value sent with the data.', ['Bitstream','Dolby Digital','STATUS'],menu(3),'CRC stands for cyclic redundancy check.')
model('THD','A measure of how much an audio circuit adds frequencies that are multiples of the original tone.', ['Frequency','Gain','Power amplifier'],source(5),'THD stands for total harmonic distortion. Compare readings only at the stated load, frequency and level.')
model('S/N','The ratio of the wanted signal to background noise.', ['Decibel','Line level','Gain'],source(5),'Also called signal-to-noise ratio, commonly given in dB.',('SNR','signal-to-noise ratio'))

abbrev_definitions = """C.A.EL.CHP|An aluminum electrolytic capacitor that mounts directly on the board surface.|Electrolytic capacitor,Polarity
C.CE|A capacitor with ceramic between its conductive layers.|Capacitor,Capacitance
C.CE.ARRAY|Several ceramic capacitors in one package.|C.CE,Capacitor
C.CE.CHP|A small ceramic capacitor that solders directly to the board surface.|C.CE,Pad
C.CE.ML|A ceramic capacitor that stacks many thin layers in one body.|C.CE,Capacitance
C.CE.M.CHP|A multilayer ceramic capacitor in a surface-mount package.|C.CE.ML,Decoupling
C.CE.SAFTY|A ceramic capacitor with recognized safety approval for its rated circuit use.|C.CE,Mains
C.CE.TUBLR|A ceramic capacitor built in the shape of a small tube.|C.CE,Capacitor
C.CE.SMI|The parts-table code for a semiconductive ceramic capacitor.|C.CE,Capacitance
C.EL|A capacitor that uses an electrolyte to store substantial charge in a small package.|Electrolytic capacitor,Polarity
C.MICA|A capacitor using thin mica as the insulating layer.|Capacitor,Capacitance
C.ML.FLM|A capacitor that stacks thin layers of plastic film.|Capacitor,C.MYLAR.ML
C.MP|A paper capacitor whose conducting layer is metal deposited on the paper.|C.PAPER,Capacitor
C.MYLAR|A film capacitor made with Mylar, a polyester material.|C.POL,Capacitor
C.MYLAR.ML|A capacitor made with stacked layers of Mylar polyester film.|C.MYLAR,C.ML.FLM
C.PAPER|A capacitor that uses paper as its insulating layer.|C.MP,Capacitor
C.PLS|A film capacitor that uses polystyrene.|Capacitor,C.POL
C.POL|A film capacitor that uses polyester.|C.MYLAR,Capacitor
C.POLY|The parts-table code for a polyethylene film capacitor.|C.POL,C.PP
C.PP|A film capacitor that uses polypropylene.|Capacitor,C.POL
C.TNTL|An electrolytic capacitor made with tantalum. Most have a marked polarity.|Electrolytic capacitor,Polarity
C.TNTL.CHP|A tantalum capacitor that solders directly to the board surface.|C.TNTL,Pad
C.TRIM|A small capacitor whose value can be adjusted.|Capacitor,Trimmer
CN|A part that joins a cable or circuit board to another circuit.|Connector,Contact
CN.BS.PIN|A row of pins on a board that accepts a matching plug.|Connector,CN.POST
CN.CANNON|The parts-table name for a Cannon-style connector, often associated with XLR.|Connector,CN.DIN
CN.DIN|A connector that follows a DIN specification, often with several pins in a round housing.|Connector,CN.CANNON
CN.FLAT|A connector designed to hold a flat ribbon or flexible cable.|Connector,PCB
CN.POST|A board connector with projecting metal posts for a mating connection.|Connector,CN.BS.PIN
COIL.MX.AM|A coil used in the mixer stage of an AM tuner.|AM,TUNER.AM,Inductor
COIL.AT.FM|A coil in an FM tuner’s antenna input circuit.|FM,TUNER.FM,Inductor
COIL.DT.FM|A coil used in an FM tuner’s signal detector.|FM,Demodulator,Inductor
COIL.MX.FM|A coil used in the mixer stage of an FM tuner.|FM,TUNER.FM,Inductor
COIL.OUTPT|A coil in the amplifier output path that helps it handle loads at high frequencies.|Power amplifier,Inductor,Speaker load
DIOD.ARRAY|Several diodes in one package.|Diode,DIODE.BRG
DIODE.BRG|A set of four diodes wired to turn both halves of AC into pulses of one polarity.|Bridge rectifier,Rectifier
DIODE.CHP|A diode that solders directly to the board surface.|Diode,Pad
DIODE.VAR|A diode whose capacitance changes as the applied reverse voltage changes.|Diode,Capacitance
DIOD.Z.CHP|A zener diode that solders directly to the board surface.|Zener diode,DIODE.ZENR
DIODE.ZENR|A diode designed to hold near a rated reverse voltage while conducting.|Zener diode,Clamp
DSCR.CE|A ceramic part that helps recover sound from an FM signal.|FM,Demodulator
FER.BEAD|A small ferrite part that helps block high-frequency interference on a signal or supply path.|Ferrite,EMI
FER.CORE|A ferrite piece that guides the magnetic field of a coil or transformer.|Ferrite,Transformer
FET.CHP|A field-effect transistor that solders directly to the board surface.|FET,Pad
FL.DSPLY|A vacuum fluorescent display, the glowing glass front-panel display in this amplifier.|FL tube,Grid
FLTR.CE|A ceramic filter made to pass a particular range of frequencies.|Filter,Ceramic resonator
FLTR.COMB|A module that filters a regular series of frequency bands, for example to separate color and brightness in composite video.|Filter,Composite video
FLTR.LC.RF|A filter using a coil and capacitor to reduce radio-frequency interference.|Inductor,Capacitor,EMI
GND.MTL|A metal plate used as a ground connection.|Ground,Chassis
GND.TERM|A post or contact used to connect a ground wire.|Ground,Connector
HOLDER.FUS|The clip or socket that holds a replaceable fuse and makes contact with it.|Fuse,Contact
IC.PRTCT|A small fuse-like part that opens a circuit under overload to protect other parts.|Fuse,IC
JUMPER.CN|A connector or removable link used to bridge two contacts.|Connector,Jumper
JUMPER.TST|A wire link that also gives access for a measurement.|Jumper,Test point
L.DTCT|A module that senses incoming light, such as an infrared or optical receiver.|LED,Optical input
L.EMIT|A module that sends out light, such as a digital audio optical transmitter.|LED,Optical input
LED.DSPLY|A display built from light-emitting diodes.|LED,FL.DSPLY
LED.INFRD|A diode that emits infrared light, such as the one in a remote control.|LED,Learning remote
MODUL.RF|A circuit module that puts a signal onto a radio-frequency carrier.|Modulator,RF
PHOT.CPL|A part that passes a signal by light between electrically isolated circuits.|Optocoupler,LED
PHOT.INTR|A sensor that detects when an object breaks a light beam across a gap.|PHOT.CPL,L.DTCT
PHOT.RFLCT|A sensor that detects light reflected back from a nearby surface.|L.DTCT,L.EMIT
PIN.TEST|A metal pin provided as a place to take a measurement.|Test point,Pad
PLST.RIVET|A plastic fastener that holds parts together through a hole.|SUPRT.PCB,PCB
R.ARRAY|Several resistors in one package.|Resistor,Resistance
R.CAR|A resistor that uses a carbon resistive element, commonly a carbon film.|Resistor,Resistance
R.CAR.CHP|A resistor that solders directly to pads on the board surface.|Resistor,Pad
R.CAR.FP|A carbon resistor made with flame-resistant construction.|Resistor,R.FUS
R.FUS|A resistor designed to open safely under specified overload conditions.|Resistor,Fuse
R.MTL.CHP|A metal-film resistor that solders directly to the board surface.|R.MTL.FLM,Pad
R.MTL.FLM|A resistor with a thin metal film as its resistive element.|Resistor,Resistance
R.MTL.OXD|A resistor whose resistive layer is a metal oxide.|Resistor,R.MTL.FLM
R.MTL.PLAT|A resistor made with a metal plate or strip, commonly for low resistance and higher current.|Resistor,Emitter resistor
RSNR.CE|A ceramic part that helps set the frequency of an oscillator.|Ceramic resonator,Clock
RSNR.CRYS|A crystal part that helps an oscillator hold a precise frequency.|Crystal,Oscillator
R.TW.CEM|Two fixed power resistors in one cement body.|Resistor,R.WW
R.WW|A resistor made by winding resistance wire.|Resistor,R.TW.CEM
SCR.BND.HD|The parts-table code for a B-tite screw with a low rounded bind head.|PLST.RIVET,SCR.CUP
SCR.BW.HD|A self-threading screw with the head style Yamaha labels BW.|SCR.BND.HD,SCR.CUP
SCR.CUP|The parts-table code for Yamaha’s Cup Tite screw category.|SCR.BND.HD,SCR.BW.HD
SCR.TERM|A threaded terminal that clamps a wire or metal connection with a screw.|Contact,Connector,TERM.SP
SCR.TR|A screw that fastens a transistor, often to the heat sink.|Transistor,Heat sink
SUPRT.PCB|A spacer or support that holds a board in position.|PCB,PLST.RIVET
SURG.PRTCT|A part intended to limit or absorb short voltage spikes.|Clamp,Mains
SW.TACT|A small pushbutton that gives a brief electrical contact and a tactile click.|Switch,Contact
SW.LEAF|A switch that uses a flexible metal strip to make or break a contact.|Switch,Contact
SW.LEVER|A switch moved by a lever.|Switch,Contact
SW.MICRO|A small switch with a fast snap-action contact mechanism.|Switch,SW.LEVER
SW.PUSH|A switch operated by pressing a button.|Switch,SW.TACT
SW.RT.ENC|A knob control that produces electrical pulses as it turns.|Rotary encoder,Input selector
SW.RT.MTR|A rotary switch whose position can be changed by a motor.|SW.RT,VR.MTR
SW.RT|A switch turned to select one of several positions.|Switch,Input selector
SW.SLIDE|A switch operated by sliding its handle.|Switch,Contact
TERM.SP|The connection where a speaker wire attaches.|Connector,Speaker load
TERM.WRAP|A terminal with a post intended to have wire tightly wrapped around it.|Connector,Contact
THRMST.CHP|A temperature-sensitive resistor mounted on the board surface.|Thermistor,THM
TR.CHP|A transistor that solders directly to the board surface.|Transistor,Pad
TR.DGT|A transistor with built-in input resistors, commonly used to turn a circuit on or off.|Transistor,BJT,Switch
TR.DGT.CHP|A transistor with built-in resistors in a surface-mount package.|TR.DGT,Pad
TRANS|A part that transfers AC energy between coils using a magnetic field.|Transformer,AC
TRANS.PULS|A transformer made to transfer short electrical pulses.|Transformer,Digital signal
TRANS.PWR|The complete transformer assembly used in a power supply.|Transformer,Mains
TUNER.AM|A module for receiving AM radio signals.|AM,TUNER.PK
TUNER.FM|A module for receiving FM radio signals.|FM,TUNER.PK
TUNER.PK|A tuner module containing the first stages that receive a radio signal.|TUNER.AM,TUNER.FM
VR|A rotary control that varies resistance or divides a voltage.|Potentiometer,Resistor
VR.MTR|A potentiometer with a motor that can turn its shaft.|Potentiometer,Master volume
VR.SW|A potentiometer combined with a rotary switch.|Potentiometer,SW.RT
VR.SLIDE|A potentiometer moved by sliding its control.|Potentiometer,Attenuation
VR.TRIM|A small adjustable resistor used to set a service or factory value.|Trimmer,Potentiometer,Idling current"""
defs={}
for line in abbrev_definitions.splitlines():
    code,short,links=line.split('|')
    defs[code]=(short,links.split(','))

abbrevs=manual['parts-a']['abbreviations']
assert set(defs)=={a['abbr'] for a in abbrevs}
for a in abbrevs:
    code=a['abbr']
    short,related=defs[code]
    term(code,short,related,src=source(a['src'][0],a['src'][1:]),text=a['meaning'],category='parts abbreviation')

terms.sort(key=lambda t:t['term'].casefold().lstrip('+'))
glossary_pages = sorted({t['src']['pdfPage'] for t in terms if 'src' in t})
write(root/'synth/glossary.json', {
    '_doc':'Glossary entries keyed by the app’s term slugs. short is the plain definition, technician is an optional second reading level, aka lists searchable synonyms, and related contains glossary IDs. category groups concepts, manual usages and parts abbreviations. All 110 parts-table codes retain their exact printed expansion in text and link to the abbreviation row. General definitions cover basic electronics and bench vocabulary.',
    '_task':'SYNTH-howitworks','_pages':glossary_pages,'terms':terms
})
