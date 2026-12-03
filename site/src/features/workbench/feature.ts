import { ClipboardList } from 'lucide-react';
import type { FeatureDef } from '../../app/types.ts';
import { links } from '../../lib/links.ts';

export const feature: FeatureDef = {
  id: 'workbench',
  nav: [{ group: 'Diagnose', label: 'Case file', to: links.caseFile(), icon: ClipboardList, order: 45 }],
  routes: [{ path: 'case', lazy: () => import('./Workbench.tsx') }],
  commands: [{
    id: 'case.measurement',
    title: 'Log a measurement',
    keywords: 'case reading voltage',
    run: ({ navigate, close }) => { navigate(`${links.caseFile()}?action=measure`); close(); },
  }],
};
