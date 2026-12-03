import { CircuitBoard } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';
import { links } from '../../lib/links.ts';
import { DESIGNATOR_FULL_RE, boardKey, findRefs, normRef } from '../../lib/refs.ts';

/** "R333", "MAIN R333", "main:r333", "locate R333" → { ref, board? } */
function parseLocate(q: string): { ref: string; board?: string } | null {
  const t = q.trim().replace(/^(locate|find|board)\s+/i, '');
  const m = /^(?:(main|video|dsp|function|tone\s*con(?:trol)?)\s*[:·\s]\s*)?([a-z]{1,3}\d{1,4}[a-z]?)$/i.exec(t);
  if (!m || !DESIGNATOR_FULL_RE.test(normRef(m[2]!))) return null;
  return { ref: normRef(m[2]!), board: m[1] ? boardKey(m[1]) : undefined };
}

export const feature: FeatureDef = {
  id: 'boards',
  nav: [{ group: 'Reference', label: 'Circuit boards', to: '/boards', icon: CircuitBoard, order: 20 }],
  routes: [
    { path: 'boards', lazy: () => import('./BoardsIndex.tsx') },
    { path: 'boards/:page', lazy: () => import('./BoardPage.tsx') },
  ],
  commands: [
    {
      id: 'boards.locate',
      title: 'Locate a part on the circuit board',
      keywords: 'board pcb locate find position where',
      match: (q) => {
        const p = parseLocate(q);
        return p ? { title: `Show ${p.board ? `${p.board} · ` : ''}${p.ref} on the circuit board`, subtitle: 'Circuit boards' } : null;
      },
      run: ({ navigate, query, close }) => {
        const p = parseLocate(query);
        close();
        if (!p) return navigate('/boards');
        void findRefs(p.ref).then((hits) => {
          const h = hits.find((e) => (!p.board || e.board === p.board) && e.pcb?.length) ?? hits.find((e) => e.pcb?.length);
          const loc = h?.pcb?.[0];
          if (h && loc) navigate(links.board(loc.pdfPage, { ref: h.ref, board: h.board }));
          else navigate(`/boards?find=${encodeURIComponent(p.ref)}${p.board ? `&board=${encodeURIComponent(p.board)}` : ''}`);
        });
      },
    },
    {
      id: 'boards.electrolytics',
      title: 'Electrolytic capacitor map (recapping)',
      keywords: 'recap capacitors electrolytic board map',
      run: ({ navigate, close }) => {
        navigate('/boards/48?layers=el');
        close();
      },
    },
    {
      id: 'boards.idling',
      title: 'Idling-current test points on the board',
      keywords: 'idling bias current adjust vr301 vr302 vr303 vr304 vr305 r333 test point',
      run: ({ navigate, close }) => {
        navigate('/boards/48?layers=idle');
        close();
      },
    },
  ],
  inspector: [{ id: 'boards.onboard', title: 'On the circuit board', order: 15, lazy: () => import('./InspectorSection.tsx') }],
};
