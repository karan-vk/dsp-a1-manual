import type { HTMLAttributes, ReactNode } from 'react';
import { cx } from '../lib/utils.ts';
import s from './Badge.module.css';

export type Tone = 'neutral' | 'accent' | 'signal' | 'ok' | 'warn' | 'danger';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: Tone;
  /** Mono text (for codes, refs, values). */
  mono?: boolean;
  /** Filled (solid) instead of outlined. */
  solid?: boolean;
  icon?: ReactNode;
}

/** Small status / category label. */
export function Badge({ tone = 'neutral', mono, solid, icon, className, children, ...rest }: BadgeProps) {
  return (
    <span className={cx(s.badge, s[tone], mono && s.mono, solid && s.solid, className)} {...rest}>
      {icon && <span className={s.icon} aria-hidden="true">{icon}</span>}
      {children}
    </span>
  );
}
