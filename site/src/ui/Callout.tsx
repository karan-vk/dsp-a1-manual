import type { ReactNode } from 'react';
import { AlertTriangle, Info, OctagonAlert, CheckCircle2 } from 'lucide-react';
import { cx } from '../lib/utils.ts';
import s from './Callout.module.css';

export interface CalloutProps {
  tone?: 'info' | 'warn' | 'danger' | 'ok';
  title?: ReactNode;
  /** Override the default icon (pass null for none). */
  icon?: ReactNode | null;
  /** Buttons / links shown at the end (wraps below on narrow screens). */
  actions?: ReactNode;
  children?: ReactNode;
  className?: string;
}

const ICONS = { info: <Info />, warn: <AlertTriangle />, danger: <OctagonAlert />, ok: <CheckCircle2 /> };

/** Full-outline notice box (never a left-border stripe). Use `danger` for mains / stored-charge hazards. */
export function Callout({ tone = 'info', title, icon, actions, children, className }: CalloutProps) {
  const role = tone === 'danger' || tone === 'warn' ? 'note' : undefined;
  return (
    <div className={cx(s.callout, s[tone], className)} role={role}>
      {icon !== null && <span className={s.icon} aria-hidden="true">{icon ?? ICONS[tone]}</span>}
      <div className={s.body}>
        {title && <strong className={s.title}>{title}</strong>} {children}
      </div>
      {actions && <div className={s.actions}>{actions}</div>}
    </div>
  );
}
