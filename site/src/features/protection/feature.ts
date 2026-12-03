import { ShieldAlert } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'protection',
  nav: [{ group: 'Diagnose', label: 'Protection messages', to: '/protection', icon: ShieldAlert, order: 30, keywords: 'shuts off i protection ps prt dc prt tmp prt' }],
  routes: [{ path: 'protection', lazy: () => import('./ProtectionPage.tsx') }],
  commands: [
    {
      id: 'protection.shuts-off',
      title: 'My amp shuts off',
      keywords: 'shuts off turns off protection shutdown cuts out',
      run: ({ navigate, close }) => {
        navigate('/protection');
        close();
      },
    },
  ],
};
