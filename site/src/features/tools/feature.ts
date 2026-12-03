import { Calculator } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'tools',
  nav: [{ group: 'Diagnose', label: 'Decoders & calculators', to: '/tools', icon: Calculator, order: 50 }],
  routes: [
    { path: 'tools', lazy: () => import('./ToolsPage.tsx') },
    { path: 'tools/:tool', lazy: () => import('./ToolsPage.tsx') },
  ],
  commands: [
    { id: 'tools.resistor', title: 'Decode resistor colour bands', run: ({ navigate, close }) => { navigate('/tools/resistor'); close(); } },
    { id: 'tools.idling', title: 'Calculate idling current', run: ({ navigate, close }) => { navigate('/tools/idling-current'); close(); } },
    {
      id: 'tools.status',
      title: 'Decode DIAG STATUS hex',
      match: (query) => /^decode status (?:0x)?[0-9a-f]{1,2}$/i.test(query) ? { title: 'Decode DIAG STATUS hex' } : null,
      run: ({ navigate, close, query }) => {
        const hex = query.trim().split(/\s+/).at(-1) ?? '00';
        navigate('/tools/diag-status?' + new URLSearchParams({ hex }));
        close();
      },
    },
  ],
};
