import { Hammer } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'refurbish',
  nav: [{ group: 'Procedures', label: 'Refurbish', to: '/refurbish', icon: Hammer, order: 40 }],
  routes: [{ path: 'refurbish', lazy: () => import('./RefurbishPage.tsx') }],
  commands: [
    {
      id: 'refurbish.plan',
      title: 'Refurbish plan: what to replace, what it costs',
      keywords: 'refurbish refurbishment recap capacitors cost cheap tiers restore service old ageing',
      run: ({ navigate, close }) => {
        navigate('/refurbish');
        close();
      },
    },
    {
      id: 'refurbish.c21',
      title: 'Best-value fix: replace back-up capacitor C21',
      keywords: 'C21 backup memory capacitor settings lost IC5 LC78213 leak supercap',
      run: ({ navigate, close }) => {
        navigate('/refurbish#best-value');
        close();
      },
    },
    {
      id: 'refurbish.caps',
      title: 'Electrolytic capacitors per board',
      keywords: 'capacitors electrolytic list board recap 361 counts refs',
      run: ({ navigate, close }) => {
        navigate('/refurbish#capacitors');
        close();
      },
    },
  ],
};
