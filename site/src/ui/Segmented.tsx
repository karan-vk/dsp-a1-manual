import type { KeyboardEvent, ReactNode } from 'react';
import { cx } from '../lib/utils.ts';
import s from './Segmented.module.css';

export interface SegmentedOption<T extends string> {
  value: T;
  label: ReactNode;
  icon?: ReactNode;
  /** Accessible label when `label` is icon-only. */
  title?: string;
}

export interface SegmentedProps<T extends string> {
  options: SegmentedOption<T>[];
  value: T;
  onChange: (v: T) => void;
  /** Accessible group name. */
  label: string;
  size?: 'sm' | 'md';
  /** Stretch to container width with equal columns. */
  full?: boolean;
  /** Let options wrap onto more rows when space runs out (e.g. 5+ options on a phone). */
  wrap?: boolean;
  className?: string;
}

/** Mutually exclusive choice (radio group semantics), e.g. reading level, dark/light. */
export function Segmented<T extends string>({ options, value, onChange, label, size = 'md', full, wrap, className }: SegmentedProps<T>) {
  const onKey = (e: KeyboardEvent) => {
    const i = options.findIndex((o) => o.value === value);
    let n = -1;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') n = (i + 1) % options.length;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') n = (i - 1 + options.length) % options.length;
    if (n >= 0) {
      e.preventDefault();
      onChange(options[n]!.value);
      const el = (e.currentTarget as HTMLElement).querySelectorAll<HTMLButtonElement>('button')[n];
      el?.focus();
    }
  };
  return (
    <div
      role="radiogroup"
      aria-label={label}
      className={cx(s.group, s[size], full && s.full, wrap && s.wrap, className)}
      style={full && !wrap ? { gridTemplateColumns: `repeat(${options.length}, minmax(0, 1fr))` } : undefined}
      onKeyDown={onKey}
    >
      {options.map((o) => {
        const sel = o.value === value;
        return (
          <button
            key={o.value}
            type="button"
            role="radio"
            aria-checked={sel}
            tabIndex={sel ? 0 : -1}
            title={o.title}
            aria-label={o.title}
            className={cx(s.opt, sel && s.selected)}
            onClick={() => onChange(o.value)}
          >
            {o.icon && <span className={s.icon} aria-hidden="true">{o.icon}</span>}
            {o.label}
          </button>
        );
      })}
    </div>
  );
}
