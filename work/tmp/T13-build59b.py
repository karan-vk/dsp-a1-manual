# -*- coding: utf-8 -*-
# T13 page 59 builder part b: regions. Loads T13-p59-part0.json, writes T13-p59-part1.json
import json
P=59; MP="71"
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
def fm(symptom,suspects,why,check,conf="medium"):
    return {"symptom":symptom,"suspects":suspects,"why":why,"check":check,"kind":"derived","confidence":conf}
def k(ref,typ,role,at,**kw):
    d={"ref":ref,"type":typ,"role":role,"at":at}; d.update(kw); return d
def v(where,val,at,unit="V",**kw):
    d={"where":where,"value":val,"unit":unit,"at":at}; d.update(kw); return d
D=json.load(open(ROOT+'work/tmp/T13-p59-part0.json'))
R=[]
def reg(id,name,bbox,board,cat,beg,tech,keys,sin,sout,sup,volts,fms,label=None,channel=None,nets=None,adj=None):
    r={"id":id,"name":name}
    if label: r["printedLabel"]=label
    r.update({"bbox":bbox,"board":board,"category":cat})
    if channel: r["channel"]=channel
    r.update({"beginner":beg,"technician":tech,"keyComponents":keys,"signalsIn":sin,"signalsOut":sout,"supplies":sup,"voltages":volts})
    if adj: r["adjustments"]=adj
    if nets: r["nets"]=nets
    r["failureModes"]=fms; r["src"]=src(bbox)
    R.append(r)

# ---------------- TONECON (1) ----------------
reg("tc1-power-and-function-connectors","Supply input (W805) and FUNCTION board connector (CB801)",[460,1370,400,1150],"TONECON (1)","connector-field",
 "Two plugs on the left edge. The small 5-wire plug W805 brings the supply voltages (+15 V, -15 V, +5 V twice and -5 V) from the video board. The long 19-wire plug CB801 goes to the FUNCTION board, which holds the main computer and the main signal switching: it sends the left, right and centre sound here (TIL, TIR, TIC), takes the tone-controlled sound back (TOL, TOR, TOC), carries the mute and headphone-detect control wires and the REC OUT knob position, and passes the supply voltages on. Two tiny 3.3-ohm resistors (R838, R839) feed +15 V and -15 V into this board. They are flame-proof (fire-proof carbon film) series resistors: they will not catch fire if overloaded, and a fault can make one open, but they are not specified as fuses. If one opens, the tone section loses one supply rail and the front left, right and centre channels distort or go silent.",
 "W805 (DA140KR, 5-pin; pin 1 = +15): +15, -15, -5V, +5D2, +5D1 from VIDEO (3) (#85, P-E72/J70 J-5). All five rails go straight through to CB801 pins 15-19 for FUNCTION. On this board +/-15 V are taken through R838 3.3 ohm (-15) and R839 3.3 ohm (+15), both fire-proof carbon film (half-filled-square mark), and read +14.4 / -14.3 V at the op-amp pins. Parts list (pdfPage 78): both HV453330, R.CAR.FP 3.3 Ω 1/4 W - ordinary fire-proof carbon film series drops, listed separately from fusible resistors (R.FUS); no fusing action is specified. CB801 (52044, 19-pin, #8 to FUNCTION P-E69/J67 K-2; mate FUNCTION CB8 52045): 1 REC, 2 /HPI, 3 /HMT, 4 G, 5 AMT, 6 E, 7 TOC, 8 TOR, 9 TOL, 10 E, 11 TIC, 12 TIR, 13 TIL, 14 E, 15 -5V, 16 +5D2, 17 +5D1, 18 -15, 19 +15. E = audio earth, G = control/digital ground. -5V, +5D1 and +5D2 are not used on TONECON (1); they are only routed through.",
 [k("W805","DA140KR 5-pin","supply input from VIDEO (3)",[504,1462]),k("CB801","52044 19-pin","to FUNCTION CB8",[504,2202]),
  k("R838","3.3 ohm fire-proof carbon film (HV453330)","-15 V series feed resistor (flame-proof, not a specified fuse)",[1099,2441],note="drawn just right of this region's box, inside the TONE AMP caption area"),k("R839","3.3 ohm fire-proof carbon film (HV453330)","+15 V series feed resistor (flame-proof, not a specified fuse)",[1099,2473],note="drawn just right of this region's box, inside the TONE AMP caption area")],
 [{"name":"+15, -15, +5D1, +5D2, -5V","from":"W805 (VIDEO (3))"},{"name":"TIL, TIR, TIC (line-level front L/R and centre audio)","from":"CB801 (FUNCTION)"},{"name":"AMT, /HMT (mute controls)","from":"CB801 (FUNCTION CPU)"}],
 [{"name":"TOL, TOR, TOC (tone-controlled audio)","to":"CB801 (FUNCTION)"},{"name":"REC (REC OUT selector position, analogue level)","to":"CB801 (FUNCTION CPU A/D)"},{"name":"/HPI (headphones plugged in)","to":"CB801 (FUNCTION CPU)"},{"name":"supply rails passed on","to":"CB801 (FUNCTION)"}],
 ["+15","-15","+5D1","+5D2","-5V"],
 [],
 [fm("Front L, R and centre distorted, weak or silent; rear/effect speakers normal",["R838","R839","W805","CB801"],"R838/R839 are 3.3 ohm flame-proof series feeds; an op-amp short on this board can overheat one until it opens, and the whole tone section loses a rail. Replace with HV453330.","Measure +15/-15 V at W805 and at IC801 pin 8 / pin 4: expect about +14.4 / -14.3 V. Full rail at W805 but none at the IC = open R838/R839 (then look for the shorted part that caused it).","high"),
  fm("Intermittent loss of front channels or tone, crackle when the front panel is tapped",["CB801","W805"],"Cracked solder joints on the board-to-board connectors are common in 25-year-old sets.","Reflow CB801/W805 pins; check continuity of the TIL/TIR/TIC paths pin to pin.","medium")],
 nets=["W805 +15 -> R839 -> +15 bus of IC801/802/803 and R852 (phones amp)","W805 -15 -> R838 -> -15 bus","W805 +5D1/+5D2/-5V -> CB801 only (pass-through)"])

reg("tc1-tone-amp-l","Tone amplifier, front LEFT (IC801 L half)",[860,2260,580,640],"TONECON (1)","tone",
 "The left-channel sound enters here and is amplified by one half of the dual op-amp IC801 (an op-amp is a small amplifier chip). The amplifier's own feedback path is routed out to the BASS and TREBLE knobs on the next board, so turning those knobs changes how much the amplifier boosts or cuts low and high notes. The output goes through a large coupling capacitor to the knobs and then on to the buffer. If this stage fails the front left speaker is silent, distorted or has a crackle that changes with the bass/treble knobs.",
 "TIL -> C807 3.3 uF/50 V -> R804 100 k to E (input bias) -> CB802 L+1 -> BASS EXTENSION switch on TONECON (2) -> back on L+2 -> R803 560 k (to E) -> C803 1 uF/50 V -> R801 390 k (bias to E) -> IC801 pin 5 (+). Non-inverting stage: pin 6 (-) to pin 7 through R811 150 k // C809 22 pF (DC feedback, HF roll-off); pin 6 also via C810 1 uF -> node L- with R813 4.7 k to E. Node L- goes to TONECON (2), where VR801/VR802 add frequency-dependent feedback between the output and L-. Flat gain about 1 + 3.3 k/(4.7 k // ~10 k) before the passive loss of the network (derived). Output pin 7 -> C808 47 uF/16 V -> LO1 -> TONECON (2). DC: pin 8 = +14.4 V, pins 5/6/7 read 0 V.",
 [k("IC801","NJM2068LD (half L: pins 5/6/7)","tone amplifier L",[1246,2680]),k("C807","3.3/50 electrolytic","input coupling",[906,2291]),k("C803","1/50 electrolytic","coupling after bass extension",[1090,2657]),
  k("R811","150K","DC feedback",[1290,2733]),k("C810","1/50 electrolytic","feedback foot coupling to node L-",[1198,2785]),k("R813","4.7K","feedback foot to E (node L-)",[1198,2860]),k("C808","47/16 electrolytic","output coupling to LO1",[1365,2675])],
 [{"name":"TIL","from":"tc1-power-and-function-connectors"},{"name":"L+2 (after BASS EXTENSION)","from":"tc2-bass-extension"},{"name":"L- (tone network feedback)","from":"tc2-tone-network-lr"}],
 [{"name":"L+1 (to BASS EXTENSION)","to":"tc2-bass-extension"},{"name":"LO1 (amp output)","to":"tc2-tone-network-lr"}],
 ["+15","-15"],
 [v("IC801 pin 8 (+VCC)","14.4",[1265,2610]),v("IC801 pins 5, 6, 7","0",[1246,2640],note="printed 'O' beside each pin")],
 [fm("Left channel thin/no bass, or level drifts; crackle when BASS/TREBLE turned",["C807","C803","C808","C810"],"Dried or leaky electrolytic coupling caps lose low frequencies; leakage puts DC on the pots, which then crackle as they move.","Check for DC across VR801/VR802 (should be 0 V); measure ESR/capacitance of C803, C807, C808, C810.","high"),
  fm("Left about 6 dB lower than right and BASS/TREBLE do nothing on the left",["C810","R813","CB802 L- pin"],"With C810 open the stage drops to unity gain and the feedback network no longer has a reference.","Compare L and R signal at LO1 with a test tone; check C810 and the L- connection.","medium"),
  fm("Left channel distorted or with DC offset",["IC801"],"Failed op-amp half.","Pin 7 should sit at 0 V DC with signal symmetrical; replace IC801 (NJM2068 or equivalent low-noise dual).","medium")],
 channel="FRONT L",label="TONE AMP / MAIN (L ch)")

reg("tc1-tone-amp-r","Tone amplifier, front RIGHT (IC801 R half)",[860,2900,580,340],"TONECON (1)","tone",
 "The same circuit as the left tone amplifier, for the right channel (other half of IC801).",
 "Identical topology to tc1-tone-amp-l: TIR -> C829 3.3/50 -> R805 100 k -> R+1/R+2 (BASS EXTENSION) -> R807 560 k -> C806 1/50 -> R808 390 k -> IC801 pin 3 (+); pin 2 (-) via R816 150 k // C811 22 pF to pin 1; C812 1/50 + R814 4.7 k -> node R-; output pin 1 -> C813 47/16 -> RO1. Pin 4 = -14.3 V.",
 [k("IC801","NJM2068LD (half R: pins 3/2/1)","tone amplifier R",[1255,3149]),k("C829","3.3/50","input coupling",[909,3166]),k("C806","1/50","coupling",[1091,3164]),k("R816","150K","DC feedback",[1290,3085]),k("C812","1/50","feedback foot coupling (R-)",[1198,3040]),k("R814","4.7K","feedback foot",[1198,2950]),k("C813","47/16","output coupling to RO1",[1377,3144])],
 [{"name":"TIR","from":"tc1-power-and-function-connectors"},{"name":"R+2","from":"tc2-bass-extension"},{"name":"R-","from":"tc2-tone-network-lr"}],
 [{"name":"R+1","to":"tc2-bass-extension"},{"name":"RO1","to":"tc2-tone-network-lr"}],
 ["+15","-15"],
 [v("IC801 pin 4 (-VCC)","-14.3",[1290,3182]),v("IC801 pins 1, 2, 3","0",[1250,3120],note="printed 'O'")],
 [fm("Right channel thin, weak or crackly with tone knobs",["C829","C806","C813","C812","IC801"],"Same mechanisms as the left channel.","As for the left channel; compare L and R side by side.","high")],
 channel="FRONT R")

reg("tc1-tone-amp-center","Tone amplifier, CENTER (IC803 first half)",[860,3380,580,360],"TONECON (1)","tone",
 "The centre-speaker sound gets its own tone amplifier, built the same way as left and right, so the BASS and TREBLE knobs also act on the centre channel. (The balance knob does not.)",
 "TIC is DC-coupled (no input capacitor drawn) to IC803 pin 3 (+), R809 180 k to E. Pin 2 (-) via R817 150 k // C815 22 pF to pin 1; C816 1/50 + R819 4.7 k -> node C- (to TONECON (2)). Output pin 1 -> C814 47/16 -> CO1. No BASS EXTENSION in the centre path (spec: bass extension L/R only). Pin 8 = +14.4 V.",
 [k("IC803","NJM2068LD (half: pins 3/2/1)","centre tone amplifier",[1255,3502]),k("R809","180K","input bias",[1160,3565]),k("R817","150K","DC feedback",[1300,3555]),k("C816","1/50","feedback foot coupling (C-)",[1210,3620]),k("R819","4.7K","feedback foot",[1210,3690]),k("C814","47/16","output coupling to CO1",[1373,3498])],
 [{"name":"TIC","from":"tc1-power-and-function-connectors"},{"name":"C-","from":"tc2-tone-network-center"}],
 [{"name":"CO1","to":"tc2-tone-network-center"}],
 ["+15","-15"],
 [v("IC803 pin 8 (+VCC)","14.4",[1280,3415]),v("IC803 pins 1, 2, 3","0",[1250,3470],note="printed 'O'")],
 [fm("Centre channel weak, thin or distorted while L/R are fine",["C814","C816","IC803"],"Coupling/feedback electrolytics or the op-amp.","Signal trace TIC -> pin 1 -> CO1 with a test tone; check DC at pin 1 (0 V).","medium"),
  fm("Centre channel has DC offset / thump",["IC803","source on FUNCTION"],"TIC is DC-coupled into pin 3, so any DC from the FUNCTION board is amplified here (output is capacitor-coupled by C814, so the next stage is protected).","Measure DC at TIC (CB801 pin 11): should be close to 0 V.","low")],
 channel="CENTER",label="CENTER")

reg("tc1-buffer-lr","Output buffers, front L and R (IC802)",[1930,2520,370,760],"TONECON (1)","tone",
 "After the knobs, the left and right sound comes back to this board and passes through a 'buffer': an amplifier with a gain of exactly one that can drive the cable back to the FUNCTION board without being affected by it. The same buffered signal also feeds the headphone amplifier.",
 "LO2 (from balance pot) -> C824 10 uF/16 V -> R836 47 k to E with C825 100 pF -> IC802 pin 4 (+); pin 3 (-) tied to pin 2 output (voltage follower). R: RO2 -> C827 10/16 -> R837 47 k, C826 100 pF -> pin 6 (+); pin 7 tied to pin 8. Supply pins 1 and 9 = +14.4 V, pin 5 = -14.3 V; C832/C833 22 uF/25 V decoupling. Outputs DC-coupled to TOL (pin 2) and TOR (pin 8) -> CB801, and via C831/C834 to the headphone branch.",
 [k("IC802","uPC4570HA (SIP-9)","unity-gain buffers L (pins 4/3/2) and R (pins 6/7/8)",[2170,2900]),k("C824","10/16","input coupling L",[1958,2602]),k("R836","47K","input bias L",[2010,2740]),k("C827","10/16","input coupling R",[1960,3201]),k("R837","47K","input bias R",[2010,3040]),k("C832","22/25","supply decoupling",[2245,2865]),k("C833","22/25","supply decoupling",[2275,2865])],
 [{"name":"LO2, RO2 (after balance)","from":"tc2-balance"}],
 [{"name":"TOL, TOR","to":"CB801 (FUNCTION)"},{"name":"L/R to headphone branch","to":"tc1-audio-mute"}],
 ["+15","-15"],
 [v("IC802 pins 1, 9 (Vcc)","14.4",[2262,2550]),v("IC802 pin 5 (VEE)","-14.3",[2190,3245])],
 [fm("Front L or R missing from speakers AND headphones while centre works",["IC802","C824","C827","VR803"],"Everything after the balance pot passes through IC802.","Signal at LO2/RO2 present but not at TOL/TOR -> IC802 or its coupling caps.","medium"),
  fm("Faint DC offset / thump at TOL/TOR",["C824","C827","IC802"],"Outputs are DC-coupled to FUNCTION; a leaky C824/C827 or failing IC802 shifts the output.","TOL/TOR should read about 0 V DC.","medium")],
 label="BUFFER")

reg("tc1-center-post-amp","Centre output amplifier (IC803 second half)",[1930,3380,330,330],"TONECON (1)","tone",
 "The centre signal comes back from the knobs and is amplified about three times by the second half of IC803 before going back to the FUNCTION board. (The left and right channels use buffers with no gain instead; the manual does not say why the centre is treated differently.)",
 "CO2 -> C821 10/16 -> R834 47 k to E, C830 100 pF -> IC803 pin 5 (+). Feedback pin 7 -> R871 3.3 k // C854 22 pF -> pin 6, R872 1.5 k + C853 47/16 to E: gain 1 + 3.3/1.5 = 3.2 (about +10 dB) at audio, unity at DC. Pin 7 -> TOC (DC-coupled) -> CB801 pin 7. Pin 4 = -14.3 V. The extra gain presumably makes up for the centre network (VR801/VR802 C gangs + R833 5.1 k) having more loss than the L/R path (derived, low confidence).",
 [k("IC803","NJM2068LD (half: pins 5/6/7)","centre post-amplifier x3.2",[2165,3489]),k("C821","10/16","input coupling",[1960,3465]),k("R871","3.3K","feedback",[2202,3555]),k("R872","1.5K","feedback foot",[2107,3605]),k("C853","47/16","feedback foot DC block",[2107,3667])],
 [{"name":"CO2","from":"tc2-tone-network-center"}],[{"name":"TOC","to":"CB801 (FUNCTION)"}],["+15","-15"],
 [v("IC803 pin 4 (-VCC)","-14.3",[2215,3410])],
 [fm("Centre channel much too quiet (about 10 dB down)",["C853","R872"],"An open C853 removes the gain-setting foot, so the stage falls to unity gain.","Compare level at CO2 and TOC: should rise about 3x.","medium")],
 channel="CENTER")

reg("tc1-audio-mute","Audio mute and headphone feed (Q801, Q802)",[2270,2560,450,830],"TONECON (1)","muting",
 "The headphone signal is taken from the buffers. Two transistors here can turn the headphone level down by about 20 dB on command from the main computer ('AUDIO MUTE', as on the remote's MUTE key). They do this by connecting the signal to ground through a small resistor.",
 "From IC802 outputs: C831 (L) / C834 (R) 10 uF/16 V, R840/R841 100 k to E, R843/R846 1 k series. Q801/Q802 (2SD1915F, marked 'D1915F(S/T)') shunt the node to E through R844/R845 110 ohm: 110/(1000+110) = -20 dB, matching the spec 'AUDIO MUTING -20dB'. Bases driven from AMT via R848/R849 10 k. Printed base voltage -13.8 V = transistors held off (not muted) in the measured state; collectors/emitters read 0 V. This mute acts only on the headphone branch on this sheet (speaker muting of TOL/TOR is done elsewhere; derived).",
 [k("Q801","2SD1915F","audio mute shunt L",[2607,2837]),k("Q802","2SD1915F","audio mute shunt R",[2607,2966]),k("C831","10/16","coupling L",[2289,2621]),k("C834","10/16","coupling R",[2295,3177]),k("R843","1K","series L",[2499,2714]),k("R846","1K","series R",[2499,3100]),k("R844","110","mute attenuator L",[2591,2765]),k("R845","110","mute attenuator R",[2591,3044]),k("R848","10K","base resistor L",[2691,2834]),k("R849","10K","base resistor R",[2691,2967])],
 [{"name":"L/R from buffers","from":"tc1-buffer-lr"},{"name":"AMT","from":"CB801 pin 5 (FUNCTION CPU)"}],
 [{"name":"L/R headphone signal","to":"tc1-hp-mute"}],["-15"],
 [v("Q801 base","-13.8",[2655,2815]),v("Q802 base","-13.8",[2660,2990])],
 [fm("Headphones always quiet (about 20 dB down)",["Q801","Q802","AMT line"],"A leaky/shorted mute transistor or AMT stuck in the mute state.","Base should be about -13.8 V when not muted; check transistor C-E for leakage.","medium")],
 label="AUDIO MUTE")

reg("tc1-hp-mute","Headphone mute (Q803, Q804)",[2720,2560,260,830],"TONECON (1)","muting",
 "A second pair of transistors shorts the headphone signal to ground completely. The main computer uses this to silence the headphones at switch-on, switch-off and while changing settings, so you do not hear thumps.",
 "Q803/Q804 (2SD1915F) collectors on the headphone signal node after R843/R846, emitters to E, bases from /HMT via R847/R850 10 k with R851 100 k to -15 (pull-down keeps them off when the line floats low). C835/C836 33 uF/16 V couple on to IC804. Printed base 0.7 V = transistors conducting (headphones muted) in the measured state - the voltages were evidently taken without headphones playing (derived).",
 [k("Q803","2SD1915F","headphone mute shunt L",[2862,2804]),k("Q804","2SD1915F","headphone mute shunt R",[2862,3008]),k("R847","10K","base L",[2934,2804]),k("R850","10K","base R",[2934,3007]),k("R851","100K","base pull-down to -15",[2989,3146]),k("C835","33/16","coupling L to phones amp",[2923,2712]),k("C836","33/16","coupling R",[2923,3099])],
 [{"name":"/HMT","from":"CB801 pin 3 (FUNCTION CPU)"},{"name":"L/R","from":"tc1-audio-mute"}],[{"name":"L/R","to":"tc1-phones-amp"}],["-15"],
 [v("Q803 base","0.7",[2900,2785],note="conducting = muted in the measured state"),v("Q804 base","0.7",[2900,3023])],
 [fm("No sound in headphones although speakers work",["Q803","Q804","/HMT line","R851"],"If /HMT never releases (CPU sees no headphone plug, or line fault) or a transistor is shorted C-E, the headphone signal is held at ground.","With headphones playing the bases should drop to about 0 V or negative; 0.7 V means still muted. Check /HPI plug detect first (tc7-phones-jack).","high")],
 label="H.P. MUTE")

reg("tc1-phones-amp","Headphone amplifier (IC804)",[2990,2440,840,950],"TONECON (1)","headphone",
 "A dual op-amp chip (IC804) boosts the left and right signal about 8.5 times so that it can drive headphones. It runs on slightly reduced supply voltages made by resistors and diodes, and each output has a 100-ohm resistor in series to protect the chip and set the headphone output impedance. The signal then goes by a 4-wire cable to the PHONES socket board.",
 "IC804 NJM4556AL (high-current dual op-amp), both halves non-inverting: + input with C855/C856 100 pF and R855/R856 15 k to E; feedback R853/R858 15 k // C837/C842 22 pF; foot R854/R857 2 k + C839/C840 100 uF/6.3 V to E: gain 1 + 15/2 = 8.5 (18.6 dB). C838/C841 100 pF between the inputs. Supplies: +15 -> R852 220 ohm (fire-proof) -> 12.5 V -> D801 1SR139-400 -> 11.8 V; -15 -> R859 220 ohm -> -12.4 V -> D802 -> -11.7 V; reservoirs C843/C857 (+) and C844/C858 (-) 470 uF/16 V. Outputs via R860/R861 100 ohm (fire-proof) -> HL/HR -> W804A. Spec: output impedance 100 ohm; 0.2 V into 8 ohm for 50 mV CD input. Pin numbers of IC804 are not printed on the symbol; inputs/outputs read 0 V. A small mark read as 'l5' / 't5' is printed above D801 and D802 (meaning not given).",
 [k("IC804","NJM4556AL","headphone amplifier L/R",[3270,2900]),k("R852","220 fire-proof carbon film (HV455220)","+ supply dropper (flame-proof, not a specified fuse)",[3053,2600]),k("R859","220 fire-proof carbon film (HV455220)","- supply dropper (flame-proof, not a specified fuse)",[3053,3210]),k("D801","1SR139-400T32","+ supply diode",[3162,2599]),k("D802","1SR139-400T32","- supply diode",[3162,3207]),
  k("R853","15K","feedback L",[3291,2794]),k("R854","2K","feedback foot L",[3157,2797]),k("C843","470/16","+ reservoir",[3447,2852]),k("C844","470/16","- reservoir",[3447,2960]),k("C857","470/16","+ reservoir",[3519,2852]),k("C858","470/16","- reservoir",[3519,2960]),
  k("R860","100 fire-proof","output series L",[3543,2732]),k("R861","100 fire-proof","output series R",[3543,3077]),k("W804A","DA100KR 4-pin","to TONECON (7) CB805",[3804,2920])],
 [{"name":"L/R","from":"tc1-hp-mute"}],[{"name":"HL, HR, HE","to":"W804A -> tc7-phones-jack"},{"name":"/HPI (passes through)","to":"CB801 pin 2"}],["+15","-15"],
 [v("R852/D801 junction","12.5",[3105,2586]),v("IC804 + supply (after D801)","11.8",[3295,2670]),v("R859/D802 junction","-12.4",[3110,3197]),v("IC804 - supply (after D802)","-11.7",[3305,3135])],
 [fm("No headphone sound at all, speakers fine",["R852","R859","D801","D802","IC804"],"The fire-proof 220 ohm droppers open if IC804 shorts; then IC804 has no supply.","Measure 11.8 V / -11.7 V at the IC; 15 V before R852 but 0 after = open dropper.","high"),
  fm("Headphones work on one side only",["R860","R861","IC804","W804A","JK802"],"Open output resistor (often after a shorted plug), one dead op-amp half or a cracked joint.","Signal before and after R860/R861; then continuity through W804A/CB805 to JK802.","high"),
  fm("Headphone hum or distortion at high level",["C843","C844","C857","C858","C839","C840"],"Dried reservoir or feedback-foot electrolytics.","Check ripple on the 11.8 V rails and ESR of the 470 uF and 100 uF caps.","medium")],
 label="PHONES AMP / H.P. AMP",
 nets=["W804A: 1 /HPI, 2 HR, 3 HE, 4 HL (pin order on the symbol from bottom: /HPI, HR, HE, HL) -> #84 -> CB805"])

# ---------------- TONECON (2) ----------------
reg("tc2-board-link","Board-to-board link TONECON (1) <-> (2) (CB802 / CB803)",[2020,770,190,580],"TONECON (1) / TONECON (2)","connector-field",
 "An 18-pin plug-and-socket pair joins the amplifier board to the board that carries the knobs. All the tone-control signals for left, right and centre cross here, so a bad contact causes crackles or a channel that comes and goes.",
 "CB802 (53290, on TONECON (1)) mates CB803 (52418, on TONECON (2)). Pins (pin 18 at top .. pin 1 = G at bottom, double circle): L+2, L+1, L-, LO1, LO2, E, R+1, R+2, R-, RO1, RO2, E, C-, CO1, CO2, E, REC, G. REC and G continue via jumpers J883/J884 to the REC OUT selector on TONECON (3).",
 [k("CB802","53290 18-pin","TONECON (1) side",[2050,1056]),k("CB803","52418 18-pin","TONECON (2) side",[2177,1056])],
 [{"name":"L+1, R+1, LO1, RO1, CO1","from":"TONECON (1) tone amps"}],[{"name":"L+2, R+2, L-, R-, C-, LO2, RO2, CO2, REC","to":"TONECON (1)"}],[],[],
 [fm("Crackle or a channel cutting in and out, worse when the front panel is touched",["CB802","CB803"],"Oxidised or cracked joints on the inter-board connector.","Reflow both rows; wiggle test while listening.","medium")])

reg("tc2-bass-extension","BASS EXTENSION switch (SW801)",[2310,600,340,500],"TONECON (2)","tone",
 "The BASS EXTENSION button adds extra deep bass (about +6 dB at 70 Hz, per the specifications) to the front left and right channels only. When it is off the signal still passes through the switch contacts, so a dirty switch can cause crackles or drop-outs even if you never use the feature.",
 "SW801 (2-pole) sits in the L+1 -> L+2 and R+1 -> R+2 path ahead of the tone amp's coupling cap. Drawn position (OFF/bypass): contacts short L+1 to L+2. ON: the signal goes through C801 0.047 uF + C802 0.047 uF in series, with R802 18 k from their junction to L- (the tone-amp feedback node) - a bootstrapped second-order high-pass/resonant network that peaks the response near 70 Hz (derived from topology; spec p5: '+6dB (70Hz)'). R ch: C804, C805, R806 18 k to R-.",
 [k("SW801","push switch, 2 pole","BASS EXTENSION on/off",[2545,790]),k("C801","0.047","series C L",[2492,704]),k("C802","0.047","series C L",[2594,704]),k("R802","18K","bootstrap to L-",[2552,751]),k("C804","0.047","series C R",[2493,1007]),k("C805","0.047","series C R",[2594,1007]),k("R806","18K","bootstrap to R-",[2552,1059])],
 [{"name":"L+1, R+1","from":"tc1-tone-amp-l / tc1-tone-amp-r"}],[{"name":"L+2, R+2","to":"tc1-tone-amp-l / tc1-tone-amp-r"}],[],[],
 [fm("Left or right drops out or crackles (even with BASS EXTENSION off)",["SW801"],"Signal passes through the switch contacts in the OFF position; oxidised contacts become intermittent.","Press the button several times / clean with contact cleaner; continuity L+1 to L+2 when OFF.","high"),
  fm("BASS EXTENSION has no effect on one channel",["C801","C802","C804","C805","R802","R806"],"Open component in the network.","Measure the parts; compare L and R.","low")],
 label="BASS EXTENSION")

reg("tc2-tone-network-lr","BASS and TREBLE controls, front L and R (VR801, VR802)",[2650,580,520,520],"TONECON (2)","tone",
 "The BASS knob (VR801) and the TREBLE knob (VR802) are stacked potentiometers with three sections each - one for left, one for right, one for centre - so a single knob adjusts all three channels together. They sit in the feedback loop of the tone amplifiers: in one direction they make the amplifier boost low or high notes, in the other direction they cut them. Worn tracks give crackling or a channel that fades when the knob is moved.",
 "VR801 '16KSX3' (16 k, 3 gangs, S-taper; each gang drawn as two half-resistive / half-conductive elements). Left element -> R812 3.3 k -> L- (feedback arm: boost); right element -> output node (cut); C817 0.1 uF across the element; R826 3.3 k from the element to the output node LO1. VR802 '20KSX3' (20 k, 3 gangs, centre-tapped, with 'MIN' marked): ends between output node and L-, centre tap to E, wiper -> C818 0.022 uF + R828 560 ohm to E (shelving treble boost/cut). R827 6.2 k from the output node to E. Same for R: R815, C820, R831, C819, R829, R830. Spec p5: BASS +/-10 dB at 50 Hz (turnover 350 Hz), TREBLE +/-10 dB at 20 kHz (turnover 3.5 kHz). Node after this network = input of balance pot. Internal pot construction is inferred from the symbols (doubt).",
 [k("VR801","16KSX3 (L gang)","BASS L",[2758,648]),k("VR801","16KSX3 (R gang)","BASS R",[2758,965]),k("VR802","20KSX3 (L gang)","TREBLE L",[3000,639]),k("VR802","20KSX3 (R gang)","TREBLE R",[3000,979]),
  k("R812","3.3K","bass boost arm L",[2758,746]),k("R815","3.3K","bass boost arm R",[2758,1077]),k("C817","0.1","bass L",[2860,653]),k("C820","0.1","bass R",[2860,984]),k("R826","3.3K","bass cut arm L",[2926,590]),k("R831","3.3K","bass cut arm R",[2926,928]),
  k("C818","0.022","treble L",[2940,690]),k("R828","560","treble L",[2940,751]),k("C819","0.022","treble R",[2940,1021]),k("R829","560","treble R",[2940,1087]),k("R827","6.2K","output node load L",[3114,746]),k("R830","6.2K","output node load R",[3114,1077])],
 [{"name":"LO1, RO1","from":"tc1-tone-amp-l / -r"}],[{"name":"L-, R- (feedback)","to":"tc1-tone-amp-l / -r"},{"name":"to balance pot","to":"tc2-balance"}],[],[],
 [fm("Crackling or scratching when BASS or TREBLE is turned",["VR801","VR802","C803","C806","C808","C813"],"Worn/dirty carbon tracks; made much worse by DC on the track from leaky coupling caps.","First check for 0 V DC across the pots; then clean (contact cleaner through the gaps) or replace. Original types 16KSX3 / 20KSX3 are special centre-flat pots - a plain linear pot will not give a flat centre position.","high"),
  fm("Tone control works on one channel only",["VR801/VR802 gang","R812","R826","C817"],"One gang worn open or a network part open.","Measure each gang's end-to-end resistance with the set unplugged and parts lifted.","medium")],
 channel="FRONT L/R",label="TONE CONTROL / BASS / TREBLE")

reg("tc2-tone-network-center","BASS and TREBLE, CENTER gangs (VR801, VR802)",[2650,1100,520,450],"TONECON (2)","tone",
 "The third section of each tone knob does the same job for the centre channel.",
 "Same network: VR801 C gang (2758,1288) with R818 3.3 k to C-, C822 0.1 uF, R832 3.3 k to the output node; VR802 C gang (3000,1302) with C823 0.022 uF + R835 560 ohm to E; R833 5.1 k node load (6.2 k in L/R). The node after R832 is CO2 directly (no balance gang for the centre).",
 [k("VR801","16KSX3 (C gang)","BASS C",[2758,1288]),k("VR802","20KSX3 (C gang)","TREBLE C",[3000,1302]),k("R818","3.3K","bass boost arm C",[2758,1409]),k("C822","0.1","bass C",[2860,1302]),k("R832","3.3K","bass cut arm C",[2926,1247]),k("C823","0.022","treble C",[2940,1348]),k("R835","560","treble C",[2940,1404]),k("R833","5.1K","output node load C",[3075,1390])],
 [{"name":"CO1","from":"tc1-tone-amp-center"}],[{"name":"C-","to":"tc1-tone-amp-center"},{"name":"CO2","to":"tc1-center-post-amp"}],[],[],
 [fm("Centre crackles with BASS/TREBLE",["VR801 C gang","VR802 C gang","C814"],"As for L/R.","As for L/R.","medium")],
 channel="CENTER")

reg("tc2-balance","BALANCE control (VR803)",[3150,760,140,370],"TONECON (2)","tone",
 "The BALANCE knob shifts the sound between the front left and front right speakers. It does not affect the centre channel. It is printed 'BALLANCE' (sic) on the sheet.",
 "VR803 '30KMN' (30 k, 2 gangs, MN = special balance taper: one gang flat over half its travel, the other attenuating; derived from type code, medium confidence). L gang wiper -> LO2, R gang -> RO2 -> back through CB803 to the buffers.",
 [k("VR803","30KMN (L gang)","BALANCE L",[3198,825]),k("VR803","30KMN (R gang)","BALANCE R",[3198,937])],
 [{"name":"L/R tone network outputs","from":"tc2-tone-network-lr"}],[{"name":"LO2, RO2","to":"tc1-buffer-lr"}],[],[],
 [fm("One front speaker fades or crackles when BALANCE is touched",["VR803"],"Worn track/wiper.","Clean or replace with a 30 k MN balance pot.","high")],
 label="BALLANCE (sic)")

# ---------------- TONECON (3) ----------------
reg("tc3-recout-selector","REC OUT selector (SW803) resistor ladder",[3290,760,470,820],"TONECON (3)","input-select",
 "The REC OUT knob chooses which source is sent to the recorder outputs. It does not switch audio itself: it is a rotary switch that picks a point on a chain of resistors, so each position gives a different voltage on the REC wire. The main computer reads that voltage and switches the audio accordingly. A worn switch makes the recording source jump or not follow the knob.",
 "SW803 wiper to G (via J881/J882); positions VIDEO AUX, DVD/VCR3, VCR2, TV/DBS, LD, SOURCE, CD, DUMMY (crossed out) tap a ladder R825 1.2 k, R824 1.2 k, R823 1.8 k, R822 2.7 k, R821 3.3 k, R820 4.7 k to the REC line (via J883/J884 -> CB803/CB802 -> CB801 pin 1 -> FUNCTION; 10 k pull-up there). REC-to-G resistance 0 / 1.2 / 2.4 / 4.2 / 6.9 / 10.2 / 14.9 k -> 0 / 10.7 / 19.4 / 29.6 / 40.8 / 50.5 / 59.8 % of the pull-up supply, matching the DIAG 'Standard value of REC OUT position' (pdfPage 21): V-AUX 0, VCR3/DVD 10, VCR2 20, TV/DBS 30, LD 40, SOURCE 50, TAPE1-CD 60. See resistorLadders.",
 [k("SW803","rotary switch","REC OUT selector",[3612,1320]),k("R820","4.7K","ladder (CD)",[3682,808]),k("R821","3.3K","ladder",[3640,884]),k("R822","2.7K","ladder",[3610,952]),k("R823","1.8K","ladder",[3580,1024]),k("R824","1.2K","ladder",[3550,1096]),k("R825","1.2K","ladder",[3520,1160])],
 [{"name":"G","from":"CB803 pin 1 via J881/J882"}],[{"name":"REC","to":"CB803 -> CB801 pin 1 -> FUNCTION CPU A/D"}],[],[],
 [fm("REC OUT source jumps, or DIAG REC value is not on a step (0/10/20/.../60)",["SW803","J881-J884","ladder resistors"],"Oxidised rotary contacts add resistance and shift the voltage between steps.","Use DIAG (pdfPage 21) to read the REC value at each knob position; clean or replace SW803.","high")],
 label="RECOUT SEL.",
 nets=["J883/J884: REC ladder end <-> CB803 REC","J881/J882: SW803 wiper <-> CB803 G"])

# ---------------- TONECON (5), (6), (7) ----------------
reg("tc5-interconnect","Video-source audio interconnect (TONECON (5))",[3810,560,1160,1300],"TONECON (5)","connector-field",
 "A small board with no parts except four plugs. It carries the audio of the video sources (LD, TV, VCR1, VCR2, VCR3 - both playback and record) between the DSP board and the video board. If a joint cracks, one video source loses sound on one side.",
 "CB504 (52418, 10-pin, -> DSP (5) P-E66/J64 D-8): E, V3RL, V2RL, V3L, V2L, V1L, LDL, TVL, V1RL, E. CB501 (-> DSP (5) E-8): E, V3RR, V2RR, V3R, V2R, V1R, LDR, V1RR, TVR, E. CB505 (-> VIDEO (4) P-E72/J70 J-9): E, V3RL, V3RR, V2RL, V2RR, V3L, V2L, V1L, LDL, E. CB502 (-> VIDEO (4) K-9): E, V1RL, V1RR, V3R, V2R, V1R, LDR, TVL, TVR, E. Suffix L/R = channel; 'R' after the source number (V1R L) = record output (derived from naming). Straight-through tracks with a common E bus at y~1077.",
 [k("CB504","52418 10-pin","to DSP (5)",[4091,783]),k("CB501","10-pin","to DSP (5)",[4517,783]),k("CB505","10-pin","to VIDEO (4)",[4031,1636]),k("CB502","10-pin","to VIDEO (4)",[4518,1636])],
 [{"name":"video-source play audio","from":"VIDEO (4)"}],[{"name":"video-source play/rec audio","to":"DSP (5)"}],[],[],
 [fm("One video source (e.g. VCR2) has no sound on one channel",["CB501","CB502","CB504","CB505"],"Cracked connector joint or open track on the passive board.","Continuity pin to pin with the plugs removed.","medium")])

reg("tc6-video-aux-jacks","Front VIDEO AUX jacks (TONECON (6))",[5022,505,606,1560],"TONECON (6)","connector-field",
 "The sockets behind the front-panel door: left and right audio, composite video and S-video. Small resistors and capacitors protect the inputs from static and radio interference; 75-ohm resistors terminate the video lines correctly.",
 "PJ801 (YKC21 series 3-way RCA): L and R audio via R862/R865 470 ohm series, R863/R864 47 k to AXE, C845/C846 470 pF shunt -> AXL/AXR on W803 (-> DSP (5) #83 E-1). Composite V -> AXV with R866 75 ohm to VE -> W802 (#82 VIDEO (2) B-2). JK801 S-video (YKF51-53XX): Y and C with R867/R868 75 ohm to VE -> W801 AXY/AXC (#81 VIDEO (1) C-6). C848 0.01 uF AXE -> chassis, C849 0.01 uF VE -> chassis. W801 PH6002SYE (1 AXC, 2 VE, 3 AXY); W802 PH6501SYE (1 VE, 2 AXV); W803 PH7002SRE (1 AXR, 2 AXE, 3 AXL).",
 [k("PJ801","YKC21 3-way RCA","VIDEO AUX L / R / V",[5626,1392]),k("JK801","YKF51-53XX","VIDEO AUX S-video",[5628,1817]),k("R862","470","series L",[5440,1189]),k("R863","47K","bias L",[5386,1228]),k("C845","470P","RF shunt L",[5320,1235]),k("R865","470","series R",[5439,1392]),k("R864","47K","bias R",[5383,1342]),k("C846","470P","RF shunt R",[5323,1342]),k("R866","75","composite termination",[5514,1629]),k("R867","75","S-video Y termination",[5454,1813]),k("R868","75","S-video C termination",[5495,1821])],
 [{"name":"front AUX audio/video","from":"user equipment"}],[{"name":"AXL, AXR","to":"W803 -> DSP (5)"},{"name":"AXV","to":"W802 -> VIDEO (2)"},{"name":"AXY, AXC","to":"W801 -> VIDEO (1)"}],[],[],
 [fm("Front AUX input crackles or one side missing",["PJ801","R862","R865"],"Worn sockets, cracked joints from plugging; series resistors can open after a static discharge.","Continuity jack -> W803; resistor values.","medium"),
  fm("S-video picture too bright / washed out or dark",["R867","R868","R866"],"Missing or wrong 75 ohm termination.","Measure 75 ohm from each video pin to VE.","low")],
 label="VIDEO-AUX")

reg("tc7-phones-jack","PHONES jack (TONECON (7))",[4060,2560,500,850],"TONECON (7)","headphone",
 "The headphone socket. Apart from the left, right and ground contacts it has a switch contact that tells the main computer when headphones are plugged in (wire /HPI); the computer then mutes the speakers and un-mutes the headphone amplifier.",
 "CB805 (4-pin, printed 'PHI', pin 1 /HPI) receives /HPI, HR, HE, HL from W804A (#84). JK802 HLJ5307-01-4160 stereo jack: HL tip, HR ring, HE sleeve, plus a switch contact on /HPI. RF bypass to chassis: C850 1000 pF (HL), C847 1000 pF (HR), C851 1000 pF (/HPI), C852 0.01 uF (HE). Plug-detect polarity (whether inserting the plug opens or closes /HPI to HE) cannot be read from the symbol (doubt).",
 [k("JK802","HLJ5307-01-4160","PHONES jack with plug-detect switch",[4520,2955]),k("CB805","4-pin 'PHI'","from W804A",[4073,2920]),k("C847","1000P","RF bypass HR",[4207,3127]),k("C850","1000P","RF bypass HL",[4279,3127]),k("C851","1000P","RF bypass /HPI",[4350,3127]),k("C852","0.01/16","HE to chassis",[4411,3127])],
 [{"name":"HL, HR, HE","from":"tc1-phones-amp"}],[{"name":"/HPI","to":"CB805 -> W804A -> CB801 pin 2 -> FUNCTION CPU"}],[],[],
 [fm("Speakers do not mute when headphones are plugged in, or headphones stay silent",["JK802 switch contact","/HPI wiring","C851"],"Dirty or bent detect contact; the CPU never sees the plug, keeps H.P. MUTE on and the speakers on.","Measure /HPI with and without a plug: it must change state.","high"),
  fm("Crackle or one side missing in headphones; changes when the plug is twisted",["JK802","CB805"],"Worn jack contacts or cracked solder joints.","Clean/replace JK802; reflow.","high")],
 label="PHONES")

# ---------------- TONECON (4) ----------------
reg("tc4-motor-drive","Motorised volume driver (IC302 LB1641)",[4900,2182,700,800],"TONECON (4)","volume",
 "The big VOLUME knob has a small motor so it can turn by itself when you use the remote control. This chip is the motor driver: two control wires from the main computer (VUP = turn up, VDN = turn down) make it push current through the motor one way or the other.",
 "IC302 LB1641 (bidirectional motor driver, 10-pin SIP; pinout inset on the sheet): IN1 pin 5 <- VUP, IN2 pin 6 <- VDN, OUT1 pin 2 -> VUO, OUT2 pin 10 -> VDO, VCC1/VCC2 pins 7/8 <- +10 (9.1 V measured), pin 1 GND, VZ pin 4 -> D302 MTZJ5.1B zener to G (sets the output voltage ~ motor speed), P1 pin 3 / P2 pin 9 linked by C303 0.1 uF. C302 0.1 uF supply decoupling, C305 0.1 uF across the outputs (semiconductive ceramic). Motor is not on this sheet: VUO/VDO go back through CB301 to FUNCTION and on to the volume pot motor. CB302 (4-pin 'PHL', #23 -> VIDEO (3) P-E72/J70 J-5): 1 PRV2, 2 +10, 3 G, 4 +5V. Printed DC at idle: pins 5/6 4.4 V, outputs 0.5 V, pins 3/4/9 0.7 V.",
 [k("IC302","LB1641","volume motor bridge driver",[5350,2500]),k("D302","MTZJ5.1B","output-level zener on VZ",[5503,2588]),k("C303","0.1/25 semiconductive ceramic","P1-P2",[5472,2487]),k("C305","0.1/25","across motor outputs",[5502,2947]),k("C302","0.1/25","+10 decoupling",[5034,2699]),k("CB302","4-pin 'PHL'","supply from VIDEO (3)",[4923,2858])],
 [{"name":"VUP, VDN","from":"CB301 (FUNCTION CPU)"},{"name":"+10, +5V, PRV2","from":"CB302 (VIDEO (3))"}],[{"name":"VUO, VDO (motor)","to":"CB301 -> FUNCTION -> volume motor"}],["+10","+5V"],
 [v("IC302 pin 10 (OUT2)","0.5",[5404,2346]),v("IC302 pin 9 (P2)","0.7",[5404,2380]),v("IC302 pin 8 (VCC2)","9.1",[5404,2408]),v("IC302 pin 7 (VCC1)","9.1",[5404,2438]),v("IC302 pin 6 (IN2)","4.4",[5404,2470]),v("IC302 pin 5 (IN1)","4.4",[5404,2500]),v("IC302 pin 4 (VZ)","0.7",[5404,2531]),v("IC302 pin 3 (P1)","0.7",[5404,2557]),v("IC302 pin 2 (OUT1)","0.5",[5404,2591]),v("IC302 pin 1 (GND)","0",[5404,2625])],
 [fm("Volume knob does not turn from the remote (front-panel volume works)",["IC302","+10 supply","D302","C303","motor"],"Driver dead, no +10 V, or a seized motor; also check the remote/CPU side.","With a VOL+ command one of IN1/IN2 must change and VUO-VDO should show several volts; 9.1 V on pins 7/8.","high"),
  fm("Volume runs on by itself or moves only one way",["IC302","VUP/VDN lines"],"One input stuck or driver half failed.","Watch IN1/IN2 while pressing the remote keys.","medium")],
 label="VOL. / MOTOR DRIVE")

reg("tc4-input-selector","INPUT SELECTOR encoder (SW301) and FUNCTION connector CB301",[4900,3000,1020,800],"TONECON (4)","input-select",
 "The INPUT SELECTOR knob is a rotary encoder: it has no end stops and gives two on/off pulse trains (A and B) as it turns. From their order the main computer knows the direction and steps through the inputs printed beside it (PHONO, CD, TUNER, MD/TAPE1, LD, TV/DBS, VCR1, VCR2, DVD/VCR3, V-AUX). Worn encoders cause skipped or reversed steps.",
 "SW301 'EC16B12202' rotary encoder: A -> IPA, B -> IPB (pulled up on FUNCTION; 4.9 V printed at rest), COM -> G (0 V). CB301 (52044, 10-pin, #3 -> FUNCTION P-E69/J67 A-5, mate CB3): 1 +5V, 2 VDO, 3 VUO, 4 VDN, 5 VUP, 6 G, 7 PRV2, 8 IPA, 9 IPB, 10 +10. The mating symbol is drawn with only 9 rows (doubt). +5V and PRV2 pass straight through from CB302. As drawn, CB301 G connects only to SW301 COM and CB302 G only to IC302/C302/D302 (no junction drawn between them; doubt).",
 [k("SW301","EC16B12202 rotary encoder","INPUT SELECTOR",[5678,3508]),k("CB301","52044 10-pin","to FUNCTION CB3",[4925,3272])],
 [{"name":"knob rotation","from":"user"}],[{"name":"IPA, IPB","to":"CB301 -> FUNCTION CPU"}],["+5V"],
 [v("SW301 A (IPA)","4.9",[5602,3462]),v("SW301 B (IPB)","4.9",[5606,3494]),v("SW301 COM","0",[5616,3526])],
 [fm("INPUT SELECTOR skips, jumps back or needs several clicks",["SW301"],"Worn/dirty encoder contacts produce bounce.","Scope IPA/IPB while turning: clean 0/4.9 V square waves in quadrature; replace with an equivalent EC16 type.","high")],
 label="INPUT SEL.")

D["regions"]=R
json.dump(D,open(ROOT+'work/tmp/T13-p59-part1.json','w'),ensure_ascii=False,indent=2)
print('regions',len(R))
