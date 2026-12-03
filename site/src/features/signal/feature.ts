import { Waypoints } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'signal',
  nav: [{ group: 'Understand', label: 'Signal flow', to: '/signal-flow', icon: Waypoints, order: 20 }],
  routes: [
    { path: 'signal-flow', lazy: () => import('./SignalPage.tsx') },
    { path: 'power-tree', lazy: () => import('./PowerPage.tsx') },
    { path: 'interconnect', lazy: () => import('./InterconnectPage.tsx') },
  ],
};
