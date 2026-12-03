import { Cpu } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'ics',
  nav: [{ group: 'Reference', label: 'IC pinouts', to: '/ics', icon: Cpu, order: 30 }],
  routes: [
    { path: 'ics', lazy: () => import('./Index.tsx') },
    { path: 'ics/semiconductors', lazy: () => import('./Semiconductors.tsx') },
    { path: 'ics/:id', lazy: () => import('./Detail.tsx') },
  ],
  inspector: [{ id: 'ics.pinout', title: 'IC reference', order: 12, lazy: () => import('./Inspector.tsx') }],
};
