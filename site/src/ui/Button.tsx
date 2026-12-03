import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from 'react';
import { Link } from 'react-router';
import { cx } from '../lib/utils.ts';
import s from './Button.module.css';

export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger';
export type ButtonSize = 'sm' | 'md' | 'lg';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  /** Leading icon (a lucide icon element). */
  icon?: ReactNode;
  /** Trailing icon. */
  iconRight?: ReactNode;
  /** Render as an in-app link. */
  to?: string;
  /** Render as an external link (opens in a new tab). */
  href?: string;
  /** Icon-only button: pass the accessible label here. */
  iconOnly?: boolean;
  full?: boolean;
  pressed?: boolean;
}

/** Button / link with the instrument look. Hit target is always >= 44 px (sm is 36 px for dense toolbars). */
export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = 'secondary', size = 'md', icon, iconRight, to, href, iconOnly, full, pressed, className, children, type, ...rest },
  ref,
) {
  const cls = cx(s.btn, s[variant], s[size], iconOnly && s.iconOnly, full && s.full, pressed && s.pressed, className);
  const inner = (
    <>
      {icon && <span className={s.icon} aria-hidden="true">{icon}</span>}
      {children != null && <span className={iconOnly ? 'visually-hidden' : s.text}>{children}</span>}
      {iconRight && <span className={s.icon} aria-hidden="true">{iconRight}</span>}
    </>
  );
  if (to) {
    return (
      <Link to={to} className={cls} aria-label={rest['aria-label']} title={rest.title}>
        {inner}
      </Link>
    );
  }
  if (href) {
    return (
      <a href={href} className={cls} target="_blank" rel="noreferrer noopener" aria-label={rest['aria-label']} title={rest.title}>
        {inner}
      </a>
    );
  }
  return (
    <button ref={ref} type={type ?? 'button'} className={cls} aria-pressed={pressed} {...rest}>
      {inner}
    </button>
  );
});
