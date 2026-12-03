// Keep this file tiny: it is loaded eagerly at startup.
import { Package, ShoppingBag } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

/** Yamaha part numbers: two characters then six (VZ800900, Vi845900, iA093320, HV453470, XC115B00, V2261600). */
const PART_NO = /^[A-Z][A-Z0-9][0-9]{3}[0-9A-Z]{2,3}$/i;
/** Board-scoped refs typed as "MAIN C380" / "MAIN:C380" or a bare designator. */
const DESIG = /^(?:(FUNCTION|MAIN|DSP|VIDEO|TONE(?:\s+CON(?:TROL)?)?)\s*[:·\s]\s*)?((?:IC|VR|CB|RY|SW|TH|PJ|JK|XL|TE|[RCLQDFTUVWG])\d{1,4}[AC]?)$/i;

export const feature: FeatureDef = {
  id: 'parts',
  nav: [
    { group: 'Reference', label: 'Parts', to: '/parts', icon: Package, order: 40 },
    { group: 'Reference', label: 'Modern replacements', to: '/parts/modern', icon: ShoppingBag, order: 41, parent: '/parts', keywords: 'buy modern replacement equivalent digikey mouser lcsc substitute order' },
  ],
  routes: [
    { path: 'parts', lazy: () => import('./PartsPage.tsx') },
    { path: 'parts/bom', lazy: () => import('./BomPage.tsx') },
    { path: 'parts/modern', lazy: () => import('./ModernPage.tsx') },
  ],
  commands: [
    {
      id: 'parts.find-number',
      title: 'Find a part number in the parts list',
      keywords: 'part number yamaha order',
      match: (q) => {
        const t = q.trim();
        if (!PART_NO.test(t) || !/\d{4}/.test(t)) return null;
        return { title: `Find part number ${t}`, subtitle: 'Parts list · matches i/I and O/0 alike' };
      },
      run: ({ navigate, query, close }) => {
        navigate(`/parts?q=${encodeURIComponent(query.trim())}`);
        close();
      },
    },
    {
      id: 'parts.find-ref',
      title: 'Show a reference in the parts list',
      match: (q) => {
        const m = DESIG.exec(q.trim());
        if (!m) return null;
        const board = m[1]?.toUpperCase();
        return { title: `Parts list: ${board ? `${board} · ` : ''}${m[2]!.toUpperCase()}`, subtitle: board ? 'Board-scoped reference' : 'Every board that uses this reference' };
      },
      run: ({ navigate, query, close }) => {
        const m = DESIG.exec(query.trim());
        if (!m) return;
        const ref = m[2]!.toUpperCase();
        navigate(m[1] ? `/parts?board=${encodeURIComponent(m[1].toUpperCase())}&ref=${ref}` : `/parts?q=${encodeURIComponent(ref)}`);
        close();
      },
    },
    {
      id: 'parts.bom',
      title: 'Open my BOM (shopping list)',
      keywords: 'bom cart shopping list parts order buy',
      run: ({ navigate, close }) => {
        navigate('/parts/bom');
        close();
      },
    },
    {
      id: 'parts.modern',
      title: 'Modern replacements: what to buy',
      keywords: 'buy modern replacement equivalent digikey mouser lcsc substitute order shop',
      run: ({ navigate, close }) => {
        navigate('/parts/modern');
        close();
      },
    },
    {
      id: 'parts.caps',
      title: 'Electrolytic capacitor replacement lists',
      keywords: 'recap capacitors electrolytic caps replace refurbish',
      run: ({ navigate, close }) => {
        navigate('/parts/bom#caps');
        close();
      },
    },
    {
      id: 'parts.resistors',
      title: 'Resistor part-number tables (carbon and chip)',
      keywords: 'resistor carbon chip value lookup',
      run: ({ navigate, close }) => {
        navigate('/parts?tab=resistors');
        close();
      },
    },
  ],
  inspector: [{ id: 'parts.details', title: 'In plain words', order: 12, lazy: () => import('./InspectorParts.tsx') }],
};
