import { Wrench } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'disassembly',
  nav: [{ group: 'Procedures', label: 'Disassembly', to: '/disassembly', icon: Wrench, order: 20 }],
  routes: [{ path: 'disassembly', lazy: () => import('./DisassemblyPage.tsx') }],
  commands: [
    {
      id: 'disassembly.procedure',
      title: 'Disassembly procedure',
      keywords: 'disassembly open remove cover panel screws',
      match: (q) => {
        const m = /^(?:disassembly|procedure|remove)\s*([1-6])$/i.exec(q.trim());
        return m ? { title: `Disassembly procedure ${m[1]}` } : null;
      },
      run: ({ navigate, query, close }) => {
        const n = /([1-6])\s*$/.exec(query)?.[1];
        navigate(n ? `/disassembly#procedure-${n}` : '/disassembly');
        close();
      },
    },
    { id: 'disassembly.open', title: 'Open the amplifier (remove covers)', keywords: 'disassembly top cover front panel screws open', run: ({ navigate, close }) => { navigate('/disassembly'); close(); } },
  ],
};
