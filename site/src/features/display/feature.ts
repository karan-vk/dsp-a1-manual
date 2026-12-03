import { Monitor } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'display',
  nav: [{ group: 'Reference', label: 'Display', to: '/display', icon: Monitor, order: 60 }],
  routes: [{ path: 'display', lazy: () => import('./DisplayPage.tsx') }],
  inspector: [{ id: 'display.tube', title: 'Front display', order: 20, lazy: () => import('./DisplayInspector.tsx') }],
};
