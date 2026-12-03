import { BookA } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'glossary',
  nav: [{ group: 'Understand', label: 'Glossary', to: '/glossary', icon: BookA, order: 30 }],
  routes: [{ path: 'glossary', lazy: () => import('./GlossaryPage.tsx') }],
  commands: [
    {
      id: 'glossary.open',
      title: 'Open the glossary',
      keywords: 'terms definitions abbreviations what does mean',
      run: ({ navigate, close }) => {
        navigate('/glossary');
        close();
      },
    },
  ],
};
