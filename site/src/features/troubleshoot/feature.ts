import { Stethoscope } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'troubleshoot',
  nav: [{ group: 'Diagnose', label: 'Troubleshooter', to: '/troubleshoot', icon: Stethoscope, order: 10, keywords: 'diagnose wizard fault symptom question not working broken' }],
  routes: [
    { path: 'troubleshoot', lazy: () => import('./Wizard.tsx') },
    { path: 'troubleshoot/:node', lazy: () => import('./Wizard.tsx') },
  ],
  commands: [
    {
      id: 'troubleshoot.start',
      title: 'Diagnose a fault (wizard)',
      keywords: 'troubleshoot diagnose wizard symptom broken fault not working',
      run: ({ navigate, close }) => {
        navigate('/troubleshoot');
        close();
      },
    },
  ],
};
