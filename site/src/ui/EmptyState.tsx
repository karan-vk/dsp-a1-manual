import type { ReactNode } from 'react';
import { FileQuestion } from 'lucide-react';
import { cx } from '../lib/utils.ts';
import s from './EmptyState.module.css';

export interface EmptyStateProps {
  title: ReactNode;
  icon?: ReactNode;
  children?: ReactNode;
  /** Data files that would fill this view (shown as mono list, e.g. "data/manual/diag.json"). */
  missing?: string[];
  actions?: ReactNode;
  compact?: boolean;
  className?: string;
}

/** "data/manual/diag.json › menus" → "diag › menus": name the data set, not the build path. */
export function missingLabel(m: string): string {
  return m.replace(/\bdata\/(?:manual|research|synth|derived|locator)\//g, '').replace(/\.json\b/g, '').replace(/\s*\(task [^)]*\)/g, '');
}

/** Honest empty state: says what is missing and what to do instead. */
export function EmptyState({ title, icon, children, missing, actions, compact, className }: EmptyStateProps) {
  return (
    <div className={cx(s.empty, compact && s.compact, className)} role="status">
      <span className={s.icon} aria-hidden="true">{icon ?? <FileQuestion />}</span>
      <div className={s.text}>
        <strong className={s.title}>{title}</strong>
        {children && <div className={s.body}>{children}</div>}
        {missing && missing.length > 0 && (
          <ul className={s.missing} aria-label="Missing data files">
            {missing.map((m) => <li key={m}>{missingLabel(m)}</li>)}
          </ul>
        )}
        {actions && <div className={s.actions}>{actions}</div>}
      </div>
    </div>
  );
}
