/*
 * Central sidebar labels, groups and order (the newer artboards: Journey, Workbench, Trace).
 * Features keep their own ids, routes and `nav` entries; the registry applies these overrides by `to` when
 * it merges the nav, so a feature's label in feature.ts does not need to change. Items not listed here keep
 * what their feature declares. `parent` nests an item under another one (indented, shown with its parent).
 */
import type { NavGroup } from './types.ts';

export interface NavOverride {
  label?: string;
  group?: NavGroup;
  order?: number;
  /** `to` of the item this one is nested under. */
  parent?: string;
  /** Extra words the palette's section search matches (the old label is added automatically). */
  keywords?: string;
}

export const NAV_OVERRIDES: Record<string, NavOverride> = {
  // Diagnose
  '/': { label: 'Bench', group: 'Diagnose', order: 0 },
  '/troubleshoot': { label: 'Diagnosis wizard', group: 'Diagnose', order: 10, keywords: 'troubleshooter questions symptoms' },
  '/guides': { label: 'Repair guides', group: 'Diagnose', order: 20, keywords: 'journeys how to fix' },
  '/diag': { label: 'DIAG mode', group: 'Diagnose', order: 30, keywords: 'diagnostic self test' },
  '/case': { label: 'My workbench', group: 'Diagnose', order: 40, keywords: 'case file measurements log' },
  '/protection': { label: 'Protection messages', group: 'Diagnose', order: 50 },
  '/tools': { label: 'Decoders & calculators', group: 'Diagnose', order: 60 },
  // Understand
  '/signal-flow': { label: 'Signal and power tracer', group: 'Understand', order: 10, keywords: 'signal flow power tree interconnect boards map' },
  '/how-it-works': { label: 'How it works', group: 'Understand', order: 20 },
  '/glossary': { label: 'Glossary', group: 'Understand', order: 30 },
  // Reference
  '/schematics': { label: 'Schematics and boards', group: 'Reference', order: 10, keywords: 'schematic circuit diagram' },
  '/boards': { label: 'Circuit boards', group: 'Reference', order: 11, parent: '/schematics', keywords: 'pcb board layout' },
  '/parts': { label: 'Parts', group: 'Reference', order: 20 },
  '/refurbish': { label: 'Refurbish', group: 'Reference', order: 30, keywords: 'recap restore' },
  '/ics': { label: 'IC pinouts', group: 'Reference', order: 40 },
  '/specs': { label: 'Specifications', group: 'Reference', order: 50 },
  '/display': { label: 'Display', group: 'Reference', order: 60 },
  '/remote': { label: 'Remote control', group: 'Reference', order: 70 },
  '/original': { label: 'Original manual', group: 'Reference', order: 90 },
  '/about': { label: 'About and credits', group: 'Reference', order: 100 },
  // Procedures
  '/safety': { label: 'Safety first', group: 'Procedures', order: 10 },
  '/disassembly': { label: 'Disassembly', group: 'Procedures', order: 20 },
  '/adjustments': { label: 'Adjustments', group: 'Procedures', order: 30 },
};
