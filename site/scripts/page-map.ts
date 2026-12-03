// The page map of the scanned service manual: pdfPage -> printed page number, title and section.
// Source: work/EXTRACTION_GUIDE.md, corrected against the printed footers ("E-43/J-41") found in the OCR.
// Extracted data (pcb.json / schematic-pNN.json) may override `manualPage` at data-build time.

export interface SectionDef { id: string; title: string; from: number; to: number }
export interface PageInfo { pdfPage: number; manualPage: string | null; title: string; section: string; sectionTitle: string }

export const SECTIONS: SectionDef[] = [
  { id: 'front', title: 'Front matter', from: 2, to: 4 },
  { id: 'specs', title: 'Specifications & tables', from: 5, to: 7 },
  { id: 'procedures', title: 'Internal view, disassembly, adjustments', from: 8, to: 10 },
  { id: 'diag', title: 'Self-diagnosis (DIAG)', from: 11, to: 23 },
  { id: 'display', title: 'Display data', from: 24, to: 24 },
  { id: 'ic', title: 'IC data', from: 25, to: 39 },
  { id: 'block', title: 'Block diagrams', from: 40, to: 41 },
  { id: 'pcb', title: 'Printed circuit boards', from: 42, to: 53 },
  { id: 'schematic', title: 'Schematic diagrams', from: 54, to: 61 },
  { id: 'parts', title: 'Electrical parts list', from: 62, to: 78 },
  { id: 'mechanical', title: 'Exploded views & mechanical parts', from: 79, to: 84 },
  { id: 'remote', title: 'Remote control transmitter', from: 85, to: 89 },
  { id: 'back', title: 'Resistor list & back cover', from: 90, to: 91 },
];

const TITLES: Record<number, string> = {
  2: 'Cover, important notice, contents',
  3: 'To service personnel, rear panels',
  4: 'Rear panels by market model',
  5: 'Specifications',
  6: 'DSP parameter table',
  7: 'SET MENU table, dimensions',
  8: 'Internal view, disassembly',
  9: 'Disassembly procedures',
  10: 'Adjustments: idling current, test points',
  23: 'DIAG VER/EXT · Display data (FL tube V901)',
  24: 'Display data (FL tube V901)',
  40: 'Block diagram (1)',
  41: 'Block diagram (2)',
  53: 'Printed circuit boards · Pin connection diagram',
  78: 'Parts list: TONE CONTROL, chip resistors',
  79: 'Exploded view',
  80: 'Exploded view (details)',
  85: 'Remote control: schematic',
  86: 'Remote control: key arrangement, fixed codes',
  87: 'Remote control: learning and macro keys',
  88: 'Remote control: lighting, transmission',
  89: 'Remote control: exploded view, parts',
  90: 'Parts list for carbon resistors',
  91: 'Back cover',
};

// Printed page numbers. Single pages: pdfPage-2 for 3..39; A3 spreads and fold-outs from the printed footers.
const MANUAL: Record<number, string | null> = {
  2: 'cover', 40: '38-39', 41: '40-41', 42: '42-43', 43: '44-45', 44: '46-47', 45: '48-49', 46: '50-51',
  47: '52-53', 48: '54-55', 49: '56-57', 50: '58-59', 51: '60-61', 52: '62-63', 53: '64',
  54: '65-66', 55: '67', 56: '68', 57: '69', 58: '70', 59: '71', 60: '72', 61: '73',
  78: '90-91', 79: '92-93', 80: '94', 91: null,
};

export function sectionOf(pdfPage: number): SectionDef {
  return SECTIONS.find((s) => pdfPage >= s.from && pdfPage <= s.to) ?? SECTIONS[SECTIONS.length - 1]!;
}

export function manualPageOf(pdfPage: number): string | null {
  if (pdfPage in MANUAL) return MANUAL[pdfPage] ?? null;
  if (pdfPage >= 3 && pdfPage <= 39) return String(pdfPage - 2);
  if (pdfPage >= 62 && pdfPage <= 77) return String(pdfPage + 12);
  if (pdfPage >= 81 && pdfPage <= 90) return String(pdfPage + 14);
  return null;
}

export function titleOf(pdfPage: number): string {
  if (TITLES[pdfPage]) return TITLES[pdfPage]!;
  const s = sectionOf(pdfPage);
  if (s.id === 'diag') return 'Self-diagnosis function (DIAG)';
  if (s.id === 'ic') return 'IC data (pin tables)';
  if (s.id === 'pcb') return 'Printed circuit boards';
  if (s.id === 'schematic') return 'Schematic diagram';
  if (s.id === 'parts') return 'Electrical parts list';
  if (s.id === 'mechanical') return 'Mechanical parts list';
  return s.title;
}

export function pageInfo(pdfPage: number): PageInfo {
  const s = sectionOf(pdfPage);
  return { pdfPage, manualPage: manualPageOf(pdfPage), title: titleOf(pdfPage), section: s.id, sectionTitle: s.title };
}

export const FIRST_PAGE = 2;
export const LAST_PAGE = 91;
export const pad2 = (n: number) => String(n).padStart(2, '0');
