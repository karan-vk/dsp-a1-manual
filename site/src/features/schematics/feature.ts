import { Workflow } from 'lucide-react';
import type { FeatureDef, PaletteCommand } from '../../app/types.ts';
import { SHEET_HINTS } from './catalog.ts';

const DESIGNATOR = /^(?:IC|VR|CB|CN|RY|SW|TH|PJ|JK|XL|[RCLQDFTXWJV])\d{1,4}[A-Z]?$/i;

const sheetCommands: PaletteCommand[] = SHEET_HINTS.map((h) => ({
  id: `schematics.sheet.${h.pdf}`,
  title: `Open schematic sheet ${h.name}`,
  subtitle: h.hint,
  keywords: `schematic sheet circuit diagram ${h.name} ${h.hint}`,
  run: ({ navigate, close }) => {
    navigate(`/schematics/${h.pdf}`);
    close();
  },
}));

export const feature: FeatureDef = {
  id: 'schematics',
  nav: [{ group: 'Reference', label: 'Schematics', to: '/schematics', icon: Workflow, order: 10 }],
  routes: [
    { path: 'schematics', lazy: () => import('./IndexPage.tsx') },
    { path: 'schematics/:sheet', lazy: () => import('./SheetPage.tsx') },
  ],
  commands: [
    {
      id: 'schematics.locate',
      title: 'Show a part on the schematic',
      keywords: 'locate find schematic part designator',
      match: (q) => {
        const t = q.trim().replace(/^(locate|find|show)\s+/i, '');
        return DESIGNATOR.test(t) ? { title: `Show ${t.toUpperCase()} on the schematic`, subtitle: 'Opens the sheet zoomed to the part' } : null;
      },
      run: ({ navigate, query, close }) => {
        const t = query.trim().replace(/^(locate|find|show)\s+/i, '').toUpperCase();
        close();
        void import('../../lib/refs.ts').then(async ({ findRefs }) => {
          const hits = (await findRefs(t)).filter((h) => h.sch?.length);
          const h = hits[0];
          if (hits.length === 1 && h?.sch?.[0]) navigate(`/schematics/${h.sch[0].pdfPage}?ref=${encodeURIComponent(h.ref)}&board=${encodeURIComponent(h.board)}`);
          else navigate(`/schematics?find=${encodeURIComponent(t)}`);
        });
      },
    },
    ...sheetCommands,
  ],
  inspector: [{ id: 'schematics.context', title: 'On the schematic', order: 12, lazy: () => import('./InspectorSection.tsx') }],
};
