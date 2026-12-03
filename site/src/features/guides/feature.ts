import { BookOpenCheck } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'guides',
  nav: [{ group: 'Diagnose', label: 'Repair guides', to: '/guides', icon: BookOpenCheck, order: 20, keywords: 'repair guide fix how to journey step by step video' }],
  routes: [
    { path: 'guides', lazy: () => import('./GuidesIndex.tsx') },
    { path: 'guides/:id', lazy: () => import('./GuidePage.tsx') },
  ],
  commands: [
    {
      id: 'guides.index',
      title: 'Repair guides',
      keywords: 'repair fix guide journey step by step',
      run: ({ navigate, close }) => {
        navigate('/guides');
        close();
      },
    },
  ],
};
