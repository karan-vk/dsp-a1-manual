import { Lightbulb } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'how-it-works',
  nav: [{ group: 'Understand', label: 'How it works', to: '/how-it-works', icon: Lightbulb, order: 10 }],
  routes: [
    { path: 'how-it-works', lazy: () => import('./HowItWorksPage.tsx') },
    { path: 'how-it-works/:topic', lazy: () => import('./HowItWorksPage.tsx') },
  ],
  commands: [
    {
      id: 'how-it-works.open',
      title: 'How the amplifier works',
      keywords: 'theory explain chapters signal path board map',
      run: ({ navigate, close }) => {
        navigate('/how-it-works');
        close();
      },
    },
  ],
};
