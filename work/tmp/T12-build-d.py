#!/usr/bin/env python3
# T12 builder part D: regions (audio side + reference areas), signalPaths, crossSheet.
import json, os
P = 57; MP = "69"
def S(b=None, **kw):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    s.update(kw); return s
def FM(symptom, suspects, why, check, conf="medium"):
    return {"symptom": symptom, "suspects": suspects, "why": why, "check": check, "kind": "derived", "confidence": conf}
def KC(ref, typ, role, at): return {"ref": ref, "type": typ, "role": role, "at": at}
def V(where, value, at, **kw):
    d = {"where": where, "value": value, "unit": "V", "at": at}; d.update(kw); return d
def R(id, name, bbox, cat, beg, tech, **kw):
    d = {"id": id, "name": name, "bbox": bbox, "board": "FUNCTION", "category": cat, "beginner": beg, "technician": tech}
    d.update(kw); d["src"] = S(bbox); return d
G = []
OPDC = "All op-amp inputs and outputs in this block are printed 0 V; supply pins about +14.1 V (pin 8, or pin 4 on the quad types) and -14.0 V (pin 4, or pin 11 on the quad types)."

G.append(R("audio-input-connectors", "Audio input connectors from the DSP boards (CB5, CB7) and the external-decoder bus", [560, 480, 2100, 660], "connector-field",
  "Two ribbon sockets on the top edge bring all the sound into this board. CB5 carries the ordinary stereo signal of the "
  "selected source plus the six signals from the 6CH EXTERNAL DECODER sockets. CB7 sends the stereo signal over to the "
  "digital board to be processed and brings the eight processed channels back.",
  "CB5 19P (#5, DSP(5) sheet P-E66/J64 grid G-3): CET, SCK, SDT, -15, +15, XE, XSW, XC, XR, XL, XSR, XSL, XE, E, R, E, E, L, E. The X "
  "lines run as a labelled bus (XE, XSR, XSL, XSW, XC, XR, XL) to the source-select block. L and R run to the bypass "
  "inputs of IC3 and are also tied to CB7 pins ADL / ADR (the feed to the A-D converter). CB7 12P (#7, DSP(1) sheet "
  "P-E68/J66 grid L-4): ADL, ADR, RR, RL, FR, FL, E, E, LFE, C, DAR, DAL. The +15/-15 pins of CB5 join the board's analog rails.",
  keyComponents=[KC("CB5", "19P 52045", "From DSP(5)", [845, 727]), KC("CB7", "12P 52045", "To/from DSP(1)", [2284, 722])],
  signalsIn=[{"name": "L, R (selected analog source)", "from": "CB5"}, {"name": "XL, XR, XC, XSW, XSL, XSR (external decoder)", "from": "CB5"},
             {"name": "DAL, DAR, C, LFE, FL, FR, RL, RR (processed)", "from": "CB7"}],
  signalsOut=[{"name": "ADL, ADR", "to": "CB7"}, {"name": "all inputs", "to": "source-select-main-center-lfe, source-select-rear, master-volume"}],
  supplies=["+15", "-15"],
  failureModes=[FM("One channel missing only in DSP modes, or only in bypass, or only on the external-decoder input", ["CB5", "CB7", "ribbon cables #5 and #7"],
       "Each mode uses a different wire of these two ribbons, so a single open conductor removes one channel in one mode only.",
       "Feed a tone and compare the signal on the matching pins at both ends of the ribbon.", "medium")]))

G.append(R("source-select-main-center-lfe", "Source selection EXT / DSP / BYPASS for main L/R, EXT / DSP for centre and LFE", [2600, 1310, 640, 1170], "input-select",
  "Electronic switches (all inside one chip, IC3) that decide which version of the sound goes on to the volume control. "
  "For the main left and right channels there are three choices: BYPASS (the untouched analog signal, used when you "
  "switch the effects off for pure stereo), DSP (the signal after the digital sound processor) and EXT (the six-channel "
  "external decoder input). Centre and subwoofer have two choices, DSP or EXT. If a switch section fails, one channel "
  "disappears in one mode but is fine in another - a strong clue that this chip, not the amplifier, is at fault.",
  "IC3 LC78211 sections drawn as switch symbols. Main L (caption EXT/DSP/BYPASS): pin 27 = XL via C112 10 µF/25 V (R132 "
  "100 kΩ to ground), pin 28 = DAL direct from CB7 (R131), pin 29 = analog L via C118 10 µF (R130), pin 30 unused; common "
  "pin 26 -> R145 1 MΩ to ground -> IC11 pin 3. Main R: pin 2 = analog R via C119 (R133), pin 3 = DAR (R134), pin 4 = XR via "
  "C113 (R135), pin 1 unused; common pin 5 -> R146 1 MΩ -> IC11 pin 5. Centre (caption EXT/DSP): pin 24 = XC via C114, pin 25 = "
  "C from CB7; common 23 -> R147 1 MΩ -> IC12 pin 3 (R136, R137 100 kΩ). LFE: pin 6 = LFE from CB7 (R138 100 kΩ), pin 7 = XSW "
  "via C115 10 µF and the pad R140 39 kΩ series / R139 18 kΩ shunt (about -10 dB); common 8 -> R148 1 MΩ -> IC12 pin 5. All "
  "switch pins printed 0 V. Control pins of IC3 are in the block 'switch-ic-control-pins'.",
  printedLabel="EXT/DSP/BYPASS ; EXT/DSP",
  keyComponents=[KC("IC3", "LC78211", "Switch section main L (pins 27-30, 26)", [3125, 1435]), KC("IC3", "LC78211", "Switch section main R (pins 1-4, 5)", [3125, 1700]),
                 KC("IC3", "LC78211", "Switch section centre (pins 24, 25, 23)", [3127, 2040]), KC("IC3", "LC78211", "Switch section LFE (pins 6, 7, 8)", [3127, 2425]),
                 KC("C112", "10/25", "Coupling, XL", [2645, 1395]), KC("C118", "10/25", "Coupling, analog L (bypass)", [2880, 1440]), KC("C119", "10/25", "Coupling, analog R (bypass)", [2880, 1690]),
                 KC("C113", "10/25", "Coupling, XR", [2645, 1740]), KC("C114", "10/25", "Coupling, XC", [2645, 2030]), KC("C115", "10/25", "Coupling, XSW", [2645, 2435]),
                 KC("R140", "39K", "Series arm of the XSW pad", [2970, 2435]), KC("R139", "18K", "Shunt arm of the XSW pad", [3055, 2290]),
                 KC("R145", "1M", "Bias, main L common", [3195, 1510]), KC("R146", "1M", "Bias, main R common", [3195, 1620])],
  signalsIn=[{"name": "L, R, XL, XR, XC, XSW", "from": "CB5"}, {"name": "DAL, DAR, C, LFE", "from": "CB7"}],
  signalsOut=[{"name": "selected main L/R", "to": "input-buffer-main"}, {"name": "selected C, LFE", "to": "input-buffer-center-lfe"}],
  supplies=["VDD +14.1", "VEE -14.0"],
  voltages=[V("IC3 switch pins 26-30", "0", [3070, 1400]), V("IC3 switch pins 1-5", "0", [3070, 1665])],
  failureModes=[
    FM("One channel dead or distorted in one mode only (e.g. stereo bypass silent but DSP programs fine)", ["IC3", "C118", "C119", "C112", "C113", "C114", "C115"],
       "Each mode enters through its own switch pin and coupling capacitor; a failed CMOS switch section or an open 10 µF electrolytic removes just that path.",
       "Inject a 1 kHz tone: signal must be present on the selected input pin and equal on the common pin (26, 5, 23 or 8). Present on the input, missing on the common = IC3 or its control data.", "medium"),
    FM("No sound on any channel that passes IC3, all modes", ["IC3 supply", "CEL2 / SCK / SDT bus"],
       "With VDD/VEE missing or no serial data the LC78211 leaves every switch open.",
       "IC3 pin 19 +14.1 V, pin 12 -14.0 V, pin 18 (/RES) +14.1 V; bursts on pins 13-15 when the input or program is changed.", "medium")]))

G.append(R("source-select-rear", "Source selection EXT / DSP for rear L/R", [2600, 2790, 640, 1530], "input-select",
  "The same kind of electronic switch as above, for the two rear (surround) channels: it picks either the processed rear "
  "signal from the DSP board or the surround inputs of the external decoder sockets. The front effect channels have no "
  "switch at all - they only exist as DSP outputs and run straight through this area to the volume control.",
  "External surround inputs XSL / XSR are AC-coupled by C116 / C117 (10 µF/25 V) and run down to the rear switch sections "
  "of IC3 (caption EXT/DSP): rear L pin 21 = XSL, pin 22 = RL from CB7, common 20 -> R149 1 MΩ -> IC13 pin 5; rear R pins 9 "
  "and 10 (XSR and RR), common 11 -> R150 1 MΩ -> IC13 pin 3. R141-R144 100 kΩ bias the inputs to ground. FL and FR from CB7 "
  "cross this area directly to the FL / FR tracks of VR101.",
  printedLabel="EXT/DSP",
  keyComponents=[KC("IC3", "LC78211", "Switch section rear L (pins 21, 22, 20)", [3117, 3880]), KC("IC3", "LC78211", "Switch section rear R (pins 9, 10, 11)", [3117, 4257]),
                 KC("C116", "10/25", "Coupling, XSL", [2645, 2820]), KC("C117", "10/25", "Coupling, XSR", [2645, 2865]),
                 KC("R141", "100K", "Input bias", [3013, 4020]), KC("R142", "100K", "Input bias", [3060, 4020]), KC("R143", "100K", "Input bias", [3013, 4130]), KC("R144", "100K", "Input bias", [3060, 4130]),
                 KC("R149", "1M", "Bias, rear L common", [3200, 4020]), KC("R150", "1M", "Bias, rear R common", [3200, 4130])],
  signalsIn=[{"name": "XSL, XSR", "from": "CB5"}, {"name": "RL, RR, FL, FR", "from": "CB7"}],
  signalsOut=[{"name": "selected RL/RR", "to": "input-buffer-rear"}, {"name": "FL, FR", "to": "master-volume"}],
  voltages=[V("IC3 switch pins 20-22", "0", [3075, 3855]), V("IC3 switch pins 9-11", "0", [3070, 4235])],
  note="Right EXT (C117) is pin 10 and DSP (CB7 RR) is pin 9.",
  failureModes=[FM("A rear channel missing only on the external decoder input, or only in DSP programs", ["IC3", "C116", "C117"],
       "Same mechanism as the main-channel selector.", "Tone on the selected input pin must appear on common pin 20 (rear L) or 11 (rear R).", "medium")]))

def buf(id, name, bbox, ic, chans, secs, to, vp="14.2", vn="-14.1", outcaps="C123, C124"):
    return R(id, name, bbox, "preamp",
      "A buffer: a small amplifier chip with a gain of exactly one. It does not make the signal louder; it gives it the "
      "strength to drive the volume control without being loaded down. One half of the chip serves each channel (" + chans + ").",
      ic + " µPC4570G2, each half wired as a voltage follower (output tied to the inverting input). Inputs from the IC3 "
      "common pins (biased by 1 MΩ to ground), outputs through 10 µF/25 V coupling capacitors (" + outcaps + ") to the top of the "
      "matching VR101 track. Supply pins printed " + vp + " V (pin 8) and " + vn + " V (pin 4); inputs and outputs 0 V.",
      printedLabel="BUFFER", keyComponents=secs, signalsIn=[{"name": chans, "from": "source select (IC3)"}], signalsOut=[{"name": chans, "to": to}],
      supplies=["+15", "-15"], voltages=[V(ic + " pin 8", vp, [secs[0]["at"][0] + 20, secs[0]["at"][1] - 70]), V(ic + " pin 4", vn, [secs[1]["at"][0] + 5, secs[1]["at"][1] + 70])],
      failureModes=[FM("One channel dead or heavily distorted in every mode; possibly DC on that channel", [ic, "output coupling capacitor"],
         "A failed op-amp half usually sticks its output at one supply rail; the coupling capacitor then blocks the DC but no audio passes.",
         "Output pin (1 or 7) must sit at 0 V DC and carry the same signal as the input pin (3 or 5). A reading near +13 V or -13 V means the IC is dead.", "medium")])
G.append(buf("input-buffer-main", "Input buffers, main L and R (IC11)", [3240, 1340, 190, 470], "IC11", "main L, main R",
    [KC("IC11", "µPC4570G2", "Main L follower (pins 3, 2, 1)", [3290, 1420]), KC("IC11", "µPC4570G2", "Main R follower (pins 5, 6, 7)", [3290, 1724])], "master-volume"))
G.append(buf("input-buffer-center-lfe", "Input buffers, centre and LFE (IC12)", [3240, 1990, 190, 500], "IC12", "centre, LFE",
    [KC("IC12", "µPC4570G2", "Centre follower (pins 3, 2, 1)", [3290, 2051]), KC("IC12", "µPC4570G2", "LFE follower (pins 5, 6, 7)", [3290, 2419])], "master-volume", outcaps="C125, C126"))
G.append(buf("input-buffer-rear", "Input buffers, rear L and R (IC13)", [3240, 3810, 190, 510], "IC13", "rear L, rear R",
    [KC("IC13", "µPC4570G2", "Rear L follower (pins 5, 6, 7)", [3292, 3888]), KC("IC13", "µPC4570G2", "Rear R follower (pins 3, 2, 1)", [3295, 4252])], "master-volume", outcaps="C127, C128"))

G.append(R("master-volume", "Master volume VR101 (motor-driven, 8 tracks)", [3430, 1440, 200, 2960], "volume",
  "The big volume knob. Behind it is one long control with eight separate resistance tracks on a single shaft - one "
  "track for each channel (L, R, centre, LFE, front L, front R, rear L, rear R) - so turning the knob changes all eight "
  "together. A small motor on the same shaft turns the knob when you use the remote control, and an indicator LED is "
  "built in. A worn track is the classic cause of crackling when the knob is turned, of one channel being louder than "
  "another at low volume, or of one channel cutting out at a certain knob position.",
  "VR101, printed 100KYX8 (parts list RK16Y18MCL, 'VR. MTR'): eight 100 kΩ tracks ganged (dashed line at x=3500). Each "
  "track is fed from its buffer's coupling capacitor (FL/FR directly from CB7), the wiper goes through a 2.2 µF/50 V "
  "capacitor to the make-up amplifier, the bottom end to ground. Because the master volume attenuates before the gain "
  "stages, the following amplifiers add the gain back (+16.5 dB to +31.5 dB). Motor M and C122 0.1 µF are driven by the "
  "VDO / VUO lines from the TONE CON board (CB3); the CPU only issues VUP / VDN commands (stop = both high). LED 2.0 V "
  "printed, driven by Q2 through R24.",
  printedLabel="MASTER VOLUME",
  keyComponents=[KC("VR101", "100KYX8", "Track L", [3466, 1490]), KC("VR101", "100KYX8", "Track R", [3466, 1650]), KC("VR101", "100KYX8", "Track C", [3470, 2110]),
                 KC("VR101", "100KYX8", "Track LFE", [3470, 2380]), KC("VR101", "100KYX8", "Track FL", [3478, 3350]), KC("VR101", "100KYX8", "Track FR", [3478, 3640]),
                 KC("VR101", "100KYX8", "Track RL", [3466, 3945]), KC("VR101", "100KYX8", "Track RR", [3466, 4200]),
                 KC("VR101", "LED", "Indicator LED", [3555, 2650]), KC("VR101", "M", "Drive motor", [3555, 2780]), KC("C122", "0.1/25", "Across the motor", [3600, 2780])],
  signalsIn=[{"name": "L, R", "from": "input-buffer-main"}, {"name": "C, LFE", "from": "input-buffer-center-lfe"}, {"name": "RL, RR", "from": "input-buffer-rear"},
             {"name": "FL, FR", "from": "CB7"}, {"name": "VDO, VUO (motor)", "from": "CB3"}, {"name": "LED drive", "from": "volume-led-driver"}],
  signalsOut=[{"name": "L, R wipers", "to": "post-volume-amp-main"}, {"name": "C, LFE wipers", "to": "post-volume-amp-center-lfe"},
              {"name": "FL, FR wipers", "to": "post-volume-amp-front"}, {"name": "RL, RR wipers", "to": "post-volume-amp-rear"}],
  voltages=[V("VR101 LED", "2.0", [3520, 2650])],
  adjustments=[],
  failureModes=[
    FM("Crackle or drop-outs while turning the volume; channel imbalance at low settings; one channel vanishes at certain knob positions", ["VR101"],
       "Wear and contamination of the carbon tracks and wipers. With eight tracks, tolerance between tracks also shows up as imbalance near the bottom of the range.",
       "Scope the wiper of the suspect track while turning the knob slowly with a steady tone applied; the level must change smoothly with no jumps.", "high"),
    FM("Volume does not move by remote control but works by hand (or runs away to one end)", ["VR101 motor", "C122", "motor driver on the TONE CON board", "CB3"],
       "The motor is driven from the TONE CON board; this board only passes the VDO / VUO lines and issues VUP / VDN.",
       "IC1 pins 24 / 25 rest at 4.4 V and one goes low while a volume key on the remote is held; a few volts of either polarity should then appear across the motor.", "medium")]))

G.append(R("post-volume-amp-main", "Make-up amplifier, main L and R (+16.5 dB) with the BASS OUT TO MAIN switch", [3600, 1250, 570, 640], "preamp",
  "After the volume control the signal is small, so this chip amplifies it again (about seven times). It also has a "
  "second job. When you set BASS OUT to MAIN in the set-up menu, the deep bass that would otherwise go to a subwoofer is "
  "added to the main left and right channels right here, by an electronic switch that connects the bass signal into the "
  "amplifier.",
  "IC14 NJM2068MD, non-inverting, printed +16.5dB. L half: + input pin 5 from the VR101 wiper via C129 2.2 µF/50 V with R151 "
  "1 MΩ and R160 270 kΩ to ground; output pin 7; R159 1 MΩ and C130 100 pF from output to the inverting input pin 6, which "
  "is also the common (pin 3) of an IC4 switch section. That switch picks one of two feedback dividers: pin 2 = R184 "
  "6.8 kΩ / R185 1.2 kΩ + C153 100 µF/6.3 V, whose tap also receives the bass signal from IC18 through C165 and R190 "
  "13 kΩ (BASS OUT TO MAIN on); pin 1 = R161 6.8 kΩ / R186 1.1 kΩ + C155 100 µF/6.3 V (bass off). 1.1 kΩ equals 1.2 kΩ in "
  "parallel with 13 kΩ, so the main-channel gain is the same in both positions. R half is the mirror image: pin 3 input "
  "via C132 (R152 1 MΩ, R163 270 kΩ), output pin 1, R162 1 MΩ / C131, IC4 pins 30 / 29 -> 28, dividers R164 6.8 kΩ / R187 "
  "1.1 kΩ + C156 and R189 6.8 kΩ / R188 1.2 kΩ + C158 with R192 13 kΩ from IC18. C154 / C157 47 µF/16 V decouple the "
  "rails. IC4 switch pins printed 0.1 V.",
  printedLabel="+16.5dB ; BASS OUT TO MAIN (caption above the block)",
  keyComponents=[KC("IC14", "NJM2068MD", "Main L amplifier (pins 5, 6, 7)", [3816, 1343]), KC("IC14", "NJM2068MD", "Main R amplifier (pins 3, 2, 1)", [3816, 1801]),
                 KC("IC4", "LC78213", "BASS OUT TO MAIN switch, L (pins 1, 2, 3)", [3800, 1490]), KC("IC4", "LC78213", "BASS OUT TO MAIN switch, R (pins 30, 29, 28)", [3800, 1650]),
                 KC("C129", "2.2/50", "Input coupling, L", [3680, 1325]), KC("C132", "2.2/50", "Input coupling, R", [3680, 1815]),
                 KC("R184", "6.8K", "Feedback, L, bass-on divider", [3955, 1390]), KC("R185", "1.2K", "Gain leg, L, bass-on divider", [3995, 1478]),
                 KC("R161", "6.8K", "Feedback, L, bass-off divider", [3908, 1390]), KC("R186", "1.1K", "Gain leg, L, bass-off divider", [3995, 1533]),
                 KC("C153", "100/6.3", "Gain-leg capacitor", [4065, 1478]), KC("C155", "100/6.3", "Gain-leg capacitor", [4065, 1533]),
                 KC("C156", "100/6.3", "Gain-leg capacitor", [4065, 1610]), KC("C158", "100/6.3", "Gain-leg capacitor", [4065, 1665]),
                 KC("R159", "1M", "DC feedback, L", [3820, 1395]), KC("R162", "1M", "DC feedback, R", [3820, 1750])],
  signalsIn=[{"name": "L, R wipers", "from": "master-volume"}, {"name": "bass (inverted)", "from": "bass-out-to-main"}],
  signalsOut=[{"name": "main L, R", "to": "tone-control-insert"}], supplies=["+15", "-15"],
  voltages=[V("IC14 pin 8", "14.1", [3790, 1290]), V("IC14 pin 4", "-14.0", [3785, 1840]), V("IC14 pins 5, 6, 7", "0", [3760, 1325]),
            V("IC4 pins 1, 2, 3", "0.1", [3850, 1465]), V("IC4 pins 28, 29, 30", "0.1", [3850, 1625]), V("IC14 pins 1, 2, 3", "0.1", [3760, 1790])],
  failureModes=[
    FM("Main channels thin, lacking bass, or one main channel quieter than the other", ["C153", "C155", "C156", "C158", "C129", "C132"],
       "The 100 µF/6.3 V capacitors in the gain legs set the low-frequency gain. As they dry out, gain falls towards unity at low frequencies first.",
       "Compare L and R output (pins 7 and 1) with the same input at 50 Hz and at 1 kHz; both channels must show the same roughly sevenfold gain at both frequencies.", "medium"),
    FM("No extra bass in the main speakers with BASS OUT = MAIN, or main channel dies when that setting is changed", ["IC4", "IC18", "C165", "C166", "R190", "R192"],
       "The bass is injected only through the IC4 section and the 13 kΩ resistors; an open switch section removes the feedback path entirely for that setting.",
       "Toggle the BASS OUT setting: the DC on IC14 output must stay at 0 V and the gain must not change; with a 40 Hz tone in the LFE channel the tone should appear at IC14 outputs only in the MAIN setting.", "medium"),
    FM("One main channel dead with DC on IC14 output", ["IC14"], "Failed op-amp half.", "Pins 7 and 1 at 0 V DC; supplies +14.1 / -14.0 V on pins 8 / 4.", "medium")]))

G.append(R("bass-out-to-main", "Bass feed amplifiers for BASS OUT TO MAIN (IC18)", [4170, 1380, 430, 380], "preamp",
  "A helper amplifier that prepares the deep-bass signal so it can be mixed into the main left and right channels when "
  "there is no subwoofer.",
  "IC18 µPC4570G2, two inverting stages drawn facing left: inputs from the bass-mix section through R218 / R219 4.7 kΩ to "
  "pins 6 / 2, feedback R191 / R193 10 kΩ with C164 / C167 100 pF (gain about -2.1, +6.6 dB), non-inverting inputs on the "
  "ground line. Outputs pins 7 / 1 (0.2 V printed) -> C165 / C166 47 µF/16 V -> R190 / R192 13 kΩ -> the switched feedback "
  "tap of IC14.",
  keyComponents=[KC("IC18", "µPC4570G2", "Bass feed to main L (pins 6, 5, 7)", [4405, 1493]), KC("IC18", "µPC4570G2", "Bass feed to main R (pins 2, 3, 1)", [4405, 1654]),
                 KC("R218", "4.7K", "Input resistor, L", [4505, 1440]), KC("R219", "4.7K", "Input resistor, R", [4505, 1700]), KC("R191", "10K", "Feedback, L", [4360, 1440]),
                 KC("R193", "10K", "Feedback, R", [4360, 1700]), KC("C165", "47/16", "Output coupling, L", [4285, 1440]), KC("C166", "47/16", "Output coupling, R", [4285, 1700]),
                 KC("R190", "13K", "Injection resistor into IC14, L", [4225, 1440]), KC("R192", "13K", "Injection resistor into IC14, R", [4225, 1700])],
  signalsIn=[{"name": "bass mix", "from": "bass-mix-lpf"}], signalsOut=[{"name": "bass for main L, R", "to": "post-volume-amp-main"}], supplies=["+15", "-15"],
  voltages=[V("IC18 pin 7", "0.2", [4340, 1465]), V("IC18 pin 1", "0.2", [4315, 1632]), V("IC18 pin 8", "14.1", [4420, 1445]), V("IC18 pins 5, 6", "0", [4460, 1470])],
  note="Where exactly R218 / R219 pick up the bass signal (which sub output) was not traced to the end.",
  failureModes=[FM("Thump or DC shift in the main channels when BASS OUT is switched to MAIN", ["C165", "C166", "IC18"],
       "The output of IC18 carries a small DC offset (0.2 V printed); leaky coupling capacitors pass it into IC14 where it is amplified.",
       "DC at IC14 pins 7 / 1 must stay at 0 V in both BASS OUT settings.", "low")]))

G.append(R("post-volume-amp-center-lfe", "Make-up amplifiers, centre (+16.5 dB) and LFE (+26.5 dB)", [3600, 1990, 400, 560], "preamp",
  "The same job as the main make-up amplifier, for the centre channel and for the LFE (subwoofer effects) channel. The "
  "LFE half has much more gain because the LFE signal arrives 10 dB lower.",
  "IC15 NJM2068MD non-inverting stages. Centre: pin 3 from the VR101 C wiper via C133 2.2 µF (R153 1 MΩ, R166 270 kΩ to "
  "ground), feedback R165 7.5 kΩ / R168 1.3 kΩ + C136 100 µF/6.3 V, C135 100 pF, printed +16.5dB, output pin 1 via C134 10 µF "
  "(R167 100 kΩ). LFE: pin 5 from the LFE wiper via C140 2.2 µF (R154 1 MΩ, R170 270 kΩ), feedback R171 27 kΩ / R169 1.3 kΩ + "
  "C138 100 µF/6.3 V, C137 100 pF, printed +26.5dB, output pin 7. " + OPDC,
  printedLabel="+16.5dB ; +26.5dB",
  keyComponents=[KC("IC15", "NJM2068MD", "Centre amplifier (pins 3, 2, 1)", [3819, 2063]), KC("IC15", "NJM2068MD", "LFE amplifier (pins 5, 6, 7)", [3819, 2445])],
  signalsIn=[{"name": "C, LFE wipers", "from": "master-volume"}], signalsOut=[{"name": "centre", "to": "tone-control-insert and the centre bass-feed switch Q109"}, {"name": "LFE", "to": "bass-mix-resistor-network"}],
  supplies=["+15", "-15"], voltages=[V("IC15 pin 8", "14.1", [3790, 2010]), V("IC15 pin 4", "-14.0", [3790, 2490])],
  failureModes=[FM("Centre or LFE weak, missing or distorted in all modes", ["IC15", "C136", "C138", "C133", "C140"],
       "Failed op-amp half or dried gain-leg / coupling electrolytics.", "0 V DC at pins 1 and 7; gain about 6.8x (centre) and 21x (LFE) at 100 Hz.", "medium")]))

G.append(R("center-mute", "Centre feed switch for bass mixing", [3860, 2680, 180, 340], "muting",
  "This switch controls whether the centre channel feeds the bass-mix network, which collects low sounds for the subwoofer outputs.",
  "Q109 2SD1915F (S/T) is in series between the IC15 centre output after C134 and the C input to the bass-mix resistor network. "
  "Its base node is wired directly to IC4 common pin 22 and also biased through R204 22 kΩ. IC4 pins 23 and 24 both terminate at −14.0 V.",
  keyComponents=[KC("Q109", "D1915F(S/T)", "Series switch in centre bass feed", [3932, 2762]), KC("R204", "22K", "Base bias resistor", [3980, 2850]),
                 KC("IC4", "LC78213", "Pin 22 switches base to pins 23/24", [3972, 2940])],
  signalsIn=[{"name": "Centre branch after C134", "from": "post-volume-amp-center-lfe"}, {"name": "Switch bias", "from": "IC4"}],
  signalsOut=[{"name": "Centre bass feed", "to": "bass-mix-resistor-network"}],
  voltages=[V("Q109 base", "-13.9", [3900, 2800]), V("Q109 collector", "0.1", [3865, 2726]), V("Q109 emitter", "0", [3980, 2726]),
            V("IC4 pins 23, 24", "-14.0", [3920, 2990])]))

G.append(R("post-volume-amp-front", "Make-up amplifiers, front effect L and R (+31.5 dB)", [3600, 3230, 400, 480], "preamp",
  "Make-up amplifiers for the two front effect channels (the extra front speakers used by the DSP sound-field programs).",
  "IC16 NJM2068MD non-inverting. FL: pin 5 from the VR101 FL wiper via C141 2.2 µF/50 V (R155 1 MΩ, R173 270 kΩ), feedback "
  "R172 30 kΩ / R174 820 Ω + C143 100 µF/6.3 V, C142 22 pF, printed +31.5dB, output pin 7. FR: pin 3 via C146 (R156 1 MΩ, "
  "R176 270 kΩ), R177 30 kΩ / R175 820 Ω + C145, C144, output pin 1. " + OPDC,
  printedLabel="+31.5dB",
  keyComponents=[KC("IC16", "NJM2068MD", "Front L amplifier (pins 5, 6, 7)", [3819, 3303]), KC("IC16", "NJM2068MD", "Front R amplifier (pins 3, 2, 1)", [3817, 3640])],
  signalsIn=[{"name": "FL, FR wipers", "from": "master-volume"}], signalsOut=[{"name": "FL, FR", "to": "level-control-front"}], supplies=["+15", "-15"],
  voltages=[V("IC16 pin 8", "14.1", [3790, 3250]), V("IC16 pin 4", "-14.0", [3790, 3690])],
  failureModes=[FM("Front effect speakers silent, weak or hissing", ["IC16", "C143", "C145", "C141", "C146"],
       "This stage has the highest gain on the board (about 38x), so op-amp noise and dried gain-leg capacitors show up here first.",
       "0 V DC on pins 1 and 7; equal gain in both halves.", "medium")]))

G.append(R("post-volume-amp-rear", "Make-up amplifiers, rear L and R (+31.5 dB)", [3600, 3830, 400, 480], "preamp",
  "Make-up amplifiers for the two rear (surround) channels.",
  "IC17 NJM2068MD non-inverting. RL: pin 5 via C147 2.2 µF/50 V (R157 1 MΩ, R179 270 kΩ), feedback R178 30 kΩ / R180 820 Ω + C149 "
  "100 µF/6.3 V, C148 22 pF, printed +31.5dB, output pin 7. RR: pin 3 via C152 (R158 1 MΩ, R182 270 kΩ), R183 30 kΩ / R181 820 Ω + "
  "C151, C150, output pin 1. " + OPDC,
  printedLabel="+31.5dB",
  keyComponents=[KC("IC17", "NJM2068MD", "Rear L amplifier (pins 5, 6, 7)", [3820, 3904]), KC("IC17", "NJM2068MD", "Rear R amplifier (pins 3, 2, 1)", [3820, 4238])],
  signalsIn=[{"name": "RL, RR wipers", "from": "master-volume"}], signalsOut=[{"name": "RL, RR", "to": "hpf-rear"}], supplies=["+15", "-15"],
  voltages=[V("IC17 pin 8", "14.1", [3790, 3850]), V("IC17 pin 4", "-14.0", [3790, 4290])],
  failureModes=[FM("Rear speakers silent, weak or hissing", ["IC17", "C149", "C151", "C147", "C152"], "As for the front effect stage.",
       "0 V DC on pins 1 and 7; equal gain in both halves.", "medium")]))

def hpf(id, name, bbox, ch, tech, kc, frm, to, label, extra=None):
    d = R(id, name, bbox, "other",
      "A bass-blocking filter (high-pass filter) for the " + ch + ". Small speakers cannot reproduce deep bass and can be "
      "damaged by it. When you tell the amplifier in the set-up menu that these speakers are SMALL, an electronic switch "
      "puts this filter into the signal path so the deep bass is removed here (and sent to the subwoofer instead). Set to "
      "LARGE, the switch routes the signal around the filter.",
      tech, printedLabel=label, keyComponents=kc, signalsIn=[{"name": ch, "from": frm}], signalsOut=[{"name": ch, "to": to}], supplies=["+15", "-15"],
      failureModes=[FM("Channel plays in LARGE but is silent or thin in SMALL (or the reverse); loud click when the speaker-size setting is changed", ["IC4", "IC5", kc[0]["ref"], "filter capacitors"],
         "The LARGE and SMALL paths use different switch pins; one failed section or filter component kills one setting only.",
         "Switch the speaker size in the SET MENU with a 50 Hz and a 1 kHz tone applied: 1 kHz is unchanged, 50 Hz drops clearly in SMALL. DC on the op-amp output must stay at 0 V.", "medium")])
    if extra: d.update(extra)
    return d
G.append(hpf("hpf-center", "Centre LARGE/SMALL high-pass filter", [3960, 2000, 530, 340], "centre channel",
  "IC19 (pins 3, 2, 1) µPC4570G2 unity-gain 2nd-order high-pass: C168, C169 0.027 µF/100 V in series, R194 47 kΩ and R195 "
  "91 kΩ (corner near 90 Hz). An IC4 section (pins 7, 8 -> 9, with C159 10 µF/25 V) selects filtered or unfiltered centre. "
  "Supplies 14.1 / -14.0 V.",
  [KC("IC19", "µPC4570G2", "Centre high-pass (pins 3, 2, 1)", [4380, 2080]), KC("IC4", "LC78213", "CENTER LARGE/SMALL switch (pins 7, 8, 9)", [4040, 2105]),
   KC("C168", "0.027/100", "Filter capacitor", [4170, 2060]), KC("C169", "0.027/100", "Filter capacitor", [4250, 2060])],
  "tone-control-insert", "level-control-center-swm", "LARGE/ SMALL H.P.F."))
G.append(hpf("hpf-rear", "Rear LARGE/SMALL high-pass filters", [4000, 3860, 490, 530], "rear channels",
  "IC20 µPC4570G2, two unity-gain 2nd-order high-pass stages: rear L (pins 5, 6, 7) C172, C173 0.027 µF/100 V, R214 47 kΩ, R215 "
  "91 kΩ; rear R (pins 3, 2, 1) C174, C175, R216 91 kΩ, R217 47 kΩ. IC4 sections pins 4, 5 -> 6 (C160 10 µF) and 27, 26 -> 25 (C163 "
  "10 µF) select filtered or unfiltered. C161, C162 47 µF/16 V rail decoupling. Supplies 14.1 / -14.0 V.",
  [KC("IC20", "µPC4570G2", "Rear L high-pass (pins 5, 6, 7)", [4382, 3917]), KC("IC20", "µPC4570G2", "Rear R high-pass (pins 3, 2, 1)", [4385, 4222]),
   KC("IC4", "LC78213", "REAR LARGE/SMALL switch, L (pins 4, 5, 6)", [4050, 3940]), KC("IC4", "LC78213", "REAR LARGE/SMALL switch, R (pins 27, 26, 25)", [4050, 4200])],
  "post-volume-amp-rear", "level-control-rear", "LARGE/SMALL H.P.F."))
G.append(hpf("hpf-main", "Main LARGE/SMALL high-pass filters (after the tone-control return)", [5500, 1300, 500, 560], "main channels",
  "IC21 µPC4570G2. In the direct legs the IC5 switches connect the R247/R248 and R251/R252 junctions to the inverting inputs "
  "(pin 2 to 3 on IC5 for left; pin 29 to 28 for right). The filtered legs come from C213 and C216 into IC5 pins 1 and 30 respectively. "
  "The IC4 sections 10/11 and 21/20 switch the input/filter networks around R238/R239 and C206/C207. "
  "IC21 outputs 1 and 7 continue through C226 and C229 to the main audio mute branches. Supplies 14.1 / -14.1 V.",
  [KC("IC21", "µPC4570G2", "Main L stage (pins 3, 2, 1)", [5925, 1445]), KC("IC21", "µPC4570G2", "Main R stage (pins 5, 6, 7)", [5925, 1697]),
   KC("IC5", "LC78213", "MAIN LARGE/SMALL switch, L (pins 2, 1, 3)", [5815, 1420]), KC("IC5", "LC78213", "MAIN LARGE/SMALL switch, R (pins 30, 29, 28)", [5815, 1710]),
   KC("IC4", "LC78213", "Switch section pins 10, 11", [5560, 1500]), KC("IC4", "LC78213", "Switch section pins 21, 20", [5560, 1640])],
  "tone-control-insert", "audio-mute", "LARGE/SMALL H.P.F."))

G.append(R("bass-mix-resistor-network", "Bass-mix summing resistors", [4340, 2340, 310, 1010], "other",
  "A ladder of resistors that collects a little of every channel so that the deep bass of all of them can be added "
  "together and sent to the subwoofer outputs. How much each channel contributes is set by the resistor values.",
  "Two columns of summing resistors feeding the bass-mix summers: R196 33 kΩ (L), R197 180 kΩ (RL), R198 5.6 kΩ, R199 33 kΩ (R), "
  "R200 180 kΩ (RR), R201 5.6 kΩ, R202 33 kΩ (C); and R205 56 kΩ (C), R206 33 kΩ (L), R207 180 kΩ (RL), R208 5.6 kΩ, R209 33 kΩ "
  "(R), R210 180 kΩ (RR), R211 5.6 kΩ, R212 56 kΩ (C); R203 33 kΩ nearby. The rear channels enter at 180 kΩ because their "
  "make-up gain is 15 dB higher than that of the main channels; the 5.6 kΩ resistors carry the LFE feed.",
  keyComponents=[KC("R196", "33K", "L feed", [4480, 2660]), KC("R199", "33K", "R feed", [4480, 2830]), KC("R202", "33K", "C feed", [4480, 2990]),
                 KC("R205", "56K", "C feed", [4570, 2660]), KC("R212", "56K", "C feed", [4570, 3300]), KC("R203", "33K", "Summing resistor", [4380, 2380])],
  signalsIn=[{"name": "L, R, C, LFE, RL, RR (post volume)", "from": "post-volume amplifiers"}], signalsOut=[{"name": "bass sums", "to": "bass-mix-summing"}],
  uncertain=True, note="Channel letters beside the resistors are as noted from the sheet; which resistor carries LFE and the grouping into SWM / SWL / SWR sums is my interpretation (low confidence).",
  failureModes=[FM("Subwoofer output lacks the bass of one particular channel", ["the 33 kΩ / 56 kΩ / 180 kΩ resistor of that channel"], "An open summing resistor removes that channel's contribution only.",
       "Play a 50 Hz tone in one channel at a time with all speakers set SMALL; each must appear at the subwoofer output.", "low")]))

# astra-B-017: anchors on the printed supply numbers next to each LC7535's own VCC (pin 15, top bank),
# VEE (pin 8) and VDD (pin 10, bottom bank). Overlay-checked on pdfPage 57.
SUPPLY_AT = {
    "IC6": ([4804, 2292], [4849, 2470], [4805, 2465]),
    "IC8": ([4804, 3252], [4848, 3455], [4794, 3440]),
    "IC9": ([4808, 3990], [4856, 4165], [4808, 4170]),
    "IC7": ([6605, 2888], [6648, 3070], [6605, 3075]),
}

def lev(id, name, bbox, vol, quad, chA, chB, ce, s, frm, to, kc, extra_t=""):
    return R(id, name, bbox, "volume",
      "An electronic volume control chip with a small buffer amplifier before and after it. It is not the main volume: it "
      "is the fine trim the amplifier uses for the per-channel level settings (" + chA + " and " + chB + ") - the values you "
      "set with the LEVEL keys and the test tone. The computer sets it over the serial control wires; nothing here "
      "moves mechanically.",
      vol + " LC7535 (two channels, a 5 dB-step ladder followed by a 1 dB-step ladder per channel), buffered by " + quad +
      " µPC4574G2: follower into the 5 dB input, the 5 dB output feeds the 1 dB input, and a second follower takes the 1 dB "
      "output. Inputs are AC-coupled (10 µF/25 V) with 1 MΩ bias resistors and 0.1 µF/50 V capacitors on the ladder taps. "
      "Control: chip enable " + ce + ", address select " + s + ", shared CLK / DI. Printed pin voltages: VCC 5.1, VDD 14.1, VEE "
      "-14.0, VSS 0, CE 0, DI 0.1, CLK 0.1 V." + extra_t,
      printedLabel="LEVEL CONTROL", keyComponents=kc, signalsIn=[{"name": chA + ", " + chB, "from": frm}, {"name": ce + ", SCK, SDT", "from": "main-cpu"}],
      signalsOut=[{"name": chA + ", " + chB, "to": to}], supplies=["+15", "-15", "5.1 V (D101)"],
      voltages=[V(vol + " VCC (pin 15)", "5.1", SUPPLY_AT[vol][0]), V(vol + " VDD (pin 10)", "14.1", SUPPLY_AT[vol][1]),
                V(vol + " VEE (pin 8)", "-14.0", SUPPLY_AT[vol][2])],
      voltagesNote="Each value is anchored on the printed number beside its own pin (VCC pin 15 on the top bank, VEE pin 8 and VDD pin 10 on the bottom bank).",
      failureModes=[
        FM(chA + " / " + chB + ": level setting has no effect, channel stuck very quiet, or channel silent", [vol, "D101 5.1 V supply", ce + " line"],
           "The LC7535 powers up at maximum attenuation and only opens when it receives valid serial data with its own CE and address. No VCC, no CE or a dead chip leaves the channel muted.",
           "5.1 V on pin 15, +14.1 V on pin 10, -14.0 V on pin 8; pulses on CE (pin 14), CLK (pin 12), DI (pin 13) when the channel level is changed.", "medium"),
        FM(chA + " / " + chB + ": distortion, DC offset or noise that does not change with the level setting", [quad, "coupling capacitors"],
           "A failed section of the quad op-amp before or after the volume chip.", "Compare the DC readings at outputs 1, 7, 8 and 14 with the schematic. Several buffer outputs are marked 0.3 V and the +6 dB sub outputs are marked 0.7 V.", "medium")])
G.append(lev("level-control-center-swm", "Level control, centre and subwoofer mono (IC6 + IC28)", [4600, 2010, 490, 790], "IC6", "IC28", "centre", "subwoofer mono (SWM)", "CEL1", "S:Lo",
  "hpf-center, bass-mix-lpf", "center-output-amp, CB1",
  [KC("IC6", "LC7535", "Electronic volume, C / SWM", [4770, 2367]), KC("IC28", "µPC4574G2", "Centre buffer in (pins 3, 2, 1)", [4668, 2113]), KC("IC28", "µPC4574G2", "Centre buffer out (pins 5, 6, 7)", [4953, 2113]),
   KC("IC28", "µPC4574G2", "SWM buffer in (pins 12, 13, 14)", [4668, 2639]), KC("IC28", "µPC4574G2", "SWM output amplifier +6dB (pins 10, 9, 8)", [4953, 2639])],
  " The SWM output stage is a non-inverting amplifier with R228 / R229 4.7 kΩ and C194 100 pF, printed +6dB, 0.7 V DC printed at its output."))
G.append(lev("level-control-front", "Level control, front effect L and R (IC8 + IC30)", [4600, 3040, 490, 730], "IC8", "IC30", "front effect L", "front effect R", "CEL2", "S:Lo",
  "post-volume-amp-front", "CB1 and front-output-buffer",
  [KC("IC8", "LC7535", "Electronic volume, FL / FR", [4771, 3340]), KC("IC30", "µPC4574G2", "FL buffer in (pins 3, 2, 1)", [4668, 3094]), KC("IC30", "µPC4574G2", "FL buffer out (pins 5, 6, 7)", [4950, 3094]),
   KC("IC30", "µPC4574G2", "FR buffer in (pins 12, 13, 14)", [4668, 3595]), KC("IC30", "µPC4574G2", "FR buffer out (pins 10, 9, 8)", [4950, 3595])]))
G.append(lev("level-control-rear", "Level control, rear L and R (IC9 + IC31)", [4600, 3780, 490, 620], "IC9", "IC31", "rear L", "rear R", "CEL2", "S:Hi",
  "hpf-rear", "CB1",
  [KC("IC9", "LC7535", "Electronic volume, RL / RR", [4780, 4075]), KC("IC31", "µPC4574G2", "RL buffer in (pins 3, 2, 1)", [4668, 3825]), KC("IC31", "µPC4574G2", "RL buffer out (pins 5, 6, 7)", [4950, 3825]),
   KC("IC31", "µPC4574G2", "RR buffer in (pins 12, 13, 14)", [4668, 4320]), KC("IC31", "µPC4574G2", "RR buffer out (pins 10, 9, 8)", [4950, 4320])]))
G.append(lev("level-control-subwoofer-lr", "Level control, subwoofer L and R (IC7 + IC29)", [6380, 2700, 680, 565], "IC7", "IC29", "subwoofer L (SWL)", "subwoofer R (SWR)", "CEL1", "S:Hi",
  "bass-mix-lpf", "CB1",
  [KC("IC7", "LC7535", "Electronic volume, SWL / SWR", [6565, 2977]), KC("IC29", "µPC4574G2", "SWL buffer in (pins 3, 2, 1)", [6460, 2760]), KC("IC29", "µPC4574G2", "SWR buffer in (pins 12, 13, 14)", [6465, 3199]),
   KC("IC29", "µPC4574G2", "SWL output amplifier +6dB (pins 5, 6, 7)", [6950, 2880]), KC("IC29", "µPC4574G2", "SWR output amplifier +6dB (pins 10, 9, 8)", [6950, 3080])],
  " Output stages: R303 4.7 kΩ / R306 5.1 kΩ (SWL) and R304 4.7 kΩ / R307 5.1 kΩ (SWR) with C270 / C271 100 pF, printed +6dB, 0.7 V DC printed at the SWL output."))

G.append(R("bass-mix-summing", "Bass-mix summing amplifiers (IC23, IC25)", [5290, 2430, 300, 720], "other",
  "Three small amplifiers that add up the bass contributions collected by the resistor ladder: one sum for the mono "
  "subwoofer output and one each for the left and right subwoofer outputs.",
  "Inverting summers: IC23 pins 2, 3, 1 (SWM; R241 33 kΩ, feedback R240 33 kΩ, C209 100 pF), IC25 pins 2, 3, 1 (SWL; R243 56 kΩ, "
  "feedback R242 33 kΩ, C210 100 pF) and IC25 pins 6, 5, 7 (SWR; R244 56 kΩ, feedback R245 33 kΩ, C211 100 pF). The second half "
  "of IC23 (pins 5, 6, 7) is not used for signal: its pins are printed 13.3 V (pin 6), -14.0 V (pin 5) and 13.3 V (pin 7), i.e. "
  "the unused amplifier is parked with its output at the positive rail - this is normal, not a fault.",
  keyComponents=[KC("IC23", "µPC4570G2", "SWM summer (pins 2, 3, 1)", [5506, 2564]), KC("IC23", "µPC4570G2", "Unused half (pins 5, 6, 7), parked", [5350, 2490]),
                 KC("IC25", "µPC4570G2", "SWL summer (pins 2, 3, 1)", [5507, 2879]), KC("IC25", "µPC4570G2", "SWR summer (pins 6, 5, 7)", [5507, 3085])],
  signalsIn=[{"name": "bass sums", "from": "bass-mix-resistor-network"}], signalsOut=[{"name": "SWM, SWL, SWR (full band)", "to": "bass-mix-lpf"}], supplies=["+15", "-15"],
  voltages=[V("IC23 pin 6", "13.3", [5320, 2470]), V("IC23 pin 5", "-14.0", [5320, 2510]), V("IC23 pin 7", "13.3", [5390, 2490]), V("IC23 pin 8", "14.1", [5530, 2520]), V("IC25 pin 4", "-14.0", [5530, 3130])],
  voltagesNote="The three IC23 values are as noted from the sheet; their exact positions are approximate.",
  uncertain=True, note="The parked half of IC23 and its odd voltages were read in a quick pass; verify on the sheet before condemning or clearing that IC.",
  failureModes=[FM("No subwoofer output (mono, L or R) although LFE and bass management are active", ["IC23", "IC25"], "Failed summer.",
       "Signal pins: 0 V DC at IC23 pin 1 and IC25 pins 1 and 7 (do not be misled by the 13.3 V on IC23 pin 7).", "medium")]))

G.append(R("bass-mix-lpf", "Bass-mix low-pass filters (IC24, IC26)", [5700, 2490, 500, 670], "other",
  "Filters that let only deep bass through to the subwoofer outputs, so a subwoofer does not reproduce voices. Each of "
  "the three subwoofer feeds (mono, left, right) passes through two filter stages in a row, giving a steep cut-off "
  "at roughly 90 Hz.",
  "Per output, a Sallen-Key 2nd-order low-pass (two 56 kΩ, 0.039 µF and 0.033 µF) followed by a multiple-feedback 2nd-order "
  "low-pass (three 82 kΩ, 5600 pF and 0.1 µF): SWM = IC24 pins 5, 6, 7 (R254, R255, C218, C219) then pins 3, 2, 1 (R265-R267, C232, "
  "C233), out via C243 10 µF/25 V; SWL = IC26 pins 10, 9, 8 (R256, R257, C220, C221) then 12, 13, 14 (R268-R270, C234, C235), out via "
  "C244; SWR = IC26 pins 5, 6, 7 (R258, R259, C222, C223) then 3, 2, 1 (R271-R273, C237, C236), out via C247. 4th-order overall, "
  "corner of the first stage about 79 Hz. " + OPDC,
  printedLabel="BASS MIX  L.P.F.",
  keyComponents=[KC("IC24", "µPC4570G2", "SWM low-pass stage 1 (pins 5, 6, 7)", [5808, 2562]), KC("IC24", "µPC4570G2", "SWM low-pass stage 2 (pins 3, 2, 1)", [6095, 2572]),
                 KC("IC26", "µPC4574G2", "SWL stage 1 (pins 10, 9, 8)", [5809, 2874]), KC("IC26", "µPC4574G2", "SWL stage 2 (pins 12, 13, 14)", [6094, 2884]),
                 KC("IC26", "µPC4574G2", "SWR stage 1 (pins 5, 6, 7)", [5808, 3086]), KC("IC26", "µPC4574G2", "SWR stage 2 (pins 3, 2, 1)", [6094, 3073])],
  signalsIn=[{"name": "SWM, SWL, SWR sums", "from": "bass-mix-summing"}], signalsOut=[{"name": "SWM", "to": "level-control-center-swm"}, {"name": "SWL, SWR", "to": "level-control-subwoofer-lr"},
             {"name": "bass for BASS OUT TO MAIN", "to": "bass-out-to-main"}], supplies=["+15", "-15"],
  voltages=[V("IC24 pin 8", "14.1", [6110, 2530]), V("IC24 pin 4", "-14.0", [6110, 2620]), V("IC26 pin 4", "14.1", [6110, 2840]), V("IC26 pin 11", "-14.0", [6110, 3120])],
  failureModes=[FM("Subwoofer output contains mid-range (voices) or is much too weak; L and R subwoofer outputs differ", ["IC24", "IC26", "C218-C223", "C232-C237"],
       "Film capacitors rarely fail, so suspect the op-amps first; a dead second stage passes nothing, a dead first stage leaves the output stuck at a rail.",
       "Sweep 20-500 Hz into one channel set SMALL: output should be flat to about 80 Hz then fall steeply (about 24 dB per octave).", "medium")]))

G.append(R("tone-control-insert", "Tone-control send/return (CB11, CB12, CB8)", [5760, 690, 800, 500], "connector-field",
  "The BASS and TREBLE controls live on a different board. Here the main left, main right and centre signals leave "
  "this board, go through those controls, and come back. If the 19-way ribbon on CB8 or the short 11-way jumper between "
  "CB11 and CB12 is loose, all three of those channels go silent while the effect, rear and subwoofer channels still play.",
  "CB11 (11P) receives main L, main R and centre from the make-up amplifiers and returns them to the following stages; it "
  "is linked pin-for-pin by jumper cable #100 to CB12, which is hard-wired to CB8: sends TIL, TIR, TIC and returns TOL, TOR, "
  "TOC, with grounds E between them. CB8 (19P, #8, TONECON(1) sheet P-E71/J69 grid A-4) also carries +15, -15, +5D1, +5D2, -5V, AMT, G, "
  "HMT, /HPI and REC. The grey MAIN (L ch) band on the sheet runs through TIL and back through TOL.",
  keyComponents=[KC("CB11", "11P 52045", "Board side of jumper #100", [5785, 1022]), KC("CB12", "11P 52045", "Tone side of jumper #100", [5972, 1022]), KC("CB8", "19P 52045", "To TONECON(1)", [6272, 720])],
  signalsIn=[{"name": "main L, R", "from": "post-volume-amp-main"}, {"name": "centre", "from": "post-volume-amp-center-lfe"}, {"name": "TOL, TOR, TOC", "from": "CB8"}],
  signalsOut=[{"name": "TIL, TIR, TIC", "to": "CB8"}, {"name": "main L, R (after tone)", "to": "hpf-main"}, {"name": "centre (after tone)", "to": "hpf-center"}],
  failureModes=[FM("Main L, main R and centre all silent; front effect, rear and subwoofer outputs still work", ["CB8", "CB11", "CB12", "cables #8 and #100", "TONE CON board"],
       "These three channels are the only ones that leave the board for the tone controls.",
       "Compare signal at each TI send and matching TO return with tone controls flat, then check continuity through cable #100 with power removed.", "high")]))

G.append(R("audio-mute", "Main L/R and centre fold-down mute", [6100, 1360, 520, 500], "muting",
  "Two transistor switches silence the main stereo signals. Two more silence the centre sound that can be sent to the main speakers. All four get the same mute command.",
  "IC5 pin 21 (5.1 V) switches to pin 20 (5.0 V printed), then R246 1 kΩ feeds the common mute line and CB8 AMT (position 15). "
  "R262 100 kΩ and C242 1 µF/50 V tie that line to the negative rail. R279/R280 and R289/R290 (10 kΩ each) feed the four bases. "
  "Q105/Q106 shunt the separate centre fold-down branches through R277/R282 (330 Ω). Those branches originate after C231, split through R276/R283 (10 kΩ), "
  "and continue via C240/C241 and R286/R293 (4.7 kΩ) to IC5 pins 5/26. Q107/Q108 shunt the main L/R feeds through R288/R291 (91 Ω) "
  "after series R287/R292 (1.8 kΩ), ahead of C252/C253 and IC22. All four bases are annotated −13.8 V and the grounded terminals 0 V.",
  printedLabel="AUDIO MUTE",
  keyComponents=[KC("Q105", "D1915F(S/T)", "Left centre fold-down shunt", [6260, 1530]), KC("Q106", "D1915F(S/T)", "Right centre fold-down shunt", [6260, 1607]),
                 KC("Q107", "D1915F(S/T)", "Main L shunt", [6492, 1530]), KC("Q108", "D1915F(S/T)", "Main R shunt", [6492, 1607]),
                 KC("IC5", "LC78213", "AUDIO MUTE CONTROL section (pins 21, 20)", [5554, 1230]), KC("R246", "1K", "Series resistor of the mute command", [5694, 1230])],
  signalsIn=[{"name": "Main L, R", "from": "hpf-main"}, {"name": "Centre fold-down feed", "from": "center-output-amp"}, {"name": "Mute command", "from": "IC5 pins 21/20"}],
  signalsOut=[{"name": "Main L, R and the centre mix feeds", "to": "main-output-amp"}, {"name": "AMT", "to": "CB8"}],
  supplies=["5.1 V mute feed", "−15 V mute bias"],
  voltages=[V("Q105 base", "-13.8", [6180, 1550]), V("Q106 base", "-13.8", [6180, 1575]),
            V("Q107 base", "-13.8", [6410, 1550]), V("Q108 base", "-13.8", [6410, 1575]),
            V("IC5 pin 21", "5.1", [5487, 1208]), V("IC5 pin 20", "5.0", [5612, 1208])],
  failureModes=[
    FM("Both main channels silent or heavily attenuated while other channels play", ["IC5", "R246", "Q107", "Q108", "C242"],
       "A shared mute control fault can hold both main shunts on. A shorted or leaky shunt can affect one channel.",
       "Compare the audio at IC21 pins 1 and 7, the Q107/Q108 shunt nodes and IC22 pins 1 and 7. Watch the shared mute line and base voltages while toggling MUTE. Compare with the printed −13.8 V baseline and check the IC5 bus if the line stays fixed.", "high")]))

G.append(R("main-output-amp", "Main L/R output amplifiers with FRONT MIX / CENTER NONE summing", [6630, 1310, 370, 710], "preamp",
  "The last amplifier stage sends the main left and right signals to the power-amplifier board. It can add the sound meant for front effect speakers or the centre speaker to the main pair.",
  "IC22 µPC4570G2 inverting summers. Main L passes C252 and R298 (1.5 kΩ) to pin 2, with R297 (3.3 kΩ) and C260 in feedback. "
  "Main R passes C253 and R299 (1.5 kΩ) to pin 6, with R300 (3.3 kΩ) and C261 in feedback. "
  "FRONT MIX feeds from IC27 pin 1 through R296 to IC5 pin 4 and from IC27 pin 7 through R301 to IC5 pin 27 (both 3.3 kΩ). "
  "CENTER NONE injects the centre output through R286/R293 into IC5 pins 5/26. R312/R313 (100 kΩ) reference those centre branches to ground. "
  "IC5 commons 6 and 25 feed IC22 inputs 2 and 6 respectively. IC22 pins 1 and 7 feed CB1 L and R.",
  printedLabel="FRONT MIX / CENTER NONE",
  keyComponents=[KC("IC22", "µPC4570G2", "Main L output (pins 2, 3, 1)", [6845, 1458]), KC("IC22", "µPC4570G2", "Main R output (pins 6, 5, 7)", [6845, 1678]),
                 KC("IC5", "LC78213", "Mix switch, L (pins 4, 5, 6)", [6705, 1388]), KC("IC5", "LC78213", "Mix switch, R (pins 27, 26, 25)", [6705, 1748])],
  signalsIn=[{"name": "Main L/R and centre fold-down", "from": "audio-mute"}, {"name": "Front-effect mix taps", "from": "front-output-buffer"}],
  signalsOut=[{"name": "L, R", "to": "CB1"}], supplies=["+15", "-15"],
  voltages=[V("IC22 pin 8", "14.1", [6845, 1410]), V("IC22 pin 4", "-14.0", [6845, 1722])],
  failureModes=[FM("One main channel dead at the pre-out or power-amp input", ["IC22", "R298", "R299"],
       "An open summing path or failed op-amp half can lose one channel before CB1.",
       "Check 0 V DC at IC22 pins 1 and 7 and compare audio at IC21 and IC22 outputs.", "medium")]))

G.append(R("center-output-amp", "Centre output amplifier", [5850, 1960, 330, 150], "preamp",
  "The last amplifier for the centre channel before it leaves for the power amplifier.",
  "IC19 pins 6, 5, 7: inverting, input R213 2.2 kΩ with R253 1 kΩ, feedback R263 3.3 kΩ and C230 100 pF, output through C231 47 µF/16 V "
  "with R264 100 kΩ to ground, to CB1 pin C (grey CENTER band).",
  keyComponents=[KC("IC19", "µPC4570G2", "Centre output (pins 6, 5, 7)", [5927, 2033]), KC("C231", "47/16", "Output coupling", [6040, 2033])],
  signalsIn=[{"name": "centre", "from": "level-control-center-swm"}], signalsOut=[{"name": "C", "to": "CB1"}], supplies=["+15", "-15"],
  failureModes=[FM("No centre channel in any mode", ["IC19", "C231"], "Failed op-amp half or open output capacitor.", "0 V DC at IC19 pin 7 and signal on both sides of C231.", "medium")]))

G.append(R("front-output-buffer", "Front effect mix buffers (IC27)", [5875, 3380, 390, 360], "preamp",
  "These two buffers copy the front effect signals so they can be added to the main left and right channels when FRONT MIX is enabled.",
  "IC27 µPC4570G2 inverting unity-gain stages: FL pins 2, 3, 1 (C238 47 µF/16 V, R274 3.3 kΩ in, R284 3.3 kΩ feedback, C248 100 pF), FR "
  "pins 6, 5, 7 (C239, R275, R285, C249). Supplies printed 14.0 / -14.1 V. Outputs feed IC5 pins 4 and 27 via R296 and R301. "
  "The dedicated front outputs tap IC30 pins 7 and 8 upstream of IC27.",
  keyComponents=[KC("IC27", "µPC4570G2", "Front L mix tap (pins 2, 3, 1)", [6091, 3494]), KC("IC27", "µPC4570G2", "Front R mix tap (pins 6, 5, 7)", [6091, 3635])],
  signalsIn=[{"name": "FL, FR", "from": "level-control-front"}], signalsOut=[{"name": "FL/FR mix taps", "to": "main-output-amp"}], supplies=["+15", "-15"],
  voltages=[V("IC27 pin 8", "14.0", [6080, 3442]), V("IC27 pin 4", "-14.1", [6080, 3685])],
  failureModes=[FM("One front effect channel is missing only from the main speaker mix", ["IC27", "IC5", "C238", "C239"],
       "An open coupling capacitor or failed mix buffer or switch loses one mix tap.", "Trace the affected channel from the IC30 output through IC27 and IC5 with FRONT MIX enabled.", "medium")]))

G.append(R("switch-ic-control-pins", "Supply and serial-control pins of the three analog switch ICs (IC3, IC4, IC5)", [5280, 3910, 1800, 560], "digital-io",
  "The switch chips are drawn in pieces all over the sheet; this is where their power and control pins are shown, with "
  "a caption above each saying what the chip switches. All three listen to the same three control wires from the "
  "computer (data, clock, and a shared 'chip enable'). Each chip knows which messages are meant for it by its type and "
  "by one pin (S) wired either low or high.",
  "IC3 LC78211 (caption EXT/DSP/BYPASS; CEL2, S:Lo), IC4 LC78213 (captions BASS OUT TO MAIN ON/OFF, MAIN LARGE/SMALL, CENTER "
  "LARGE/SMALL, REAR LARGE/SMALL; CEL2, S:Lo), IC5 LC78213 (captions AUDIO MUTE CONTROL, FRONT MIX ON/OFF, CENTER NONE, MAIN "
  "LARGE/SMALL; CEL2, S:Hi). Pins: VDD 19 = 14.1 V, /RES 18 = 14.1 V (tied to VDD), S 17, VSS 16 = 0 V, CL 15 = 0.1 V, DI 14 = "
  "0.1 V, CE 13 = 0 V, VEE 12 = -14.0 V. CE of all three is CEL2 (IC1 pin 72 through R41); CL is SCK (pin 74 through R42), DI is SDT (pin 75 through R39). "
  "CEL1 serves IC6 and IC7 and display driver IC902 for the upper row. CEL2 also serves IC8 and IC9 and display driver IC901 for the lower row. "
  "IC5 pin 17 is marked 0 V, while the wire ties it to VDD and the caption reads S:Hi.",
  printedLabel="EXT/DSP/BYPASS ; BASS OUT TO MAIN ON/OFF, MAIN LARGE/SMALL, CENTER LARGE/SMALL, REAR LARGE/SMALL ; AUDIO MUTE CONTROL, FRONT MIX ON/OFF, CENTER NONE, MAIN LARGE/SMALL",
  keyComponents=[KC("IC3", "LC78211", "Control pins 12-19", [5484, 4305]), KC("IC4", "LC78213", "Control pins 12-19", [5960, 4302]), KC("IC5", "LC78213", "Control pins 12-19", [6700, 4302])],
  signalsIn=[{"name": "CEL2, SCK, SDT", "from": "main-cpu"}], signalsOut=[{"name": "switch states", "to": "all analog switch sections"}],
  supplies=["VDD +14.1", "VEE -14.0"],
  voltages=[V("IC5 VDD (pin 19)", "14.1", [6685, 4210]), V("IC5 VEE (pin 12)", "-14.0", [6685, 4385]), V("IC5 CE (pin 13)", "0", [6713, 4380]),
            V("IC5 DI (pin 14)", "0.1", [6735, 4390]), V("IC5 CL (pin 15)", "0.1", [6759, 4390])],
  failureModes=[
    FM("Several unrelated audio functions wrong at once: wrong source, speaker-size settings ignored, mute stuck", ["CEL2 line", "SCK / SDT bus", "R39–R44", "IC3", "IC4", "IC5"],
       "All three switch ICs and two of the volume ICs share CEL2 / SCK / SDT. A bus line held low or high by one faulty chip (or by a board plugged into CB2 / CB4 / CB5) blocks them all.",
       "Check for activity on IC5 CE, CL and DI while changing input or toggling mute. Compare the IC1 and bus sides of R41, R42 and R39, and check whether the same activity reaches CB4. For a missing lower display row, compare CEL2 with CEL1 and verify /FLR at both display drivers.", "medium"),
    FM("All switches open - no audio through any switched path", ["±15 V rails", "IC3", "IC4", "IC5"], "The LC782xx needs VDD and VEE to pass signal.", "+14.1 V on pin 19 and -14.0 V on pin 12 of each.", "medium")]))

G.append(R("output-connector-main", "Output connector to the MAIN board (CB1) and the control bus", [7230, 2230, 640, 540], "connector-field",
  "The 21-way ribbon to the power-amplifier board. Ten finished audio channels go out; relay, mute and level commands go "
  "out; and the two alarm wires from the power amplifiers (DC at an output = PRD, too much current = PRI) come back to the "
  "computer. A long bundle of labelled lines along the bottom of the sheet joins this connector to the computer area.",
  "CB1 21P (#1, MAIN(1) sheet P-E73/J71 grid A-4), top to bottom: L, R, C, SWL, SWM, SWR, FL, FR, RL, RR, E x4, MLV, PRI, /FMT, SRY, P/N, PRD, "
  "+5M. The control lines run on the bus drawn at y = 4687 to 4918 with printed labels G, HMT, REC, /HPI, MLV, PRI, /FMT, SRY, P/N, PRD, +5M "
  "(G, HMT, REC and /HPI continue up the right side to CB8).",
  keyComponents=[KC("CB1", "21P 52045", "To MAIN(1)", [7564, 2500])],
  signalsIn=[{"name": "PRD, PRI, P/N", "from": "CB1"}], signalsOut=[{"name": "L, R, C, SWL, SWM, SWR, FL, FR, RL, RR, MLV, /FMT, SRY, +5M", "to": "CB1"}],
  failureModes=[FM("Protection at power-on, or a whole group of channels dead, after the MAIN board has been removed and refitted", ["CB1", "cable #1"],
       "PRD and PRI are pulled to their normal levels only when the cable is connected at both ends.",
       "Continuity of all 21 conductors; PRD 0.4 V and PRI 0 V at IC1 pins 31 and 65 with the cable fitted.", "medium")]))

G.append(R("sub-cpu-link-connector", "Connector to the DSP board sub CPU and supply pass-through (CB6)", [2250, 4990, 520, 380], "connector-field",
  "A 12-way ribbon to the digital board. It carries the private conversation between the main computer on this board "
  "and the second computer that runs the sound processors, and passes several supply voltages along.",
  "CB6 12P (#6, DSP(1) sheet P-E68/J66 grid L-2), left to right: CLK, STM, MTS, /MRQ, /SBR, /SRQ, +15, -15, +5D1, +5D1, +5D2, -5V. The "
  "serial lines come from IC1 pins 9, 10, 11, 13, 15, 20 (470 Ω series resistors R26-R30); +5D1, +5D2 and -5V are straight "
  "connections to the pins of the same name on CB8.",
  keyComponents=[KC("CB6", "12P 52045", "To DSP(1)", [2538, 5057]), KC("R128", "(see note)", "Resistor group above CB6", [2530, 4640])],
  note="A small group of resistors sits just above CB6 (around R128); they were not read individually.",
  signalsIn=[{"name": "STM, /SRQ", "from": "CB6"}], signalsOut=[{"name": "CLK, MTS, /MRQ, /SBR", "to": "CB6"}], supplies=["+15", "-15", "+5D1", "+5D2", "-5V"],
  failureModes=[FM("No DSP programs / no digital inputs / frozen display while the analog bypass still works", ["CB6", "cable #6"],
       "Without this link the sub CPU is never released from reset or never receives commands.", "/SBR 4.8 V, activity on CLK, MTS, STM.", "medium")]))

G.append(R("waveform-figures", "Oscilloscope reference pictures (Point ⑥ and Point ⑦)", [380, 5140, 1800, 850], "other",
  "Two oscilloscope pictures printed for reference. The left one shows the computer's 8 MHz clock. The right one shows "
  "what the standby supply and the reset line do at the moment the mains plug is inserted and pulled out.",
  "Point ⑥: IC1 pin 2, 0.2 V/div, 50 ns/div. Point ⑦: CH1 IC2 IN 0.5 V/div, CH2 Q3 collector 2 V/div, 0.5 s/div. Details in waveforms[].",
  keyComponents=[]))
G.append(R("ic-reference-drawings", "IC internal block diagrams and pin-outs (right edge of sheet)", [7600, 700, 660, 4010], "other",
  "Small drawings of what is inside the main chip types used on this board and which pin is which. Use them to find "
  "the pin you need to measure.",
  "LC78211 (IC3), LC78213 (IC4, IC5), LC7535 (IC6-IC9), dual op-amp µPC4570G2 / NJM2068MD, quad op-amp µPC4574G2. Transcribed in icPinoutFigures[].",
  keyComponents=[]))
G.append(R("header-tables", "Header tables (reference-number index, interchangeable parts, market changes, symbol legends)", [3230, 190, 4950, 440], "other",
  "The tables along the top edge: which reference numbers exist on this board, which transistor types are "
  "interchangeable, the single market difference (one jumper), and the key to the resistor and capacitor symbols.",
  "Transcribed in tables[].", keyComponents=[]))

# ------------------------------------------------------------------ signal paths
SP = []
SP.append({"id": "main-left", "name": "Main left channel: connector in to connector out (main right is identical with the other halves of each IC)",
  "beginner": "The signal first meets a three-way electronic switch that picks plain analog, DSP-processed or external-decoder "
              "sound. A buffer strengthens it, the big volume knob turns it down, an amplifier brings it back up (and adds the "
              "subwoofer bass if you have no subwoofer). It then visits the tone-control board for BASS / TREBLE, passes a "
              "bass-cut filter that is only active when the main speakers are set to SMALL, passes the mute switches, and a "
              "final amplifier sends it to the power-amplifier board.",
  "steps": [
    {"region": "audio-input-connectors", "what": "Three versions arrive: analog L (CB5 pin L), DSP L (CB7 DAL), external decoder L (CB5 XL)", "refs": ["CB5", "CB7"]},
    {"region": "source-select-main-center-lfe", "what": "IC3 pins 27 / 28 / 29 -> 26 choose EXT / DSP / BYPASS", "refs": ["IC3", "C112", "C118"]},
    {"region": "input-buffer-main", "what": "Voltage follower IC11 (pins 3 -> 1)", "refs": ["IC11", "C123"]},
    {"region": "master-volume", "what": "VR101 track L", "refs": ["VR101"]},
    {"region": "post-volume-amp-main", "what": "IC14 (pins 5 -> 7), +16.5 dB; bass injected here when BASS OUT = MAIN", "refs": ["IC14", "IC4", "IC18"]},
    {"region": "tone-control-insert", "what": "Out on TIL, through the tone board, back on TOL", "refs": ["CB11", "CB12", "CB8"]},
    {"region": "hpf-main", "what": "LARGE/SMALL high-pass / buffer IC21 (pins 3 -> 1)", "refs": ["IC21", "IC4", "IC5"]},
    {"region": "audio-mute", "what": "Main L shunt Q107 via R288, then C252/R298 into IC22", "refs": ["Q107", "R288", "C252", "R298"]},
    {"region": "main-output-amp", "what": "IC22 (pins 2 -> 1), optional front-effect / centre mix-in", "refs": ["IC22", "IC5"]},
    {"region": "output-connector-main", "what": "CB1 pin L to the MAIN board", "refs": ["CB1"]}],
  "kind": "derived", "confidence": "medium", "basis": "Grey MAIN (L ch) path band and connector, filter, shunt and summing-node traces",
  "src": S([2100, 690, 5500, 1700])})
SP.append({"id": "center", "name": "Centre channel",
  "beginner": "Centre has two sources (DSP or external decoder), then follows the same pattern as the main channels: buffer, "
              "volume knob, make-up amplifier, tone controls, bass-cut filter for a SMALL centre speaker, electronic level trim and an output amplifier. A separate branch feeds the bass mix.",
  "steps": [
    {"region": "source-select-main-center-lfe", "what": "IC3 pins 24 / 25 -> 23 choose EXT (XC) or DSP (C)", "refs": ["IC3", "C114"]},
    {"region": "input-buffer-center-lfe", "what": "Follower IC12 (pins 3 -> 1)", "refs": ["IC12"]},
    {"region": "master-volume", "what": "VR101 track C", "refs": ["VR101"]},
    {"region": "post-volume-amp-center-lfe", "what": "IC15 (pins 3 -> 1), +16.5 dB", "refs": ["IC15"]},
    {"region": "tone-control-insert", "what": "From C134 to CB11/CB12 and CB8 TIC; returns on TOC and continues to C159", "refs": ["CB11", "CB12", "CB8", "C134", "C159"]},
    {"region": "hpf-center", "what": "LARGE/SMALL high-pass IC19 (pins 3 -> 1) selected by IC4 pins 7 / 8 -> 9", "refs": ["IC19", "IC4"]},
    {"region": "level-control-center-swm", "what": "IC28 buffer -> IC6 LC7535 (centre half) -> IC28 buffer", "refs": ["IC28", "IC6"]},
    {"region": "center-output-amp", "what": "IC19 (pins 6 -> 7), C231", "refs": ["IC19", "C231"]},
    {"region": "output-connector-main", "what": "CB1 pin C", "refs": ["CB1"]}],
  "kind": "derived", "confidence": "high", "basis": "Traced centre from C134 through TIC/TOC and C159 to IC19, IC6 and the final output stage",
  "src": S([2100, 1960, 5500, 900])})
SP.append({"id": "front-effect-left", "name": "Front effect left channel (right is identical)",
  "beginner": "The front effect channels exist only as outputs of the digital sound processor, so there is no source switch: "
              "straight to the volume knob, a high-gain make-up amplifier, the electronic level trim and then to MAIN. A separate buffer feeds the optional front mix.",
  "steps": [
    {"region": "audio-input-connectors", "what": "CB7 pin FL", "refs": ["CB7"]},
    {"region": "master-volume", "what": "VR101 track FL (fed directly, no buffer)", "refs": ["VR101"]},
    {"region": "post-volume-amp-front", "what": "IC16 (pins 5 -> 7), +31.5 dB", "refs": ["IC16", "C141"]},
    {"region": "level-control-front", "what": "IC30 buffer -> IC8 LC7535 -> IC30 buffer", "refs": ["IC30", "IC8"]},
    {"region": "output-connector-main", "what": "IC30 pin 7 feeds CB1 FL directly", "refs": ["IC30", "CB1"]},
    {"region": "front-output-buffer", "what": "Separate FL tap via C238 and IC27 pin 1 to IC5 pin 4 for FRONT MIX", "refs": ["IC27", "IC5"]}],
  "kind": "derived", "confidence": "medium", "basis": "grey FRONT (L ch) path band and stage positions", "src": S([2100, 2800, 5500, 1000])})
SP.append({"id": "rear-left", "name": "Rear left channel (right is identical)",
  "beginner": "Rear has two sources (DSP or the external decoder's surround input), then buffer, volume knob, high-gain "
              "make-up amplifier, bass-cut filter for SMALL rear speakers, and the electronic level trim.",
  "steps": [
    {"region": "source-select-rear", "what": "IC3 pins 21 (XSL via C116) / 22 (RL from CB7) -> 20", "refs": ["IC3", "C116"]},
    {"region": "input-buffer-rear", "what": "Follower IC13 (pins 5 -> 7)", "refs": ["IC13"]},
    {"region": "master-volume", "what": "VR101 track RL", "refs": ["VR101"]},
    {"region": "post-volume-amp-rear", "what": "IC17 (pins 5 -> 7), +31.5 dB", "refs": ["IC17"]},
    {"region": "hpf-rear", "what": "LARGE/SMALL high-pass IC20 (pins 5 -> 7), IC4 pins 4 / 5 -> 6", "refs": ["IC20", "IC4"]},
    {"region": "level-control-rear", "what": "IC31 buffer -> IC9 LC7535 -> IC31 buffer", "refs": ["IC31", "IC9"]},
    {"region": "output-connector-main", "what": "CB1 pin RL", "refs": ["CB1"]}],
  "kind": "derived", "confidence": "medium", "basis": "grey REAR (L ch) path band and stage positions", "src": S([2100, 3500, 5500, 900])})
SP.append({"id": "subwoofer-bass-mix", "name": "LFE and bass management to the subwoofer outputs",
  "beginner": "The LFE (effects bass) channel goes through the source switch, buffer, volume knob and a make-up amplifier "
              "like the others. Then it is joined by a share of the bass from every channel whose speakers are set to "
              "SMALL. The sum is filtered so only deep bass remains, trimmed by an electronic level control and sent to "
              "the three subwoofer outputs (mono, left, right). If BASS OUT is set to MAIN the same bass is added into the "
              "main channels instead.",
  "steps": [
    {"region": "source-select-main-center-lfe", "what": "IC3 pins 6 (LFE from CB7) / 7 (XSW through the -10 dB pad) -> 8", "refs": ["IC3", "C115", "R140", "R139"]},
    {"region": "input-buffer-center-lfe", "what": "Follower IC12 (pins 5 -> 7)", "refs": ["IC12"]},
    {"region": "master-volume", "what": "VR101 track LFE", "refs": ["VR101"]},
    {"region": "post-volume-amp-center-lfe", "what": "IC15 (pins 5 -> 7), +26.5 dB", "refs": ["IC15"]},
    {"region": "bass-mix-resistor-network", "what": "Summed with L, R, C, RL, RR through 33 kΩ / 56 kΩ / 180 kΩ resistors", "refs": ["R196-R212"]},
    {"region": "bass-mix-summing", "what": "Inverting summers IC23 (SWM), IC25 (SWL, SWR)", "refs": ["IC23", "IC25"]},
    {"region": "bass-mix-lpf", "what": "Two cascaded 2nd-order low-pass stages per output", "refs": ["IC24", "IC26"]},
    {"region": "level-control-center-swm", "what": "SWM: IC28 -> IC6 (SWM half) -> IC28 +6 dB", "refs": ["IC28", "IC6"]},
    {"region": "level-control-subwoofer-lr", "what": "SWL / SWR: IC29 -> IC7 -> IC29 +6 dB", "refs": ["IC29", "IC7"]},
    {"region": "bass-out-to-main", "what": "Alternative: IC18 -> R190 / R192 -> IC14 when BASS OUT = MAIN", "refs": ["IC18", "IC4"]},
    {"region": "output-connector-main", "what": "CB1 pins SWL, SWM, SWR", "refs": ["CB1"]}],
  "kind": "derived", "confidence": "low", "basis": "captions BASS MIX L.P.F., BASS OUT TO MAIN, +26.5dB, +6dB and stage positions; the summing network was not traced resistor by resistor",
  "src": S([2100, 2300, 5500, 900])})
SP.append({"id": "protection-supervision", "name": "How a fault elsewhere reaches the main CPU (protection sense lines)",
  "beginner": "Four wires tell the computer that something is wrong. Each has a normal resting voltage printed on the sheet. "
              "If the amplifier keeps shutting down, measure these four at the computer chip first; the one that is not at "
              "its normal value points to the board where the real fault is.",
  "steps": [
    {"region": "control-connectors-left", "what": "PRV: 'a supply voltage is wrong' - CB4 pin PRV1 (DSP board) and CB3 pin PRV2 (TONE CON board), joined on this board", "refs": ["CB4", "CB3"]},
    {"region": "cpu-analog-inputs", "what": "PRV -> C6, D3 clamp -> IC1 pin 30, normal 0.5 V", "refs": ["D3", "C6", "IC1"]},
    {"region": "output-connector-main", "what": "PRD: 'DC at a power-amplifier output' - CB1 pin PRD (MAIN board)", "refs": ["CB1"]},
    {"region": "cpu-analog-inputs", "what": "PRD -> R10 pull-up -> IC1 pin 31, normal 0.4 V", "refs": ["R10", "IC1"]},
    {"region": "output-connector-main", "what": "PRI: 'excess current in a power amplifier' - CB1 pin PRI (MAIN board)", "refs": ["CB1"]},
    {"region": "cpu-protection-digital-inputs", "what": "PRI -> R49, D11 clamp -> IC1 pin 65, normal 0 V", "refs": ["R49", "D11", "IC1"]},
    {"region": "control-connectors-left", "what": "THM: heat-sink temperature - CB13 pin TH4 (thermistor lead #61)", "refs": ["CB13"]},
    {"region": "cpu-analog-inputs", "what": "TH4 through R1 to IC1 pin 34, with C11/C3 shunts and D4/R14 clamp. About 1.3 V printed. DIAG THM falls with heat.", "refs": ["R1", "D4", "R14", "IC1"]},
    {"region": "power-down-detect", "what": "PDT: 'mains is disappearing' - +MB from CB9 -> Q1 / D2 -> IC1 pin 18, normal 4.7 V", "refs": ["Q1", "D2", "IC1"]},
    {"region": "main-cpu", "what": "Reaction: IC1 drops SRY (pin 68, speaker relays), asserts /FMT (pin 66) and releases PRY (pin 69, power relay)", "refs": ["IC1"]}],
  "kind": "derived", "confidence": "high", "basis": "IC DATA table (pdfPages 25-26) + wire tracing on this sheet; the reaction sequence is general practice for this type of circuit, not printed here",
  "src": S([150, 1880, 2000, 3000])})
SP.append({"id": "standby-power-and-reset", "name": "Standby power, back-up and reset of the main CPU",
  "beginner": "The always-on 11 V from the standby supply becomes 5 V for the computer; a memory capacitor keeps the "
              "computer's memory alive when unplugged; a detector warns it when mains disappears; and a reset pulse starts "
              "it cleanly when mains returns.",
  "steps": [
    {"region": "control-connectors-left", "what": "+MB 11.3 V arrives on CB9", "refs": ["CB9"]},
    {"region": "standby-5v-regulator-and-backup", "what": "IC2 -> 5.5 V -> D9 -> +5BU 4.8 V (C21 back-up) and D10 -> +5M 4.9 V", "refs": ["IC2", "D8", "D9", "D10", "C21"]},
    {"region": "power-down-detect", "what": "Q1 / D2 watch +MB and give PDT", "refs": ["Q1", "D2", "D1"]},
    {"region": "reset", "what": "C10 / Q3 give the /RES pulse at mains-on", "refs": ["C10", "Q3"]},
    {"region": "main-cpu", "what": "IC1 runs from +5BU with the 8 MHz clock XL1; on a POWER command it drives PRY to CB9", "refs": ["IC1", "XL1"]}],
  "kind": "derived", "confidence": "high", "basis": "wire tracing and printed voltages", "src": S([340, 3300, 1400, 1600])})

# ------------------------------------------------------------------ cross-sheet
XS = [
 {"signal": "L, R, C, SWL, SWM, SWR, FL, FR, RL, RR (line-level outputs)", "leavesVia": "CB1", "goesTo": "MAIN(1), sheet P-E73/J71, grid A-4"},
 {"signal": "MLV, /FMT, SRY (commands) ; PRI, PRD, P/N (sense, inbound) ; +5M", "leavesVia": "CB1", "goesTo": "MAIN(1), sheet P-E73/J71, grid A-4"},
 {"signal": "VSY (inbound), E/I, CES, SCK, SDT, CEL1", "leavesVia": "CB2", "goesTo": "VIDEO(1), sheet P-E72/J70, grid F-6"},
 {"signal": "VDN, VUP (out) ; VDO, VUO, PRV2, IPA, IPB, +5V, +10 (in)", "leavesVia": "CB3", "goesTo": "TONECON(4), sheet P-E71/J69, grid I-6"},
 {"signal": "CEL1, SCK, CEL2, SDT, /FLR, FAN, +5M (out) ; PSW, REM, PRV1, KEY (in) ; +FL", "leavesVia": "CB4", "goesTo": "DSP(3), sheet P-E70/J68, grid I-5"},
 {"signal": "CET, SCK, SDT (out) ; L, R, XL, XR, XC, XSW, XSL, XSR (in) ; +15, -15", "leavesVia": "CB5", "goesTo": "DSP(5), sheet P-E66/J64, grid G-3"},
 {"signal": "CLK, MTS, /MRQ, /SBR (out) ; STM, /SRQ (in) ; +15, -15, +5D1, +5D2, -5V", "leavesVia": "CB6", "goesTo": "DSP(1), sheet P-E68/J66, grid L-2"},
 {"signal": "ADL, ADR (out) ; DAL, DAR, C, LFE, FL, FR, RL, RR (in)", "leavesVia": "CB7", "goesTo": "DSP(1), sheet P-E68/J66, grid L-4"},
 {"signal": "TIL, TIR, TIC, AMT, HMT (out) ; TOL, TOR, TOC, /HPI, REC (in) ; +15, -15, +5D1, +5D2, -5V, G", "leavesVia": "CB8", "goesTo": "TONECON(1), sheet P-E71/J69, grid A-4"},
 {"signal": "PRY (out) ; +MB, MG (in)", "leavesVia": "CB9", "goesTo": "VIDEO (6), P-E72/J70 grid K-6, cable #11 (standby supply and power relay)"},
 {"signal": "TH1, TH4", "leavesVia": "CB13", "goesTo": "VIDEO (9), P-E72/J70 grid L-8, cable #61 (heat-sink sensing lead)"}]
for x in XS:
    x["src"] = S(); x["note"] = x.get("note", "Direction (in/out) is my reading of the circuit, not printed.")
json.dump({"regions": G, "signalPaths": SP, "crossSheet": XS}, open(os.path.join(os.path.dirname(__file__), 'T12-part-d.json'), 'w'), ensure_ascii=False, indent=1)
print('part D ok', len(G), 'regions', len(SP), 'paths', len(XS), 'cross')
