#!/usr/bin/env python3
"""T22c builder: counts wear parts from data/manual/parts-*.json, applies sourced prices,
writes data/research/refurbishment.json. Run from project root: python3 -I work/tmp/T22c-build.py"""
import json, re, collections

ACC = "2026-12-03"
rows = []
for f in "abcd":
    d = json.load(open(f"data/manual/parts-{f}.json"))
    for r in d["rows"]:
        r["_file"] = f"data/manual/parts-{f}.json"
        rows.append(r)

def uf(v):
    m = re.match(r"([\d.]+)\s*(µF|pF|nF|F)", v or "")
    return float(m.group(1)) * {"µF": 1, "nF": 1e-3, "pF": 1e-6, "F": 1e6}[m.group(2)]

def volts(v):
    return float(re.match(r"([\d.]+)", v).group(1))

def refkey(s):
    return int(re.sub(r"\D", "", s) or 0)

def srcof(r):
    s = r["src"]
    if isinstance(s, list):
        return {"pdfPage": s[0], "bbox": s[1:5]}
    return s

# ---------------------------------------------------------------- electrolytic census
el = [r for r in rows if r.get("type") == "C.EL"]
BOARDS = ["FUNCTION", "MAIN", "DSP", "VIDEO", "TONE CONTROL"]

# price classes, anchored on page-read DigiKey prices below (see `prices`)
def pclass(r):
    c, v = uf(r["value"]), volts(r["rating"])
    if r["board"] == "FUNCTION" and r["ref"] == "C21":
        return "F-supercap"
    if c >= 20000:
        return "E-reservoir-snapin"
    if c >= 4700 and v >= 35:
        return "D-snapin-4700-50V"
    if c >= 2200:
        return "C-large-radial"
    if c >= 100 or v >= 100:
        return "B-medium"
    return "A-small"

CLASS = {
    "A-small": {"what": "≤ 47 µF, ≤ 63 V radial (signal coupling, decoupling)",
                "low": 0.19, "high": 0.82,
                "anchor": ["p-47u50-fr", "p-47u50-upv"],
                "basis": "low = Panasonic EEU-FR1H470B at qty 100 ($0.1873); high = Nichicon UPV1H470MGD1TD at qty 1 ($0.82). Same size class; values 0.1–47 µF price alike."},
    "B-medium": {"what": "100–1000 µF ≤ 35 V, and 10–47 µF at 100 V",
                 "low": 0.52, "high": 1.22,
                 "anchor": ["p-1000u6v3", "p-1000u16", "p-100u63-fr", "p-470u50-upw"],
                 "basis": "low = Nichicon UHE0J102MPD 1000 µF 6.3 V ($0.52) and EEU-FR1J101 100 µF 63 V at qty 50 ($0.52); high = Nichicon UPW1H471MHD 470 µF 50 V at qty 1 ($1.22). The 100 V small values were not priced individually; they are assumed to fall inside this band (unverified)."},
    "C-large-radial": {"what": "2200–6800 µF, 6.3–25 V radial",
                       "low": 1.45, "high": 4.20,
                       "anchor": ["p-6800u16-uvz", "p-6800u16-upw", "p-4700u25-uhe"],
                       "basis": "low = Nichicon UVZ1C682MHD at qty 100 ($1.4495); high = Nichicon UHE1E472MHD 4700 µF 25 V ($4.20, qty tier not shown)."},
    "D-snapin-4700-50V": {"what": "4700 µF 50 V (replacing 45 V) snap-in",
                          "low": 2.67, "high": 4.83,
                          "anchor": ["p-4700u50-lgu"],
                          "basis": "Nichicon LGU1H472MELZ: $4.83 qty 1, $2.6692 qty 50 (backordered on the access date)."},
    "E-reservoir-snapin": {"what": "27,000 µF 80 V snap-in (replacing 27,000 µF 71 V main reservoir)",
                           "low": 37.39, "high": 42.29,
                           "anchor": ["p-27000u80-85", "p-27000u80-105"],
                           "basis": "Cornell Dubilier 382LX273M080B082VS (85 °C, 50×82 mm) $37.39 and 383LX273M080B102VS (105 °C, 50×107 mm) $42.29, qty 1."},
    "F-supercap": {"what": "0.047 F 5.5 V memory back-up capacitor",
                   "low": 3.07, "high": 3.07,
                   "anchor": ["p-supercap"],
                   "basis": "Cornell Dubilier EDC473Z5R5V: $3.07 at quantity 1 (one C21 is needed, so the single-unit budget uses it); the $1.6341 quantity-100 price is kept only in the supplier row `p-supercap` (its quantity-break note)."},
}

census = []
for b in BOARDS:
    c = collections.Counter((r["value"], r["rating"]) for r in el if r["board"] == b)
    items = []
    for (val, rat), n in sorted(c.items(), key=lambda kv: (uf(kv[0][0]), volts(kv[0][1]))):
        rs = sorted([r for r in el if r["board"] == b and r["value"] == val and r["rating"] == rat], key=lambda r: refkey(r["ref"]))
        mk = sorted({tuple(r["markets"]) for r in rs if r.get("markets")})
        it = {"value": val, "rating": rat, "count": n, "refs": [r["ref"] for r in rs],
              "partNos": sorted({r["partNo"] for r in rs}), "priceClass": pclass(rs[0])}
        if mk:
            it["marketNote"] = "Some refs fitted only in markets " + ", ".join("".join(m) for m in mk) + ": " + ", ".join(r["ref"] for r in rs if r.get("markets"))
        items.append(it)
    census.append({"board": b, "total": sum(c.values()), "byValue": items})

total_el = len(el)
mkt_el = [r for r in el if r.get("markets")]

# ---------------------------------------------------------------- other wear parts
def grab(types):
    out = []
    for r in rows:
        if r.get("type") in types:
            o = {"board": r["board"], "ref": r["ref"], "partNo": r["partNo"], "type": r["type"], "desc": r.get("desc")}
            if r.get("model"): o["model"] = r["model"]
            if r.get("markets"): o["markets"] = "".join(r["markets"])
            if r.get("safety"): o["safety"] = True
            o["src"] = srcof(r)
            out.append(o)
    return out

wear = {
    "relays": {"rows": grab({"RELAY"}),
               "count": "4 speaker relays on MAIN (RY301, RY302, RY304 = DH24D2-OT/M, part KC002020; RY303 = DH24D2-OT/M2, part VK438300) + 1 power relay RY101 on VIDEO whose type depends on market (DH12D1-O/M for R,T; VS-12MB-NR for U,C,A,B,G; both safety-marked).",
               "note": "RY303 has a different part number (…/M2) from the other three; the difference is not explained in the list. Replace like-for-like or confirm on the schematic before substituting."},
    "fuses": {"rows": grab({"FUSE"}),
              "count": "MAIN F101, F102 (4 A; 250 V part VT943100 for R,T,A,B,G; part VU079100 printed '4A 125A(UC)' for U,C; a misprint: the market fuse table on the MAIN schematic (pdfPage 61) gives 4A125V, VU07910). The pdfPage 61 table marks the R,T,A,B,G fuse T4.0AL250 (time-delay, low breaking capacity) with code KB00079, which does not match the parts-list VT943100; confirm the part with Yamaha. VIDEO F101/F102: market-specific (T5.0A 250V, TH2.5A 250V, 12A 250V). All safety-marked.",
              "note": "Fuses are only replaced with the exact rating and type for the unit's market (the safety mark). The fuse is not a wear part; a blown fuse is a symptom."},
    "fuseHolders": {"count": "8 HOLDER.FUS rows (EYF-52BC: MAIN CB102, CB103, CB105, CB106; VIDEO CB105–CB108, market-dependent) + 2 CLIP.FUSE (EYF64BC, VIDEO CB104, CB106 for U,C,R,T)",
                    "note": "Clips can lose grip or tarnish; clean and check tension (general practice)."},
    "trimmers": {"rows": grab({"VR.TRIM"}),
                 "count": "7 idling-current trimmers: MAIN VR301–VR305 (B330Ω, part VJ692700); VIDEO VR301, VR302 (B470Ω, part VJ692800). Plus 1 trimmer capacitor DSP D12 (KV1851-TL, listed as C.TRIM).",
                 "note": "Do not spray or replace; re-set idling current after any work on the power amplifiers."},
    "backupCapacitor": {"rows": [o for o in grab({"C.EL"}) if o["board"] == "FUNCTION" and o["ref"] == "C21"],
                        "count": "1: FUNCTION C21, 47000µF 5.5V (0.047 F), part VU545000."},
    "fan": {"count": "1 DC fan motor in the exploded-view parts list: ref 18, part printed V2063800 (reads like VZ063800 in this typeface; not confirmed), 'DC FAN MOTOR', type 'DC MMS-06D24DU-ROE'. Also ref 65 SUPPORT FAN, ref 94 CUSHION FAN, ref 95 PLATE FAN COVER (UC).",
            "src": {"pdfPage": 82, "note": "row 18 of the mechanical parts list; fan cushion/cover rows on pdfPage 83"},
            "sizeInference": {"text": "The type code '06D24' suggests a 60 mm-class, 24 V fan (sibling Melco-style types MMF-06D24… are 60×60×25 mm, 24 V on retailer listings). Not confirmed: measure the frame and read the label before buying.",
                              "kind": "derived", "basis": "type-code pattern + https://www.newegg.com/p/1YF-01C4-00D98 (MMF-06D24DM-AC4, 60×60×25 mm, 24 V)", "confidence": "low"},
            "note": "The block diagram/PCB data mention a FAN connector on the VIDEO/power-supply board ('FROM: FAN'). Fan control voltage was not checked; a replacement must also start reliably at whatever reduced voltage the control circuit gives at low temperature."},
    "fusibleResistors": {"rows": grab({"R.FUS"}),
                         "count": "36 R.FUS rows: MAIN 31 (all safety-marked), VIDEO 5 (R103 R,T only; R319, R330 not safety-marked; R338, R349 safety-marked).",
                         "note": "Check them with the meter (power off); they are designed to open on overload. Replace only with the same R.FUS type, never an ordinary resistor."},
    "controls": {"rows": grab({"VR", "VR.MTR", "SW.TACT", "SW.SLIDE", "SW.PUSH", "SW.RT", "SW.RT.ENC", "JACK.PHONE"}),
                 "count": "Pots: TONE CONTROL VR801 16KΩ, VR802 20KΩ, VR803 MN30KΩ; motor volume pot FUNCTION VR101 RK16Y18MCL. Switches: 9 tact (DSP SW901–909, SKHVAA), 3 slide (MAIN SW301 SSAA22 R,T only; MAIN SW303 ESD-2764; DSP SW701 SL14-22AM5F C only, safety-marked), push SW801 SPUN12, rotary SW803 SRRM17, encoder SW301 EC16B12202 (all TONE CONTROL), headphone jack JK802 HLJ5307.",
                 "note": "Scratchy pots and intermittent switches are cleaned first; replacement only if cleaning fails."},
    "thermal": {"rows": grab({"POSISTOR"}),
                "count": "1 posistor VIDEO TH601 PTH9M04 BE (90°C): the heat-sink temperature sensor feeding the CPU's THM protection input (see data/notes/T05.md).",
                "note": "Not a wear part; leave alone unless thermal protection trips falsely."},
    "speakerTerminals": {"count": "MAIN TE551, TE552 (8P; VJ792600 for U,C,R,T,A; VV452500 for B,G)", "note": "Clean with contact cleaner; check for loose screw posts."},
    "display": {"rows": grab({"FL.DSPLY"}), "count": "1 fluorescent display V901 32-BT-04G on DSP board",
                "note": "Flicker on this model is reported as cracked solder joints on its pins (Bughunter video), not tube wear. No replacement tube source was searched."},
    "icSocket": {"count": "1 SOCKET.IC DSP CB11 CLC3064-0101", "note": "Reseat once if the DSP misbehaves (general)."},
}

# ---------------------------------------------------------------- prices
def P(id, item, spec, low, high, per, qty, url, retailer, verification, note="", partNo=None, status=None):
    o = {"id": id, "item": item, "spec": spec, "priceUSD": {"low": low, "high": high, "per": per}, "qtyBasis": qty,
         "url": url, "retailer": retailer, "accessed": ACC, "verification": verification}
    if partNo: o["partNo"] = partNo
    if status: o["status"] = status
    if note: o["note"] = note
    return o

PR = "page-read (product page fetched; figures from an automatic extract of a truncated page; re-check before ordering)"
SN = "search-snippet only (the search index showed this price; the page itself was not read); treat as indicative"

prices = [
    P("p-supercap", "Memory back-up capacitor (replaces FUNCTION C21)", "0.047 F, 5.5 V, through-hole, 11.5 mm dia × 13 mm, 5 mm lead spacing, 1000 h @ 70 °C", 3.07, 3.07, "each",
      "qty 1 $3.07; qty 10 $2.126; qty 100 $1.6341", "https://www.digikey.com/en/products/detail/cornell-dubilier-knowles/EDC473Z5R5V/10412873", "DigiKey", PR,
      "Check the original's lead spacing and height before ordering; the coin-type EDC series comes in several lead styles (suffixes C, H, V).", "Cornell Dubilier EDC473Z5R5V", "Active"),
    P("p-27000u80-85", "Main reservoir capacitor (MAIN C111/C112), 85 °C option", "27,000 µF 80 V snap-in, 5-lead, 50 × 82 mm, 3000 h @ 85 °C", 37.39, 37.39, "each",
      "qty 1", "https://www.digikey.com/en/products/detail/cornell-dubilier-knowles/382LX273M080B082VS/2256593", "DigiKey", PR,
      "Read from a DigiKey keyword search result (https://www.digikey.com/en/products/result?keywords=27000uF%2080V). Pin count and pitch must match the board: the original's pin layout was not checked.", "Cornell Dubilier 382LX273M080B082VS", "Active"),
    P("p-27000u80-105", "Main reservoir capacitor (MAIN C111/C112), 105 °C option", "27,000 µF 80 V snap-in, 5-lead, 50 × 107 mm, 3000 h @ 105 °C", 42.29, 42.29, "each",
      "qty 1", "https://www.digikey.com/en/products/detail/cornell-dubilier-knowles/383LX273M080B102VS/2256640", "DigiKey", PR,
      "107 mm tall: check head-room under the cover before choosing it. Only 19 in stock on the access date.", "Cornell Dubilier 383LX273M080B102VS", "Active"),
    P("p-22000u80", "Alternative reservoir value", "22,000 µF 80 V snap-in, 5-lead, 50 × 65 mm, 3000 h @ 85 °C", 26.72, 38.56, "each",
      "qty 1 $38.56; qty 18 $28.23; qty 54 $26.72", "https://www.digikey.com/en/products/detail/cornell-dubilier-knowles/382LX223M080B062VS/2256592", "DigiKey", PR,
      "Shown for comparison only; the like-for-like 27,000 µF parts above cost about the same.", "Cornell Dubilier 382LX223M080B062VS", "Active"),
    P("p-4700u50-lgu", "4700 µF snap-in (replaces MAIN C113/C114, 4700 µF 45 V)", "4700 µF 50 V, 22 × 47 mm, 10 mm spacing, 3000 h @ 105 °C", 2.67, 4.83, "each",
      "qty 1 $4.83; qty 10 $3.301; qty 50 $2.6692", "https://www.digikey.com/en/products/detail/nichicon/LGU1H472MELZ/2540634", "DigiKey", PR,
      "0 in stock on the access date (250 expected 16 Dec 2026; 44-week factory lead time). Case diameter of the originals not checked.", "Nichicon LGU1H472MELZ", "Active"),
    P("p-6800u16-uvz", "6800 µF 16 V radial (replaces VIDEO C210–C214)", "6800 µF 16 V, 16 × 37 mm, 7.5 mm spacing, 2000 h @ 105 °C", 1.45, 2.99, "each",
      "qty 1 $2.99; qty 10 $1.995; qty 100 $1.4495", "https://www.digikey.com/en/products/detail/nichicon/UVZ1C682MHD/589032", "DigiKey", PR, "", "Nichicon UVZ1C682MHD", "Active"),
    P("p-6800u16-upw", "6800 µF 16 V radial, low-impedance long-life option", "6800 µF 16 V, 18 × 35.5 mm, 7.5 mm spacing, 8000 h @ 105 °C", 2.05, 4.07, "each",
      "qty 1 $4.07; qty 10 $2.762; qty 100 $2.0507", "https://www.digikey.com/en/products/detail/nichicon/UPW1C682MHD/589546", "DigiKey", PR,
      "Marked 'Not For New Designs'; DigiKey lists UPJ1C682MHD as similar ($3.22).", "Nichicon UPW1C682MHD", "Not For New Designs"),
    P("p-4700u25-uhe", "4700 µF 25 V radial (replaces VIDEO C206/C208)", "4700 µF 25 V radial (UHE: 10000 h @ 105 °C per a distributor listing)", 4.20, 4.20, "each",
      "price shown in search result; quantity tier not stated", "https://www.digikey.com/en/products/result?keywords=UHE1E472MHD", "DigiKey", PR,
      "Product path shown: /en/products/detail/nichicon/UHE1E472MHD/589313.", "Nichicon UHE1E472MHD"),
    P("p-470u50-upw", "Medium radial, price anchor", "470 µF 50 V, 12.5 × 20 mm, 7000 h @ 105 °C", 0.54, 1.22, "each",
      "qty 1 $1.22; qty 10 $0.78; qty 100 $0.5366", "https://www.digikey.com/en/products/detail/nichicon/UPW1H471MHD/589652", "DigiKey", PR,
      "Not For New Designs. Used here as the upper anchor of the 'medium' class.", "Nichicon UPW1H471MHD", "Not For New Designs"),
    P("p-100u63-fr", "Medium radial, price anchor", "100 µF 63 V, 10 × 14 mm, 6000 h @ 105 °C (Panasonic FR)", 0.52, 1.09, "each",
      "qty 1 $1.09; qty 10 $0.69; qty 50 $0.5238", "https://www.digikey.com/en/products/detail/panasonic-industry/EEU-FR1J101/3072282", "DigiKey", PR, "", "Panasonic EEU-FR1J101", "Active"),
    P("p-1000u6v3", "1000 µF 6.3 V radial (FUNCTION C2/C22/C23, VIDEO ×8)", "1000 µF 6.3 V radial (Nichicon UHE)", 0.52, 0.52, "each",
      "qty 1 (tiers not shown)", "https://www.digikey.com/en/products/result?keywords=UHE0J102MPD", "DigiKey", PR,
      "Product path shown: /en/products/detail/nichicon/UHE0J102MPD/589208.", "Nichicon UHE0J102MPD"),
    P("p-1000u16", "1000 µF 16 V radial (VIDEO C215/C216)", "1000 µF 16 V radial (Nichicon UHE)", 0.97, 0.97, "each",
      "quantity tier not stated", "https://www.digikey.com/en/products/result?keywords=UHE1C102MPD", "DigiKey", PR,
      "Product path shown: /en/products/detail/nichicon/UHE1C102MPD/589267.", "Nichicon UHE1C102MPD"),
    P("p-47u50-fr", "Small radial, price anchor", "47 µF 50 V, 6.3 × 12.7 mm, 5000 h @ 105 °C (Panasonic FR)", 0.19, 0.47, "each",
      "qty 1 $0.47; qty 10 $0.287; qty 100 $0.1873", "https://www.digikey.com/en/products/result?keywords=EEU-FR1H470B", "DigiKey", PR,
      "0 in stock on the access date (2,000 expected 12 Feb 2027).", "Panasonic EEU-FR1H470B", "Active"),
    P("p-47u50-upv", "Small radial, price anchor", "47 µF 50 V, 8 × 13 mm, 5000 h @ 105 °C", 0.35, 0.82, "each",
      "qty 1 $0.82; qty 10 $0.516; qty 100 $0.347", "https://www.digikey.com/en/products/detail/nichicon/UPV1H470MGD1TD/4320993", "DigiKey", PR,
      "Not For New Designs.", "Nichicon UPV1H470MGD1TD", "Not For New Designs"),
    P("p-10u50-uhe", "Small radial, price anchor", "10 µF 50 V radial (Nichicon UHE)", 0.08, 0.08, "each",
      "$0.07864 shown; quantity tier not stated (probably a reel tier)", "https://www.digikey.com/en/products/result?keywords=UHE1H100MDD", "DigiKey", PR,
      "Indicates how cheap the smallest values are in volume; single pieces will cost more.", "Nichicon UHE1H100MDD"),
    P("p-relay-g2r", "24 V DPDT PCB relay: PRICE-CLASS EXAMPLE ONLY", "Omron/Aratas G2R-2 DC24, DPDT 5 A, 24 V DC coil", 5.61, 6.30, "each",
      "qty 1 $6.30; qty 10 $5.61", "https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/G2R-2-DC24/368766", "DigiKey", PR,
      "NOT a verified drop-in for the original DH24D2-OT/M: no data sheet for the original was found, so coil voltage, contact rating and pin layout must be read from the old relay and the board before choosing any substitute.", "G2R-2 DC24", "Active"),
    P("p-tta1943", "Output transistor (only if one has failed)", "Toshiba TTA1943(Q), PNP 230 V 15 A 150 W TO-3P(L)", 2.75, 4.19, "each",
      "qty 1 $4.19; qty 10 $2.75", "https://www.digikey.com/en/products/detail/toshiba-semiconductor-and-storage/TTA1943-Q/2520939", "DigiKey", PR,
      "72 in stock; DigiKey says backorders not accepted (constrained supply). Toshiba lists it 'Not Recommended for New Design' (see data/research/semiconductors.json).", "TTA1943(Q)", "Active at DigiKey; NRND at Toshiba"),
    P("p-ttc5200", "Output transistor (only if one has failed)", "Toshiba TTC5200(Q), NPN complement", 2.19, 3.35, "each",
      "Mouser 757-TTC5200Q: qty 1 $3.35, qty 10 $2.19: as reported by an aggregator, date unknown", "https://www.findchips.com/search/tc520", "Mouser (via FindChips aggregator)", SN,
      "Mouser's own page could not be reached (timeouts). Re-check at mouser.com.", "TTC5200(Q)"),
    P("p-fan-60", "60 × 25 mm 24 V fan: candidate if the original is confirmed 60 mm / 24 V", "Sunon MF60252VX-1000U-A99, 60×60×25 mm, 24 V DC", 9.71, 11.98, "each",
      "qty 1 $11.98; qty 10 $9.709", "https://www.digikey.com/en/products/detail/sunon-fans/MF60252VX-1000U-A99/6198985", "DigiKey", PR,
      "Airflow/noise not checked against the original; confirm frame size, voltage, connector and start-up voltage first.", "Sunon MF60252VX-1000U-A99", "Active"),
    P("p-fuse-4a-t", "5 × 20 mm 4 A 250 V time-lag fuse (spare for MAIN F101/F102, R/T/A/B/G models)", "Littelfuse 0218004.MXP (time-lag)", 1.19, 1.56, "each",
      "qty 1 $1.56; qty 10 $1.191", "https://www.digikey.com/en/products/detail/littelfuse-inc/0218004-MXP/777602", "DigiKey", PR,
      "The parts list prints only '4A 250V', but the market fuse table on the MAIN schematic (pdfPage 61) marks the R,T,A,B,G fuse T4.0AL250: T = time-delay, L = low breaking capacity (glass body). This Littelfuse 218 is time-lag and glass-bodied; still confirm against the marking on the original fuse cap. U,C models use 4 A 125 V (VU079100).", "0218004.MXP", "Active"),
    P("p-fuse-4a-f", "5 × 20 mm 4 A 250 V fast-acting fuse (alternative)", "Littelfuse 0217004.MXP (fast)", 0.44, 0.57, "each",
      "qty 1 $0.57; qty 10 $0.438", "https://www.digikey.com/en/products/detail/littelfuse-inc/0217004-MXP/777547", "DigiKey", PR, "Not the characteristic marked on the schematic (T4.0AL250 = time-delay). Do not substitute a fast fuse for MAIN F101/F102.", "0217004.MXP", "Active"),
    P("p-deoxit-d5-dk", "Contact cleaner, DeoxIT D5 spray (5 oz)", "CAIG D5S-6", 23.95, 23.95, "each", "qty 1", "https://www.digikey.com/en/products/detail/caig-laboratories-inc/D5S-6/17736892", "DigiKey", PR, "", "D5S-6", "Active"),
    P("p-deoxit-d5-ifixit", "Contact cleaner, DeoxIT D5 spray (5 oz)", "CAIG D5S-6", 19.99, 19.99, "each", "qty 1", "https://www.ifixit.com/products/deoxit-d5-spray", "iFixit", PR, "", "D5S-6"),
    P("p-ipa", "99.9 % isopropyl alcohol, aerosol 450 g", "MG Chemicals 824-450G", 16.06, 18.25, "each", "qty 1 $18.25; qty 12 $16.06", "https://www.digikey.com/en/products/detail/mg-chemicals/824-450G/1884995", "DigiKey", PR,
      "The 824-450G aerosol is not sold in the EU/UK (MG Chemicals data sheet); a bottle of electronics-grade IPA is equivalent.", "824-450G", "Active"),
    P("p-thermal", "Thermal compound (only if a transistor is removed)", "Wakefield 120-2, silicone/zinc-oxide, 2 oz jar", 11.69, 11.69, "each", "qty 1",
      "https://www.digikey.com/en/products/filter/thermal-adhesives-epoxies-greases-pastes/220", "DigiKey", SN,
      "Price seen only in a search snippet for the DigiKey 120-2 listing; the guessed product URL opened a different product, so the category page is cited.", "Wakefield 120-2"),
    P("p-braid", "Desoldering braid", "Chemtronics Soder-Wick 40-4-5, 2.79 mm × 1.5 m, no-clean", 7.00, 8.04, "each", "qty 1 $8.04; qty 10 $6.999", "https://www.digikey.com/en/products/detail/chemtronics/40-4-5/768496", "DigiKey", PR, "", "40-4-5", "Active"),
    P("p-pump", "Desoldering pump", "Engineer solder sucker (now model SS-03)", 17.55, 19.50, "each", "1–9 $19.50; 10+ $17.55", "https://www.adafruit.com/product/1597", "Adafruit", PR, "Out of stock on the access date.", "Engineer SS-03"),
    P("p-pinecil", "Temperature-controlled soldering iron (budget)", "PINE64 Pinecil V2", 25.99, 35.99, "each", "community price $25.99, retail $35.99", "https://pine64.com/product/pinecil-smart-mini-portable-soldering-iron/", "PINE64 store", PR,
      "Needs a USB-C PD or DC power supply (not included in the price; not checked).", "PINECIL-BB2"),
    P("p-hakko", "Temperature-controlled soldering station", "Hakko FX-888DX", 129.95, 133.81, "each", "DigiKey qty 1 $133.81; SparkFun $129.95", "https://www.digikey.com/en/products/detail/american-hakko-products-inc/FX888DX-010BY/24390014", "DigiKey (also SparkFun https://www.sparkfun.com/hakko-fx-888dx-soldering-station.html)", PR, "120 V version.", "FX888DX-010BY", "Active"),
    P("p-esr70", "In-circuit ESR meter", "Peak Atlas ESR70", 117.06, 117.06, "each", "qty 1", "https://www.digikey.com/en/products/detail/peak-electronic-design-limited/ESR70/9687220", "DigiKey", PR, "", "ESR70", "Active"),
    P("p-ut33b", "Basic digital multimeter with 200 mV DC range", "UNI-T UT33B+", 12.00, 12.00, "each", "qty 1", "https://www.tme.com/id/en/details/ut33b+/portable-digital-multimeters/uni-t/", "TME", SN,
      "Search snippet only. Any meter with a 200 mV DC range (0.1 mV resolution) is enough for the 2.5–6 mV idling-current reading; a better meter (e.g. Fluke) costs several times more but was not priced from a verified page.", "UT33B+"),
    P("p-variac", "Variable autotransformer (variac), 0–130 V 3 A bench unit", "Parts Express 120-840", 56.98, 56.98, "each", "qty 1", "https://www.parts-express.com/3A-Variac-0-130-VAC-120-840", "Parts Express", SN,
      "Page fetch returned an empty page; price from search snippet. 120 V mains only. A 3 A unit is under-sized for full-power use of a 500 W amplifier but adequate for slow bring-up at idle (general).", "120-840"),
    P("p-variac-staco", "Variable autotransformer, panel-mount, 120 V 3 A (authorised distributor)", "Staco 291", 330.00, 330.00, "each", "qty 1", "https://www.digikey.ca/en/products/detail/staco-energy-products-company/291/3608477", "DigiKey", SN,
      "Search snippet only, from the DigiKey Canada page, the currency of the $330 figure was not confirmed. Shows that branded variacs at authorised distributors cost far more than hobby units.", "Staco 291"),
]
pmap = {p["id"]: p for p in prices}

# ---------------------------------------------------------------- tier costing
def cost_of(sel):
    by = collections.Counter(pclass(r) for r in sel)
    lines, lo, hi = [], 0.0, 0.0
    for k in sorted(by):
        c = CLASS[k]
        lines.append({"priceClass": k, "count": by[k], "unitUSD": {"low": c["low"], "high": c["high"]},
                      "subtotalUSD": {"low": round(by[k] * c["low"], 2), "high": round(by[k] * c["high"], 2)}})
        lo += by[k] * c["low"]; hi += by[k] * c["high"]
    return lines, round(lo, 2), round(hi, 2)

full_sel = [r for r in el if not r.get("markets")]          # 359 fitted in every market
supply_sel = [r for r in el if (r["board"] == "MAIN" and r["ref"] not in ("C111", "C112"))
              or (r["board"] != "MAIN" and uf(r["value"]) >= 220 and not (r["board"] == "FUNCTION" and r["ref"] == "C21"))]
supply_sel = [r for r in supply_sel if not r.get("markets")]
rec_lines, rec_lo, rec_hi = cost_of(supply_sel)
full_lines, full_lo, full_hi = cost_of(full_sel)
rec_by_board = collections.Counter(r["board"] for r in supply_sel)

out = {
    "_doc": ("T22c refurbishment research for the Yamaha DSP-A1. Everything with a URL is kind 'external'; "
             "bench practice with no specific source is kind 'general' with a confidence; counts taken from the factory parts list are kind 'derived' with basis = the parts files. "
             "Schema follows work/tasks/T22c-research-refurb.md (agingMechanisms, practices, debates, capacitorGuide, prices, tools, effort, deadEnds) with these additions: "
             "`bomCensus` (electrolytic capacitors per board by value/voltage, counted from data/manual/parts-a..d.json, with refs, Yamaha part numbers and the price class used), "
             "`wearParts` (relays, fuses, trimmers, back-up capacitor, fan, fusible resistors, controls, thermal sensor, terminals, display, socket; counted the same way, each row with its parts-list src), "
             "`priceClasses` (how each capacitor size class is priced, with the page-read anchors), `tiers` (essential / recommended / full: parts and counts, cost ranges computed from the census × price classes, tools, time, skill, risk), "
             "`notWorthDoing`, `firstPowerUp` (with `audience`, `neverTouch`), `cleaning`, `idlingCurrent` (procedure follows the settled safe order: discharge, meter on with power off, watch from switch-on, stop on 0 mV / fast rise, then warm up and adjust; marked `audience: qualified technician`); each tier may carry `ownerSafeWork` and `qualifiedOnlyWork` (re-set procedure, values from data/manual/adjustments.json pdfPage 10). "
             "Each price row has `verification`: 'page-read' (product page fetched on the access date) or 'search-snippet' (price seen only in a search index; indicative). "
             "Prices are USD from the US storefronts unless stated, accessed 2026-12-03, single-piece unless a quantity is given; they drift, so ranges not point values are used in the tiers. "
             "Known-faults output from T22a had not landed in data/research/ when this was written (only a checkpoint note, data/notes/T22a.md); the Bughunter video summary (data/research/video-bughunter.json) is the only unit-specific fault evidence used."),
    "_task": "T22c",
    "_pages": [5, 10, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 82, 83],
    "searchedOn": ACC,
    "inputsUsed": ["data/manual/parts-a.json", "data/manual/parts-b.json", "data/manual/parts-c.json", "data/manual/parts-d.json",
                   "data/manual/adjustments.json", "data/manual/specs.json", "data/research/video-bughunter.json", "data/research/semiconductors.json",
                   "work/ocr/p-82.txt, p-83.txt + page images (fan rows of the mechanical parts list)"],
}

out["bomCensus"] = {
    "kind": "derived", "basis": "Every row with type 'C.EL' in data/manual/parts-a.json … parts-d.json, keyed by board + ref (no duplicate board+ref among C.EL rows).", "confidence": "high",
    "totalElectrolytics": total_el,
    "fittedInAllMarkets": total_el - len(mkt_el),
    "marketOnly": [{"board": r["board"], "ref": r["ref"], "desc": r["desc"], "markets": "".join(r["markets"])} for r in mkt_el],
    "byBoard": census,
    "summary": {b["board"]: b["total"] for b in census},
    "distinctValueVoltagePairs": len({(r["value"], r["rating"]) for r in el}),
    "notElectrolytic": "Film (C.MYLAR 93, C.POL 63, C.PP 55, C.POLY 8, C.MYLAR.ML 17), ceramic (C.CE.M.CHP 193, C.CE.TUBLR 34, C.CE 17, C.CE.SMI 4) and mica (C.MICA 29) capacitors are not wear parts and are excluded (general practice, see notWorthDoing).",
}
out["wearParts"] = wear
out["priceClasses"] = CLASS

# ---------------------------------------------------------------- aging mechanisms
S = lambda url, title, typ, quote=None: {k: v for k, v in {"url": url, "title": title, "type": typ, "quote": quote}.items() if v}
CHEMI = S("https://www.chemi-con.co.jp/en/faq/detail.php?id=29BDBH5", "Lifetime of Aluminum Electrolytic Capacitors: Nippon Chemi-Con FAQ", "manufacturer FAQ")
REESE = "https://www.nmr.mgh.harvard.edu/~reese/electrolytics/"
VID = "https://www.youtube.com/watch?v=i4gIRO4OwXs"

out["agingMechanisms"] = [
    {"id": "electrolytic-drying", "component": "aluminium electrolytic capacitors (361 in this unit)",
     "what": "The liquid inside each can slowly escapes through the rubber seal. Less liquid means less capacitance and more internal resistance, so supplies get noisier and coupling caps start to colour or block the sound. Heat speeds this up a lot.",
     "symptoms": ["hum or buzz", "noise or motor-boating in one section", "regulator outputs that ripple or sag", "intermittent faults that change as the unit warms", "bulging tops or brown residue at the base"],
     "likelihood": "high", "consequence": "Mostly gradual performance loss; in supplies it can stress regulators and digital circuits; a shorting cap can blow fuses.",
     "whereFirst": "Small caps next to hot parts (heat sinks, regulators, power resistors) and caps carrying ripple current in power supplies age fastest; big reservoir caps run cool and often survive (general practice consistent with the manufacturer temperature rule).",
     "sources": [dict(CHEMI, quote="affected mainly by the loss of electrolyte as the result of diffusion through the rubber seal materials"),
                 dict(CHEMI, quote="the lifetime is approximately halved for every 10°C rise in ambient temperature")],
     "kind": "external", "confidence": "high (mechanism); medium (which positions fail first)"},
    {"id": "storage-oxide-degradation", "component": "aluminium electrolytic capacitors after years unpowered",
     "what": "While unused, the thin oxide insulating layer inside an electrolytic slowly weakens. On first power-up it re-forms, drawing extra leakage current and warming the cap. Done gently this heals it; done suddenly it can overheat or vent a weak cap.",
     "symptoms": ["high current draw at first switch-on that falls over minutes", "a cap that gets warm", "fuse blowing on a unit that worked when stored"],
     "likelihood": "medium", "consequence": "Often tolerable if power is applied under current limiting, but not guaranteed harmless; a reason to make the first power-up a current-limited, monitored one (qualified person).",
     "whereFirst": "Highest-voltage caps (main reservoir C111/C112 on the ±rails).",
     "sources": [S("https://forum.digikey.com/t/faq-aluminum-caps-storage-chemi-con/40871", "FAQ – Aluminum Caps & Storage (Chemi-con), DigiKey TechForum", "manufacturer guidance (reposted by distributor)", "While it depends on the product, storage limits are 2 to 3 years."),
                 S(REESE, "Strategies to Repair or Replace Old Electrolytic Capacitors (T. Reese)", "restoration guide", "each capacitor is slowly brought up to working voltage by slowly raising the line voltage to the power supply")],
     "kind": "external", "confidence": "medium"},
    {"id": "backup-supercap-leak", "component": "memory back-up capacitor FUNCTION C21 (47000 µF / 0.047 F 5.5 V)",
     "what": "A small 'super capacitor' keeps the settings alive when the amp is unplugged. With age it stops holding charge and can leak a corrosive electrolyte onto the board. On the one unit filmed (Bughunter, 2014) the repairer found residue on C21 and visible damage to the chip next to it (IC5, LC78213), and said at 11:00 that he was not sure whether the damage came from the C21 electrolyte or something else. The unit's settings were kept after C21 was replaced, and main L/R audio and the second display line came back after IC5 was replaced. Those are two separate repairs with separate observations; that C21's electrolyte destroyed IC5 is a hypothesis, and how often it happens is unknown.",
     "symptoms": ["settings lost within minutes or hours of unplugging", "brown crust or residue under/around C21", "main L/R silent with mute not working on them", "second display line blank"],
     "likelihood": "high (the part is ~28 years old)", "consequence": "A cheap part, and a leaking one can damage nearby parts and traces (suspected on the filmed unit; not shown to be the cause there). Replacing it is a low-cost precaution, not a proven cure for IC5 faults.",
     "whereFirst": "FUNCTION board, C21 beside IC5.",
     "sources": [S(VID, "Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter, 2014)", "first-hand repair video", None),
                 S("https://www.diyaudio.com/community/threads/replace-memory-capacitor.357378", "replace memory capacitor (diyAudio thread, receiver memory cap)", "forum", None)],
     "unitSpecific": {"from": "data/research/video-bughunter.json", "repairs": ["lost-settings-backup-capacitor", "main-lr-dead-ic5-lc78213", "second-display-line-blank-ic5"]},
     "kind": "external", "confidence": "medium (single first-hand source for this model; mechanism widely reported)"},
    {"id": "cracked-solder-joints", "component": "solder joints on heavy, hot or stressed pins",
     "what": "Years of warming up and cooling down make solder joints on big or hot parts crack in a ring around the pin. The contact then comes and goes. On the DSP-A1 the display connection to the DSP (3) board is a reported weak spot.",
     "symptoms": ["display flicker (reported as 'well-known' on this model)", "faults that appear when tapped or warm", "intermittent channels"],
     "likelihood": "high", "consequence": "Intermittent faults; occasionally arcing/heat at power connectors.",
     "whereFirst": "Display pins on DSP (3) (the video counts 138), regulator and power-transistor legs, connector pins, large capacitors and relays (general practice for the latter).",
     "sources": [S(VID + "&t=300s", "Servicing a Yamaha DSP-A1 Integrated Amplifier: display repair chapter", "first-hand repair video", None)],
     "kind": "external", "confidence": "medium"},
    {"id": "relay-contact-oxidation", "component": "speaker relays MAIN RY301–RY304 (DH24D2-OT/M family) and power relay VIDEO RY101",
     "what": "Speaker relays carry the music. After decades their contacts tarnish, especially when used at low volume, so a channel crackles, drops out or sounds lopsided until it is 'woken up' by loud playback.",
     "symptoms": ["one channel cuts in and out", "crackle at low volume that clears when loud", "channel imbalance", "clicks but no sound"],
     "likelihood": "medium", "consequence": "Annoying, rarely damaging; confirm the relay is the cause before replacing (switches, pots and joints give the same symptom).",
     "whereFirst": "Speaker relays RY301–RY304 on the MAIN board.",
     "sources": [S("https://www.diyaudio.com/community/threads/cleaning-of-relay-contacts-or-replacement.18165", "cleaning of relay contacts or replacement (diyAudio)", "forum (page bot-protected on the access date; seen in search results)", None),
                 S("https://audiokarma.org/forums/threads/speaker-relays.278757/", "speaker relays (AudioKarma)", "forum (not opened: site blocks automated readers)", None)],
     "kind": "external", "confidence": "medium (forum consensus, anecdotal)"},
    {"id": "dirty-controls-and-contacts", "component": "pots, switches, input/output jacks, speaker terminals, ribbon and pin connectors",
     "what": "Contacts tarnish and gather dust. Turning a scratchy control or reseating a connector often fixes noise and dropouts without any parts.",
     "symptoms": ["scratchy volume or tone control", "input that cuts out", "buttons that need several presses", "noise when cables are touched"],
     "likelihood": "high", "consequence": "Nuisance; cheap to fix.",
     "whereFirst": "Rear RCA jacks, speaker terminals TE551/TE552, tone pots VR801–VR803, the 9 front tact switches (DSP SW901–909), board-to-board connectors.",
     "sources": [S("https://store.caig.com/s.nl/ctype.KB/it.I/id.1828/KB.215/.f", "Vintage Audio System Maintenance: CAIG knowledge base", "manufacturer guidance", "Sealed pots, found in newer equipment, cannot be restored, and must be replaced.")],
     "kind": "external", "confidence": "high"},
    {"id": "fan-bearing", "component": "DC fan motor (MMS-06D24DU-ROE)",
     "what": "Fan bearings dry out; the fan gets noisy, slow or stops, and the amp then runs hotter (which also ages capacitors faster).",
     "symptoms": ["grinding or ticking noise", "fan does not start", "thermal protection shutting the amp down after long loud use"],
     "likelihood": "medium", "consequence": "Overheating risk under heavy use.", "whereFirst": "The single fan.",
     "sources": [], "kind": "general", "confidence": "medium"},
    {"id": "thermal-compound", "component": "thermal grease under output transistors and regulators",
     "what": "Silicone grease under transistors can dry, but a disturbed joint is worse than an old one. Re-grease only when a transistor is removed anyway.",
     "symptoms": ["one channel's heat sink area runs much hotter", "thermal protection trips"],
     "likelihood": "low", "consequence": "Rarely a real problem in amplifiers of this age when undisturbed.", "whereFirst": "n/a",
     "sources": [], "kind": "general", "confidence": "medium"},
    {"id": "fusible-resistor-drift", "component": "fusible resistors (36 R.FUS rows)",
     "what": "These resistors act as fuses inside the circuit. They open when something else fails. They are checked, not replaced preventively.",
     "symptoms": ["dead channel", "missing supply rail", "discoloured resistor body"],
     "likelihood": "low", "consequence": "Symptom of another failure.", "whereFirst": "MAIN power-amp section (31 of 36).",
     "sources": [], "kind": "general", "confidence": "high"},
    {"id": "vfd-dimming", "component": "fluorescent display V901 (32-BT-04G)",
     "what": "Vacuum fluorescent displays dim slowly with use. On this model, flicker is more often a solder-joint fault than a worn tube.",
     "symptoms": ["evenly dim display", "flicker (→ check joints first)"],
     "likelihood": "low", "consequence": "Cosmetic; no replacement tube source was searched.", "whereFirst": "n/a",
     "sources": [S(VID + "&t=300s", "Servicing a Yamaha DSP-A1: display flicker was cracked joints", "first-hand repair video", None)],
     "kind": "external", "confidence": "low"},
    {"id": "glue-corrosion", "component": "brown/yellow component glue",
     "what": "Some 1980s–90s equipment used a glue that darkens and becomes conductive/corrosive. Whether the DSP-A1 has it was not found in any source.",
     "symptoms": ["dark brown brittle glue around parts", "corroded leads under glue"],
     "likelihood": "unknown", "consequence": "If present and darkened, remove it carefully.", "whereFirst": "Inspect during disassembly.",
     "sources": [], "kind": "general", "confidence": "low"},
]

# ---------------------------------------------------------------- practices
out["practices"] = [
    {"id": "dim-bulb-tester", "title": "Dim-bulb tester (series lamp) for the first switch-on",
     "beginner": "A dim-bulb tester is an ordinary old-style (filament) light bulb wired in series with the amplifier's mains lead. If something inside is shorted, the bulb lights brightly and takes most of the voltage, so far less current flows than from the wall. That limits the damage; it does not make a fault harmless, because the lamp still passes current and the large charged capacitors inside can still release energy into a fault. It is mains-voltage equipment. Plug the amp into the tester, switch on: the bulb should flash bright for a moment (capacitors charging) and then settle dim. If it stays bright, switch off and look for the fault. LED or energy-saving bulbs do not work.",
     "technician": "Incandescent lamp in series with the line (live) conductor, earthed metal box, protective cover over the lamp, fully insulated wiring. Start low and step up: the DSP-A1 is rated 500 W consumption (spec, pdfPage 5); a 60–100 W lamp (at the local mains voltage) is a sensible first step and 150–200 W lets the supply come up far enough for the protection relay to engage (general practice). With too small a lamp the rails sag under the bias/idle load and the protection may hold the speaker relays off or the CPU may cycle; that is expected, not a fault. Never judge idling current or play music through the tester.",
     "cautions": ["Mains voltage: build it in an earthed enclosure and insulate every connection.", "It limits current but does not isolate from the mains.", "LED/CFL bulbs regulate their own current and do not work.", "In 220–240 V countries use 230 V lamps; the same wattage passes half the current of a 120 V lamp."],
     "sources": [S("https://pa3fwm.nl/technotes/tn29a-dim-bulb-tester.html", "The 'dim bulb tester': PA3FWM technote 29a", "explainer", "Effectively, the light bulb acts as a current limiter."),
                 S("https://applied-ee.github.io/ee-notebook/docs/debugging/tools-and-fixtures/dim-bulb-tester", "Dim Bulb Tester: EE Notebook", "explainer", "Use the lowest wattage bulb that allows the DUT to power up."),
                 S("https://applied-ee.github.io/ee-notebook/docs/debugging/tools-and-fixtures/dim-bulb-tester", "Dim Bulb Tester: EE Notebook", "explainer", "The dim bulb tester limits current but does not provide isolation from mains."),
                 S("https://spectrum.ieee.org/vintage-electronics-dim-bulb", "This DIY Test Equipment Could Save Your Radio: IEEE Spectrum, 2025", "magazine", "you should resist the urge to just plug it in to see if it works"),
                 S("https://hackaday.com/2024/01/18/a-dim-bulb-tester-is-for-testing-other-equipment-not-bulbs", "A Dim Bulb Tester Is For Testing Other Equipment, Not Bulbs: Hackaday", "magazine", "you really need to know what you’re doing to use one safely, as mains voltages are involved.")],
     "sourceConflict": "PA3FWM suggests a bulb of about three times the equipment's wattage; EE Notebook says the lowest wattage that lets it power up. For a 500 W amplifier three times would be 1500 W, which no longer limits much; the step-up approach is used here (general).",
     "kind": "external", "confidence": "high (principle); medium (wattage choice for this unit)"},
    {"id": "variac-bring-up", "title": "Variac (variable transformer): a different tool from the dim bulb, not a substitute",
     "beginner": "A variac lets you turn the mains voltage up slowly, like a dimmer. It changes the voltage; it does not limit the current if something is shorted, which is what a dim-bulb lamp does, and a current meter only shows the current, it does not limit it. So they are three different things: a lamp limits current, a meter monitors it, a variac adjusts voltage. Use a variac only together with a current limiter and a meter, and only if you know how to work safely with mains.",
     "technician": "Raise line voltage in steps (e.g. 25 %, 50 %, 75 %, 100 % with several minutes at each) while watching line current and the rails. Below roughly 70–80 % the CPU/protection may not release the relays (expected). A variac does not limit fault current by itself: combine it with a series lamp (limiting) and a current meter (monitoring). In this unit the main transformer is switched by relay RY101 under CPU control, so ramping the line voltage does not guarantee that each reservoir capacitor sees a slow DC ramp (the relay closes at a threshold and the CPU may not release it at low line voltage); do not rely on a variac ramp to 'reform' the capacitors (general).",
     "cautions": ["A variac is an autotransformer: no isolation from the mains.", "It does not limit fault current: it is not equivalent protection to a series lamp.", "Hobby 3 A units are adequate for idle bring-up only."],
     "sources": [S(REESE, "Strategies to Repair or Replace Old Electrolytic Capacitors (T. Reese)", "restoration guide", "each capacitor is slowly brought up to working voltage by slowly raising the line voltage to the power supply"),
                 S("https://spectrum.ieee.org/vintage-electronics-dim-bulb", "IEEE Spectrum, 2025", "magazine", "Better to start it up gently to look for signs of trouble.")],
     "kind": "external", "confidence": "medium"},
    {"id": "capacitor-discharge", "title": "Discharging the big capacitors before touching anything",
     "beginner": "The two big capacitors (C111, C112: 27,000 µF each) can stay charged after the plug is pulled. Wait, then check with the meter that the voltage is near zero before working on the power board.",
     "technician": "Unplug, wait several minutes, measure across each reservoir (±rails). If voltage remains, discharge through a resistor of a few hundred ohms, 5–10 W, held with insulated clips, never a screwdriver short. Re-measure (general practice).",
     "cautions": ["Shorting large caps with a tool can weld the tip and damage the cap."], "sources": [], "kind": "general", "confidence": "high"},
    {"id": "reforming-debate-practice", "title": "Reforming electrolytics after long storage",
     "beginner": "Some restorers bring a stored amplifier up slowly (dim bulb, or a variac with a current limiter) and leave it idling while watching the current, instead of removing every capacitor to 'reform' it on a bench supply. That is a common practice, but it has not been shown to reform the capacitors in an assembled DSP-A1, and it is not a substitute for checking them. Replace any capacitor that bulges, leaks, or keeps drawing current.",
     "technician": "Manufacturers describe voltage treatment through a current-limiting resistor for parts stored beyond 2–3 years. Restorers report that a slow line-voltage bring-up does something similar in circuit, but for this unit that is unverified: the transformer is relay-switched, the capacitors are fed through rectifiers, and no measurement of per-capacitor voltage or leakage during a bring-up is available here, so reforming of the assembled DSP-A1 is not demonstrated. Small signal-path caps see low voltage and reform trivially. Any cap that bulges, vents or won't reform is replaced.",
     "cautions": [], "sources": [S(REESE, "Strategies to Repair or Replace Old Electrolytic Capacitors (T. Reese)", "restoration guide", "If the electrolytic bulges, shows obvious loss of electrolyte, or simply can't be reformed you must replace it."),
                                  S("https://forum.digikey.com/t/faq-aluminum-caps-storage-chemi-con/40871", "FAQ – Aluminum Caps & Storage (Chemi-con)", "manufacturer guidance", "room temperature of 5° to 35°C, and a relative humidity of 75% or lower")],
     "kind": "external", "confidence": "medium"},
    {"id": "clean-pots-switches", "title": "Cleaning pots and switches",
     "beginner": "Spray a short burst of contact cleaner into the control (or switch) through its opening, then turn or press it 20–30 times. Use very little. Wipe off any overspray. If it is still scratchy after a second try, the control is worn.",
     "technician": "Metal contacts (switches, encoder, jacks, terminals): DeoxIT D5. Carbon-track pots on a ~28-year-old unit: CAIG itself cautions that D5 can lift carbon on equipment older than about 5 years and recommends the 100 % DeoxIT spray (D100S) for rotary pots, or FaderLube F5 for lubrication. The motor-driven volume pot VR101 (RK16Y18MCL); clean only if accessible and noisy; it cannot be replaced cheaply. Never spray trimmers VR301–VR305 or the video-board trimmers.",
     "cautions": ["No silicone-based sprays.", "Do not spray inside the display or onto the motor.", "Flammable propellants: unit unplugged, ventilate, let it dry fully before power-up."],
     "sources": [S("https://store.caig.com/s.nl/ctype.KB/it.I/id.2255/KB.215/.f", "Silicone on Graphic Equalizer: CAIG knowledge base", "manufacturer guidance", "If equipment is more than 5 yrs old, there may be some concern about the D5 removing some of the carbon from the surface."),
                 S("https://store.caig.com/s.nl/ctype.KB/it.I/id.1828/KB.215/.f", "Vintage Audio System Maintenance: CAIG knowledge base", "manufacturer guidance", "Rotary pots and linear faders respond best to DeoxIT® 100% spray (D100S) rather than the DeoxIT® 100% liquid in the needle dispenser (D100L-25C)"),
                 S("https://store.caig.com/s.nl/ctype.KB/it.I/id.2255/KB.215/.f", "Silicone on Graphic Equalizer: CAIG knowledge base", "manufacturer guidance", "Using a product containing silicone is not advisable for the following reasons:")],
     "kind": "external", "confidence": "high"},
    {"id": "clean-connectors-relays", "title": "Connectors, jacks, terminals and relays",
     "beginner": "Unplug and replug every internal connector once (except the one the video warns about), and clean the rear jacks and speaker terminals with contact cleaner on a cotton bud. For relays: if a channel drops out, play the amp moderately loud for a while first; if it persists, the relay contacts are suspect.",
     "technician": "Reseat board-to-board connectors one at a time and note orientation. Bughunter: one ribbon cable at the FUNCTION board should be unplugged at the board end only, after lifting the board (its far end is very hard to refit). Relays: confirm by bridging that channel's contacts briefly with the amp idle (protection is then bypassed; only for diagnosis) or by measuring contact resistance with the coil energised. Opening the relay cover to burnish contacts is possible on unsealed types; pitted contacts mean replacement.",
     "cautions": ["Do not spray contact cleaner into a sealed relay; it can leave residue on the contacts.", "Bypassing a speaker relay removes speaker protection."],
     "sources": [S(VID + "&t=595s", "Servicing a Yamaha DSP-A1: FUNCTION board removal tip", "first-hand repair video", None)],
     "kind": "external", "confidence": "medium"},
    {"id": "board-cleaning-after-leak", "title": "Cleaning electrolyte residue (around C21 / IC5)",
     "beginner": "After removing the old memory capacitor, scrub the area with isopropyl alcohol and a soft brush until no brown or white residue is left, and let it dry completely. Look closely at the chip next to it (IC5) for green or dark legs.",
     "technician": "IPA ≥ 99 %, repeated; inspect traces and vias under magnification; check IC5 (LC78213) pins for corrosion; repair lifted traces with wire. Fit the new 0.047 F cap observing polarity.",
     "cautions": ["IPA is flammable."], "sources": [S(VID + "&t=660s", "Servicing a Yamaha DSP-A1: C21 residue", "first-hand repair video", None)],
     "kind": "external", "confidence": "medium"},
    {"id": "dc-offset-check", "title": "DC offset check at the speaker outputs",
     "beginner": "With no speakers connected and no music playing, the meter across each speaker output should read almost nothing. A large reading means a fault; do not connect speakers.",
     "technician": "Meter on 200 mV / 2 V DC across each speaker output after warm-up. The service manual (pdfPage 10) gives no offset figure; as general practice a few tens of mV or less is normal, and anything approaching 100 mV or rising deserves investigation before speakers are connected.",
     "cautions": ["The CPU's PRD protection input watches for DC at the speaker output and will hold the relays off if offset is large (see data/notes/T05.md)."],
     "sources": [], "kind": "general", "confidence": "medium"},
]

out["firstPowerUp"] = {
    "kind": "general", "confidence": "high",
    "label": "General bench practice for a unit that has been stored; not from the Yamaha manual.",
    "audience": "Steps 1–2 are unplugged inspection. Steps 3 onward energise the unit: the mains inlet, the power transformer and relay, and the ±47 V amplifier rails with 27,000 µF reservoirs are live or charged inside the case. They are for a qualified technician, or an experienced person with an earthed, insulated, enclosed dim-bulb tester. If you are not that person, stop after step 2 and have the powered tests done for you.",
    "neverTouch": "Never touch energised parts, inside or outside the unit, to check for heat or anything else. Use an infrared thermometer or a thermocouple probe while it runs, or switch off, unplug, discharge the reservoir capacitors (measure C111/C112 until about 0 V) and only then feel.",
    "steps": [
        "Unplugged: open the cover, look for bulged or leaking capacitors (especially C21 on FUNCTION and the large cans on MAIN/VIDEO), burnt parts, loose screws or debris, and check the fuses are the rating printed in the parts list for this unit's market.",
        "Unplugged: measure the mains plug pins with the power switch on: a dead short is a fault; an open circuit with the switch on may mean a blown fuse or the power relay path (the CPU switches the power transformer through relay RY101, see data/notes/T05.md, so a cold reading across the plug can look open on a healthy unit).",
        "No speakers, no sources connected. Plug into a dim-bulb tester (60–100 W lamp first). The lamp limits current but does not make a fault harmless and gives no isolation from the mains; the large capacitors can still discharge into a fault.",
        "Switch on and watch the lamp: it flashes then dims. If it stays bright, switch off, unplug, discharge and investigate.",
        "Step up to a 150–200 W lamp (a variac may be added only together with the lamp and a current meter) and let it idle 30–60 minutes, watching the lamp and the current. Do not touch parts inside the unit while it is plugged in: watch for smell, smoke, noise and lamp brightness, and measure temperature with an infrared thermometer or thermocouple probe. To feel a part, switch off, unplug, discharge and confirm about 0 V on C111/C112 first.",
        "Check the display comes up and the speaker relays click in after their delay. If they do not, read the protection cause in DIAG before going further (see data/manual/diag.json).",
        "Measure DC offset at each speaker output with the speakers disconnected, using insulated probes at the speaker terminals. A large reading means a fault: do not connect speakers.",
        "Idling current (bias): do NOT warm the unit up first. Unplug and discharge; clip the meter onto the channel's test resistor with the power OFF; switch on while watching the meter; stop (off, unplug, discharge) at 0 mV or a fast rise; only a steady plausible reading is warmed for 10 minutes and then adjusted. Follow idlingCurrent.procedure step by step; it is an energised adjustment inside an amplifier, for a qualified person.",
        "Only then connect inexpensive speakers and play quietly.",
    ],
    "sources": [S("https://spectrum.ieee.org/vintage-electronics-dim-bulb", "IEEE Spectrum, 2025", "magazine", "Better to start it up gently to look for signs of trouble.")],
}

out["cleaning"] = {
    "what": ["Dust: soft brush + vacuum or compressed air with the fan blades held still (spinning a fan with air can generate voltage and damage bearings; general).",
             "Metal contacts (switches, encoder, rear RCA jacks, speaker terminals, connector pins): DeoxIT D5.",
             "Carbon pots (TONE CONTROL VR801–VR803): DeoxIT D100S or FaderLube F5 per CAIG; avoid flooding.",
             "Board residue and flux: 99 % isopropyl alcohol.",
             "Do not spray: trimmers, the display, the fan motor, sealed relays."],
    "products": ["p-deoxit-d5-dk", "p-deoxit-d5-ifixit", "p-ipa"],
    "sources": [S("https://store.caig.com/s.nl/ctype.KB/it.I/id.1828/KB.215/.f", "Vintage Audio System Maintenance: CAIG", "manufacturer guidance", "The DeoxIT® FaderLube, 100% solution offers LUBRICATION ONLY")],
    "kind": "external", "confidence": "high",
}

out["idlingCurrent"] = {
    "kind": "manual",
    "src": {"pdfPage": 10, "manualPage": 8, "file": "data/manual/adjustments.json"},
    "precondition": "Before this adjustment, wait for 10 minutes with no signal applied after the power is turned ON.",
    "target": "2.5 mV to 6 mV DC across the test resistor, every channel",
    "channels": [
        {"channel": "MAIN L", "board": "MAIN", "trimmer": "VR304", "measure": "across R333 or R394 (single 0.22 Ω 5 W wire-wound; both ends)"},
        {"channel": "MAIN R", "board": "MAIN", "trimmer": "VR303", "measure": "across R334 or R393 (both ends)"},
        {"channel": "CENTER", "board": "MAIN", "trimmer": "VR305", "measure": "R445: centre lead and one end (dual 0.22 Ω + 0.22 Ω resistor)", "erratum": "Table prints R455; drawing, schematic and parts list say R445 (settled erratum)."},
        {"channel": "REAR L", "board": "MAIN", "trimmer": "VR301", "measure": "R511: centre lead and one end", "erratum": "Table prints R551; drawing, schematic and parts list say R511 (settled erratum)."},
        {"channel": "REAR R", "board": "MAIN", "trimmer": "VR302", "measure": "R517: centre lead and one end"},
        {"channel": "FRONT L", "board": "VIDEO", "trimmer": "VR301", "measure": "R339: centre lead and one end"},
        {"channel": "FRONT R", "board": "VIDEO", "trimmer": "VR302", "measure": "R350: centre lead and one end"},
    ],
    "procedure": {
        "kind": "general", "confidence": "high",
        "audience": "Qualified technician. Steps 5–8 are done with the amplifier energised and its covers off. This procedure follows the corrected centralised one in data/manual/adjustments.json (idlingCurrent.procedure); where the two ever differ, that one wins.",
        "neverTouch": "Do not touch energised parts. Use an insulated trimmer tool, keep clips and fingers clear of everything else, and use a thermometer or IR gun, not a finger, to judge heat.",
        "steps": [
            "Unplug the amplifier and remove the top cover.",
            "Discharge: measure the DC voltage across the big reservoir capacitors C111 and C112 (MAIN) and wait until it is close to 0 V.",
            "Meter on its lowest DC range (tenths of a millivolt) with insulated clip probes.",
            "With the power OFF and the capacitors discharged, clip the probes onto the channel's test resistor (both ends of R333/R394 or R334/R393; for CENTER R445, REAR L R511, REAR R R517, FRONT L R339 and FRONT R R350 the centre lead and one end). Check the clips cannot touch each other or neighbouring parts.",
            "No speakers, no input signal, volume down. Switch on while watching the meter. After an output-stage repair use a current-limited supply with the trimmer at its MIN end. The schematic (pdfPage 61) marks a MIN end beside each trimmer symbol, but nothing printed says which way the screw turns to reach it, so do not rely on a pre-set: the protection is connecting the meter first and watching from switch-on.",
            "STOP at once if the reading is 0 mV, rises quickly, or is far above 6 mV: switch off, unplug, and discharge before touching anything. The channel has a fault or a clip is on the wrong part; fix that before touching the trimmer. Do not warm up a channel that misbehaves at switch-on.",
            "Only if the reading is steady and plausible, leave it with no signal for 10 minutes (the manual's condition, pdfPage 10), still watching the meter; a reading that keeps climbing is a fault, not something to trim away. Judge heat with a thermometer, not by touch.",
            "Read it. If outside 2.5–6 mV (sign does not matter), turn that channel's trimmer very slowly with an insulated tool to inside the window (about 4 mV is a sensible target), pausing a minute after each small turn. VR301/VR302 exist on BOTH the MAIN and the VIDEO board; they are different channels.",
            "Switch off, unplug, and re-measure about 0 V on C111/C112 before moving the clips to the next channel. Do all seven, then a final check of every channel with the unit fully warm.",
        ],
        "why": "2.5–6 mV across 0.22 Ω is roughly 11–27 mA of standing current (derived: Ohm's law, see adjustments.json). Too low adds crossover distortion; too high makes the output stage run hot and can run away thermally.",
    },
    "whenToDo": "After the first safe power-up of a stored unit; after replacing any capacitor, transistor or trimmer on the MAIN or VIDEO power-amp sections; after reseating heat-sink hardware.",
}

# ---------------------------------------------------------------- debates
out["debates"] = [
    {"question": "Recap everything, or only what tests bad?",
     "positions": [
         {"view": "Preventive full recap", "argument": "Electrolytics are the main ageing part and a 28-year-old unit is past the rated life of most of them; one session replaces all and avoids repeat openings.",
          "sources": [S(REESE, "Strategies to Repair or Replace Old Electrolytic Capacitors (T. Reese)", "restoration guide", "Electrolytic power supply caps likely constitute the single worst liability in old audio, radio and test equipment."),
                      S(REESE, "Strategies to Repair or Replace Old Electrolytic Capacitors (T. Reese)", "restoration guide", "preemptive \"recapping\" may be the best course to restore the equipment to functionally original condition.")]},
         {"view": "Test, then replace what is bad or high-risk", "argument": "Each joint reworked is a chance to lift a pad or fit a part backwards; many old caps measure fine; filter caps often survive while small hot caps and coupling caps fail. An in-circuit ESR meter makes targeted replacement practical.",
          "sources": [S("https://www.diyaudio.com/community/threads/how-important-is-recapping-older-amps-preamps.402370/latest", "How important is recapping older amps/preamps (diyAudio)", "forum (seen via search; not opened)", None),
                      S("https://audiokarma.org/forums/threads/recap-restore-or-modify-what-why-and-how-an-engineers-perspective.806764/", "Recap, restore or modify: an engineer's perspective (AudioKarma)", "forum (seen via search; not opened; site blocks automated readers)", None)]},
     ],
     "ourRecommendationInput": "For this unit, a staged approach: (1) replace the back-up capacitor C21 (cheap; on one filmed DSP-A1 it had residue and the neighbouring IC5 was damaged, cause not established); (2) replace the supply-class and hot-board electrolytics (the 'recommended' tier: 85 parts) because that is where heat concentrates the ageing; (3) leave the remaining small signal caps and the two big reservoir caps unless they measure poorly or show physical signs. 361 electrolytics across five boards, including a dense DSP board, makes a blanket recap a multi-day job with real rework risk, so it is offered as a 'full' tier rather than the default."},
    {"question": "Reform old capacitors, or replace them?",
     "positions": [
         {"view": "Reform in circuit by slow bring-up", "argument": "Manufacturers document voltage treatment of individual capacitors after storage; some restorers report that a slow line-voltage increase does the same for the supply caps in place (not verified for an assembled DSP-A1, where the transformer is relay-switched).",
          "sources": [S(REESE, "T. Reese", "restoration guide", "each capacitor is slowly brought up to working voltage by slowly raising the line voltage to the power supply")]},
         {"view": "Replace anything doubtful", "argument": "A cap that bulges, vents or keeps drawing current cannot be trusted.",
          "sources": [S(REESE, "T. Reese", "restoration guide", "If the electrolytic bulges, shows obvious loss of electrolyte, or simply can't be reformed you must replace it.")]}],
     "ourRecommendationInput": "A cautious current-limited bring-up (qualified person) is a sensible first look at a stored unit, but it is a safety check, not proof that the capacitors have been reformed; replace on evidence."},
    {"question": "Are 'audiophile' capacitor upgrades worth it?",
     "positions": [
         {"view": "Use audio-grade lines (Elna Silmic II, Nichicon Muse KZ/FG)", "argument": "Some restorers prefer their sound in signal paths.",
          "sources": [S("https://audiokarma.org/forums/threads/substitutions-for-discontinued-capacitors.1029926/", "substitutions for discontinued capacitors (AudioKarma)", "forum (seen via search)", None)]},
         {"view": "Use long-life general-purpose 105 °C lines", "argument": "Several audio lines are discontinued or hard to find (Silmic II shown obsolete at Mouser per forum/search reports; KZ listed discontinued by a retailer); reliability, not tone, is the aim of a refurbishment.",
          "sources": [S("https://www.audiophonics.fr/en/nichicon/nichicon-kz-muse-hifi-audio-capacitor-100v-100f-p-5916.html", "Nichicon KZ Muse 100 V 100 µF: Audiophonics (listed discontinued)", "retailer", None)]}],
     "ourRecommendationInput": "Not worth it for a cost-effective refurbishment; use the same value, equal or higher voltage, 105 °C long-life parts of the same size."},
]

# ---------------------------------------------------------------- capacitor guide
out["capacitorGuide"] = [
    {"use": "power-supply smoothing and regulator input/output (100 µF – 6800 µF: VIDEO C206/208/210–216, C2/6/16/18/101/402–407; MAIN C107/C113/C114/C398; FUNCTION C2/C22/C23; DSP 220–470 µF; TONE 470 µF)",
     "recommend": ["105 °C low-impedance long-life radial lines, e.g. Nichicon UHE / UPW-successors (UPJ, UPM), Panasonic FR, Rubycon ZLH (examples priced in `prices`)"],
     "why": "These carry ripple current and sit near regulators; long rated life at 105 °C and low impedance matter here. Life roughly doubles for every 10 °C cooler than rating (Chemi-Con).",
     "avoid": "85 °C general-purpose parts; values far above the original (can stress rectifiers/regulators at switch-on) (general).",
     "sources": [dict(CHEMI, quote="ambient temperature and heating due to the ripple current are crucial factors")], "kind": "external"},
    {"use": "main reservoir C111/C112 (27,000 µF 71 V)",
     "recommend": ["27,000 µF 80 V snap-in of the same diameter (50 mm) and pin pattern, e.g. Cornell Dubilier 382LX273M080B082VS (85 °C, 50×82) or 383LX273M080B102VS (105 °C, 50×107)"],
     "why": "71 V is not a current standard rating; 80 V is the next standard step. Same capacitance keeps inrush and rail behaviour unchanged.",
     "avoid": "Changing capacitance much; taller cans that hit the cover; parts with a different pin count/pitch from the board. Replace only if they measure poorly, bulge or leak (they usually survive).",
     "sources": [S("https://www.digikey.com/en/products/result?keywords=27000uF%2080V", "DigiKey search: 27000 µF 80 V", "distributor", None)], "kind": "external"},
    {"use": "signal coupling and small decoupling (0.1–47 µF, 16–100 V)",
     "recommend": ["Same value, same or higher voltage, 105 °C general-purpose or low-leakage radial of the same diameter and lead spacing."],
     "why": "These see little ripple; physical fit and correct polarity matter more than series. Most are 5–8 mm cans.",
     "avoid": "Swapping to film or bipolar parts without checking DC bias and space; non-polar where polarity matters does no harm electrically but often will not fit (general).",
     "sources": [], "kind": "general", "confidence": "high"},
    {"use": "memory back-up C21 (0.047 F 5.5 V)",
     "recommend": ["0.047 F 5.5 V coin-type EDLC with matching lead style, e.g. Cornell Dubilier EDC473Z5R5V"],
     "why": "Same capacitance gives the same hold-up time; the repairer in the Bughunter video used a DigiKey 0.047 F 5.5 V part.",
     "avoid": "Higher-capacitance parts without checking the charge resistor (longer charge time; usually harmless; general).",
     "sources": [S(VID + "&t=720s", "Bughunter: C21 replacement", "first-hand repair video", None)], "kind": "external"},
    {"use": "voltage and size rules",
     "recommend": ["Voltage rating equal to or one standard step above the original (6.3→6.3/10 V, 45→50 V, 71→80 V).", "Same or slightly smaller diameter, same lead spacing; check height under brackets and the cover.", "Observe polarity marked on the PCB silk-screen and photograph each area before removing parts."],
     "why": "Fit and polarity mistakes are the commonest recap failures (general).", "avoid": "Much higher voltage ratings in tiny spaces (bigger cans).",
     "sources": [], "kind": "general", "confidence": "high"},
    {"use": "where to buy (counterfeit avoidance)",
     "recommend": ["Authorised distributors (DigiKey, Mouser, Newark/Farnell, RS) or the maker's distributor list."],
     "why": "Counterfeit branded electrolytics circulate on marketplaces; Nichicon publishes an authorised-distributor directory.",
     "avoid": "Marketplace listings for branded electrolytics.",
     "sources": [S("https://www.nichicon.com/en-us/directory", "Sales & Distributor Directory: Nichicon", "manufacturer", "Find authorized sales representatives and distributors near you."),
                 S("https://mouser.com/ecia/", "Authorized Distributors: Mouser/ECIA", "distributor", None)], "kind": "external"},
    {"use": "lifecycle notes seen while pricing",
     "recommend": [],
     "why": "Nichicon UPW and UPV radial series were marked 'Not For New Designs' on DigiKey on the access date (pages read), and UVZ1J100MDD 'Obsolete'. Nichicon UHE and Panasonic FR were orderable.",
     "avoid": "Planning around a specific series; pick an orderable equivalent on the day.",
     "sources": [S("https://www.digikey.com/en/products/detail/nichicon/UPW1C682MHD/589546", "DigiKey: Nichicon UPW1C682MHD", "distributor", None),
                 S("https://www.digikey.com/en/products/detail/nichicon/UVZ1J100MDD/589092", "DigiKey: Nichicon UVZ1J100MDD", "distributor", None)], "kind": "external"},
]

out["prices"] = prices

# ---------------------------------------------------------------- tools
out["tools"] = [
    {"tier": "minimum", "item": "Digital multimeter with 200 mV DC range", "why": "Idling current (mV), DC offset, fuses, fusible resistors, discharge check.", "priceUSD": {"low": 12.00, "high": 12.00}, "url": pmap["p-ut33b"]["url"], "priceRef": "p-ut33b"},
    {"tier": "minimum", "item": "Screwdrivers (Phillips, small flat insulated trimmer tool), cotton buds, soft brush", "why": "Disassembly, trimmer adjustment, cleaning.", "priceUSD": None, "url": None, "kind": "general", "note": "Not priced."},
    {"tier": "minimum", "item": "Contact cleaner (DeoxIT D5) + isopropyl alcohol", "why": "Cleaning controls/contacts; residue removal.", "priceUSD": {"low": 19.99 + 16.06, "high": 23.95 + 18.25}, "url": pmap["p-deoxit-d5-dk"]["url"], "priceRef": ["p-deoxit-d5-dk", "p-deoxit-d5-ifixit", "p-ipa"]},
    {"tier": "minimum", "item": "Dim-bulb tester (home-built: incandescent lamp, holder, outlet box, earthed enclosure)", "why": "Safe first power-up.", "priceUSD": None, "url": None, "kind": "general", "note": "Not priced: hardware-store parts; incandescent lamps may need a specialist/rough-service lamp where sale is restricted."},
    {"tier": "intermediate", "item": "Temperature-controlled soldering iron", "why": "C21, display pins, capacitor swaps.", "priceUSD": {"low": 25.99, "high": 133.81}, "url": pmap["p-pinecil"]["url"], "priceRef": ["p-pinecil", "p-hakko"]},
    {"tier": "intermediate", "item": "Desoldering braid + pump", "why": "Clearing through-holes without lifting pads.", "priceUSD": {"low": 7.00 + 17.55, "high": 8.04 + 19.50}, "url": pmap["p-braid"]["url"], "priceRef": ["p-braid", "p-pump"]},
    {"tier": "intermediate", "item": "In-circuit ESR meter", "why": "Targets the capacitor replacement (test-then-replace).", "priceUSD": {"low": 117.06, "high": 117.06}, "url": pmap["p-esr70"]["url"], "priceRef": "p-esr70"},
    {"tier": "advanced", "item": "Variac (variable autotransformer)", "why": "Slow bring-up after a recap or reservoir change.", "priceUSD": {"low": 56.98, "high": 330.00}, "url": pmap["p-variac"]["url"], "priceRef": ["p-variac", "p-variac-staco"]},
    {"tier": "advanced", "item": "Oscilloscope, signal generator, 8 Ω dummy loads", "why": "Checking for oscillation and clipping symmetry after power-amp work.", "priceUSD": None, "url": None, "kind": "general", "note": "Not priced in this research."},
    {"tier": "advanced", "item": "Desoldering station (vacuum gun)", "why": "Speeds up a full recap of 361 parts and the snap-in caps.", "priceUSD": None, "url": None, "kind": "general", "note": "Not priced in this research."},
]

# ---------------------------------------------------------------- tiers
rec_counts = {"MAIN (all electrolytics except C111/C112)": rec_by_board["MAIN"], "FUNCTION ≥220 µF (C2, C22, C23)": rec_by_board["FUNCTION"],
              "DSP ≥220 µF (C180, C236 470µF; plus 330/220 µF)": rec_by_board["DSP"], "VIDEO ≥220 µF (1000–6800 µF)": rec_by_board["VIDEO"], "TONE CONTROL ≥220 µF (C843, C844, C857, C858)": rec_by_board["TONE CONTROL"]}

ess_lo = CLASS["F-supercap"]["low"] + 0  # supercap
ess_hi = CLASS["F-supercap"]["high"]
consum_lo, consum_hi = 19.99 + 16.06, 23.95 + 18.25

def r2(x): return round(x, 2)
out["tiers"] = [
    {"id": "essential", "name": "Essential: service and protect (cheap, prevents damage)",
     "goal": "Check a stored unit before it is run, replace the cheap memory back-up capacitor whose leakage was seen next to a damaged IC on one filmed unit (a hypothesis, not a proven cause), and fix the commonest faults with no parts.",
     "work": ["First power-up under a dim-bulb tester (qualified person; see firstPowerUp).",
              "Replace memory back-up capacitor FUNCTION C21 (0.047 F 5.5 V) and clean the board round it; inspect IC5 (LC78213).",
              "Re-solder the display pins on DSP (3) and any visibly cracked joints on regulators, connectors, relays and large parts.",
              "Clean dust; clean switches, jacks, terminals with D5 and carbon pots per CAIG guidance; reseat connectors.",
              "Check fan spins freely; check fuses are the correct rating for the market; meter the fusible resistors.",
              "Measure DC offset; check and re-set idling current on all 7 channels (qualified person; energised adjustment)."],
     "ownerSafeWork": ["Visual inspection and cleaning with the unit unplugged and the reservoirs confirmed discharged.", "Replacing C21 and re-soldering the display pins (low-voltage boards, unit unplugged and discharged).", "Cleaning controls, jacks and terminals; re-seating connectors (unplugged).", "Checking fuse ratings against the parts list (unplugged)."],
     "qualifiedOnlyWork": ["Building the dim-bulb tester (mains wiring in an earthed enclosure).", "Any powered test: first power-up, idle watching, DC offset at the speaker terminals.", "Idling-current check and trimmer adjustment (energised, covers off, ±47 V rails and charged reservoirs).", "Variac or current-limited bring-up."],
     "parts": [{"what": "0.047 F 5.5 V back-up capacitor (C21)", "count": 1, "priceRef": "p-supercap", "subtotalUSD": {"low": 3.07, "high": 3.07}},
               {"what": "Contact cleaner + IPA (consumables)", "count": 2, "priceRef": ["p-deoxit-d5-dk", "p-deoxit-d5-ifixit", "p-ipa"], "subtotalUSD": {"low": r2(consum_lo), "high": r2(consum_hi)}},
               {"what": "Solder", "count": None, "note": "Not priced."}],
     "partsCostUSD": {"low": r2(3.07 + consum_lo), "high": r2(3.07 + consum_hi), "note": "Parts and consumables only, single-piece prices; shipping excluded."},
     "toolsCostUSD": {"low": r2(12.00 + 25.99 + 7.00), "high": r2(12.00 + 133.81 + 8.04), "note": "Multimeter + soldering iron + braid, if not already owned; dim-bulb parts not priced."},
     "tools": ["multimeter (200 mV DC)", "dim-bulb tester (mains fixture: build or buy only if qualified)", "infrared thermometer or thermocouple probe (instead of touching parts)", "temperature-controlled iron", "braid", "insulated trimmer tool"],
     "hours": {"low": 4, "high": 8}, "hoursKind": "general", "hoursConfidence": "low",
     "skill": "Unplugged tasks (inspection, cleaning, C21, display pins): beginner-to-intermediate soldering. Powered tests, the dim-bulb tester build and the idling-current adjustment: qualified technician.",
     "risk": "Unplugged tasks: low, provided the reservoir capacitors are confirmed discharged first. Powered tasks: high. Mains is present on the inlet, transformer and relay, ±47 V rails and 27,000 µF reservoirs stay charged, and adjustments are made inside the energised unit. Also the FUNCTION ribbon cable that is hard to refit (Bughunter tip).",
     "valueNote": "C21 costs about $3 for one. On the filmed unit it had leaked residue and IC5 beside it was damaged; the repairer was unsure whether one caused the other, so treat the benefit as a low-cost precaution, not a demonstrated cure."},
    {"id": "recommended", "name": "Recommended: preventive capacitors where heat and ripple are",
     "goal": "Replace the electrolytics statistically most likely to fail next: every electrolytic on the hot MAIN power-amp board except the two big reservoirs, plus the supply-class (≥220 µF) caps on the other boards.",
     "work": ["Everything in Essential.",
              "Replace the electrolytics listed in `parts` (85 parts, fitted in all markets).",
              "Clean or, if pitted/intermittent after cleaning, replace speaker relays RY301–RY304 (conditional).",
              "Replace the fan if noisy or slow (conditional; confirm size and voltage first).",
              "Current-limited (dim-bulb) bring-up after the work, then re-set idling current on all 7 channels (qualified person; energised steps)."],
     "parts": [{"what": "Electrolytic capacitors: selection", "counts": rec_counts, "total": len(supply_sel), "byPriceClass": rec_lines,
                "subtotalUSD": {"low": rec_lo, "high": rec_hi}, "kind": "derived", "basis": "census × price classes (priceClasses)"},
               {"what": "C21 back-up capacitor (from Essential)", "count": 1, "subtotalUSD": {"low": 3.07, "high": 3.07}},
               {"what": "Speaker relays RY301–RY304 (conditional)", "count": 4, "priceRef": "p-relay-g2r", "subtotalUSD": {"low": r2(4 * 5.61), "high": r2(4 * 6.30)},
                "note": "Price class only, no verified drop-in for DH24D2-OT/M was found; RY303 is a different variant (…/M2)."},
               {"what": "Fan (conditional)", "count": 1, "priceRef": "p-fan-60", "subtotalUSD": {"low": 9.71, "high": 11.98}}],
     "partsCostUSD": {"low": r2(rec_lo + 3.07 + consum_lo), "high": r2(rec_hi + 3.07 + consum_hi),
                      "withConditionalLow": r2(rec_lo + 3.07 + consum_lo + 4 * 5.61 + 9.71), "withConditionalHigh": r2(rec_hi + 3.07 + consum_hi + 4 * 6.30 + 11.98),
                      "note": "Capacitors + C21 + consumables; 'withConditional' adds 4 relays and the fan. Single-piece/low-quantity prices; small-order shipping excluded (can be a large share of an order this small)."},
     "toolsCostUSD": {"low": r2(12.00 + 25.99 + 7.00 + 17.55), "high": r2(12.00 + 133.81 + 8.04 + 19.50 + 117.06), "note": "Adds a desoldering pump; ESR meter optional (high end)."},
     "tools": ["Essential tools", "desoldering pump", "ESR meter (optional)", "variac (optional)"],
     "hours": {"low": 8, "high": 16}, "hoursKind": "general", "hoursConfidence": "low",
     "skill": "intermediate: confident through-hole desoldering on double-sided boards, polarity discipline, board removal (MAIN, VIDEO, FUNCTION, DSP, TONE CONTROL).",
     "risk": "Moderate. Lifted pads/traces, reversed polarity, mis-routed cables on reassembly. Power-amp work requires the idle re-set afterwards."},
    {"id": "full", "name": "Full: complete electrolytic recap and wear-part renewal",
     "goal": "Every electrolytic renewed, including the two main reservoir caps; relays and fan renewed.",
     "work": ["Everything in Recommended.",
              f"Replace all {len(full_sel)} electrolytics fitted in every market ({total_el} on the R/T market variant, which adds VIDEO C102 47µF 63V and C108 10µF 16V).",
              "Replace C111/C112 with 27,000 µF 80 V snap-ins of matching diameter and pin pattern.",
              "Replace the four speaker relays and (optionally) the power relay RY101 with the market-correct type.",
              "Bring up under a series lamp with a current meter (a variac only alongside them), re-set idling current, check offset and (ideally) look for oscillation on a scope with dummy loads."],
     "parts": [{"what": "All electrolytic capacitors", "total": len(full_sel), "byPriceClass": full_lines, "subtotalUSD": {"low": full_lo, "high": full_hi},
                "kind": "derived", "basis": "census × price classes"},
               {"what": "Speaker relays RY301–RY304", "count": 4, "priceRef": "p-relay-g2r", "subtotalUSD": {"low": r2(4 * 5.61), "high": r2(4 * 6.30)}, "note": "Price class only."},
               {"what": "Fan", "count": 1, "priceRef": "p-fan-60", "subtotalUSD": {"low": 9.71, "high": 11.98}},
               {"what": "Power relay RY101", "count": 1, "note": "Not priced: market-specific type (VS-12MB-NR or DH12D1-O/M); no source searched."}],
     "partsCostUSD": {"low": r2(full_lo + consum_lo + 4 * 5.61 + 9.71), "high": r2(full_hi + consum_hi + 4 * 6.30 + 11.98),
                      "note": "Includes C21 (it is one of the 359) and consumables; excludes RY101, solder and shipping."},
     "toolsCostUSD": {"low": r2(12.00 + 25.99 + 7.00 + 17.55 + 56.98), "high": r2(12.00 + 133.81 + 8.04 + 19.50 + 117.06 + 330.00), "note": "Adds a variac; scope/dummy loads not priced."},
     "tools": ["Recommended tools", "variac", "oscilloscope + dummy loads (advisable)", "desoldering station (time saver)"],
     "hours": {"low": 20, "high": 40}, "hoursKind": "general", "hoursConfidence": "low",
     "skill": "advanced hobbyist / technician: about 720 solder joints (two per capacitor) on five boards including the dense DSP board; snap-in reservoir caps on the power board.",
     "risk": "Highest. Rework damage scales with the number of joints; the DSP and FUNCTION boards carry the parts that are hardest to replace (CPU, DSP chips, IC5). Mistakes on the power board can destroy output transistors that are now NRND (see semiconductors.json)."},
]

out["notWorthDoing"] = [
    {"item": "Preventive replacement of output transistors (5 × 2SA1943/2SC5200 pairs on MAIN) or drivers", "why": "Not wear parts; originals are now NRND/discontinued and counterfeits are common; replacing them risks more than it saves. Replace only on failure, as matched pairs, then re-set idle.", "kind": "external", "sources": [{"url": "data/research/semiconductors.json", "title": "semiconductor research (project file, not a web page)"}]},
    {"item": "Replacing film, ceramic and mica capacitors (C.MYLAR, C.POL, C.PP, C.POLY, C.CE, C.MICA; over 500 parts)", "why": "No liquid electrolyte to dry out; failure rate is very low.", "kind": "general", "confidence": "high"},
    {"item": "'Audiophile' capacitor upgrades", "why": "Costs more, several lines discontinued, no reliability gain over 105 °C long-life parts.", "kind": "external", "sources": [S("https://www.audiophonics.fr/en/nichicon/nichicon-kz-muse-hifi-audio-capacitor-100v-100f-p-5916.html", "Nichicon KZ listed discontinued (Audiophonics)", "retailer")]},
    {"item": "Replacing the two 27,000 µF reservoir caps by default", "why": "≈$75–85 for the pair, the most expensive line in the recap, and big reservoir caps usually survive; replace if they bulge, leak, run warm or measure low.", "kind": "external", "sources": [S("https://www.digikey.com/en/products/result?keywords=27000uF%2080V", "DigiKey prices", "distributor")]},
    {"item": "Replacing trimmers, fusible resistors, fuses, ICs or the thermal sensor preventively", "why": "They are not wear items; check and replace on evidence only.", "kind": "general", "confidence": "high"},
    {"item": "Removing transistors just to renew thermal compound", "why": "Disturbing insulators and mounting torque risks shorts; old silicone grease rarely causes faults.", "kind": "general", "confidence": "medium"},
    {"item": "Reforming every capacitor individually on a bench supply", "why": "An in-circuit slow bring-up does the same job for free; replace any that misbehave.", "kind": "external", "sources": [S(REESE, "T. Reese", "restoration guide")]},
    {"item": "Spraying contact cleaner into trimmers, sealed relays, the display or the fan", "why": "Can shift settings, leave residue on contacts or damage parts.", "kind": "general", "confidence": "high"},
    {"item": "Buying branded capacitors from marketplaces", "why": "Counterfeit risk; buy from authorised distributors.", "kind": "external", "sources": [S("https://www.nichicon.com/en-us/directory", "Nichicon distributor directory", "manufacturer")]},
]

out["effort"] = [
    {"task": "Dim-bulb tester build (mains wiring in an earthed enclosure)", "hours": {"low": 1, "high": 2}, "difficulty": "qualified person only", "kind": "general", "confidence": "medium", "sources": []},
    {"task": "Disassembly to reach FUNCTION and DSP (3) boards (front panel off)", "hours": {"low": 1, "high": 2}, "difficulty": "intermediate", "kind": "external", "confidence": "low",
     "note": "Bughunter shows the front-panel and board removal sequence in a 4–5 minute chapter; real time is longer.", "sources": [S(VID + "&t=38s", "Bughunter: disassembly chapters", "first-hand repair video")]},
    {"task": "C21 replacement + cleaning", "hours": {"low": 0.5, "high": 1}, "difficulty": "beginner", "kind": "general", "confidence": "medium", "sources": []},
    {"task": "Re-solder 138 display pins", "hours": {"low": 0.5, "high": 1.5}, "difficulty": "intermediate", "kind": "general", "confidence": "medium", "sources": []},
    {"task": "Cleaning controls/contacts", "hours": {"low": 1, "high": 2}, "difficulty": "beginner", "kind": "general", "confidence": "medium", "sources": []},
    {"task": "Idling current re-set (7 channels; energised adjustment)", "hours": {"low": 0.5, "high": 1}, "difficulty": "qualified person only", "kind": "general", "confidence": "high", "sources": []},
    {"task": "Electrolytic replacement rate", "hours": {"low": 0.05, "high": 0.15}, "difficulty": "intermediate", "kind": "general", "confidence": "low",
     "note": "Per capacitor, once the board is out: roughly 3–9 minutes including desoldering, cleaning holes, fitting and checking polarity. No sourced restorer time figures were found for comparable AV amplifiers."},
]

out["deadEnds"] = [
    "No data sheet or cross-reference found for the speaker relay DH24D2-OT/M (or the DH24D2 family); substitutes must be chosen from the physical relay and board.",
    "No listing found for the fan type MMS-06D24DU-ROE; only sibling MMF-06D24… 60 mm 24 V types on marketplace listings.",
    "Mouser category and product pages timed out for the automated reader on 2026-12-03; Mouser prices only via an aggregator.",
    "KEMET 'rebuilding the dielectric' page now redirects to a YAGEO landing page with no article; ROHM 10 °C-rule page returned 404; Würth 'Afraid of aging' PDF could not be text-extracted.",
    "diyAudio, AudioKarma and BadCaps threads are bot-protected or 403 for the automated reader: cited only as 'seen via search', never quoted.",
    "No sourced time-per-job figures for recapping a comparable AV amplifier; all hours are labelled general/low confidence.",
    "No source on whether the DSP-A1 uses the darkening 'brown glue'; inspect during disassembly.",
    "T22a (unit known-faults) output had not landed in data/research/ at writing; only the Bughunter video was used for model-specific faults.",
    "Power relay RY101 (VS-12MB-NR / DH12D1-O/M) and the VIDEO-board market-specific fuses were not priced.",
    "Wakefield 120-2 thermal compound price seen only in a search snippet (guessed product URL showed a different product).",
]

json.dump(out, open("data/research/refurbishment.json", "w"), ensure_ascii=False, indent=2)
print("total EL", total_el, "all-markets", len(full_sel), "recommended", len(supply_sel), dict(rec_by_board))
print("rec", rec_lo, rec_hi, rec_lines)
print("full", full_lo, full_hi, full_lines)
for t in out["tiers"]:
    print(t["id"], t["partsCostUSD"], t["toolsCostUSD"])
