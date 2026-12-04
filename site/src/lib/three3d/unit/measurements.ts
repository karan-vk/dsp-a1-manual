/*
 * DSP-A1 measurements, in millimetres, taken from the service-manual scans (300 dpi page renders,
 * `python3 work/tools/view.py <pdfPage> x y w h`). No three.js here: the posters and the specs pages use it too.
 *
 * Drawing scales (page px per mm), each found from a printed dimension:
 *   p.2  front-panel cover drawing   3.375  (panel 435 mm = 1470 px; panel left edge x 825.5, top edge y 873.7)
 *   p.3  R/T rear-panel drawing      4.575  (panel 435 mm = 1990 px; left edge x 222, top edge y 2196)
 *   p.7  dimension drawings          1.23   (Titanium/Gold: 473 mm = 582 px; side panel 24 px = 19.5 mm)
 *   p.8  internal view (top view)    1.943 across (435 mm = 845 px, left side x 433), 1.918 front to back
 *                                    (429 mm = 823 px, front face y 1378)
 * Printed dimensions (p.7, data/manual/set-menu.json `dimensions`): 435 (473 with side panels) x 191 (191.5) x 473,
 * cabinet 170 (170.5) without feet, feet 21, cabinet depth 429, knobs stand 22.5 proud, rear jacks 21.5 proud.
 *
 * Measured but not printed (the manual has no side elevation of the inside): heights of the boards, heat sinks,
 * transformer and fan, and the feet depth. Those are estimates and are marked `est.` below.
 */

/* ---------------- overall ---------------- */

export const DIM = {
  /** Black model width; Titanium and Gold add a 19 mm side panel each side (p.7). */
  W: 435,
  CHEEK: 19,
  /** Overall height with feet (p.7). */
  H: 191,
  FOOT: 21,
  /** Cabinet height without feet (p.7; 170.5 on Titanium/Gold, modelled as 170). */
  PANEL_H: 170,
  /** Overall depth, rear terminals to knobs (p.7). */
  D: 473,
  /** Front face to the back of the cabinet (p.7). */
  BODY_D: 429,
  /** Knobs stand proud of the front face (p.7). */
  KNOB: 22.5,
  /** Rear jacks and terminals stand proud of the rear panel (p.7). */
  REAR_PROUD: 21.5,
  /** Front panel thickness: internal view p.8, panel band y 1327..1378 = 51 px. */
  PANEL_T: 26,
  /** Steel cover thickness (est.). */
  SHEET: 1.2,
} as const;

/** z of the front face (the model is centred on the overall depth, +z towards the viewer). */
export const Z_FRONT = DIM.D / 2 - DIM.KNOB;
/** z of the outside of the rear panel. */
export const Z_REAR = Z_FRONT - DIM.BODY_D;
export const PANEL_TOP = DIM.FOOT + DIM.PANEL_H;

export type Finish = 'black' | 'titanium' | 'gold';
export const FINISHES: { id: Finish; label: string; width: number }[] = [
  { id: 'black', label: 'Black', width: 435 },
  { id: 'titanium', label: 'Titanium', width: 473 },
  { id: 'gold', label: 'Gold', width: 473 },
];
export const finishWidth = (f: Finish) => (f === 'black' ? DIM.W : DIM.W + 2 * DIM.CHEEK);

/* ---------------- front panel (p.2) ---------------- */

/** p.2 page px to panel mm (x right from the left edge, y down from the top edge). */
export const frontPx = (x: number, y: number): [number, number] => [(x - 825.5) / 3.375, (y - 873.7) / 3.375];

/** Panel coordinates in mm. Page px in comments. */
export const FRONT = {
  /** Printed legend baseline (y 926). */
  legendY: 15.7,
  /** Two engraved steps across the panel (y 1001.5 and 1178.5). */
  grooves: [37.9, 90.4],
  /** Hairline linking the upper controls (y 1088). */
  midLine: 63.5,
  /** STANDBY/ON key in its bezel (x 891..974, y 1070..1112). */
  standby: { x: 19.5, y: 58.3, w: 24.6, h: 12.4 },
  /** Remote sensor window, dashed square inside the display (x 1029..1076, y 1089..1146). */
  sensor: { x: 60.4, y: 64, w: 13.9, h: 16.8 },
  /** Display window (x 1014..1727, y 1025..1158.5). */
  display: { x: 55.9, y: 45, w: 211, h: 39.5 },
  /** Display contents, x ranges inside the window (decoder lamps x 1139..1202, text 1217..1530, inputs 1542..1678). */
  displayZones: { lamps: [93, 111.5], text: [116, 208.6], inputs: [212, 252] },
  /** TAPE 2 MON / EXT. DECODER key (x 1761..1811, y 1076.5..1102.5). */
  tape2: { x: 277, y: 60.2, w: 14.8, h: 7.7 },
  /** INPUT SELECTOR (centre 1919.5, 1088; escutcheon 1844..1995; knob 1856..1981). */
  selector: { cx: 323.7, cy: 63.6, ring: 22.3, r: 18.5, face: 17 },
  /** VOLUME (centre 2136, 1085; printed scale ring 2045..2227.5; knob 2061..2211.5; dot 56 px above centre). */
  volume: { cx: 387.9, cy: 62.7, scale: 27, r: 22.3, face: 20.5, dot: 16.7 },
  /** dB figures round the volume knob, angle clockwise from 12 o'clock (degrees), measured on p.2. */
  volumeScale: [
    ['60', -116], ['40', -86], ['28', -57], ['20', -29], ['16', 0], ['12', 30], ['8', 57], ['4', 87], ['2', 116], ['0', 147],
  ] as [string, number][],
  /** Big dot at the start of the scale (-145 degrees). */
  volumeStart: -145,
  knobLabelY: 31.2,
  /** The opening under the hinged door (x 1011..2020, y 1205..1397.5). The door closes it flush. */
  door: { x: 55, y: 98.2, w: 299, h: 57 },
  /** Raised housing round the seven keys (x 1172.5..1722.5, y 1209..1265). */
  strip: { x: 102.8, y: 99.1, w: 163, h: 16.6 },
  /** Key legends y (1234) and key row (y 1242.5..1262.5). */
  keyLegendY: 106.8,
  keyY: 109.3,
  keyH: 5.9,
  keys: [
    { id: 'set-minus', x0: 112.1, x1: 125.5, label: '-' },
    { id: 'set-plus', x0: 131.4, x1: 144.3, label: '+' },
    { id: 'next', x0: 155.9, x1: 168.7, label: '' },
    { id: 'prog-down', x0: 182.1, x1: 201.0, label: '' },
    { id: 'prog-up', x0: 201.6, x1: 214.6, label: '' },
    { id: 'effect', x0: 222.4, x1: 235.8, label: '' },
    { id: 'input-mode', x0: 243.3, x1: 256.3, label: '' },
  ],
  keyLegends: [
    { text: '-   SET MENU   +', cx: 128.2 },
    { text: 'NEXT', cx: 162.3 },
    { text: '◁  PROGRAM  ▷', cx: 198.4 },
    { text: 'EFFECT', cx: 229.1 },
    { text: 'INPUT MODE', cx: 249.8 },
  ],
  /** Row of knobs and jacks: labels y 1275, centres y 1317.5. */
  rowLabelY: 118.9,
  rowY: 131.5,
  phones: { cx: 84.1, r: 5.2 },
  /** Push switch (x 1176..1209, y 1311..1329). */
  bassExt: { cx: 108.7, cy: 132.3, w: 9.8, h: 5.3 },
  tone: [
    { id: 'bass', cx: 136.8, label: 'BASS' },
    { id: 'treble', cx: 167.3, label: 'TREBLE' },
    { id: 'balance', cx: 199.1, label: 'BALANCE' },
  ],
  toneR: 6.7,
  recOut: { cx: 237.9, r: 7.1 },
  /** REC OUT positions, clockwise, as printed round the knob. */
  recOutLegends: ['VCR 1', 'TV/DBS', 'LD', 'SOURCE', 'CD', 'MD/TAPE 1', 'VCR 2', 'DVD/VCR 3', 'VIDEO AUX'],
  aux: [
    { id: 's-video', cx: 278.4, r: 7.1, label: 'S VIDEO', kind: 'svideo' as const },
    { id: 'video', cx: 294.4, r: 6, label: 'VIDEO', kind: 'video' as const },
    { id: 'aux-l', cx: 308.2, r: 6, label: 'L', kind: 'left' as const },
    { id: 'aux-r', cx: 322, r: 6, label: 'R', kind: 'right' as const },
  ],
  /** Feet seen from the front (x 891..1098 and 2016..2225), 21 mm tall. Depth est. 52 mm. */
  feet: [{ x: 19.5, w: 61.3 }, { x: 352, w: 62 }],
  footDepth: 52,
  /** Feet set back from the front face and from the rear (est.). */
  footInset: { front: 34, rear: 30 },
} as const;

/* ---------------- rear panel (p.3, R/T drawing) ---------------- */

/** p.3 page px to rear mm (u right from the left edge as seen from behind, v down from the top). */
export const rearPx = (x: number, y: number): [number, number] => [(x - 222) / 4.575, (y - 2196) / 4.575];

export type RearMarket = 'RT' | 'U' | 'C' | 'A' | 'B' | 'G';

/** Printed section boxes, in page px [x0, y0, x1, y1], with their legends (p.3). */
export const REAR_BOXES_PX: { label: string; box: [number, number, number, number]; lx?: number[] }[] = [
  { label: 'DOLBY DIGITAL RF SIGNAL', box: [263, 2257, 400, 2350] },
  { label: 'DIGITAL SIGNAL', box: [263, 2252, 451, 2964], lx: [357] },
  { label: 'AUDIO SIGNAL', box: [410, 2257, 643, 2734] },
  { label: 'EXTERNAL DECODER INPUT', box: [461, 2739, 712, 2964] },
  { label: 'AUDIO SIGNAL', box: [643, 2257, 984, 2883], lx: [712] },
  { label: 'VIDEO SIGNAL', box: [643, 2257, 984, 2883], lx: [900] },
  { label: 'SPEAKERS', box: [994, 2261, 1660, 2675] },
  { label: 'COUPLER', box: [1143, 2685, 1665, 2886] },
  { label: 'IMPEDANCE SELECTOR', box: [1926, 2257, 2142, 2503] },
  { label: 'VOLTAGE SELECTOR', box: [1675, 2629, 1844, 2883] },
  { label: 'AC OUTLETS', box: [1844, 2629, 2142, 2883] },
];

/** Page-px positions of the parts the data does not list one by one (p.3). */
export const REAR_PX = {
  /** Optical (square) jacks, digital column. */
  optical: [[337, 2579], [337, 2643], [337, 2707], [337, 2772], [338, 2836], [338, 2900]] as [number, number][],
  /** Binding post radius 37 px (8.1 mm); a figure-8 insulator joins each + and - pair, 89 px apart. */
  postR: 8.1,
  gnd: [439, 2321] as [number, number],
  palNtsc: [1029, 2868] as [number, number],
  centerSwitch: [1576, 2365] as [number, number],
  cord: [1775, 2305] as [number, number],
  /** Strain-relief bushing outline x 1740..1830, y 2240..2350. */
  cordBush: { w: 20, h: 24 },
  impedanceSwitch: [2015, 2297] as [number, number],
  voltage: [1774, 2730] as [number, number],
  /** Outlet bodies 60 x 95 px (13 x 21 mm), blade slots 40 x 10 px, centres at x 1910, 2002, 2095. */
  outlets: [[1910, 2732], [2002, 2732], [2095, 2732]] as [number, number][],
  outletBody: { w: 13, h: 21, slotW: 8.7, slotH: 2.2, slotDy: 7 },
  ratingPlate: [1675, 2507, 1965, 2615] as [number, number, number, number],
  serialPlate: [1944, 2581, 2145, 2618] as [number, number, number, number],
  noteVcr3: [989, 2741, 1110, 2800] as [number, number, number, number],
  /** Phillips screws on the rear panel (head radius about 2.6 mm). */
  screws: [[328, 2229], [1214, 2244], [2095, 2224], [1684, 2273], [2157, 2288], [272, 2418], [300, 2353], [434, 2486], [300, 2483], [574, 2480], [574, 2544], [709, 2480], [709, 2352], [890, 2352], [907, 2288], [890, 2480], [907, 2416], [907, 2544], [890, 2608], [907, 2673], [890, 2736], [907, 2801], [893, 2864], [574, 2673], [574, 2865], [709, 2544], [709, 2673], [709, 2737], [1115, 2409], [1435, 2409], [1115, 2583], [1435, 2583], [1709, 2473], [1911, 2473], [2111, 2531], [2157, 2534], [1773, 2655], [2001, 2667], [1773, 2811], [2001, 2793], [292, 2580], [292, 2642], [292, 2706], [292, 2770], [292, 2834], [292, 2899], [272, 2739], [272, 2939], [434, 2857], [436, 2939], [1260, 2795], [1389, 2795], [1517, 2795], [1581, 2795], [1645, 2795], [1686, 2847], [1691, 2937], [1921, 2937], [2162, 2934], [575, 2803]] as [number, number][],
};

/** RCA rows on p.3 (y px) and their columns (x px), as in data/manual/rear-panels.json. */
export const REAR_RCA_PX = {
  digitalCoax: [[334, 2321], [334, 2386], [334, 2450], [334, 2514]] as [number, number][],
  audio: [2321, 2385, 2450, 2514, 2577, 2642, 2706].flatMap((y) => [[541, y], [605, y]] as [number, number][]),
  ext: [[542, 2771], [607, 2771], [542, 2835], [607, 2835], [542, 2899], [607, 2899]] as [number, number][],
  avAudio: [2321, 2385, 2450, 2514, 2577, 2642, 2706, 2771].flatMap((y) => [[680, y], [742, y]] as [number, number][]),
  video: [2321, 2385, 2450, 2514, 2577, 2642, 2706, 2771, 2835].map((y) => [859, y] as [number, number]),
  svideo: [2321, 2385, 2450, 2514, 2577, 2642, 2706, 2771, 2835].map((y) => [937, y] as [number, number]),
  coupler: [1231, 1294, 1357, 1421, 1485, 1550, 1615].flatMap((x) => [[x, 2764], [x, 2829]] as [number, number][]),
  posts: [1060, 1174, 1377, 1492].flatMap((x) => [2366, 2455, 2541, 2629].map((y) => [x, y] as [number, number])),
};

/* ---------------- inside (p.8, top view, lid off) ---------------- */

/** p.8 page px to inside mm: x right from the left side (seen from the front), z back from the front face. */
export const insidePx = (x: number, y: number): [number, number] => [(x - 433) / 1.943, (1378 - y) / 1.918];

export type PartKind = 'pcb' | 'transformer' | 'heatsink' | 'fan';
export interface InsidePart {
  id: string;
  /** Callout number on p.8 (data/manual/internal-view.json), when the part has one. */
  n?: number;
  name: string;
  kind: PartKind;
  /** Board orientation: flat on the floor, or standing on edge along x or z. */
  lay?: 'flat' | 'edge-x' | 'edge-z';
  x0: number; x1: number;
  z0: number; z1: number;
  /** Height above the chassis floor (est. for everything). */
  y0: number; y1: number;
}

/**
 * Outlines on p.8 (page px in comments: the crop at 1.565x was converted back to page px), heights estimated.
 * Cross-check: the four binding-post columns seen from above (x 157, 181, 226, 252 mm) match the rear drawing
 * (u 183, 208, 253, 278 mm from the right) within 1 mm.
 */
export const INSIDE: InsidePart[] = [
  // between and under the heat sinks; the part seen between the spines is x 769..1029, y 592..1167
  { id: 'main1', n: 11, name: 'MAIN (1)', kind: 'pcb', lay: 'flat', x0: 122, x1: 360, z0: 100, z1: 405, y0: 6, y1: 7.6 },
  // fins x 675..767, spine 767..776, y 675..1192
  { id: 'hs-l', name: 'Heat sink', kind: 'heatsink', x0: 124.4, x1: 176.4, z0: 97, z1: 366.5, y0: 8, y1: 112 },
  // spine 1023..1031, fins 1031..1125
  { id: 'hs-r', name: 'Heat sink', kind: 'heatsink', x0: 303.7, x1: 356.2, z0: 97, z1: 366.5, y0: 8, y1: 112 },
  // x 774..892, y 838..1087, raised on stand-offs over MAIN (1)
  { id: 'video5', n: 9, name: 'VIDEO (5)', kind: 'pcb', lay: 'flat', x0: 175.4, x1: 236.2, z0: 151.7, z1: 281.7, y0: 40, y1: 41.6 },
  // outline x 457..656, y 684..1033; core between y 748 and 927; coil ends x 496..614
  { id: 'xfmr', name: 'Power transformer', kind: 'transformer', x0: 12.6, x1: 114.6, z0: 193, z1: 362, y0: 2, y1: 112 },
  // fan and its support: the leader of callout 8 ends at x 557, y 1038 (z 177) on the support's top flange,
  // drawn as a 60 mm strip x 505..622, y 1005..1028 just in front of the transformer; see FAN
  { id: 'fan', n: 8, name: 'FAN', kind: 'fan', x0: 31, x1: 92.7, z0: 156, z1: 195, y0: 2, y1: 79 },
  // x 438..665, y 556..681, flat at the rear left corner
  { id: 'video6', n: 1, name: 'VIDEO (6)', kind: 'pcb', lay: 'flat', x0: 4, x1: 119, z0: 363, z1: 420, y0: 8, y1: 9.6 },
  // thin upright strip x 467..480, y 1004..1231
  { id: 'main3', n: 7, name: 'MAIN (3)', kind: 'pcb', lay: 'edge-z', x0: 17.5, x1: 19.1, z0: 77, z1: 195, y0: 4, y1: 104 },
  // strip y 1218..1228 across x 668..1135
  { id: 'video3', n: 10, name: 'VIDEO (3)', kind: 'pcb', lay: 'edge-x', x0: 121, x1: 361, z0: 78.5, z1: 80.1, y0: 4, y1: 54 },
  // x 1141..1164, y 1029..1307
  { id: 'function', n: 12, name: 'FUNCTION', kind: 'pcb', lay: 'edge-z', x0: 370, x1: 371.6, z0: 37, z1: 182, y0: 4, y1: 104 },
  // along the inside of the rear panel behind the speaker terminals, x 665..943, y 592..598
  { id: 'main2', n: 2, name: 'MAIN (2)', kind: 'pcb', lay: 'edge-x', x0: 120, x1: 262, z0: 406, z1: 407.6, y0: 4, y1: 66 },
  // x 959..963, y 572..854
  { id: 'video1', n: 3, name: 'VIDEO (1)', kind: 'pcb', lay: 'edge-z', x0: 270.7, x1: 272.3, z0: 274, z1: 418, y0: 4, y1: 76 },
  // behind the audio RCA jacks, x 1109..1160 at y 569..588 and on to VIDEO (1)
  { id: 'dsp5', n: 4, name: 'DSP (5)', kind: 'pcb', lay: 'edge-x', x0: 276, x1: 374, z0: 404, z1: 405.6, y0: 4, y1: 60 },
  // dashed x 1218..1224, y 566..841
  { id: 'dsp1', n: 5, name: 'DSP (1)', kind: 'pcb', lay: 'edge-z', x0: 404, x1: 405.6, z0: 280, z1: 423, y0: 4, y1: 124 },
  // dashed x 1234..1243, y 681..825
  { id: 'dsp2', n: 6, name: 'DSP (2)', kind: 'pcb', lay: 'edge-z', x0: 414, x1: 415.6, z0: 288, z1: 363, y0: 22, y1: 96 },
];

/**
 * The cooling fan (callout 8). Parts list (pdf p.82 ref 18): DC fan MMS-06D24DU, a 60 mm frame, 25 mm deep
 * (standard for that size; depth est.). The exploded view (p.79) shows it upright with its axis front to back,
 * screwed to the upright SUPPORT FAN plate (65, opening for the airflow, cushion 94 on its top flange), with
 * the U/C-only cover plate (95) in front. The internal view (p.8, top view) shows the support's top flange as a
 * 60 mm strip right in front of the transformer, x 505..622 (37..97.6 mm), y 1005..1028 (z 182.5..194.5 mm).
 * Height on the floor est.
 */
export const FAN = {
  cx: 61.8,
  size: 60,
  depth: 25,
  /** Rear face of the fan, against the support plate (z from the front face). */
  fanZ1: 182.5,
  /** Bottom of the frame above the chassis floor (est.). */
  bottom: 6,
  /** Support plate height and its top flange depth. */
  plateH: 72,
  flange: 12,
} as const;

/** Connectors and small square parts drawn on MAIN (1) (p.8), [x0, z0, x1, z1] in inside mm. */
export const MAIN1_DETAIL = {
  headers: [[183.6, 234, 209.9, 236.5], [186.8, 171.5, 213, 174], [202.7, 126.8, 208.3, 151.8], [269, 125, 274, 151.6], [269, 233.6, 274, 260]] as [number, number, number, number][],
  squares: [[192.2, 325], [201.7, 270], [201.7, 183.5], [282.3, 325], [282.3, 228.4], [282.3, 120.1]] as [number, number][],
};

/** Transformer detail (p.8): core z 235..328.5, coil ends x 32.4..93.2, clamp screws at x 19.9 and 106.3, z 340. */
export const XFMR = { coreZ: [235, 328.5] as [number, number], coilX: [32.4, 93.2] as [number, number], screws: [[19.9, 340], [106.3, 340], [19.9, 215], [106.3, 215]] as [number, number][] };

/** Heat-sink fins: 29 fins at 9.7 mm pitch (p.8, 18.6 px), about 3 mm thick. */
export const FINS = { count: 29, pitch: 9.7, thick: 2.4 };

/** Board callout number → part id (p.8). */
export const CALLOUT_PART: Record<number, string> = Object.fromEntries(INSIDE.filter((p) => p.n).map((p) => [p.n!, p.id]));
