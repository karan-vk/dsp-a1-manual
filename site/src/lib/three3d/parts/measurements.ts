/*
 * Real-world package outline dimensions (in millimetres) and scene scale for DSP-A1 part previews.
 * Every dimension cites its JEDEC, JEITA, IEC, manufacturer datasheet, or DSP-A1 manual scan source.
 *
 * Scene unit convention: 1 scene unit = 10 mm (MM = 0.1).
 * This keeps the smallest 0603 chip (1.6 mm -> 0.16 units) well past the shared stage camera near plane
 * (0.05) and the largest 27000 uF reservoir capacitor (80 mm -> 8.0 units) comfortably inside far (60),
 * while keeping all parts strictly to 1:1 scale relative to each other and to the 24 mm reference coin.
 */

export const MM = 0.1;

/** Reference coin for optional 1:1 scale comparison (US Quarter / 24 mm standard disc). */
export const COIN_REF = {
  diameter: 24.26,
  thickness: 1.75,
  source: 'US Mint Quarter Dollar nominal outline (24.26 mm dia x 1.75 mm thick), close to EUR 1 (23.25 mm) and JPY 100 (22.6 mm).',
} as const;

/**
 * Axial resistor body and formed-lead dimensions.
 * Sources:
 * - DSP-A1 Service Manual pdf p.90 (manual p.104), bbox [1562, 2705, 748, 398]:
 *   HJ35 1/4W formed lead pitch = 10.0 mm; HF45 1/4W compact and HF85 1/6W formed lead pitch = 5.0 mm.
 * - KOA Speer CF / CFP / RF series & Panasonic ERJ/ERG datasheets (IEC 60115-2).
 */
export const RESISTOR_AXIAL = {
  /** 1/6W (HF85) and compact 1/4W (HF45): 5 mm formed pitch (manual pdf p.90). */
  compact: { bodyLen: 3.4, endDia: 1.9, waistDia: 1.65, leadDia: 0.45, pitch: 5.0, legDrop: 6.0 },
  /** Standard 1/4W (HJ35, R.CAR.FP, R.FUS): 10 mm formed pitch (manual pdf p.90). */
  quarterW: { bodyLen: 6.3, endDia: 2.5, waistDia: 2.2, leadDia: 0.6, pitch: 10.0, legDrop: 7.5 },
  /** 1/2W axial carbon / flame-proof (KOA CF1/2): 12.5 mm pitch. */
  halfW: { bodyLen: 9.0, endDia: 3.5, waistDia: 3.1, leadDia: 0.7, pitch: 12.5, legDrop: 8.0 },
  /** 1W metal-oxide / metal-film (KOA MOS1 / Panasonic ERG1): 15 mm pitch. */
  oneW: { bodyLen: 12.0, endDia: 4.5, waistDia: 4.0, leadDia: 0.8, pitch: 15.0, legDrop: 9.0 },
  /** 2W metal-oxide (KOA MOS2 / Panasonic ERG2): 17.5 mm pitch. */
  twoW: { bodyLen: 15.5, endDia: 5.5, waistDia: 5.0, leadDia: 0.8, pitch: 17.5, legDrop: 10.0 },
  source: 'DSP-A1 Service Manual pdf p.90 (HJ35 10 mm / HF45 & HF85 5 mm size figure); KOA Speer CF/MOS/RF series.',
} as const;

/**
 * Ceramic cement wirewound (R.WW, 5W) and dual metal-plate emitter resistor (R.MTL.PLAT, 0.22+0.22 ohm 5W).
 * Sources:
 * - Yageo SQP500 / RoyalOhm PRW05W 5W axial ceramic cement: 22.0 x 9.5 x 9.5 mm.
 * - Fukushima Futaba MPC75 / Noble RG series 5W+5W dual ceramic plate (3-lead): 25.0 x 14.0 x 5.0 mm, 7.5 mm lead pitch.
 */
export const RESISTOR_CERAMIC = {
  ww5W: { w: 22.0, h: 9.5, d: 9.5, leadDia: 0.8, pitch: 27.0, legDrop: 9.0 },
  dualPlate5W: { w: 25.0, h: 14.0, d: 5.0, leadW: 1.0, leadT: 0.5, pitch: 7.5, legDrop: 5.5, standoff: 1.5 },
  source: 'Yageo SQP500 5W ceramic cement (22x9.5x9.5 mm); Fukushima Futaba MPC75 dual 5W emitter resistor (25x14x5 mm).',
} as const;

/**
 * Surface-mount chip resistors (R.CAR.CHP, R.MTL.CHP) and MLCC chip capacitors (C.CE.M.CHP).
 * Source: EIA-575 / JEDEC metric-imperial standard chip outlines (0603, 0805, 1206).
 * Note: DSP-A1 chip resistors are 1/10W (0805 or 0603 in 1998 Yamaha boards; 0805 = 2.0 x 1.25 mm is standard 1/10W).
 */
export const CHIP_SMD = {
  '0603': { l: 1.6, w: 0.8, h: 0.45, term: 0.3 },
  '0805': { l: 2.0, w: 1.25, h: 0.55, term: 0.4 },
  '1206': { l: 3.2, w: 1.6, h: 0.6, term: 0.5 },
  source: 'EIA-575 / IEC 60115-8 standard SMD chip outlines (0603, 0805 1/10W, 1206).',
} as const;

/**
 * Electrolytic capacitor case dimensions (diameter x height x lead pitch, mm).
 * Sources:
 * - Nichicon UVR / UFW / UES (bipolar MUSE) / LKG (snap-in) standard case tables.
 * - DSP-A1 MAIN C111/C112 27000 uF 71V custom audio block can: 40 x 80 mm (measured from DSP-A1 internal view / standard Nichicon KG/Elna For Audio 27000uF 71V can).
 * - DSP-A1 MAIN C113/C114 4700 uF 45V: 25 x 40 mm snap-in / radial.
 * - DSP-A1 FUNCTION C21 0.047 F (47000 uF) 5.5V backup cap (VU545000): NEC/Tokin FA0H473ZF / Panasonic EEC-S0HD473H coin cell (13.5 mm dia x 5.5 mm tall, 5.0 mm lead pitch).
 */
export const CAP_ELECTROLYTIC = {
  coinBackup: { dia: 13.5, h: 5.5, pitch: 5.0, leadW: 0.8, leadT: 0.35, legDrop: 4.5 },
  /** Pick realistic Nichicon-class radial or snap-in case size from uF and voltage. */
  caseSize(uf: number, volts: number): { dia: number; h: number; pitch: number; leadDia: number; snapIn: boolean } {
    const v = Math.max(6.3, volts || 25);
    const cv = uf * v;
    if (uf >= 15000 && v >= 50) return { dia: 40.0, h: 80.0, pitch: 10.0, leadDia: 1.6, snapIn: true };
    if (uf >= 10000 && v >= 35) return { dia: 35.0, h: 60.0, pitch: 10.0, leadDia: 1.5, snapIn: true };
    if (uf >= 4700 && v >= 35) return { dia: 25.0, h: 40.0, pitch: 10.0, leadDia: 1.5, snapIn: true };
    if (uf >= 4700) return { dia: 18.0, h: 35.5, pitch: 7.5, leadDia: 0.8, snapIn: false };
    if (uf >= 2200 && v >= 25) return { dia: 16.0, h: 31.5, pitch: 7.5, leadDia: 0.8, snapIn: false };
    if (uf >= 1000 && v >= 25) return { dia: 12.5, h: 25.0, pitch: 5.0, leadDia: 0.6, snapIn: false };
    if (uf >= 1000 || cv >= 15000) return { dia: 10.0, h: 20.0, pitch: 5.0, leadDia: 0.6, snapIn: false };
    if (uf >= 330 || cv >= 5000) return { dia: 10.0, h: 16.0, pitch: 5.0, leadDia: 0.6, snapIn: false };
    if (uf >= 100 || cv >= 1500) return { dia: 8.0, h: 11.5, pitch: 3.5, leadDia: 0.6, snapIn: false };
    if (uf >= 22 || cv >= 500) return { dia: 6.3, h: 11.0, pitch: 2.5, leadDia: 0.5, snapIn: false };
    return { dia: 5.0, h: 11.0, pitch: 2.0, leadDia: 0.5, snapIn: false };
  },
  source: 'Nichicon UVR/UFW/LKG/UES standard radial & snap-in tables; Panasonic EEC-S0HD473H / NEC FA 0.047F 5.5V coin cell (13.5x5.5 mm).',
} as const;

/**
 * Film, ceramic disc, tubular ceramic, and silver mica capacitors.
 * Sources:
 * - Panasonic ECQ-V stacked metallised polyester (C.MYLAR.ML, e.g. ECQ-V1H104JL3): 7.2 x 6.5 x 3.2 mm, 5.0 mm pitch.
 * - WIMA MKS2 / box film: 7.2 x 6.5 x 3.5 mm (small) to 13.0 x 11.0 x 5.0 mm (large).
 * - Panasonic ECQ-M / green dipped Mylar (C.MYLAR): 7.5 x 9.5 x 4.0 mm, 5.0 mm pitch.
 * - Murata DE1/DE2 ceramic disc (C.CE, C.CE.SAFTY): 6.5 to 9.5 mm dia x 3.2 to 4.5 mm thick, 5.0 / 7.5 mm pitch.
 * - CDE CD15 dipped silver mica (C.MICA): 9.5 x 7.5 x 4.0 mm, 5.0 mm pitch.
 */
export const CAP_NON_POLAR = {
  boxFilmSmall: { w: 7.2, h: 6.5, d: 3.5, pitch: 5.0, leadDia: 0.5, legDrop: 6.0 },
  boxFilmLarge: { w: 13.0, h: 11.0, d: 5.0, pitch: 10.0, leadDia: 0.6, legDrop: 6.5 },
  dippedFilm: { w: 7.6, h: 9.2, d: 4.0, pitch: 5.0, leadDia: 0.55, legDrop: 6.5 },
  ceramicDisc: { dia: 6.5, thick: 2.8, pitch: 5.0, leadDia: 0.5, legDrop: 6.5 },
  ceramicSafety: { dia: 9.5, thick: 4.4, pitch: 7.5, leadDia: 0.6, legDrop: 7.0 },
  ceramicTubular: { bodyLen: 5.0, dia: 2.2, leadDia: 0.5, pitch: 7.5, legDrop: 5.5 },
  silverMica: { w: 9.5, h: 7.5, d: 3.8, pitch: 5.0, leadDia: 0.55, legDrop: 6.5 },
  source: 'Panasonic ECQ-V1H104JL3 (7.2x6.5x3.2 mm); ECQ-M dipped film; Murata DE ceramic disc; CDE CD15 silver mica.',
} as const;

/**
 * Transistor and voltage-regulator package outlines (mm).
 * Every outline cross-checked against DSP-A1 manual pdf p.53 (pin connection diagram) and maker datasheets.
 */
export const SEMI_OUTLINES = {
  /** JEDEC TO-92 / JEITA SC-43 / Toshiba 2-5F1B (2SC1815, 2SA1015, 2SC2240, 2SA970, 2SK246, 2SC1740S). */
  to92: {
    w: 4.6, h: 4.6, d: 3.6, flatOffset: 1.25, pitch: 1.27, leadW: 0.45, leadT: 0.4, legLen: 12.0,
    source: 'JEDEC TO-92 / JEITA SC-43 / Toshiba 2-5F1B (4.6x4.6x3.6 mm, 1.27 mm lead pitch); manual pdf p.53 tr-01/tr-03/tr-04.',
  },
  /** Toshiba 2-5J1A TO-92MOD (2SC2705, 2SA1145): taller body than standard TO-92. */
  to92Mod: {
    w: 4.8, h: 8.0, d: 3.8, flatOffset: 1.35, pitch: 1.27, leadW: 0.48, leadT: 0.42, legLen: 12.0,
    source: 'Toshiba 2-5J1A (TO-92MOD) datasheet for 2SC2705/2SA1145 (4.8x8.0x3.8 mm, 1.27 mm pitch); manual pdf p.53 tr-03.',
  },
  /** JEDEC TO-236AB / SOT-23 / JEITA SC-59 (2SA1037K, 2SC2412K, 2SC3326, DTA144EK, KV1851-TL). */
  sot23: {
    w: 2.9, d: 1.3, h: 1.0, spanD: 2.4, leadW: 0.42, leadT: 0.14, pitch: 1.9,
    source: 'JEDEC TO-236AB / SOT-23 / ROHM UMT3/SMT3 (2.9x1.3x1.0 mm, 2.4 mm lead span); manual pdf p.53 tr-02/di-03.',
  },
  /** Sanyo NMP / JEITA SC-71 (2SA1708, 2SC4488): flat moulded power body with stepped top edge, no hole. */
  sc71: {
    w: 8.0, h: 11.0, d: 3.2, stepH: 2.2, stepW: 6.4, pitch: 2.5, leadW: 0.75, leadT: 0.5, legLen: 12.5,
    source: 'Sanyo NMP / JEITA SC-71 datasheet for 2SA1708/2SC4488 (8.0x11.0x3.2 mm, 2.5 mm pitch); manual pdf p.53 tr-05.',
  },
  /** JEDEC TO-126 / SOT-32 / TO-126B-A1 (2SC1846, AN78N05): flat body with central 3.1 mm mounting hole. */
  to126: {
    w: 7.8, h: 10.8, d: 2.7, holeDia: 3.1, holeFromTop: 3.8, pitch: 2.29, leadW: 0.75, leadT: 0.5, legLen: 13.5,
    source: 'JEDEC TO-126 / SOT-32 (7.8x10.8x2.7 mm, 3.1 mm hole, 2.29 mm pitch); manual pdf p.53 tr-06/ic-01.',
  },
  /** JEDEC TO-220AB metal-tab (general reference) and Toshiba 2-10R1A TO-220NIS / NJR TO-220F full-mould. */
  to220: {
    w: 10.0, bodyH: 9.0, tabH: 6.2, d: 4.5, tabT: 1.3, holeDia: 3.6, holeFromTop: 2.8,
    pitch: 2.54, leadW: 0.8, shoulderW: 1.3, shoulderH: 3.2, leadT: 0.5, legLen: 13.0,
    source: 'JEDEC TO-220AB (10.0x15.2x4.5 mm, 2.54 mm pitch) and Toshiba 2-10R1A TO-220NIS / NJR TO-220F (10.0x15.0x4.5 mm); manual pdf p.53 tr-07/ic-02/ic-03.',
  },
  /** Sharp PQ05RF1 4-lead TO-220F full-mould regulator (10.2 x 15.0 x 4.5 mm, 2.54 mm pitch). */
  to220f4: {
    w: 10.2, bodyH: 9.0, tabH: 6.0, d: 4.5, holeDia: 3.2, holeFromTop: 2.8,
    pitch: 2.54, leadW: 0.7, leadT: 0.5, legLen: 12.5,
    source: 'Sharp PQ05RF1 datasheet 4-lead full-mold TO-220 (10.2x15.0x4.5 mm, 2.54 mm pitch); manual pdf p.53 ic-04.',
  },
  /** Sanken MT-100 / JEDEC TO-3P (2SC4467, 2SA1694): 15.6 x 20.0 x 4.8 mm, 5.45 mm pitch, metal collector back. */
  to3p: {
    w: 15.6, h: 20.0, d: 4.8, chamfer: 2.0, holeDia: 3.3, holeFromTop: 5.0,
    pitch: 5.45, leadW: 1.0, shoulderW: 2.0, shoulderH: 3.5, leadT: 0.6, legLen: 17.0,
    source: 'Sanken MT-100 / JEDEC TO-3P datasheet for 2SC4467/2SA1694 (15.6x20.0x4.8 mm, 5.45 mm pitch); manual pdf p.53 tr-08.',
  },
  /** Toshiba 2-21F1A TO-3P(L) (2SC5200, 2SA1943): 20.0 x 26.0 x 5.0 mm, side clamp notches, 5.45 mm pitch. */
  to3pl: {
    w: 20.0, h: 26.0, d: 5.0, chamfer: 2.2, holeDia: 3.3, holeFromTop: 6.0,
    notchY: 16.5, notchH: 3.2, notchDepth: 1.4,
    pitch: 5.45, leadW: 1.0, shoulderW: 2.2, shoulderH: 3.8, leadT: 0.6, legLen: 18.0,
    source: 'Toshiba 2-21F1A TO-3P(L) datasheet for 2SC5200/2SA1943 (20.0x26.0x5.0 mm, 5.45 mm pitch); manual pdf p.53 tr-09.',
  },
  /** Sanken MT-200 high-power audio transistor (2SC2922/2SA1216/2SC3264/2SA1295): 36.4 x 26.4 x 5.0 mm, dual mounting holes at 24.4 mm pitch. */
  mt200: {
    w: 36.4, h: 26.4, d: 5.0, wingH: 20.0, holeDia: 3.2, holePitch: 24.4, holeFromTop: 10.5,
    pitch: 5.45, leadW: 1.0, shoulderW: 2.2, shoulderH: 4.0, leadT: 0.6, legLen: 18.0,
    source: 'Sanken MT-200 package outline drawing (36.4x26.4x5.0 mm, two 3.2 mm mounting holes on 24.4 mm centers, 5.45 mm lead pitch).',
  },
} as const;

/**
 * Diode and bridge rectifier outlines (mm).
 * Sources: JEDEC DO-35 / DO-41 / SOD-323; Shindengen S1NB20 / D3SBA20 / D15XB20 datasheets; manual pdf p.53 di-01..di-05.
 */
export const DIODE_OUTLINES = {
  do35: { bodyLen: 3.8, dia: 1.85, leadDia: 0.5, pitch: 7.5, legDrop: 6.0 },
  do41: { bodyLen: 5.0, dia: 2.6, leadDia: 0.78, pitch: 10.0, legDrop: 7.0 },
  sod323: { bodyL: 1.7, bodyW: 1.25, bodyH: 0.9, totalL: 2.5, leadW: 0.35, leadT: 0.14 },
  bridgeDip4: { w: 8.2, d: 6.4, h: 3.2, pitchX: 5.08, pitchZ: 7.62, leadW: 0.75, leadT: 0.35, legDrop: 4.0 },
  bridgeSip4: { w: 23.0, h: 17.0, d: 4.6, holeDia: 3.2, holeFromTop: 5.0, chamfer: 2.8, pitch: 5.0, leadW: 1.0, leadT: 0.6, legLen: 11.0 },
  bridgeSip4Large: { w: 30.0, h: 20.0, d: 4.8, holeDia: 3.4, holeFromTop: 6.0, chamfer: 3.2, pitch: 7.5, leadW: 1.1, leadT: 0.6, legLen: 12.0 },
  source: 'JEDEC DO-35 (3.8x1.85 mm), DO-41 (5.0x2.6 mm), SOD-323 (2.5x1.25 mm); Shindengen S1NB20 DIP-4, D3SBA20 (23x17 mm) & D15XB20 (30x20 mm); manual pdf p.53 di-01..di-05.',
} as const;

/**
 * IC package outlines (DIP, SDIP, SIP, SOP/VSOP, QFP).
 * Sources: JEDEC MS-001 (DIP), MS-012/MS-013 (SOP), MS-026 (QFP), Hitachi FP-80A, Toshiba SDIP, NJR SIP-8, NEC SIP-9, Sanyo SIP-10; manual pdf p.53 ic-05..ic-26.
 */
export const IC_OUTLINES = {
  dip: {
    stdPitch: 2.54,
    shrinkPitch: 1.778,
    narrowRowSpan: 7.62,
    wideRowSpan: 15.24,
    sdip64RowSpan: 19.05,
    narrowBodyW: 6.35,
    wideBodyW: 13.8,
    sdip64BodyW: 17.2,
    bodyH: 3.3,
    standoff: 0.5,
    legLen: 3.3,
    source: 'JEDEC MS-001 (DIP 2.54 mm pitch, 300/600 mil) and JEITA SDIP (1.778 mm pitch); manual pdf p.53 ic-08..ic-15.',
  },
  sip: {
    pitch: 2.54,
    bodyH: 6.4,
    bodyD: 2.8,
    slimBodyH: 5.5,
    slimBodyD: 2.5,
    legLen: 4.0,
    source: 'NJR SIP8 (NJM2068L-D), NEC SIP9 (uPC4570HA), Sanyo SIP10 (LB1641), 2.54 mm pitch; manual pdf p.53 ic-05..ic-07.',
  },
  sop: {
    stdPitch: 1.27,
    vsopPitch: 0.65,
    narrowBodyW: 3.9,
    wideBodyW: 7.5,
    soic32BodyW: 11.3,
    bodyH: 1.55,
    standoff: 0.15,
    footLen: 1.05,
    source: 'JEDEC MS-012 (SOP 3.9 mm), MS-013 (SOP 7.5 mm), AKM VSOP-24 (0.65 mm pitch), Mitsubishi SOP-32 525 mil; manual pdf p.53 ic-16,19..21,24..25.',
  },
  qfp: {
    /** Exact body width x depth and lead pitch by pin count from DSP-A1 manual & datasheets. */
    byPins(pins: number, sides?: [number, number]): { bw: number; bd: number; bh: number; pitch: number; nx: number; nz: number; footLen: number } {
      if (sides && sides[0] === 30 && sides[1] === 20) {
        // 100-pin rectangular QFP (PM4007A, YSS249): 20 x 14 mm body, 0.65 mm pitch
        return { bw: 20.0, bd: 14.0, bh: 2.7, pitch: 0.65, nx: 30, nz: 20, footLen: 1.6 };
      }
      if (pins >= 128) return { bw: 20.0, bd: 20.0, bh: 2.7, pitch: 0.5, nx: 32, nz: 32, footLen: 1.5 };
      if (pins >= 80) return { bw: 14.0, bd: 14.0, bh: 2.2, pitch: 0.65, nx: 20, nz: 20, footLen: 1.5 };
      if (pins >= 64) return { bw: 14.0, bd: 14.0, bh: 2.2, pitch: 0.8, nx: 16, nz: 16, footLen: 1.5 };
      return { bw: 10.0, bd: 10.0, bh: 2.0, pitch: 0.8, nx: 11, nz: 11, footLen: 1.4 };
    },
    source: 'JEDEC MS-026 / Hitachi FP-80A (14x14 mm) / Yamaha QFP-44, QFP-64, QFP-100 (20x14 mm), QFP-128 (20x20 mm); manual pdf p.53 ic-17..18,22..23,26.',
  },
} as const;

/**
 * Other discrete parts: fuse, relay, crystal, ceramic resonator, trimmer, rotary pot, coils, posistor.
 */
export const OTHER_OUTLINES = {
  /** IEC 60127-2 5x20 mm miniature glass cartridge fuse (F101/F102). */
  fuse5x20: {
    len: 20.0, dia: 5.2, capLen: 5.1, glassDia: 5.0,
    source: 'IEC 60127-2 / UL 248-14 5x20 mm miniature glass cartridge fuse (20.0 mm L x 5.2 mm cap dia).',
  },
  /** PCB power / speaker relay (Dec DH24D2-OT/M, Takamisawa VS-12MB-NR). */
  relayPcb: {
    w: 29.0, h: 15.7, d: 12.7, pinW: 1.0, pinT: 0.5, pinLen: 4.0,
    source: 'Dec DH24D2-OT / Omron G2R-2 / Takamisawa VS-12MB PCB relay outline (29.0 x 15.7 x 12.7 mm).',
  },
  /** HC-49/S low-profile quartz crystal (XL1..XL4, XL301 DOC-49S1). */
  crystalHc49: {
    flangeL: 11.05, flangeW: 4.65, flangeH: 0.65, canL: 10.2, canW: 3.8, canH: 3.5,
    pitch: 4.88, leadDia: 0.43, legLen: 10.0,
    source: 'EIA/JEDEC HC-49/S (AT-49) low-profile crystal can (11.05x4.65 mm flange, 3.5 mm tall, 4.88 mm lead pitch).',
  },
  /** 3-terminal dipped ceramic resonator (Murata CST 8 MHz / 20 MHz, XL1/XL5). */
  resonatorCeramic: {
    w: 7.5, h: 6.5, d: 3.2, pitch: 2.5, leadDia: 0.5, legLen: 5.0,
    source: 'Murata CST/CSB 3-pin dipped ceramic resonator (7.5x6.5x3.2 mm, 2.5 mm lead pitch).',
  },
  /** Single-turn square cermet trimmer potentiometer (VR301 B330/B470, Bourns 3362P / Noble 6 mm). */
  trimmerPot: {
    w: 6.8, h: 4.6, d: 6.8, rotorDia: 4.2, pitchX: 5.08, pitchZ: 2.54, leadW: 0.55, leadT: 0.3, legLen: 4.2,
    source: 'Bourns 3362P / Copal CT-6 single-turn square cermet trimmer (6.8x6.8x4.6 mm, 2.54/5.08 mm pin grid).',
  },
  /** Alps RK16 16 mm rotary potentiometer (VR101 RK16Y18MCL, VR801..VR803). */
  potRotary: {
    bodyW: 16.5, bodyH: 17.0, bodyD: 11.0, bushDia: 7.0, bushLen: 6.5, shaftDia: 6.0, shaftLen: 14.0,
    pitch: 5.0, pinW: 1.0, pinT: 0.45, pinLen: 4.5,
    source: 'Alps Alpine RK16 series 16 mm rotary potentiometer outline (16.5 mm body, M7 bushing, 6 mm shaft, 5.0 mm pin pitch).',
  },
  /** Output-stage air-core damping inductor (L301 0.95 uH, L304 1.5 uH). */
  coilAir: {
    outerDia: 10.5, wireDia: 1.0, turns: 11, len: 13.5, legDrop: 6.5,
    source: 'Yamaha DSP-A1 MAIN amp output Zobel/choke air-core coil (0.95/1.5 uH: ~10.5 mm OD, 1.0 mm enamelled Cu wire).',
  },
  /** Radial drum-core power/signal inductor (L1 15 uH / 68 uH, L401 220 uH). */
  coilDrum: {
    dia: 7.8, h: 9.5, coreDia: 5.8, flangeH: 1.4, pitch: 5.0, leadDia: 0.65, legDrop: 4.5,
    source: 'TDK TSL0709 / Murata radial ferrite drum-core inductor (7.8 mm dia x 9.5 mm tall, 5.0 mm lead pitch).',
  },
  /** Murata PTH9M04BE PTC posistor disc (TH601, 90 degC heatsink sensor). */
  posistorDisc: {
    dia: 7.5, thick: 3.4, pitch: 5.0, leadDia: 0.6, legDrop: 7.0,
    source: 'Murata PTH9M04BE471TS2F333 radial disc PTC thermistor (7.5 mm dia x 3.4 mm thick, 5.0 mm pitch).',
  },
} as const;
