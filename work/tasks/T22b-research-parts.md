# T22b — external research: semiconductors, datasheets and modern equivalents

You research the open web (use your web search and fetch tools; if a ToolSearch tool is available, use it to
load `WebSearch`/`WebFetch`). The scanned manual is being extracted by other agents; you add **sourced**
component knowledge so a repairer can identify, test and replace parts in 2026. The site labels everything
from you "external" with its URL. No claim without a URL you actually opened.

The semiconductor types used in the DSP-A1 (from the manual's parts list — treat this list as the starting
point; `data/manual/parts-*.json` and `data/manual/semiconductors.json` may appear while you work and are
the authoritative list once present, so re-check them near the end and cover anything new):

- Large-scale ICs: Yamaha YSS214 (CDSP), YSS249 (AC3PLav Dolby Digital/Pro Logic decoder), YM3436DK (DIR),
  Pioneer PM4007A (AC-3 RF demodulator), Motorola DSP56009 (DTS decoder; printed "DSPI56009"), AKM AK4324
  (DAC), AKM AK5340 (ADC), Hitachi HD64F3337YF16 (main µ-COM, H8/3337 F-ZTAT), HD6473257P10 (sub µ-COM,
  H8/325 OTP), Mitsubishi M35013-076SP (OSD), SRAM (1M-bit: M5M51008 / UM61256 types), Sanyo LC7535
  (electronic volume), LC72131? / LC78211 / LC78213 (analog switches), Toshiba TC9273N / TC9163-type
  switches, TC74HCU04 / TC74HC00 / TC74HC157 logic, MC14577 (video amp), µPD4053BC, NJM2068, µPC4570,
  NJM2904, NJM78/79 regulators, PQ05RF1 and similar, FL driver LC75710NE? (check), M51953 reset types.
- Power and small-signal transistors: 2SA1943 / 2SC5200, 2SA1837 / 2SC4793, 2SA1145 / 2SC2705,
  2SA970 / 2SC2240, 2SC1815 / 2SA1015, 2SC1845/2SC1846?, 2SA1837, 2SC2412K, 2SC3326, 2SA1037K, 2SC2603,
  2SC2878, 2SC4488 / 2SA1694?, 2SK246, DTC144/DTA144 digital transistors, 2SD/2SB types found in the list.
- Diodes: 1SS133, 1SS355, MA185, 1SS270A, MTZJ-series zeners, bridge rectifiers (S5VB20, D25SB20 /
  RBV types), 1SR139?, LEDs.
- Others: relays (types in the parts list, e.g. DH24D2-OT/M or similar), the 0.047 F 5.5 V memory-backup
  capacitor, thermistor/posistor types, crystals/resonators.

For each type (verify the exact marking against the parts files once they exist):
1. What it is, maker, package, the key ratings a repairer needs (Vceo/Ic/Pc/hFE class for transistors;
   supply and function for ICs), pinout (with which face you are looking at) — from a datasheet.
2. Production status in 2026 (active / NRND / obsolete) and where that is stated.
3. Replacement guidance that is actually documented: manufacturer-named successors (e.g. Toshiba TTA1943 /
   TTC5200), widely used equivalents with a source (e.g. KSA992/KSC1845 for 2SA970/2SC2240, KSA1381/KSC3503
   for 2SA1145/2SC2705), and the fitting caveats that matter (pin order differences such as ECB vs BCE,
   hFE rank/gain matching for pairs, Cob, package and insulation). Counterfeit warnings for power
   transistors where sources discuss them.
4. For Yamaha/Pioneer custom LSIs with no public datasheet: say so; give what is known and from where
   (other service manuals that print the same pin table, salvage sources).
5. Simple bench tests a repairer can do (diode-test readings for a BJT, how a shorted output transistor
   measures, checking a zener in circuit) — general practice with a source where possible.

Output: `data/research/semiconductors.json`
```jsonc
{
  "_doc": "...", "_task": "T22b", "searchedOn": "2026-12-03",
  "parts": [{
    "type": "2SC5200", "aka": ["C5200", "TTC5200"], "category": "power transistor (NPN)", "maker": "Toshiba",
    "usedFor": "output stage (as marked on the DSP-A1 schematic) — fill from the manual data if available",
    "summary": {"beginner": "…", "technician": "…"},
    "ratings": {"Vceo": "230 V", "Ic": "15 A", "Pc": "150 W", "hFE": "…", "fT": "…"},
    "package": "TO-3P(L) / 2-21F1A", "pinout": "1 Base, 2 Collector, 3 Emitter — viewed from the front (marked face), leads down",
    "status": "…", "replacements": [{"type": "TTC5200", "relation": "manufacturer successor | common equivalent | functional substitute",
                                      "caveats": "…", "sources": [{"url": "…", "title": "…"}]}],
    "benchTest": "…", "counterfeitNote": "…",
    "sources": [{"url": "https://…", "title": "…", "type": "datasheet | manufacturer | distributor | forum", "quote": "≤ 25 words"}],
    "confidence": "high | medium | low"
  }],
  "general": [{"topic": "matching output transistors", "text": "…", "sources": [...], "kind": "external"}],
  "deadEnds": ["types with no public data found"]
}
```
Prioritise by repair relevance: output/driver/pre-driver transistors, protection and muting transistors,
regulators, relays, DAC/ADC/DIR/decoder ICs, the microcomputers. Do not fabricate ratings: if you did not
open a datasheet for it, leave the field out. Also write `data/notes/T22b.md` (summary + search log).
