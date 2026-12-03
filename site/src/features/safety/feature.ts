import { TriangleAlert } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'safety',
  nav: [{ group: 'Procedures', label: 'Safety first', to: '/safety', icon: TriangleAlert, order: 10 }],
  routes: [{ path: 'safety', lazy: () => import('./SafetyPage.tsx') }],
  commands: [
    { id: 'safety.discharge', title: 'How to discharge the capacitors', keywords: 'safety capacitor discharge bleed stored charge', run: ({ navigate, close }) => { navigate('/safety#discharge'); close(); } },
    { id: 'safety.first-power', title: 'Safe first power-up (current limiter / dim bulb)', keywords: 'safety dim bulb variac limiter power up', run: ({ navigate, close }) => { navigate('/safety#first-power-up'); close(); } },
    { id: 'safety.leakage', title: 'Leakage current test', keywords: 'safety leakage 0.5 mA 120V', run: ({ navigate, close }) => { navigate('/safety#leakage'); close(); } },
  ],
};
