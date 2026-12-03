# Builder for data/research/unit.json (task T22a). Run: python3 -I work/tmp/T22a-build.py
# Every quote below was copied from a page saved under work/tmp/T22a-pages/ (fetched 2026-12-03 by this
# task or by the earlier T22a agent the same day). Page file names are given in `_localCopy` for audit.
import json, os

ACC = "2026-12-03"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def src(url, title, site, typ, date, quote, lang="en", local=None, via=None, note=None):
    s = {"url": url, "title": title, "site": site, "type": typ, "date": date, "quote": quote,
         "language": lang, "accessed": ACC}
    if via: s["accessedVia"] = via
    if note: s["note"] = note
    if local: s["_localCopy"] = "work/tmp/T22a-pages/" + local
    return s

# ---------------------------------------------------------------- sources used more than once
OM_URL = "https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf"
OM_T = "Yamaha DSP-A1 Natural Sound AV Amplifier: Owner's Manual (English, U.S.A./Canada)"
SR01 = "https://worldradiohistory.com/Archive-HiFI-Stereo/90s/Stereo-Review-1998-01.pdf"
SR06 = "https://worldradiohistory.com/Archive-HiFI-Stereo/90s/Stereo-Review-1998-06.pdf"
SV = "https://www.soundandvision.com/content/throwback-thursday-iconic-yamaha-dsp-a1"
SV_WB = "http://web.archive.org/web/20250809030355/https://www.soundandvision.com/content/throwback-thursday-iconic-yamaha-dsp-a1"
SEC = "http://www.hometheaterhifi.com/volume_5_3/yamahadspa1processor.html"
HUB = "https://hub.yamaha.com/audio/a-history/cult-classics-part-3-vintage-yamaha-gear-of-the-1990s"
ADB = "https://audio-database.com/YAMAHA/amp/dsp-a1.html"
HW = "https://hifi-wiki.com/index.php/Yamaha_DSP-A_1"
AMEBLO = "https://ameblo.jp/narthex-1037/entry-11633826761.html"
AVF192 = "https://www.avforums.com/threads/yamaha-dsp-a1-my-display-has-gone-out.192170/"
AVF1058 = "https://www.avforums.com/threads/yamaha-dsp-a1-display-fix.1058423/"
AVF1503 = "https://www.avforums.com/threads/solved-yamaha-dsp-a1-surround-speaker-fault.1503899/"
AVF1503P2 = AVF1503 + "page-2"
AVF2224 = "https://www.avforums.com/threads/yamaha-dsp-a1-channels-failing.2224204/"
AVF980 = "https://www.avforums.com/threads/yamaha-dsp-a1-centre-channel-issues.980520/"
AVF980P2 = AVF980 + "page-2"
AVF273 = "https://www.avforums.com/threads/yamaha-dsp-a1-can-it-be-repaired.273284/"
AVS3060 = "https://www.avsforum.com/threads/yamaha-dsp-a1-home-cinema-amp-losing-channels.3060344/"
AVS3060_WB = "http://web.archive.org/web/20210907091317/https://www.avsforum.com/threads/yamaha-dsp-a1-home-cinema-amp-losing-channels.3060344/"
AVS3178 = "https://www.avsforum.com/threads/yamaha-dsp-a1-replacement.3178418/"
AVS3178_WB = "http://web.archive.org/web/20210908150108/https://www.avsforum.com/threads/yamaha-dsp-a1-replacement.3178418/"
AVS476 = "https://www.avsforum.com/threads/yamaha-dsp-a1-shutting-off-during-peak-loads.476344/"
AVS476_WB = "http://web.archive.org/web/20210905180415/https://www.avsforum.com/threads/yamaha-dsp-a1-shutting-off-during-peak-loads.476344/"
PCMC = "http://www.pcmediacenter.com.au/forum/topic/32804-what-to-do-with-a-dead-yamaha-dsp-a1/"
PCMC_WB = "http://web.archive.org/web/20120828104923/http://www.pcmediacenter.com.au:80/forum/topic/32804-what-to-do-with-a-dead-yamaha-dsp-a1"
EW91298 = "http://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_HiFi/rec_yamaha_dsp_a1-t91298f22_bs0.html"
EW91298_WB = "http://web.archive.org/web/20170629014030/http://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_HiFi/rec_yamaha_dsp_a1-t91298f22_bs0.html"
EW65899 = "http://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_HiFi/verst_yamaha_dsp_a1-t65899f22_bs0.html"
EW65899_WB = "http://web.archive.org/web/20130925064325/http://forum.electronicwerkstatt.de/phpBB/Ersatzteile_Reparatur_HiFi/verst_yamaha_dsp_a1-t65899f22_bs0.html"
ET72397 = "https://elektrotanya.com/node/72397"
SN = "https://www.stereonet.com/forums/topic/597627-yamaha-dsp-a1-totl-receiver-amplifier/"
HTG = "https://www.htguide.com/forum/primetime-a-v/av-chalet-and-home-theater-hangout/4723-yamaha-dsp-a1-problem"
DIY241 = "https://www.diyaudio.com/community/threads/bias-adjustment-yamaha-dsp-a1.241022/"
DIY241_WB = "http://web.archive.org/web/20171117104959/http://www.diyaudio.com:80/forums/solid-state/241022-bias-adjustment-yamaha-dsp-a1.html"
DIY348 = "https://www.diyaudio.com/community/threads/yamaha-dsp-a1-transformer-specs.348818/"
DIY348_WB = "http://web.archive.org/web/20250519085649/https://www.diyaudio.com/community/threads/yamaha-dsp-a1-transformer-specs.348818/"
CR = "https://www.commentreparer.com/37389/Ampli-Tuner/Pas-de-son-sur-la-gauche-sur-Ampli-Yamaha-Dsp-A1"
FIX = "https://fixpart.co.uk/amplifier-spare-parts/yamaha/dsp-a1"
SGER = "https://sgerasimuk.blogspot.com/2014/02/yamaha-dsp-a1.html"
BUG = "https://www.youtube.com/watch?v=i4gIRO4OwXs"
NIGEL = "https://www.youtube.com/watch?v=eiJRmpfKxBM"

om = lambda q, note=None: src(OM_URL, OM_T, "usa.yamaha.com", "manufacturer", "1997/1998 (print)", q, local="om/om.txt", note=note)

def corr(text, *evidence):
    """astra-C correction block: our own text (kind 'derived' from the cited manual evidence) + the evidence it rests on."""
    return {"text": text, "kind": "derived", "confidence": "high", "evidence": list(evidence)}

def mev(pdf, manual, bbox, what):
    return {"pdfPage": pdf, "manualPage": manual, "bbox": bbox, "what": what, "kind": "manual"}

P10 = mev(10, 8, [265, 590, 1870, 570], "IDLING CURRENT ADJUSTMENT table: the seven trimmers VR301-VR305 (MAIN P.C.B.) and VR301/VR302 (VIDEO P.C.B.) are adjusted while measuring 2.5 mV~6 mV across emitter resistors, at the centre and one end (or both ends) of each R. The manual's only trimmer procedure; it has no DC-offset trim.")

facts = []
def fact(**k):
    facts.append(k)

# =============================================================== BACKGROUND
fact(id="launch-japan-1997", topic="background",
     claim="The DSP-A1 was released in Japan in 1997 at a list price of ¥280,000.",
     detail="audio-database.com (a Japanese catalogue archive) gives '¥ 280,000 (released in 1997)'. A Japanese owner's repair blog independently says it went on sale in 1997 and that production ended in 1999.",
     appliesTo={"model": "DSP-A1", "markets": ["Japan"]},
     sources=[src(ADB, "YAMAHA DSP-A1: Audio Database", "audio-database.com", "wiki", "n.d.", "¥ 280,000 (released in 1997)", local="adb.txt"),
              src(AMEBLO, "A1の不調 (NARTHEXの日々)", "ameblo.jp", "blog", "2013", "１９９７年発売で１９９９年には生産を終了しているので", lang="ja", local="ameblo.txt")],
     corroboration="multiple-independent", confidence="medium",
     caveat="The 1999 end-of-production date comes only from the blog; hifi-wiki.com (German) gives years of manufacture 1998–2001, probably reflecting the European market. No Yamaha press release was found.")

fact(id="us-launch-spring-1998", topic="background",
     claim="In the USA the DSP-A1 was announced for spring 1998 as the replacement for the DSP-A3090 flagship, at a quoted $2,800.",
     detail="Stereo Review's January 1998 news bulletin: Yamaha 'will roll out a new flagship home-theater processor/amp this spring to replace the DSP-A3090', with Dolby Digital and DTS 5.1 decoding and 39 sound-field modes.",
     appliesTo={"model": "DSP-A1", "markets": ["USA"], "related": ["DSP-A3090"]},
     sources=[src(SR01, "Stereo Review, January 1998 (bulletin page)", "worldradiohistory.com", "review", "1998-01",
                  "Yamaha will roll out a new flagship home-theater processor/amp this spring to replace the DSP-A3090.",
                  local="sr/sr1998-01.txt", note="Scanned three-column magazine page; quote read across OCR line breaks (OCR prints 'home -theater' and splits 'DSP-/A3090').")],
     corroboration="single-source", confidence="high",
     caveat="Pre-launch price; the June 1998 test report lists $2,599 (black) and $2,799 (gold).")

fact(id="us-price-finishes", topic="background",
     claim="U.S. list price at review time was $2,599 in black and $2,799 in gold with wood side panels.",
     detail="Stereo Review test report, June 1998 (David Ranada), specification box: price, dimensions 17-1/8 × 7-1/2 × 18-3/4 in, weight 55 pounds. Sound & Vision's 2015 retrospective repeats the $2,599 figure; the Secrets of Home Theater review (1998) values it at '$2,600'.",
     appliesTo={"model": "DSP-A1", "markets": ["USA"]},
     sources=[src(SR06, "Stereo Review, June 1998, Test report: Yamaha DSP-A1 Dolby Digital/DTS Amplifier", "worldradiohistory.com", "review", "1998-06",
                  "PRICE $2,599 in black finish; $2,799 in gold with wood side panels", local="sr/sr.txt"),
              src(SEC, "Yamaha DSP-A1 Processor/Amplifier (Secrets of Home Theater & High Fidelity, Vol. 5 No. 3)", "hometheaterhifi.com", "review", "1998",
                  "this unit would still be worth the $2,600 just for the processing power", local="secrets.txt")],
     corroboration="multiple-independent", confidence="high")

fact(id="finishes", topic="background",
     claim="The DSP-A1 was made in more than one finish (black, and gold/champagne with wood sides); Yamaha's own history page says black, silver and gold.",
     detail="Yamaha's 'Cult Classics' article: 'Available in black, silver and gold finishes'. The U.S. test report lists only black and gold-with-wood. The service manual's knob part numbers come in three finish codes (GD, BL, TI), which is consistent with three finishes; 'TI' (probably titanium = silver) is our interpretation, not printed as such.",
     appliesTo={"model": "DSP-A1", "parts": ["V0046400 knob GD", "VZ622600 knob BL", "VZ622700 knob TI"]},
     sources=[src(HUB, "Cult Classics, Part 3: Vintage Yamaha Gear of the 1990s", "hub.yamaha.com", "manufacturer", "n.d.", "Available in black, silver and gold finishes", local="yhub.txt"),
              src(SR06, "Stereo Review, June 1998: Test report", "worldradiohistory.com", "review", "1998-06", "$2,799 in gold with wood side panels", local="sr/sr.txt")],
     corroboration="manufacturer", confidence="medium",
     caveat="Which finishes were sold in which market is not documented in any source found. Owners describe 'champagne gold' units with 'rosewood' sides.")

fact(id="rated-power", topic="background",
     claim="Rated output is 110 W per channel (8 Ω, 20 Hz–20 kHz) on the five main channels and 35 W per channel on the two front-effect channels.",
     detail="Yamaha marketing copy (reposted on a blog) and the Secrets review both give 110 W × 5 + 35 W × 2. Stereo Review measured 116 W per channel with all five channels driven at once.",
     appliesTo={"model": "DSP-A1"},
     sources=[src(SGER, "Infrequent Sound: Yamaha DSP-A1 (repost of Yamaha product copy)", "sgerasimuk.blogspot.com", "blog", "2014-02",
                  "The amp delivers 110 watts each to the main five channels and 35 watts each to the front effects speakers.", local="sger.txt"),
              src(SEC, "Yamaha DSP-A1 Processor/Amplifier (Secrets)", "hometheaterhifi.com", "review", "1998",
                  "It's rated at 110 watts rms per channel into 8 Ohms for the front left/center/right and rear left/right", local="secrets.txt"),
              src(SV, "Throwback Thursday: The Iconic Yamaha DSP-A1", "soundandvision.com", "review", "2015",
                  "At a measured 116 watts per channel with all five channels driven simultaneously", via=SV_WB, local="sv114455.txt")],
     corroboration="multiple-independent", confidence="high",
     caveat="Check against the service manual's own specification page (data/manual/specs.json).")

fact(id="feature-set", topic="background",
     claim="Headline features: 7 amplified channels (incl. 2 front-effect), Dolby Digital, DTS and Pro Logic decoding, an AC-3 RF input for LaserDisc, a phono stage, and 39 DSP/Cinema DSP sound-field programs (42 programs counting the decoders).",
     detail="Stereo Review's launch note says 39 sound-field modes; Yamaha copy says '42 possible programs including Dolby Digital, DTS, Dolby Pro Logic' and '39 DSP/CINEMA DSP PROGRAMS'. Yamaha's history page mentions the built-in AC-3 RF decoder and phono preamp. The copy names Yamaha's YSS-249 ASIC for Dolby Digital/Pro Logic decoding and YSS-245 for Tri-Field processing.",
     appliesTo={"model": "DSP-A1", "boards": ["DSP"], "refs": ["IC5 (DSP board, YSS249-F)"]},
     sources=[src(SGER, "Infrequent Sound: Yamaha DSP-A1 (repost of Yamaha product copy)", "sgerasimuk.blogspot.com", "blog", "2014-02",
                  "The processor provides 42 possible programs including Dolby Digital, DTS, Dolby Pro Logic", local="sger.txt"),
              src(HUB, "Cult Classics, Part 3", "hub.yamaha.com", "manufacturer", "n.d.", "even a built-in AC-3 RF decoder for Dolby Digital-encoded LaserDiscs", local="yhub.txt"),
              src(SR01, "Stereo Review, January 1998", "worldradiohistory.com", "review", "1998-01", "boasts 39 sound-field modes", local="sr/sr1998-01.txt", note="OCR prints 'sound -field'.")],
     corroboration="multiple-independent", confidence="high",
     caveat="Digital-input counts differ between sources: Yamaha copy and the owner's manual say 5 optical + 3 coaxial; the Secrets review says six Toslink and three RCA. Trust the owner's manual. The parts list (DSP board) has YSS249-F as IC5 but no YSS-245 was found in our parts extraction, unresolved.")

fact(id="weight-power-draw", topic="background",
     claim="The owner's manual gives 23.0 kg (50.6 lb) for U.S./European/UK/Australian units (25 kg for China/General models with side panels) and 500 W power consumption.",
     detail="Stereo Review printed 55 pounds, which matches the 25 kg figure rather than 23 kg.",
     appliesTo={"model": "DSP-A1"},
     sources=[om("23.0 kg (50.6 lbs.)"),
              src(SR06, "Stereo Review, June 1998", "worldradiohistory.com", "review", "1998-06", "WEIGHT 55 pounds", local="sr/sr.txt")],
     corroboration="manufacturer", confidence="high",
     caveat="Practical point for repairers: it is a heavy, two-person lift; several owners mention the weight when deciding whether to open it.")

fact(id="successors-siblings", topic="background",
     claim="Owners and German catalogue data place the DSP-AX1 (c. 2000–2002) as the DSP-A1's successor and the DSP-A2 (c. 1998–2000) as its smaller sibling.",
     detail="hifi-wiki.com lists DSP-A1 1998–2001 (≈3,998 DM), DSP-A2 1998–2000 (≈2,500 DM), DSP-AX1 2000–2002 (≈5,600 DM). An AVForums owner calls the AX1 'essentially the same amp as your A1 with a few extra bells and whistles'.",
     appliesTo={"model": "DSP-A1", "related": ["DSP-A2", "DSP-AX1", "RX-V1", "DSP-A3090"]},
     sources=[src(HW, "Yamaha DSP-A 1: HiFi-Wiki", "hifi-wiki.com", "wiki", "n.d.", "Years of manufacture: 1998 - 2001", local="hifiwiki.txt"),
              src("https://hifi-wiki.com/index.php/Yamaha_DSP-AX_1", "Yamaha DSP-AX 1: HiFi-Wiki", "hifi-wiki.com", "wiki", "n.d.", "Years of manufacture: 2000 - 2002", local="hifiwiki_ax1.txt"),
              src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009-04",
                  "this is essentially the same amp as your A1 with a few extra bells and whistles", local="avf980520.txt")],
     corroboration="multiple-independent", confidence="medium",
     caveat="'Essentially the same' is an owner's opinion. The repair-relevant difference that IS documented: the DSP-A1 uses external jumper bars between PRE OUT and MAIN IN, while the DSP-AX1/RX-V1 use switched RCA jacks (see fault report 'ax1-rxv1-switched-preout-jacks'). Do not apply AX1/RX-V1 circuit fixes to the A1 without checking the A1 schematic.")

fact(id="reviews-era", topic="background",
     claim="Contemporary reviews were very positive: Stereo Review named it one of the best products of 1998.",
     detail="Sound & Vision (successor of Stereo Review) quotes the December 1998 'best products' citation by David Ranada; the Secrets review calls it 'a masterpiece'.",
     appliesTo={"model": "DSP-A1"},
     sources=[src(SV, "Throwback Thursday: The Iconic Yamaha DSP-A1", "soundandvision.com", "review", "2015",
                  "named one of the year's best products in the December 1998 issue of Stereo Review", via=SV_WB, local="sv114455.txt"),
              src(SEC, "Yamaha DSP-A1 Processor/Amplifier (Secrets)", "hometheaterhifi.com", "review", "1998", "The fact is, the DSP-A1 is a masterpiece.", local="secrets.txt")],
     corroboration="multiple-independent", confidence="high")

# =============================================================== OWNER
fact(id="owner-impedance-switch", topic="owner",
     claim="Never move the rear IMPEDANCE SELECTOR switch with the power on, and make sure it sits fully at one end, if it is left in between, the unit may refuse to turn on or drop to standby soon after power-on.",
     detail="Owner's manual warning plus troubleshooting entry: 'The unit fails to turn on … or turns into the standby mode suddenly soon after the power is turned on' → cause 'The IMPEDANCE SELECTOR switch on the rear panel is not set to either end closely'. Left position: main/centre/rear speakers 4 Ω or more, front effect 6 Ω or more; right position: 8 Ω or more.",
     appliesTo={"model": "DSP-A1", "symptoms": ["won't turn on", "shuts off after power-on"]},
     sources=[om("Do not change the IMPEDANCE SELECTOR switch setting while the power to this unit is on, otherwise this unit may be damaged."),
              om("The IMPEDANCE SELECTOR switch on the rear panel is not set to either end closely.")],
     corroboration="manufacturer", confidence="high",
     caveat="Check this first on any 'switches itself off' unit before opening it; it is the cheapest possible cause.")

fact(id="owner-protection-reset", topic="owner",
     claim="Yamaha's own advice when the sound suddenly cuts out is that the protection circuit has tripped (e.g. a short circuit); switch to standby and back on to reset it.",
     detail="Owner's manual troubleshooting table. A separate entry says that if the unit misbehaves after lightning, static or low mains voltage, unplug it for about one minute so the internal microcomputer restarts.",
     appliesTo={"model": "DSP-A1", "symptoms": ["protection", "sound cuts out", "microcomputer frozen"]},
     sources=[om("The protection circuit has been activated because of short circuit etc."),
              om("Unplug the AC power cord from the wall AC outlet, and then plug in again after about one minute.")],
     corroboration="manufacturer", confidence="high")

fact(id="owner-memory-retention", topic="owner",
     claim="By design the DSP-A1 keeps its settings only about one week unplugged (speaker levels) and about two weeks (custom sound fields); losing settings overnight is therefore a fault, not normal.",
     detail="Owner's manual: speaker output levels return to factory settings 'if the power cord is kept disconnected for more than one week'; custom sound fields 'remain in the DSP's memory for about two weeks'. Repairers trace overnight memory loss to the failed back-up capacitor (see fault report 'memory-cap-leak-control-faults' and video-bughunter.json 'lost-settings-backup-capacitor').",
     appliesTo={"model": "DSP-A1", "boards": ["FUNCTION"], "refs": ["C21"], "symptoms": ["memory loss"]},
     sources=[om("if the power cord is kept disconnected for more than one week, these values will be automatically changed back to the original factory settings."),
              om("your custom sound fields will remain in the DSP's memory for about two weeks.")],
     corroboration="manufacturer", confidence="high")

fact(id="owner-jumper-bars", topic="owner",
     claim="On the DSP-A1 the MAIN L/R and CENTER channels reach their power amplifiers through removable jumper bars on the rear panel (PRE OUT → MAIN IN, the 'COUPLER' terminals); if a bar is missing or makes poor contact, that channel goes silent or weak.",
     detail="Owner's manual: the 'MAIN CH PRE OUT/MAIN IN terminals must be connected with jumper bars' unless an external power amplifier is used. Owners on AVForums explain the same and report that cleaning/reseating the bars or replacing them with short RCA leads cured (or reduced) weak or dropping channels.",
     appliesTo={"model": "DSP-A1", "symptoms": ["no sound on one channel", "channel weak", "channel drops out"]},
     sources=[om("terminals must be connected with jumper bars when the", note="Sentence continues on the next line of the manual; quote is the printed fragment."),
              src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009-07",
                  "On the A1 out of the box there is a jumper between the pre-out and power amp in for the left, right and centre channels.", local="avf980520.txt")],
     corroboration="manufacturer", confidence="high")

fact(id="owner-front-panel-without-remote", topic="owner",
     claim="Forum answer (unverified, and it conflates two things): 'Test tone, yes you can, you just need to use the buttons under the flap.' The owner's manual's speaker-level test tone is started with the TEST key on the REMOTE; the front panel has no TEST key. A different test noise, DIAG 7 MANUAL TEST, can be started from the front panel, but it is a service mode.",
     detail="Answer to an owner who had no remote and could not raise the centre level. Two documented procedures exist and they are not the same thing. (1) Ordinary speaker balancing (owner's manual p31 of the PDF): press the TEST key on the remote control transmitter so that 'TEST DOLBY SUR.' appears, then adjust levels; press TEST again to cancel. The key ladder behind the front flap (service manual pdfPage 42: INPUT MODE, EFFECT, PROGRAM ◄ ►, NEXT, SET MENU + −) has no TEST key, so this cannot be done from the front panel. The SET MENU does contain a separate subwoofer 'LOW FREQ. TEST' tone (owner's manual PDF p35), which is not the speaker-level calibration. (2) Service mode: DIAG 7 MANUAL TEST (service manual pdfPage 20) plays a built-in noise through a chosen channel (ALL, MAIN L, CENTER, MAIN R, REAR R, REAR L, FRONT L, FRONT R, LFE). DIAG is entered from the front panel by holding SET MENU + and NEXT while pressing POWER (pdfPage 11), but it is a service function for fault-finding, not a user level-balancing tool. Start with the volume low.",
     correction=corr("The forum answer is not a documented way to do the owner's speaker calibration. Use the remote's TEST key for that. If no remote is available, the front-panel route is DIAG 7 MANUAL TEST, which is a service mode and has its own cautions (see data/manual/diag.json, menu 7); it is not the same test and does not set speaker levels.",
                     mev(42, "42-43", [915, 2428, 1578, 232], "Front-panel key row: INPUT MODE, EFFECT, PROGRAM ◄ ►, NEXT, SET MENU + −, no TEST key."),
                     mev(20, 18, [215, 1920, 2090, 1050], "7. MANUAL TEST: test noise from the built-in DSP noise generator through the channel(s) chosen in the sub-menu."),
                     {"url": OM_URL, "page": "PDF p31 (TEST key on the remote control transmitter)", "kind": "external"}),
     appliesTo={"model": "DSP-A1"},
     sources=[src(AVF980P2, "Yamaha DSP-A1 Centre Channel Issues (page 2)", "avforums.com", "forum", "2009/2010",
                  "Test tone, yes you can, you just need to use the buttons under the flap.", local="avf980520p2.txt"),
              om("Press the TEST key on the remote control transmitter so that “TEST DOLBY SUR.” appears on the display to enter test mode.",
                 note="Owner's manual, speaker level adjustment; PDF page 31.")],
     corroboration="single-source", confidence="low",
     caveat="The forum answer stays unverified. Which front-panel key, if any, a poster meant is not stated. The two documented procedures above are manufacturer-sourced; the claim that the flap keys start 'the' speaker test tone is not supported by either.")

# =============================================================== PRACTICE
fact(id="practice-bias-claim-contradicted", topic="practice",
     claim="A diyAudio answer claiming the DSP-A1 has 'no bias adjustment' is contradicted by the factory service manual, which has an idling-current adjustment procedure for every channel.",
     detail="diyAudio, 'Bias adjustment Yamaha dsp a1' (thread from 2013): a repairer replied that bias is automatic and only DC offset should be set. The service manual (pdfPage 10, data/manual/adjustments.json) prints an IDLING CURRENT ADJUSTMENT table with trimmers per channel. Shown here so readers do not follow the forum advice.",
     appliesTo={"model": "DSP-A1", "boards": ["MAIN"], "symptoms": ["bias", "idling current"]},
     sources=[src(DIY241, "Bias adjustment Yamaha dsp a1", "diyaudio.com", "forum", "2013 (thread start; exact post date not shown in archive copy)",
                  "There is no bias adjustment on this model, it is automatic and pre set.", via=DIY241_WB, local="diy241022old.txt")],
     corroboration="single-source", confidence="low",
     caveat="CONTRADICTED by the factory manual. The same post's trimmer numbers (VR501/VR502 for DC offset, VR401/402 for phono) were not checked against this model's parts list and may belong to a different Yamaha.")

fact(id="practice-dc-offset-jp", topic="practice",
     claim="DISPUTED ACCOUNT: a Japanese repairer (blog, 2013) says he checked the DC leakage after reviving a DSP-A1, found it somewhat high, and trimmed it with 'DC balance' trimmers, believing Yamaha's target to be 5 mV or less. The DSP-A1's trimmers are idling-current (bias) controls, not DC-offset controls; the service manual identifies no factory DC-offset trim.",
     detail="Blog, 2013: after resoldering the main board, 'DC漏れをチェックすると、やや多めに漏れていた' and adjusted it 'DCバランス調整用のVRで'. He also expected the electrolytic capacitors to need replacing soon given the age. The blog does not say which trimmers, where he measured, or the reading before and after. The service manual's adjustment page (pdfPage 10) lists only the seven IDLING CURRENT trimmers, set while measuring 2.5–6 mV across emitter resistors with the power amplifier warm and idling: a different measurement from the DC voltage at a speaker terminal. Adjusting those trimmers to chase speaker-terminal DC would only move the output transistors' idling current and could overheat or damage the output stage.",
     correction=corr("Correction: the DSP-A1's seven trimmers (VR301-VR305 on MAIN, VR301/VR302 on VIDEO) set the idling current of the power-amplifier output stages, measured as 2.5 mV~6 mV across the emitter resistors (service manual pdfPage 10, manual page 8). They are not speaker-DC-offset controls. No factory offset-trim procedure is identified in this manual. Never turn these trimmers to try to bring down DC at a speaker terminal; a DC-offset fault is a repair job (see the DC protection pages), and the idling-current procedure is only for setting bias after a repair, with its own safety order.",
                     P10),
     appliesTo={"model": "DSP-A1", "boards": ["MAIN"], "symptoms": ["DC offset"]},
     sources=[src(AMEBLO, "A1の不調 (NARTHEXの日々)", "ameblo.jp", "blog", "2013", "メーカーでは、DC漏れは５ｍV以下に設定しているようで", lang="ja", local="ameblo.txt")],
     corroboration="single-source", confidence="low",
     caveat="The 5 mV figure is the blogger's belief ('ようで' = 'it seems'), not a quoted Yamaha spec. The 'DC balance' trimmers he mentions are not identified; the only trimmers the service manual documents set idling current. Treat this as an attributed, disputed account, not as a procedure.")

fact(id="practice-transformer", topic="practice",
     claim="A diyAudio thread (2020) gave two different pictures of the main power transformer (service-manual part XU312 for the U model; label TKP0278-E105): a first reply listing '32-0-32', '21-0-21' and 'a 6 volt' heater winding, and a later reading of the schematic giving 74.4 VAC and 42.7 VAC across the two windings with main rails of 47.7 / −47.6 V. Only the second matches the factory schematic, and it is an annotation printed on the schematic, not an owner's measurement.",
     detail="diyAudio, January 2020. Post 2 (the first reply) says the details are 'all in the service manual page 72' and lists 'Main power 32 - 0 - 32. Second winding 21- 0 - 21 and a low current 6volt winding for the display heater.' Post 3 says 'Looks like the transformer outputs are 74.4 VAC and 42.7VAC. Main rails are 47.7 and -47.6V' and attaches an image; it does not say a meter was used, under what load, or on what mains voltage. The factory power-supply schematic (service manual pdfPage 61 = manual page 72) prints exactly those figures: AC 74.4 V and AC 42.7 V beside the two transformer windings that feed bridges D101 (D15XB20) and D102 (D3SBA20), DC annotations 47.7 / −47.6 V and 27.2 / −27.3 V, and AC 6.9 V on connector CB107 (TRANS) feeding the display filament (FL1/FL2) through R112 2.2 Ω. Those are the manual's illustrated operating conditions, not a transformer specification. Note that '32-0-32' would be 64 V end to end, not the 74.4 V shown; the two accounts do not agree and this data does not reconcile them. The transformer part number XU312 is listed for the U (U.S.A.) model in the market table (pdfPage 60); other markets list XU311 (J), XU313 (C), XU314 (R) and XU315 (A).",
     manualEvidence=[mev(61, 72, [480, 3090, 1080, 875], "Power supply: AC 74.4 V and AC 42.7 V at the two transformer windings; −47.6 / 47.7 V and −27.3 / 27.2 V DC annotations; bridges D101 D15XB20 and D102 D3SBA20."),
                     mev(61, 72, [560, 4990, 260, 80], "AC6.9V at CB107 TRANS to FL1/FL2 via R112 2.2 Ω (display filament supply)."),
                     mev(60, 71, [6840, 1320, 110, 40], "Market table lists U:XU312.")],
     appliesTo={"model": "DSP-A1", "boards": ["MAIN"], "parts": ["XU312 power transformer (U model)"], "markets": ["U.S.A. (XU312)"]},
     sources=[src(DIY348, "Yamaha DSP-A1 Transformer Specs?", "diyaudio.com", "forum", "2020-01-28",
                  "Main power 32 - 0 - 32. Second winding 21- 0 - 21 and a low current 6volt winding for the display heater.", via=DIY348_WB, local="diy348818.txt"),
              src(DIY348, "Yamaha DSP-A1 Transformer Specs?", "diyaudio.com", "forum", "2020-01-29",
                  "Looks like the transformer outputs are 74.4 VAC and 42.7VAC. Main rails are 47.7 and -47.6V", via=DIY348_WB, local="diy348818.txt")],
     corroboration="single-source", confidence="low",
     caveat="The forum posts are not measurements and the first reply's winding voltages are unverified (and inconsistent with the schematic). The factory figures belong to the schematic's illustrated conditions. Part number XU312A00 matches data/manual/mechanical.json for the U model only; the other markets use different transformer numbers.")

fact(id="practice-display-pin-access", topic="practice",
     claim="Owners report the back of the display's two pin rows can be inspected with only the top cover off by tilting the unit forward about 45°; pressing on the display while watching the pins reveals the cracked joints.",
     detail="AVForums 2005: remove the top cover and the volume and input knobs, tilt the amp forward and look through to the rear of the display; resolder with a fine iron and little solder to avoid bridging adjacent pins. The Bughunter video (video-bughunter.json) shows the full front-panel removal instead.",
     appliesTo={"model": "DSP-A1", "boards": ["DSP (3)"], "refs": ["V901"], "symptoms": ["display dim/dead", "missing characters"]},
     sources=[src(AVF192, "Yamaha DSP-A1 : My display has gone out.....", "avforums.com", "forum", "2005-03",
                  "Tilt the whole amp forward about 45 degrees and you can see through to the rear of the display.", local="avf192170.txt")],
     corroboration="single-source", confidence="medium",
     caveat="First-hand but one poster. The display tube is V901 with 138 pins in the service manual (data/manual/display.json); which board it is soldered to should be confirmed from the manual.")

fact(id="practice-dsp-daughterboard", topic="practice",
     claim="The DSP chip sits on a daughter board inside the silver shielded box on the right-hand side, joined by short white ribbon cables that owners have reseated to cure DSP faults.",
     detail="AVForums 2011 (thread marked SOLVED): 'The DSP chip itself is on a daughter board behind the silved metal shielding cover on the right hand side', about 8 screws hold the cover.",
     appliesTo={"model": "DSP-A1", "boards": ["DSP"], "symptoms": ["no surround", "no digital input"]},
     sources=[src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                  "The DSP chip itself is on a daughter board behind the silved metal shielding cover on the right hand side.", local="avf1503899.txt")],
     corroboration="single-source", confidence="medium",
     caveat="Spelling 'silved' is in the original post. Board layout should be checked against data/manual/internal-view.json.")

# =============================================================== FIRMWARE
fact(id="firmware-none-documented", topic="firmware",
     claim="No service bulletin, firmware/microcomputer revision list or DTS-related running change for the DSP-A1 was found on the open web.",
     detail="Searches in English, German and Japanese (see deadEnds) found nothing. One owner (2010) wrote 'think mine is the older version though' without saying what differs; this is unsubstantiated.",
     appliesTo={"model": "DSP-A1"},
     sources=[src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2010-12-06",
                  "hi i have a dsp a1 think mine is the older version though", via=PCMC_WB, local="pcmc.txt")],
     corroboration="single-source", confidence="low",
     caveat="Absence of evidence only. The service manual's parts list marks some parts 'new', which may hint at revisions, a question for the manual extraction, not the web.")

# =============================================================== PARTS
fact(id="parts-dsp-board-unavailable", topic="parts",
     claim="By 2011 a Yamaha service agent reported that the DSP board/chip was no longer available from the factory; the three DSP board numbers an owner found are market variants of one assembly.",
     detail="AVForums 2011: a Yamaha agent in Doha told the owner the factory no longer had the DSP chip. The owner then listed 'V2067500/VZ801700/VZ801800' as 'the 3 main components of the board'. Our parts extraction shows these are the same P.C.B. ASS'Y DSP for different markets: V2067500 (C), VZ801700 (U/R/T), VZ801800 (A/B/G).",
     appliesTo={"model": "DSP-A1", "boards": ["DSP"], "parts": ["V2067500", "VZ801700", "VZ801800"]},
     sources=[src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                  "the Yamaha factory (probably in Japan) don't have anymore this chip available.", local="avf1503899.txt"),
              src(AVF1503P2, "SOLVED - Yamaha DSP-A1 surround speaker fault (page 2)", "avforums.com", "forum", "2011-10-25",
                  "Found out that the Part Number for the DSP board is:V2067500/VZ801700/VZ801800", local="avf1503899p2.txt")],
     corroboration="single-source", confidence="medium",
     caveat="Second-hand report of what the agent said; availability may differ by region. Correction of the owner's reading of the part numbers is ours, from data/manual/parts-b.json.")

fact(id="parts-output-transistors", topic="parts",
     claim="The output transistors are 2SA1943/2SC5200 pairs (Yamaha IX637430/IX637440); in 2026 a parts retailer still lists the Yamaha-numbered 2SA1943 for the DSP-A1 (10–11 weeks) and generic Toshiba 2SA1943 in stock.",
     detail="Parts list (data/manual/parts-b.json) on the MAIN board: Q369A/Q374A/… 2SA1943 O,R and Q369C/… 2SC5200 O,R. FixPart's DSP-A1 page lists 'Yamaha IX637430 transistor (2SA1943 o,r)' and a Toshiba 2SA1943O.",
     appliesTo={"model": "DSP-A1", "boards": ["MAIN"], "refs": ["Q369A", "Q369C", "Q374A", "Q374C", "Q378A", "Q378C", "Q380A", "Q380C", "Q382A", "Q382C"]},
     sources=[src(FIX, "Yamaha DSP-A1 amplifier spare parts: FixPart", "fixpart.co.uk", "retailer", "2026-12-03", "Yamaha IX637430 transistor (2SA1943 o,r)",
                  note="Listing read via a page-fetch tool; quote is the product name as shown. Prices/lead times change.")],
     corroboration="single-source", confidence="medium",
     caveat="Counterfeit 2SA1943/2SC5200 are common on marketplaces; buy matched pairs from reputable distributors. Only 10 of the page's 15 listings were visible.")

fact(id="parts-backup-capacitor", topic="parts",
     claim="The memory back-up capacitor is a 0.047 F (47,000 µF) 5.5 V 'super capacitor' (C21 on the FUNCTION board, Yamaha VU545000 in the service manual); 0.047 F 5.5 V replacements remain easy to buy.",
     detail="FixPart lists a 'Yamaha WD292000 buffer electrolytic capacitor (0.047F-5.5V)' as fitting the DSP-A1, a different Yamaha number from the manual's VU545000, probably a later substitute. The Bughunter repair used a generic 0.047 F 5.5 V part from DigiKey (video-bughunter.json).",
     appliesTo={"model": "DSP-A1", "boards": ["FUNCTION"], "refs": ["C21"], "parts": ["VU545000", "WD292000"]},
     sources=[src(FIX, "Yamaha DSP-A1 amplifier spare parts: FixPart", "fixpart.co.uk", "retailer", "2026-12-03", "Yamaha WD292000 buffer electrolytic capacitor (0.047F-5.5V)",
                  note="Listing read via a page-fetch tool."),
              src(BUG, "Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter)", "youtube.com", "video", "2014-09-26",
                  "Here's a tutorial on fixing the flickering display, lost user settings, and a failed L/R channel.", note="Channel description; details in data/research/video-bughunter.json.")],
     corroboration="multiple-independent", confidence="high",
     caveat="Match the physical size and pin spacing; super-capacitors of the same value come in several case styles.")

fact(id="parts-knobs", topic="parts",
     claim="Front knobs are still listed (2026) under the service-manual part numbers V0046400 (gold), VZ622600 (black) and VZ622700 (TI finish), at about £46–52 each with 10–11 week lead time.",
     detail="FixPart DSP-A1 page lists 'Yamaha V0046400 button (knob/D42 dsp-A1(g))' and VZ622600/VZ622700; these match the knob numbers in our mechanical parts extraction.",
     appliesTo={"model": "DSP-A1", "parts": ["V0046400", "VZ622600", "VZ622700"]},
     sources=[src(FIX, "Yamaha DSP-A1 amplifier spare parts: FixPart", "fixpart.co.uk", "retailer", "2026-12-03", "Yamaha V0046400 button (knob/D42 dsp-A1(g))", note="Listing read via a page-fetch tool.")],
     corroboration="single-source", confidence="medium",
     caveat="'Available' on a retailer page is not a guarantee Yamaha will ship.")

fact(id="parts-remote", topic="parts",
     claim="The original remote is reported as the Yamaha RAV160 (learning, macro-capable); substitute remotes are sold under that model name.",
     detail="hifi-wiki.com: 'Remote control: RAV160, adaptive, macros'. Replacementremotes.com has a RAV160 page offering a 'Substitute for Yamaha RAV160 Receiver Remote Control' (its DSP-A1 page could not be read). A New Zealand seller's product URL names a RAV160 replacement for the DSP-A1/DSP-A2, but the page refused automated access.",
     appliesTo={"model": "DSP-A1", "related": ["DSP-A2"], "parts": ["RAV160"]},
     sources=[src(HW, "Yamaha DSP-A 1: HiFi-Wiki", "hifi-wiki.com", "wiki", "n.d.", "Remote control: RAV160, adaptive, macros", local="hifiwiki.txt"),
              src("https://www.replacementremotes.com/yamaha/parts-accessories-for-rav160-audio-video-receiver", "Parts and Accessories for Yamaha RAV160", "replacementremotes.com", "retailer", "n.d.",
                  "Substitute for Yamaha RAV160 Receiver Remote Control", local="rr_rav160.txt")],
     corroboration="single-source", confidence="medium",
     caveat="The RAV160 model name for the DSP-A1 rests on hifi-wiki only; the Yamaha part number of the remote was not found. Several owners note the DSP-A1 needs the remote for some settings.")

fact(id="parts-display-tube", topic="parts",
     claim="No source was found selling a replacement fluorescent display tube for the DSP-A1; every display repair reported online fixed the solder joints rather than replacing the tube.",
     detail="Service manual: display tube V901, 138 pins, display data 'VZ524400' (data/manual/display.json). Web searches for a replacement turned up nothing.",
     appliesTo={"model": "DSP-A1", "refs": ["V901"], "parts": ["VZ524400"]},
     sources=[src(AVF1058, "Yamaha DSP A1 display fix.", "avforums.com", "forum", "2009-08-14", "After a hour finally taken the display out and can see the dry joints on the back.", local="avf1058423.txt")],
     corroboration="single-source", confidence="low",
     caveat="Absence of evidence; treat the tube as irreplaceable and handle it carefully.")

# =============================================================== FAULT REPORTS
faults = []
def fr(**k):
    faults.append(k)

fr(id="display-dry-joints",
   symptom="Front display loses characters or pixels, flickers, comes back when the case or display is tapped, then goes completely dark; sometimes just faded on some days.",
   reportedCause="Cracked ('dry') solder joints on the two rows of pins where the fluorescent display tube is soldered to its circuit board, caused by years of heating and cooling.",
   reportedFix="Remove the top cover (or front panel), find the cracked joints on the display pins, and resolder them with a fine iron and a little fresh solder, taking care not to bridge neighbouring pins.",
   model="DSP-A1", partsInvolved=["V901 display tube pins (138)", "display connector ribbon/plugs"],
   sources=[src(AVF192, "Yamaha DSP-A1 : My display has gone out.....", "avforums.com", "forum", "2005-03",
                "It is a fault with some of them. It is most likley a dry joint problem.", local="avf192170.txt"),
            src(AVF1058, "Yamaha DSP A1 display fix.", "avforums.com", "forum", "2009-08-14",
                "After a hour finally taken the display out and can see the dry joints on the back.", local="avf1058423.txt",
                note="First-hand, with photos in the original thread."),
            src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2010-01-11",
                "about 75% of the solder joints on the back of the VFD were bad - Common problem on these older models.", via=PCMC_WB, local="pcmc.txt"),
            src(AVF2224, "Yamaha DSP-A1 - Channels Failing", "avforums.com", "forum", "2019-04-03",
                "both also have the usual problem with dry solder joints on the PCB that the display is connected to", local="avf2224204.txt"),
            src(AVS3178, "Yamaha DSP-A1 replacement", "avsforum.com", "forum", "2021",
                "The soldering joints of the display have cracked and need to be re-floated.", via=AVS3178_WB, local="avs3178418.txt"),
            src(SN, "Yamaha DSP-A1 TOTL Receiver / Amplifier", "stereonet.com", "forum", "2023-11-06",
                "some days is a little faded (will be a dry solder joint, as is common on these).", local="sn597627.txt"),
            src(NIGEL, "Yamaha DSP-A1 - Fixing of front display (Nigel Parker)", "youtube.com", "video", "n.d.",
                "Yamaha DSP-A1 - Fixing of front display", note="Title only (verified via YouTube oEmbed); video content not reviewed. Linked from the AVForums display-fix thread.")],
   corroboration="multiple-independent", confidence="high",
   notes="The best-corroborated DSP-A1 fault: at least six independent owners 2005–2023 plus the Bughunter video (video-bughunter.json 'display-flicker-cracked-joints'). Unresolved variant: one 2010 owner resoldered every pin but the display still showed only volume changes made by remote; advice was to check the ribbon cable and the two push-in wire connectors to the display board (AVForums 1058423). A tapped-on-the-case display can also be a loose connector, not only a joint.")

fr(id="memory-cap-leak-control-faults",
   symptom="Settings forgotten overnight; volume rises and falls by itself; 'bubbling' noise in the speakers; other erratic control behaviour.",
   reportedCause="The memory back-up capacitor on a vertically mounted board on the right side leaks electrolyte onto the IC beneath it, corroding it and upsetting the control circuits. A German repairer calls it a 'Serienfehler' (a known model-wide fault) that appears after some years.",
   reportedFix="Replace the back-up capacitor; clean the IC and its pins with PCB cleaner (and replace the IC if damaged).",
   model="DSP-A1", partsInvolved=["C21 (FUNCTION board, 0.047 F 5.5 V)", "IC5 (FUNCTION board, LC78213): per Bughunter"],
   sources=[src(EW91298, "Receiver Yamaha DSP-A1 (Reparatur - HIFI-Geräte)", "forum.electronicwerkstatt.de", "forum", "2009-03-11",
                "Das ist ein Serienfehler der erst nach geraumer Zeit auftritt,", lang="de", via=EW91298_WB, local="ew91298.txt"),
            src(EW91298, "Receiver Yamaha DSP-A1 (Reparatur - HIFI-Geräte)", "forum.electronicwerkstatt.de", "forum", "2009-03-11",
                "Speicherelko erneuern, IC (und logischerweiße die Anschlusspins) mit Platinenreiniger", lang="de", via=EW91298_WB, local="ew91298.txt"),
            src(EW65899, "HiFi Verstärker Yamaha DSP-A1", "forum.electronicwerkstatt.de", "forum", "2007-02",
                "Für das \"Vergessen\" der letzten Einstellung über Nacht wird wohl ein defekter Speicherelko verantwortlich sein.", lang="de", via=EW65899_WB, local="ew65899.txt"),
            src(AVF2224, "Yamaha DSP-A1 - Channels Failing", "avforums.com", "forum", "2019-10-23",
                "99% its blown capacitor which results to damaging IC controller as well.", local="avf2224204.txt")],
   corroboration="multiple-independent", confidence="high",
   notes="Independently matches the Bughunter repair (video-bughunter.json 'lost-settings-backup-capacitor' and 'main-lr-dead-ic5-lc78213'), where C21 on the FUNCTION board had leaked onto IC5. The German poster places the capacitor on the 'Digitalboard (Platine auf der rechten Seite senkrecht verbaut)'; check which board that is in data/manual/internal-view.json. The 2007 thread's memory-loss reply is advice, not a confirmed repair. The 2019 AVForums reply links the same fault to missing channels at switch-on (IC5 also drives muting).")

fr(id="no-surround-no-digital-ribbon",
   symptom="Stereo works, but with effects on there is no sound from the surround/centre/effect channels, the test tones still work, and the digital (optical/coaxial) inputs do not work.",
   reportedCause="Poor contact in the ribbon/edge-connector cables between the input board and the DSP board, including the short white ribbon cable to the DSP daughter board under the silver shield.",
   reportedFix="Unplug, clean (alcohol) and firmly reseat every ribbon and pin connector on the DSP board, at both ends; remove the shield cover to reach the daughter-board cable.",
   model="DSP-A1", partsInvolved=["ribbon cables to DSP board", "DSP daughter board cable"],
   sources=[src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-08",
                "the problem resided with one of the ribbon/edge connector cables going from the input card into the DSP card.", local="avf1503899.txt")],
   corroboration="single-source", confidence="medium",
   notes="First-hand and marked SOLVED by the poster, who bought the unit on eBay and suspects transport loosened the connectors. A second owner with the same symptoms plus shutdowns did NOT fix it this way (see 'dsp-board-failure').")

fr(id="dsp-board-failure",
   symptom="No DSP/surround effects; in some cases crosstalk between channels or the unit switching off with effects on.",
   reportedCause="Failed DSP board (as diagnosed by Yamaha agents/repairers).",
   reportedFix="Replacement DSP board, reported unavailable from Yamaha by 2011; one UK repairer quoted £450.",
   model="DSP-A1", partsInvolved=["DSP P.C.B. assembly (V2067500 / VZ801700 / VZ801800 by market)"],
   sources=[src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                "When they plugged-in the 'troubleshooting board, they say the problem wasresolved confirming the malfunction of the board.", local="avf1503899.txt",
                note="Quote reproduces the post's missing spaces."),
            src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009",
                "Itook it to a repairer who told me the DSP board was gone and it would be £450 thank you.", local="avf980520.txt")],
   corroboration="multiple-independent", confidence="low",
   notes="Both are second-hand diagnoses with no part-level cause. Before condemning the DSP board, rule out the ribbon-cable fault ('no-surround-no-digital-ribbon') and the leaking back-up capacitor ('memory-cap-leak-control-faults'). A 2008 owner's technician replaced 'the processor' twice without a lasting cure (pcmediacenter thread).")

fr(id="shutdown-heatsink-insulators",
   symptom="Unit switches itself off (protection) a few seconds to minutes after turn-on; repeats.",
   reportedCause="Silicone insulating pads under the effect-channel power transistors (held by a spring-steel clamp rather than screws) creep over the years at unused screw holes, letting a transistor touch the heat sink; DC reaches the output and the protection circuit cuts power.",
   reportedFix="Dismantle the heat-sink clamps and fit new insulators (the poster added mica washers); check transistor-to-heat-sink insulation with a multimeter.",
   model="DSP-A1", partsInvolved=["power-transistor insulating pads (front/rear effect channels)"],
   sources=[src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2009-03-12",
                "On these unused holes on the washers, giving the time and the constant pressure of the spring plate, the material will crawl", via=PCMC_WB, local="pcmc.txt"),
            src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2009-03-11",
                "My Yamaha is working almost non stop for about 3 days now since I changed the gaskets", via=PCMC_WB, local="pcmc.txt")],
   corroboration="single-source", confidence="low",
   notes="First-hand from one owner, with only three days' follow-up. Plausible and cheap to check: measure resistance between each transistor's collector tab and the heat sink with power off.")

fr(id="shutdown-protection-transistors",
   symptom="Turns itself off about 10 seconds after power-on.",
   reportedCause="A fault in the protection circuit area; a repair shop replaced six transistors.",
   reportedFix="Six transistors replaced by an Australian repair shop (parts ≈ AU$30, labour ≈ AU$430, took months).",
   model="DSP-A1", partsInvolved=["six unspecified transistors"],
   sources=[src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2009-01-02",
                "The fault was traced to the RRCH protection Mode and 6 transistors were replaced.", via=PCMC_WB, local="pcmc.txt")],
   corroboration="single-source", confidence="low",
   notes="Owner relaying the shop's explanation; 'RRCH' is unexplained and the transistors are not named. Useful only as evidence that protection-trip shutdowns are repairable.")

fr(id="shutdown-regulator-joints",
   symptom="Switches itself off once warm (together with missing display pixels).",
   reportedCause="Bad solder joints on a row of six voltage-regulator ICs mounted on an aluminium plate along the bottom of the circuit board behind the front panel; slight PCB discolouration around them.",
   reportedFix="Remove that board and resolder the regulator joints (and the display pins).",
   model="DSP-A1", partsInvolved=["six voltage regulator ICs on the board behind the front panel"],
   sources=[src(PCMC, "What to do with a dead Yamaha DSP-A1", "pcmediacenter.com.au", "forum", "2010-01-11",
                "the PCB behind the front panel has a row of six voltage regulator IC's along the bottom, all secured to an aluminium plate.", via=PCMC_WB, local="pcmc.txt")],
   corroboration="single-source", confidence="medium",
   notes="Detailed first-hand report ('powered up now for nearly a full day'). Regulators that run warm and sit on a shared heat plate are a classic dry-joint spot; identify them in the manual before work.")

fr(id="shutdown-dry-joints-relay-or-display-board",
   symptom="Powers off every few seconds after switch-on.",
   reportedCause="Dry joints: on one unit on the power-supply relay board, on another unit on the display board.",
   reportedFix="Resolder the cracked joints.",
   model="DSP-A1", partsInvolved=["power-supply relay board joints", "display board joints"],
   sources=[src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                "My unit also kept powering off. It turned out to be a dry joint on the power supply relay board.", local="avf1503899.txt"),
            src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                "kept powering off every few seconds and it turned out to be the dry joints problem on the display board.", local="avf1503899.txt")],
   corroboration="single-source", confidence="low",
   notes="One poster describing two of his units, without locations. Related: a Japanese repairer (2013) revived a DSP-A1 whose relay would not engage and which shut down under protection by resoldering every suspect joint on the main board without finding a specific culprit (ameblo.jp, see 'relay-not-engaging-jp').")

fr(id="relay-not-engaging-jp",
   symptom="At power-on the speaker relay never connects; the protection circuit trips and the power drops.",
   reportedCause="An unidentified poor connection (aged solder or dirty contacts).",
   reportedFix="Resolder all suspect joints on the main board (reachable with the bottom cover off) and around the power supply. (The blogger also says he then adjusted 'DC balance' trimmers; see 'practice-dc-offset-jp': the only trimmers the service manual documents are idling-current controls, so this is not a procedure to copy.)",
   correction=corr("The resoldering is the reported fix. The trimmer adjustment in the blog is not supported by the service manual: its seven trimmers set idling current (2.5 mV~6 mV across emitter resistors, pdfPage 10), not speaker DC offset. Do not turn them to chase DC at a speaker terminal.", P10),
   model="DSP-A1", partsInvolved=["main board solder joints"],
   sources=[src(AMEBLO, "A1の不調 (NARTHEXの日々)", "ameblo.jp", "blog", "2013",
                "電源を入れてもリレーがつながらず、保護回路が働き、電源が落ちてしまう。", lang="ja", local="ameblo.txt"),
            src(AMEBLO, "A1の不調 (NARTHEXの日々)", "ameblo.jp", "blog", "2013",
                "目視しただけでは不良箇所は分からなかったので、怪しそうな所は全て再ハンダ", lang="ja", local="ameblo.txt")],
   corroboration="single-source", confidence="low",
   notes="First-hand Japanese blog with photos. The fix worked but the exact joint was never found.")

fr(id="shutdown-external-causes",
   symptom="Shuts off during loud passages, even at modest volume (e.g. 9 o'clock), or clicks off shortly after switch-on.",
   reportedCause="Usually external: a stray speaker-wire strand touching the chassis or the other terminal, a faulty speaker, an undersized mains voltage stabiliser, or the impedance selector set wrong for low-impedance speakers.",
   reportedFix="Disconnect all speakers and add them back one at a time; check every terminal for stray strands; test speaker cables for shorts. One forum member (htguide) also suggested setting the impedance switch to its 4 Ω position for speakers that show a 6 Ω load; that is an individual's suggestion, not a fix: the switch only changes which minimum impedance the amplifier is built to accept, it cannot clear a short or an overload, and the front-effect channels still need at least 6 Ω per speaker in that position. Change the selector only with the power off, and only to a position whose minimum-impedance rules your actual speakers meet (see the label on the unit and the owner's manual).",
   correction=corr("Do not set the IMPEDANCE SELECTOR to its lower-impedance (4 Ω) position just because speakers 'dip' to 4 Ω. In the owner's manual (PDF p22), the left (lower) position still requires at least 6 Ω for EACH FRONT EFFECT speaker; main, rear and centre need 4 Ω or more per speaker there. In the right position main, rear, front effect and a single centre speaker need 8 Ω or more, while two centre speakers need 4 Ω or more each. The label on the unit is authoritative for the market. Switch only with the power off; changing it with the power on can damage the unit. A shutdown from a short or overload is not cured by the selector.",
                   {"url": OM_URL, "page": "PDF p22 (IMPEDANCE SELECTOR switch)", "kind": "external"},
                   mev(3, 1, [1937, 2337, 168, 69], "IMPEDANCE SELECTOR label, left-position table (service manual rear-panel drawing; the 6 Ω front-effect digit is scan-uncertain there and resolved by the owner's manual, see data/manual/rear-panels.json).")),
   model="DSP-A1", partsInvolved=[],
   sources=[src(AVS476, "Yamaha DSP-A1 shutting off during peak loads", "avsforum.com", "forum", "2004-11/12",
                "Most of the time people find problems with their speaker wires.", via=AVS476_WB, local="avs476344.txt"),
            src(AVF1503, "SOLVED - Yamaha DSP-A1 surround speaker fault", "avforums.com", "forum", "2011-10",
                "once the speaker connection was shorted at the amp, so maybe you can try connecting no speakers whatsoever", local="avf1503899.txt"),
            src(HTG, "Yamaha DSP A1 Problem - HTGuide Forum", "htguide.com", "forum", "n.d.",
                "since your speakers show a 6-ohm load, which probably dips to 4 at points, I'd set the switch to the 4-ohm position.", local="htguide4723.txt")],
   corroboration="multiple-independent", confidence="medium",
   notes="General advice from several threads plus one first-hand report (a shorted speaker connection, and separately an overloaded voltage stabiliser, both caused shutdowns that stopped once corrected). Consistent with the owner's manual troubleshooting table. None of the original posters confirmed the outcome.")

fr(id="channels-dead-at-switch-on",
   symptom="After switch-on, one or more channels (often centre and/or surrounds, sometimes front left) stay silent until the volume is turned up high; they then come back one by one, sometimes with a crack, and work until the next switch-off.",
   reportedCause="Unconfirmed. Suggestions: oxidised speaker-relay contacts (silver-oxide layer); failing capacitors/transistors in the power-amp section; leaked back-up capacitor damaging the control IC.",
   reportedFix="No confirmed fix on the DSP-A1. Suggested: clean or replace the speaker relays; inspect the FUNCTION board around the back-up capacitor (see 'memory-cap-leak-control-faults').",
   model="DSP-A1", partsInvolved=["speaker relays RY301–RY304 (MAIN board, DH24D2-OT/M): per parts list", "C21/IC5 (FUNCTION), suggested"],
   sources=[src(AVS3060, "Yamaha DSP-A1 home cinema amp - losing channels", "avsforum.com", "forum", "2019-04-04",
                "In general I can fix this by turning the volume up high - the sound suddenly appears from the missing channels (one after the other)", via=AVS3060_WB, local="avs3060344.txt",
                note="Same text also posted on AVForums thread 2224204."),
            src(ET72397, "Yamaha DSP A1 surround channels mute from time to time", "elektrotanya.com", "forum", "2021-12-01",
                "it seems relays problem due to a layer of black oxide called Ag2O affecting the contact conductivity.", local="et72397.txt"),
            src(AVF980P2, "Yamaha DSP-A1 Centre Channel Issues (page 2)", "avforums.com", "forum", "2013 (approx.)",
                "I have 4 A-1s. Three have the volume/dead channel issue", local="avf980520p2.txt")],
   corroboration="multiple-independent", confidence="low",
   notes="The SYMPTOM is well corroborated (at least four separate owners, one with three affected units). The CAUSE is not: the owner with four units measured relay contacts at only 3–4 Ω and suspected capacitors or transistors; the relay-oxide explanation is advice from a forum regular, not a confirmed repair. The rising-volume behaviour fits contacts that need a minimum signal to conduct (relay oxide or the PRE OUT/MAIN IN jumper bars). The two 'clunks' at power-on are the normal power and speaker-protection relays. Our relay refs come from data/manual/parts-b.json, not from the posts.")

fr(id="channel-weak-or-dropping-jumpers",
   symptom="Centre or main channel suddenly goes quiet or silent, comes back with volume changes or loud passages; or one main channel is persistently weaker.",
   reportedCause="Poor contact at the rear-panel jumper bars linking PRE OUT to MAIN IN (MAIN L/R and CENTER), or in the jacks themselves.",
   reportedFix="Clean the jumper bars and jacks, plug an RCA plug in and out a few times, refit the bars, or replace them with short good-quality RCA leads.",
   model="DSP-A1", partsInvolved=["rear-panel PRE OUT/MAIN IN jumper bars and jacks"],
   sources=[src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009-04-17",
                "it now seems to be having an issue with the centre channel whereby it will suddenly go quiet and no output will be heard.", local="avf980520.txt"),
            src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009",
                "replacing the centre in and out connections with an phono cable, and it does seem to have made a difference.", local="avf980520.txt"),
            src(AVF980P2, "Yamaha DSP-A1 Centre Channel Issues (page 2)", "avforums.com", "forum", "2010-2013",
                "I've cleaned the jumpers and the jacks, inserted and removed a male RCA plug several times in each jack", local="avf980520p2.txt",
                note="This success report is about a DSP-A2.")],
   corroboration="multiple-independent", confidence="medium",
   notes="Mixed results on the DSP-A1 itself: one owner found the RCA-lead swap helped; another replaced both main jumpers and it 'didn't fix anything'. The clean-success report is from a DSP-A2 owner (same jumper-bar design). If cleaning the jumpers does not help, look at the speaker relays and volume control.")

fr(id="volume-pot-worn",
   symptom="Subwoofer output or individual channels dead or intermittent unless the volume knob is pressed or turned; volume-knob indicator light flickers.",
   reportedCause="Worn or dirty tracks and wipers inside the multi-gang motorised volume potentiometer, or cracked solder joints on the volume-control board.",
   reportedFix="Check and resolder the volume board joints first. If needed, desolder the pot, carefully open it (bend tabs), clean the tracks and re-tension the wipers.",
   model="DSP-A1", partsInvolved=["main VOLUME potentiometer and its board"],
   sources=[src(AVF980P2, "Yamaha DSP-A1 Centre Channel Issues (page 2)", "avforums.com", "forum", "2009-09",
                "the cause was worn/dirty tracks and sliders in the main volume potentiometer, and its an extremely involved operation to dismantle", local="avf980520p2.txt"),
            src(AVF1058, "Yamaha DSP A1 display fix.", "avforums.com", "forum", "2020-05-02",
                "one of my channels is sometimes intermittent. I think it's the volume knob.", local="avf1058423.txt"),
            src(CR, "Pas de son sur la gauche sur Ampli Yamaha Dsp A1", "commentreparer.com", "forum", "2017-03-26",
                "Avant cela, ca sortait par moment en bougeant un peu le bouton de volume.", lang="fr", local="commentrep.txt")],
   corroboration="multiple-independent", confidence="low",
   notes="One first-hand successful repair (2009) and two owners who suspect the pot. Counter-evidence: a later owner opened and cleaned the pot and it did NOT fix his main-channel level drops (same thread, page 2). The first poster calls the pot 'a known weak point (in my opinion)'. Very hard job; do it last.")

fr(id="digital-inputs-dead",
   symptom="Optical and coaxial digital inputs stopped working (analogue 5.1 input still fine).",
   reportedCause="Not determined.",
   reportedFix="None reported in the thread. See 'no-surround-no-digital-ribbon' for one cause that also kills digital inputs.",
   model="DSP-A1", partsInvolved=[],
   sources=[src(AVF273, "Yamaha DSP-A1 - can it be repaired?", "avforums.com", "forum", "2005-12-08",
                "the digital inputs (i.e. fibre-optic and co-ax) have not worked for a couple of years.", local="avf273284.txt")],
   corroboration="single-source", confidence="low",
   notes="Unresolved; included so the site can point owners with this symptom to the ribbon-cable report.")

fr(id="ax1-rxv1-switched-preout-jacks",
   symptom="Channels drop out or go very quiet; they return when the volume is raised or when an RCA plug is pushed into and out of the PRE OUT jack.",
   reportedCause="On the DSP-AX1 and RX-V1, the PRE OUT/MAIN IN RCA jacks have built-in switches that disconnect the internal amplifier when a plug is inserted; the switch contacts get dirty or lose tension.",
   reportedFix="Switch cleaner and working a plug in and out; jumpering PRE OUT to MAIN IN with an RCA lead; replacing the switched jacks or permanently bridging them on the input board.",
   model="DSP-AX1 / RX-V1 (NOT the DSP-A1)", partsInvolved=["switched RCA jacks on the input board (RX-V1: V806700, V454850 per one poster)"],
   sources=[src(AVS3060, "Yamaha DSP-A1 home cinema amp - losing channels", "avsforum.com", "forum", "2019-04",
                "It relates to some internal switching that is built into the pre-outs to disconnect the internal amplifier", via=AVS3060_WB, local="avs3060344.txt"),
            src(AVF980, "Yamaha DSP-A1 Centre Channel Issues", "avforums.com", "forum", "2009",
                "On the newer AX1 the jumpers were removed and a microswitch inserted which if a phono lead was plugged in switched off the amp.", local="avf980520.txt"),
            src(HTG, "Yamaha DSP A1 Problem - HTGuide Forum", "htguide.com", "forum", "n.d.",
                "The DSP-A1 didn't have any of the idiosyncratic problems that the RX-V1 (which I have) produced", local="htguide4723.txt")],
   corroboration="multiple-independent", confidence="high",
   notes="Very well documented for the DSP-AX1/RX-V1 and often suggested to DSP-A1 owners. It does NOT apply directly: the DSP-A1 has no switched jacks, it uses external jumper bars (owner's manual), so the A1 equivalent is 'channel-weak-or-dropping-jumpers'. Listed here so the site can say clearly why the famous AX1/RX-V1 fix is not the A1 fix.")

resources = [
    {"title": "DSP-A1 owner's manual (English, U.S.A./Canada): Yamaha PDF", "url": OM_URL, "type": "manufacturer",
     "what": "Full owner's manual (77 pages): connections, impedance selector, SET MENU with preset values, troubleshooting table, specifications. Same file is served from ca.yamaha.com.", "accessed": ACC, "opened": True},
    {"title": "DSP-A1 owner's manual (Japanese): Yamaha PDF", "url": "https://jp.yamaha.com/files/download/other_assets/3/315823/DSP-A1_j.pdf", "type": "manufacturer",
     "what": "Japanese-market owner's manual. Found in search results only; not opened by this task.", "accessed": ACC, "opened": False},
    {"title": "Yamaha USA manual library search for DSP-A1", "url": "https://usa.yamaha.com/support/manuals/index.html?l=en&k=DSP-A1", "type": "manufacturer",
     "what": "Yamaha's download library page (where the owner's manual is listed).", "accessed": ACC, "opened": True},
    {"title": "Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter)", "url": BUG, "type": "video",
     "what": "First-hand 18-minute repair: display joints, back-up capacitor C21, IC5 LC78213. Summarised in data/research/video-bughunter.json.", "accessed": ACC, "opened": True},
    {"title": "Yamaha DSP-A1 - Fixing of front display (Nigel Parker)", "url": NIGEL, "type": "video",
     "what": "Display-joint repair video linked from AVForums; title verified, content not reviewed (an AVForums poster called the picture poor).", "accessed": ACC, "opened": False},
    {"title": "AVForums: Yamaha DSP A1 display fix (with photos)", "url": AVF1058, "type": "forum",
     "what": "Step-by-step owner photos of removing the display board and resoldering the pins; later posts about related faults.", "accessed": ACC, "opened": True},
    {"title": "AVForums: Yamaha DSP-A1 Centre Channel Issues (2 pages)", "url": AVF980, "type": "forum",
     "what": "The longest DSP-A1 channel-dropout thread (2009–2013): jumper bars, AX1 switched jacks, volume-pot strip-down.", "accessed": ACC, "opened": True},
    {"title": "What to do with a dead Yamaha DSP-A1 (Australian forum, archived)", "url": PCMC_WB, "type": "forum",
     "what": "Shutdown fixes: heat-sink insulators, protection transistors, regulator joints, display joints.", "accessed": ACC, "opened": True},
    {"title": "Stereo Review test report, June 1998", "url": SR06, "type": "review",
     "what": "Full lab test by David Ranada (pages 43–48 of the issue), price and specification box.", "accessed": ACC, "opened": True},
    {"title": "Secrets of Home Theater & High Fidelity review (1998)", "url": SEC, "type": "review",
     "what": "Detailed contemporary review with rear-panel description and signal-path notes.", "accessed": ACC, "opened": True},
    {"title": "Elektrotanya: YAMAHA DSP-A1 SCH download page", "url": "https://elektrotanya.com/yamaha_dsp-a1_sch.pdf/download.html", "type": "wiki",
     "what": "Free schematic download (third-party upload); useful as a second copy of the schematic.", "accessed": ACC, "opened": True},
    {"title": "FixPart: Yamaha DSP-A1 spare parts", "url": FIX, "type": "retailer",
     "what": "Lists 15 parts for the DSP-A1 incl. back-up capacitor, 2SA1943 output transistors and knobs, with prices and lead times.", "accessed": ACC, "opened": True},
    {"title": "audio-database.com: YAMAHA DSP-A1", "url": ADB, "type": "wiki", "what": "Japanese release year, price and specification table.", "accessed": ACC, "opened": True},
    {"title": "hifi-wiki.com: Yamaha DSP-A 1", "url": HW, "type": "wiki", "what": "German catalogue data: years, DM price, remote model.", "accessed": ACC, "opened": True},
]

deadEnds = [
    "diyAudio thread 'Yamaha DSP A 1 cutting off' (threads/yamaha-dsp-a-1-cutting-off.373851, pages 1–4): blocked by a bot check and not in the Wayback Machine. Search-engine snippets mention C21 leaking and damaging 'IC5 LC78211' and a shorted power-supply relay, but nothing was read first-hand, so nothing from it is used. Note: our parts list has IC5 on the FUNCTION board as LC78213 (LC78211 is IC3).",
    "diyAudio 'dsp failures yamaha av receivers' (383010): bot check; snippet says the DSP chip 'typically gets a bad solder contact over time' but the model is unclear. Not used.",
    "AudioKarma threads on the DSP-A1 (709821, 969781, 772735 'remote'): HTTP 403 and no Wayback copy. Not used.",
    "Home Theater Forum 'Yamaha DSP-A1: repair or replace' (173841), Overclockers UK 'Problem with my Yamaha DSP-A1', Audioholics 'RX-V1 woes' and 'Yamaha DSP-A1 Blues', JustAnswer 'DSP-A1 does not power on' (snippet mentions a melted thermal fuse in the transformer after lightning): all refused automated access (403), not used.",
    "Yamaha 'DSP-A1 Factory Preset Procedures' PDF (yamaha.com/yamahavgn/Documents/YEC/Other/preset_DSP-A1.pdf), linked from a 2014 blog: dead link, no Wayback snapshot. The owner's manual has no single 'reset all' procedure; a German owner (2007) reports a start-up key combination (TAPE 2 held while switching on) but the service-mode/reset procedure should come from the service manual (data/manual/diag.json).",
    "Firmware/microprocessor versions, service bulletins, DTS-related running changes: nothing found in English, German or Japanese searches.",
    "Fan: no owner or repairer report of fan noise or fan failure on the DSP-A1 was found.",
    "Hum: no DSP-A1-specific hum fault was found beyond the owner's manual's cable/phono-ground advice.",
    "Replacement fluorescent display tube: no seller found.",
    "Big filter capacitors and relays: no DSP-A1-specific sourcing reports found (general advice only).",
    "Japanese repair blogs beyond ameblo.jp/narthex-1037 (2013): searches for 'DSP-A1 修理' etc. returned nothing else first-hand.",
    "hifi-forum.de: no DSP-A1 repair thread surfaced; German results were all forum.electronicwerkstatt.de.",
    "Two YouTube videos linked in AVS Forum thread 3060344 (hNIPbCgNWzE, tcPTqftDyPs, about RX-V1 jack fixes) no longer resolve via YouTube oEmbed, probably removed or private.",
    "hifiengine.com DSP-A1 manual page and manualslib DSP-A1 owner's manual pages: blocked (Cloudflare/403); listed only as places others mention.",
    "AVForums 'centre channel issues' thread 1150520, found during the earlier search, turned out to be about the RX-V1065, not the DSP-A1.",
    "UK launch price: only an owner's recollection of '1600UKP' (AVForums 273284, 2005); no dealer or review source found.",
]

out = {
    "_doc": "External, sourced research on the Yamaha DSP-A1 as a product and as a repair job (task T22a). Everything here is provenance kind 'external'. facts[] = background/owner/practice/firmware/parts claims; faultReports[] = symptom → reported cause → reported fix, one entry per distinct fault, model stated (sibling-model reports say so). Each source carries url, date (of the post/page), a ≤25-word verbatim quote, language and access date; 'accessedVia' is the archive copy actually read when the live page refused automated access; '_localCopy' is the saved text used to check the quote (work file, do not ship). corroboration: single-source | multiple-independent | manufacturer. Part references (C21, IC5, RY301…) that come from our own parts extraction rather than the post are marked as such in notes/caveats. The Bughunter video is summarised separately in data/research/video-bughunter.json and is only cross-referenced here.",
    "_task": "T22a",
    "searchedOn": ACC,
    "facts": facts,
    "faultReports": faults,
    "resources": resources,
    "deadEnds": deadEnds,
}
path = os.path.join(ROOT, "data", "research", "unit.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(path, "facts", len(facts), "faults", len(faults), "resources", len(resources), "deadEnds", len(deadEnds))
