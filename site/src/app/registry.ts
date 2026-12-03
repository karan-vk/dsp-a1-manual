/*
 * Discovers features from src/features/*\/feature.ts(x). Never edit this file to add a feature:
 * create the folder and export `feature`; the registry picks it up.
 */
import type { RouteObject } from 'react-router';
import { NAV_OVERRIDES } from './nav.ts';
import { NAV_GROUPS, type FeatureDef, type NavItemDef, type RouteDef } from './types.ts';

type FeatureModule = { feature?: FeatureDef };

/**
 * Production: one eager glob (registry-eager.ts, a single chunk). Dev: each feature.ts is imported on its own and a feature that fails to
 * load (a half-written file while agents work in parallel) is skipped with a console warning instead of
 * taking the whole app down.
 */
async function loadModules(): Promise<[string, FeatureModule][]> {
  if (import.meta.env.DEV) {
    const lazy = import.meta.glob<FeatureModule>('../features/*/feature.{ts,tsx}');
    const settled = await Promise.allSettled(Object.entries(lazy).map(async ([p, load]) => [p, await load()] as [string, FeatureModule]));
    return settled.flatMap((r, i) => {
      if (r.status === 'fulfilled') return [r.value];
      console.warn(`[registry] skipped ${Object.keys(lazy)[i]}: it failed to load`, r.reason);
      return [];
    });
  }
  return (await import('./registry-eager.ts')).eagerModules;
}

const modules = await loadModules();

export const features: FeatureDef[] = modules
  .map(([path, m]) => {
    if (!m.feature) console.warn(`[registry] ${path} does not export "feature"`);
    return m.feature;
  })
  .filter((f): f is FeatureDef => Boolean(f))
  .sort((a, b) => a.id.localeCompare(b.id));

/** Normalise a lazy route module: accept `Component` or a default export. */
function toRoute(r: RouteDef): RouteObject {
  const lazy = async () => {
    const m = (await r.lazy()) as Record<string, unknown>;
    const out: Record<string, unknown> = { ...m };
    if (!out.Component && m.default) out.Component = m.default;
    delete out.default;
    return out;
  };
  const base = { lazy, children: r.children?.map(toRoute) } as RouteObject;
  return r.index ? ({ index: true, lazy } as RouteObject) : { ...base, path: r.path };
}

export const featureRoutes: RouteObject[] = features.flatMap((f) => f.routes.map(toRoute));

export type NavItemOut = NavItemDef & { featureId: string; placeholder: boolean; /** The label the feature declared. */ featureLabel: string };
export interface NavGroupOut {
  group: string;
  items: NavItemOut[];
}

/** Feature nav entries with the central labels/groups/order of app/nav.ts applied. */
const allNav: NavItemOut[] = features.flatMap((f) =>
  (f.nav ?? []).map((n) => {
    const o = NAV_OVERRIDES[n.to] ?? {};
    const keywords = [n.keywords, o.keywords, o.label && o.label !== n.label ? n.label : undefined].filter(Boolean).join(' ') || undefined;
    return { ...n, ...o, keywords, featureId: f.id, placeholder: Boolean(f.placeholder), featureLabel: n.label };
  }),
);

/** Sorted by order; nested items (parent) follow their parent directly. */
export const navGroups: NavGroupOut[] = NAV_GROUPS.map((group) => {
  const inGroup = allNav.filter((n) => n.group === group).sort((a, b) => a.order - b.order || a.label.localeCompare(b.label));
  const top = inGroup.filter((n) => !n.parent || !inGroup.some((p) => p.to === n.parent));
  const items = top.flatMap((t) => [t, ...inGroup.filter((c) => c.parent === t.to && c !== t)]);
  return { group, items };
}).filter((g) => g.items.length > 0);

/** Every nav entry, flat (for pickers such as the split view's page menu). */
export const navItems: NavItemOut[] = navGroups.flatMap((g) => g.items);

export const allCommands = features.flatMap((f) => f.commands ?? []);
export const inspectorSections = features.flatMap((f) => f.inspector ?? []).sort((a, b) => a.order - b.order);
export const runtimeSearchProviders = features.filter((f) => f.search).map((f) => f.search!);

/** Duplicate-path check (dev aid): two features must not claim the same route. */
if (import.meta.env.DEV) {
  const seen = new Map<string, string>();
  for (const f of features)
    for (const r of f.routes) {
      const k = r.index ? '(index)' : r.path ?? '';
      if (seen.has(k)) console.warn(`[registry] route "${k}" claimed by both ${seen.get(k)} and ${f.id}`);
      seen.set(k, f.id);
    }
}
