import { BookOpen } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'original',
  nav: [{ group: 'Reference', label: 'Original manual', to: '/original', icon: BookOpen, order: 90 }],
  routes: [
    { path: 'original', lazy: () => import('./OriginalIndex.tsx') },
    { path: 'original/:page', lazy: () => import('./OriginalPage.tsx') },
  ],
  commands: [
    {
      id: 'original-page',
      title: 'Open original page',
      match: (q) => {
        const m = /^(?:open\s+)?(?:pdf\s*)(\d{1,2})$/i.exec(q.trim());
        return m && Number(m[1]) >= 2 && Number(m[1]) <= 91 ? { title: `Open pdf page ${m[1]} of the original scan` } : null;
      },
      run: ({ navigate, query }) => navigate(`/original/${/(\d+)/.exec(query)![1]}`),
    },
  ],
};
