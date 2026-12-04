/* Types shared by the main chunk (React layer) and the lazy 3D chunks. No three.js imports. */

/** A projected anchor in CSS px relative to the stage. */
export interface Projected {
  id: string;
  x: number;
  y: number;
  shown: boolean;
}

/** One DOM hotspot. */
export interface HotspotItem {
  id: string;
  /** Name as printed on the unit (or a plain name where nothing is printed). */
  label: string;
  /** Short name for always-visible chips. */
  short?: string;
  /** One plain sentence: what it does. Shown on hover or focus and read by screen readers. */
  what?: string;
  /** Link target: the hotspot renders as a link. Otherwise it is a button that calls onSelect. */
  to?: string;
  /** Mains or stored-charge hazard: red marker. */
  danger?: boolean;
  /** Show a label chip next to the dot (dense views such as the inside). */
  chip?: boolean;
  /** Poster mode: static position in % of the poster box instead of projected px. */
  poster?: { left: number; top: number };
}
