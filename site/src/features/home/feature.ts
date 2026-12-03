import { Gauge } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'home',
  nav: [{ group: 'Diagnose', label: 'Bench', to: '/', icon: Gauge, order: 0 }],
  routes: [{ index: true, lazy: () => import('./Home.tsx') }],
};
