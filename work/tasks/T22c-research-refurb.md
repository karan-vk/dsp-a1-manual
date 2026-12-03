# T22c — external research: refurbishing a ~1997 AV amplifier cost-effectively

You research the open web (use your web search and fetch tools; if a ToolSearch tool is available, use it to
load `WebSearch`/`WebFetch`). Context: the Yamaha DSP-A1 is a 1997–98 flagship 7-channel DSP/AV amplifier.
Surviving units are ~28 years old. The site will include a **cost-effective refurbishment plan** for owners
ranging from "never opened an amplifier" to hobbyist technicians. Other agents extract the factory manual
(parts list with every capacitor value will appear in `data/manual/parts-*.json` while you work — read those
files near the end to ground your numbers in the real bill of materials). Your job is sourced best practice
and current prices. The site labels everything from you "external" with its URL; general bench practice
without a specific source is labelled "general". No fabricated prices: every price needs a URL and a date.

Research questions:
1. What actually ages in a late-1990s Japanese AV amplifier, in order of likelihood and consequence:
   electrolytic capacitors (which positions matter first: small caps near heat, regulators, standby supply,
   signal-path coupling, main reservoir caps — and the evidence on whether main filter caps usually need
   replacing), memory-backup supercapacitors (leakage/corrosion), speaker and muting relays (contact
   oxidation → dropouts/distortion), thermal compound, cracked solder joints (regulators, connectors,
   heavy/hot parts), dirty switches/pots/jacks, fan bearings, fusible resistors, VFD display dimming,
   glue ("contact cement") corrosion if applicable to this era of Yamaha. Find authoritative or well-argued
   sources (manufacturer application notes on electrolytic lifetime, respected restoration guides, capacitor
   maker lifetime data, well-documented restoration threads).
2. Triage philosophy: "clean, inspect, measure, then replace what is proven bad or statistically doomed"
   versus blanket recapping — the best arguments and evidence on each side, so the site can recommend tiers
   honestly.
3. Safe power-up of a long-unused amplifier: dim-bulb tester / variac practice and the debate about
   "reforming" electrolytics; how to build/use a dim-bulb tester and what bulb wattage suits a ~500 W amp;
   capacitor discharge practice.
4. Cleaning: contact cleaners (DeoxIT D5 / F5 and alternatives), what is safe on which part, compressed air,
   IPA; cleaning relays vs replacing them.
5. Capacitor selection for audio gear in 2026: series people use and why (Nichicon, Panasonic FC/FR/FM,
   Elna Silmic II, Nichicon UKZ/UFG/UPW, KEMET, etc.), which lines are discontinued, 105 °C vs 85 °C,
   lifetime ratings, ripple/ESR considerations for regulators vs signal coupling, when bipolar or film is
   appropriate, voltage-rating/size rules, counterfeit avoidance (authorised distributors).
6. Current indicative prices (USD, with URL and access date) from authorised distributors (Mouser, DigiKey,
   Farnell/Newark, RS) for: typical small electrolytics (per piece at qty 10–100), a 0.047 F 5.5 V
   supercap, large snap-in reservoir caps of the size this amp uses (check the parts file; expect ~18,000–
   27,000 µF at 71–80 V class), Toshiba TTA1943/TTC5200 pairs, common small-signal transistors, 24 V
   speaker relays of the type used, thermal compound, DeoxIT, a basic multimeter, a temperature-controlled
   soldering station, desoldering braid/pump, an 80 mm-class fan if applicable. Give ranges, not false
   precision.
7. Tools and test gear tiers: minimum (multimeter, screwdrivers, contact cleaner), intermediate (soldering,
   dim-bulb tester, ESR meter), advanced (oscilloscope, signal source, dummy loads) with indicative costs.
8. Time/difficulty estimates that restorers report for comparable AV amplifiers.

Output: `data/research/refurbishment.json`
```jsonc
{
  "_doc": "...", "_task": "T22c", "searchedOn": "2026-12-03",
  "agingMechanisms": [{"id": "electrolytic-drying", "component": "aluminium electrolytic capacitors",
     "what": "plain-language explanation", "symptoms": ["hum", "…"], "likelihood": "high|medium|low", "consequence": "…",
     "whereFirst": "which circuit positions fail first and why", "sources": [{"url": "…", "title": "…", "type": "…", "quote": "≤25 words"}],
     "confidence": "…"}],
  "practices": [{"id": "dim-bulb-tester", "title": "…", "beginner": "step-by-step in plain words", "technician": "…",
     "cautions": ["…"], "sources": [...], "kind": "external | general", "confidence": "…"}],
  "debates": [{"question": "Recap everything or only what tests bad?", "positions": [{"view": "…", "argument": "…", "sources": [...]}],
     "ourRecommendationInput": "what the evidence best supports for a 28-year-old DSP-A1"}],
  "capacitorGuide": [{"use": "regulator output / supply decoupling", "recommend": ["series…"], "why": "…", "avoid": "…", "sources": [...]}],
  "prices": [{"item": "…", "spec": "…", "priceUSD": {"low": 0.0, "high": 0.0, "per": "each"}, "qtyBasis": "…",
     "url": "…", "retailer": "…", "accessed": "2026-12-03", "note": "…"}],
  "tools": [{"tier": "minimum|intermediate|advanced", "item": "…", "why": "…", "priceUSD": {"low": 0, "high": 0}, "url": "…"}],
  "effort": [{"task": "…", "hours": {"low": 0, "high": 0}, "difficulty": "beginner|intermediate|advanced", "sources": [...]}],
  "deadEnds": ["…"]
}
```
Also write `data/notes/T22c.md`: a readable brief proposing three refurbishment tiers for this amplifier
(roughly: "Service" — clean/inspect/measure, near-zero parts cost; "Preventive" — the handful of parts
most likely to fail soon; "Full restoration"), with the reasoning and what each would cost using your
sourced prices. A later agent merges this with the real bill of materials.
