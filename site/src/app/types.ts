/*
 * The feature registry contract. Each section lives in src/features/<id>/ and exports from feature.ts(x):
 *
 *   export const feature: FeatureDef = {
 *     id: 'schematics',
 *     nav: [{ group: 'Reference', label: 'Schematics', to: '/schematics', icon: CircuitBoard, order: 10 }],
 *     routes: [{ path: 'schematics', lazy: () => import('./SchematicsIndex') },
 *              { path: 'schematics/:sheet', lazy: () => import('./SchematicSheet') }],
 *   };
 *
 * Route modules export `Component` (or a default export) and optionally `loader`, `ErrorBoundary`.
 * Keep feature.ts light: it is loaded eagerly at startup; heavy code belongs in the lazy route modules.
 */
import type { ComponentType } from 'react';
import type { NavigateFunction } from 'react-router';
import type { RefEntry, SearchDoc } from '../lib/types.ts';

export const NAV_GROUPS = ['Diagnose', 'Understand', 'Reference', 'Procedures'] as const;
export type NavGroup = (typeof NAV_GROUPS)[number];

export interface NavItemDef {
  group: NavGroup;
  label: string;
  to: string;
  icon?: ComponentType<{ size?: number; 'aria-hidden'?: boolean | 'true' }>;
  /** Position within the group (lower first). */
  order: number;
  /** Small trailing marker, e.g. "soon" (placeholders set this automatically). */
  badge?: string;
  /** `to` of another nav item to nest under (indented). Usually set centrally in app/nav.ts. */
  parent?: string;
  /** Extra words for the palette's section search. */
  keywords?: string;
}

export interface RouteDef {
  /** Path relative to the root, without a leading slash: 'parts', 'parts/:board/:ref'. */
  path?: string;
  /** The home route uses `index: true`. */
  index?: boolean;
  lazy: () => Promise<Record<string, unknown>>;
  children?: RouteDef[];
}

export interface PaletteCommandContext {
  navigate: NavigateFunction;
  /** The full query typed into the palette. */
  query: string;
  close: () => void;
}
export interface PaletteCommand {
  id: string;
  /** Shown in the palette when the query matches `title`/`keywords`, or when `match` returns a result. */
  title: string;
  subtitle?: string;
  keywords?: string;
  /**
   * Parameterised commands: inspect the query and return a concrete label (or null if not applicable).
   * e.g. "decode status 24" → { title: 'Decode STATUS byte 0x24' }
   */
  match?: (query: string) => { title: string; subtitle?: string } | null;
  run: (ctx: PaletteCommandContext) => void;
}

export interface InspectorSectionProps {
  /** Board-scoped key, e.g. "MAIN:R333". */
  refKey: string;
  /** Designator, e.g. "R333" (named `designator` because `ref` is reserved by React). */
  designator: string;
  board: string;
  entry: RefEntry | undefined;
}
export interface InspectorSectionDef {
  id: string;
  title: string;
  /** Lower first. Foundation sections use 0–9; features use 10+. */
  order: number;
  /** Lazy component rendered inside the component inspector. */
  lazy: () => Promise<{ default: ComponentType<InspectorSectionProps> }>;
}

export interface FeatureDef {
  id: string;
  nav?: NavItemDef[];
  routes: RouteDef[];
  /** Optional runtime search documents (most come from build-data's search index). */
  search?: () => Promise<SearchDoc[]>;
  /** Command-palette actions. */
  commands?: PaletteCommand[];
  /** Sections contributed to the shared component inspector. */
  inspector?: InspectorSectionDef[];
  /** True for foundation placeholders (shows a "soon" badge in the nav). */
  placeholder?: boolean;
}
