import { Info } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'about',
  nav: [{ group: 'Reference', label: 'About and credits', to: '/about', icon: Info, order: 100, keywords: 'credits sources copyright licence unofficial verification limitations bughunter' }],
  routes: [{ path: 'about', lazy: () => import('./AboutPage.tsx') }],
};
