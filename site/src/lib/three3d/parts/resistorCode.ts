/*
 * IEC 60062 resistor colour-band calculator and EIA SMD chip resistor code formatter.
 * Pure TypeScript, zero three.js imports.
 */

export interface BandColor {
  name: string;
  hex: string;
  metallic?: boolean;
}

export const IEC_DIGIT_COLORS: readonly BandColor[] = [
  { name: 'Black', hex: '#141416' },
  { name: 'Brown', hex: '#6c3b1e' },
  { name: 'Red', hex: '#c8231c' },
  { name: 'Orange', hex: '#e56f18' },
  { name: 'Yellow', hex: '#ebd024' },
  { name: 'Green', hex: '#238a42' },
  { name: 'Blue', hex: '#1f5ec2' },
  { name: 'Violet', hex: '#7c38a6' },
  { name: 'Grey', hex: '#7a7e86' },
  { name: 'White', hex: '#f2f1eb' },
];

export const IEC_GOLD: BandColor = { name: 'Gold', hex: '#c9a23b', metallic: true };
export const IEC_SILVER: BandColor = { name: 'Silver', hex: '#b6bcc4', metallic: true };

/** Parse a resistance string ("180Ω", "1.5KΩ", "0.22Ω+0.22", "4.7R", "1MΩ", "B330Ω") into ohms. */
export function parseOhms(raw: string | undefined): number | null {
  if (!raw) return null;
  const cleaned = raw
    .replace(/^[A-C](?=\d)/i, '') // trimmer taper prefix like B330Ω -> 330Ω
    .replace(/Ω|OHMS?/gi, '')
    .replace(/,/g, '.')
    .trim();
  // Handle R/K/M infix notation like "4R7" or "1K5"
  const infix = /^(\d+)([RKM])(\d+)$/i.exec(cleaned);
  if (infix) {
    const num = Number(`${infix[1]}.${infix[3]}`);
    const u = infix[2]!.toUpperCase();
    return u === 'M' ? num * 1e6 : u === 'K' ? num * 1e3 : num;
  }
  const m = /(\d+(?:\.\d+)?)\s*([kKmMrR])?/.exec(cleaned);
  if (!m) return null;
  const n = Number(m[1]);
  if (!Number.isFinite(n)) return null;
  const unit = (m[2] ?? '').toUpperCase();
  if (unit === 'K') return n * 1e3;
  if (unit === 'M') return n * 1e6;
  return n;
}

/** Parse wattage from rating/desc string ("1/4W", "1/6W", "1/10W", "1W", "2W", "5W"). */
export function parseWatts(raw: string | undefined): number | null {
  if (!raw) return null;
  const frac = /(\d+)\s*\/\s*(\d+)\s*W/i.exec(raw);
  if (frac) {
    const a = Number(frac[1]);
    const b = Number(frac[2]);
    if (b > 0) return a / b;
  }
  const dec = /(\d+(?:\.\d+)?)\s*W\b/i.exec(raw);
  if (dec) return Number(dec[1]);
  return null;
}

/** Format ohms concisely for printing on ceramic bodies or captions ("0.22 Ω", "1.5 kΩ", "47 kΩ"). */
export function formatOhms(ohms: number): string {
  if (ohms === 0) return '0 Ω';
  if (ohms >= 1e6) return `${stripZero(ohms / 1e6)} MΩ`;
  if (ohms >= 1e3) return `${stripZero(ohms / 1e3)} kΩ`;
  return `${stripZero(ohms)} Ω`;
}

function stripZero(n: number): string {
  return Number(n.toPrecision(4)).toString();
}

function multiplierColor(exp: number): BandColor {
  if (exp === -2) return IEC_SILVER;
  if (exp === -1) return IEC_GOLD;
  const idx = Math.max(0, Math.min(9, exp));
  return IEC_DIGIT_COLORS[idx]!;
}

function toleranceColor(tolPct: number): BandColor {
  if (tolPct <= 0.5) return IEC_DIGIT_COLORS[5]!; // green 0.5%
  if (tolPct <= 1) return IEC_DIGIT_COLORS[1]!; // brown 1%
  if (tolPct <= 2) return IEC_DIGIT_COLORS[2]!; // red 2%
  if (tolPct <= 5) return IEC_GOLD; // gold 5%
  return IEC_SILVER; // silver 10%
}

export interface ResistorBands {
  bands: BandColor[];
  /** Human-readable band sequence, e.g. "Brown, Grey, Brown, Gold". */
  summary: string;
}

/**
 * Compute IEC 60062 4-band (5% / 10%) or 5-band (1% / 2%) colour rings for an exact resistance value.
 * Zero-ohm jumpers return a single black band per IEC 60062.
 */
export function computeResistorBands(ohms: number, tolerancePct = 5): ResistorBands {
  if (ohms <= 0 || !Number.isFinite(ohms)) {
    const black = IEC_DIGIT_COLORS[0]!;
    return { bands: [black], summary: 'Black (0 ohm jumper)' };
  }
  const fiveBand = tolerancePct <= 2;
  const tol = toleranceColor(tolerancePct);

  if (fiveBand) {
    // 3 significant digits: scale into [100, 999]
    let exp = Math.floor(Math.log10(ohms)) - 2;
    let sig = Math.round(ohms / Math.pow(10, exp));
    if (sig >= 1000) {
      sig = Math.round(sig / 10);
      exp += 1;
    }
    if (sig < 100) {
      sig *= 10;
      exp -= 1;
    }
    const d1 = Math.floor(sig / 100) % 10;
    const d2 = Math.floor(sig / 10) % 10;
    const d3 = sig % 10;
    const bands: BandColor[] = [
      IEC_DIGIT_COLORS[d1]!,
      IEC_DIGIT_COLORS[d2]!,
      IEC_DIGIT_COLORS[d3]!,
      multiplierColor(exp),
      tol,
    ];
    return { bands, summary: bands.map((b) => b.name).join(', ') };
  }

  // 4-band: 2 significant digits in [10, 99]
  let exp = Math.floor(Math.log10(ohms)) - 1;
  let sig = Math.round(ohms / Math.pow(10, exp));
  if (sig >= 100) {
    sig = Math.round(sig / 10);
    exp += 1;
  }
  if (sig < 10) {
    sig *= 10;
    exp -= 1;
  }
  const d1 = Math.floor(sig / 10) % 10;
  const d2 = sig % 10;
  const bands: BandColor[] = [
    IEC_DIGIT_COLORS[d1]!,
    IEC_DIGIT_COLORS[d2]!,
    multiplierColor(exp),
    tol,
  ];
  return { bands, summary: bands.map((b) => b.name).join(', ') };
}

/**
 * Format EIA 3-digit (5%) or 4-digit (1%) SMD chip resistor marking code.
 * Examples: 0 -> "000", 2.2 -> "2R2", 4.7 -> "4R7", 10 -> "100", 180 -> "181", 10000 -> "103", 1000000 -> "105".
 */
export function computeSmdResistorCode(ohms: number, fourDigit = false): string {
  if (ohms <= 0 || !Number.isFinite(ohms)) return '000';
  if (ohms < 10) {
    const s = ohms.toFixed(fourDigit ? 2 : 1).replace(/0+$/, '').replace(/\.$/, '');
    return s.includes('.') ? s.replace('.', 'R') : `${s}R0`;
  }
  if (fourDigit) {
    if (ohms < 100) {
      const s = Number(ohms.toPrecision(3)).toString();
      return s.includes('.') ? s.replace('.', 'R') : `${s}R0`;
    }
    let exp = Math.floor(Math.log10(ohms)) - 2;
    let sig = Math.round(ohms / Math.pow(10, exp));
    if (sig >= 1000) {
      sig = Math.round(sig / 10);
      exp += 1;
    }
    return `${sig}${Math.max(0, exp)}`;
  }
  let exp = Math.floor(Math.log10(ohms)) - 1;
  let sig = Math.round(ohms / Math.pow(10, exp));
  if (sig >= 100) {
    sig = Math.round(sig / 10);
    exp += 1;
  }
  return `${sig}${Math.max(0, exp)}`;
}

/**
 * Compute 3-digit EIA capacitor code in picofarads (e.g. 100 pF -> "101", 0.01 uF -> "103", 0.1 uF -> "104").
 */
export function computeCap3DigitCode(uf: number): string {
  const pf = uf * 1e6;
  if (pf < 10) return `${stripZero(pf)}p`;
  if (pf < 100) return `${Math.round(pf)}`;
  let exp = Math.floor(Math.log10(pf)) - 1;
  let sig = Math.round(pf / Math.pow(10, exp));
  if (sig >= 100) {
    sig = Math.round(sig / 10);
    exp += 1;
  }
  return `${sig}${Math.max(0, exp)}`;
}
