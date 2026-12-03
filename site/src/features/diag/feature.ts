import { Activity } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';

export const feature: FeatureDef = {
  id: 'diag',
  nav: [{ group: 'Diagnose', label: 'DIAG mode', to: '/diag', icon: Activity, order: 40, keywords: 'self diagnosis simulator status ad data' }],
  routes: [
    { path: 'diag', lazy: () => import('./DiagPage.tsx') },
    { path: 'diag/:menu', lazy: () => import('./DiagPage.tsx') },
  ],
  commands: [
    {
      id: 'diag.menu',
      title: 'Open DIAG menu',
      keywords: 'diag menu simulator',
      match: (q) => {
        const m = /^diag\s*(?:menu\s*)?(\d{1,2})$/i.exec(q.trim());
        return m && Number(m[1]) >= 1 && Number(m[1]) <= 11 ? { title: `Open DIAG menu ${Number(m[1])}` } : null;
      },
      run: ({ navigate, query, close }) => {
        const m = /(\d{1,2})/.exec(query);
        if (m) navigate(`/diag/${Number(m[1])}`);
        close();
      },
    },
  ],
};
