// Production feature discovery (one eager glob). Dev never requests this module: see registry.ts.
import type { FeatureDef } from './types.ts';

export const eagerModules = Object.entries(import.meta.glob<{ feature?: FeatureDef }>('../features/*/feature.{ts,tsx}', { eager: true }));
