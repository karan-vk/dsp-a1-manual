import { createBrowserRouter } from 'react-router';
import { Root } from './Root.tsx';
import { NotFound, RouteError } from './RouteError.tsx';
import { featureRoutes } from './registry.ts';

const basename = import.meta.env.BASE_URL.replace(/\/$/, '') || '/';

export const router = createBrowserRouter(
  [
    {
      path: '/',
      Component: Root,
      // first paint while the first lazy route loads (index.html already painted the theme background)
      HydrateFallback: () => null,
      children: [
        {
          errorElement: <RouteError />,
          children: [
            ...featureRoutes,
            { path: '_kitchen', lazy: () => import('./kitchen/Kitchen.tsx') },
            { path: '*', Component: NotFound },
          ],
        },
      ],
    },
  ],
  { basename },
);
