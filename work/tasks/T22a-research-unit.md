# T22a — external research: the DSP-A1 as a product and as a repair job

You research the open web (use your web search and fetch tools; if a ToolSearch tool is available, use it to
load `WebSearch`/`WebFetch`). Nothing from the scanned manual is your job — other agents extract that.
You find **additional, sourced** knowledge that makes the site more useful than the factory manual alone.
The site labels everything from you as "external", shows the URL, and shows how well corroborated it is —
so honesty about source quality is the whole point. Do not pad. No claim without a URL you actually opened.

Research questions:
1. Product background: launch year(s), original price by market, position in Yamaha's range, sibling /
   successor / related models (e.g. RX-V1, DSP-AX1, DSP-A2, DSP-E492/DSP-A3090 heritage), finishes and
   market variants, headline features (7 channels incl. front-effect, Dolby Digital, DTS, AC-3 RF, number of
   DSP programs), weight/power as marketed. Reviews of the era.
2. Owner-facing facts useful to a repairer: the owner's manual (where it can be found, e.g. Yamaha's
   download library, hifiengine, manualslib), factory reset / memory initialisation as documented for
   owners, speaker impedance switch guidance, set-menu defaults.
3. **Known faults and repairs reported for the DSP-A1** (and closely related chassis: DSP-A2, DSP-AX1, RX-V1,
   DSP-A3090 where the same circuit is involved — label which model the report is about). Search repair
   forums and channels: AudioKarma, diyAudio, AVForums, AVS Forum, HiFi-Forum.de, badcaps, EEVblog, Reddit
   (r/audiorepair, r/vintageaudio, r/hometheater), elektrotanya, repair YouTube videos, Japanese blogs
   (search in Japanese too: "DSP-A1 修理", "ヤマハ DSP-A1 故障"), German ("Yamaha DSP-A1 Reparatur",
   "Schutzschaltung"). Typical topics to probe: goes into protection / shuts off after a few seconds,
   no sound on one channel, relay clicking, display dim/dead, no digital/AC-3/DTS lock, noisy/crackling
   channel, fan, hum, memory loss (backup capacitor), cold solder joints, failed electrolytics, volume
   control problems, DSP board faults, overheating.
4. Service practice specific to this unit that technicians report: bias/idle-current setting experience,
   which capacitors/regulators run hot, connector/flat-cable problems, how to get at the boards.
5. Firmware / microcomputer versions, DTS-related running changes, service bulletins or factory
   modifications, if any are documented.
6. Parts availability today: FL display, remote control (part numbers/replacements), power transistors,
   relays, the big filter capacitors, the fan — where people source them and what substitutes are reported.

Output: `data/research/unit.json`
```jsonc
{
  "_doc": "...", "_task": "T22a", "searchedOn": "2026-12-03",
  "facts": [{
    "id": "launch-year", "topic": "background | owner | fault | practice | firmware | parts",
    "claim": "one precise sentence", "detail": "supporting detail, quoted or closely paraphrased",
    "appliesTo": {"model": "DSP-A1", "boards": ["MAIN (1)"], "refs": ["RY301"], "symptoms": ["protection"]},   // fill what you can
    "sources": [{"url": "https://…", "title": "…", "site": "audiokarma.org", "type": "manufacturer | forum | review | datasheet | video | retailer | wiki | blog",
                 "date": "…", "quote": "≤ 25 words verbatim that supports the claim", "language": "en"}],
    "corroboration": "single-source | multiple-independent | manufacturer",
    "confidence": "high | medium | low",
    "caveat": "why a reader should be careful, if applicable"
  }],
  "faultReports": [{
    "id": "…", "symptom": "…", "reportedCause": "…", "reportedFix": "…", "model": "DSP-A1",
    "partsInvolved": ["…"], "sources": [...], "corroboration": "…", "confidence": "…",
    "notes": "how this relates to the DSP-A1 specifically if the report is about a sibling model"
  }],
  "resources": [{"title": "DSP-A1 owner's manual", "url": "…", "what": "…", "type": "…"}],
  "deadEnds": ["things you searched for and could not substantiate — say so plainly"]
}
```
Rules: prefer primary sources (Yamaha, datasheets, first-hand repair logs with photos). A single forum post
is `single-source`/`low` unless it is a detailed first-hand repair. Never merge two different models'
problems into one claim. Keep quotes short. If the web has little on this model, say so — an honest thin
file beats a padded one. Also write `data/notes/T22a.md` with a readable summary and your search log.
