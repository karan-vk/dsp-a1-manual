import { SlidersHorizontal } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'adjustments',
  nav: [{ group: 'Procedures', label: 'Adjustments', to: '/adjustments', icon: SlidersHorizontal, order: 30 }],
  routes: [{ path: 'adjustments', lazy: () => import('./AdjustmentsPage.tsx') }],
  commands: [
    { id: 'adjustments.idle', title: 'Set the idling current (bias)', keywords: 'adjustment idling current bias quiescent mV trimmer VR', run: ({ navigate, close }) => { navigate('/adjustments'); close(); } },
    { id: 'adjustments.log', title: 'Log idling-current readings', keywords: 'log measurement idling bias mV case', run: ({ navigate, close }) => { navigate('/adjustments#readings'); close(); } },
  ],
};
