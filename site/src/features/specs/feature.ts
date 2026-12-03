import { Gauge } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'specs',
  nav: [{ group: 'Reference', label: 'Specifications', to: '/specs', icon: Gauge, order: 50 }],
  routes: [
    { path: 'specs', lazy: () => import('./SpecsPage.tsx') },
    { path: 'specs/front', lazy: async () => ({ Component: (await import('./Panels.tsx')).FrontPage }) },
    { path: 'specs/rear', lazy: async () => ({ Component: (await import('./Panels.tsx')).RearPage }) },
    { path: 'specs/inside', lazy: () => import('./InsidePage.tsx') },
    { path: 'specs/set-menu', lazy: () => import('./SetMenuPage.tsx') },
    { path: 'specs/dsp-programs', lazy: () => import('./DspPage.tsx') },
    { path: 'specs/notices', lazy: () => import('./NoticesPage.tsx') },
  ],
};
