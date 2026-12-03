import { Radio } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'remote',
  nav: [{ group: 'Reference', label: 'Remote control', to: '/remote', icon: Radio, order: 70 }],
  routes: [{ path: 'remote', lazy: () => import('./RemotePage.tsx') }],
  commands: [
    {
      id: 'remote.key',
      title: 'Remote control: what does a key do?',
      keywords: 'remote rav160 key learn macro code',
      run: ({ navigate, close }) => {
        navigate('/remote');
        close();
      },
    },
    {
      id: 'remote.fix',
      title: 'Remote control: troubleshoot a dead or weak remote',
      keywords: 'remote dead batteries learning infrared',
      run: ({ navigate, close }) => {
        navigate('/remote?tab=fix');
        close();
      },
    },
  ],
};
