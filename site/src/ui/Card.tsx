import type { HTMLAttributes, ReactNode } from 'react';
import { Link } from 'react-router';
import { cx } from '../lib/utils.ts';
import s from './Card.module.css';

export interface CardProps extends HTMLAttributes<HTMLElement> {
  /** Make the whole card an in-app link. */
  to?: string;
  /** Make the whole card an external link. */
  href?: string;
  /** Padding preset. */
  pad?: 'none' | 'sm' | 'md' | 'lg';
  /** Visual emphasis. 'selected' = amber outline, 'signal' = cyan (active signal stage), 'quiet' = no fill. */
  tone?: 'default' | 'selected' | 'signal' | 'quiet' | 'dashed';
  as?: 'div' | 'section' | 'article' | 'li';
  children?: ReactNode;
}

/** Surface container with a hairline border. Links get hover + focus states. */
export function Card({ to, href, pad = 'md', tone = 'default', as = 'div', className, children, ...rest }: CardProps) {
  const cls = cx(s.card, s[`pad-${pad}`], s[tone], (to || href) && s.interactive, className);
  if (to) return <Link to={to} className={cls} {...(rest as HTMLAttributes<HTMLAnchorElement>)}>{children}</Link>;
  if (href)
    return (
      <a href={href} target="_blank" rel="noreferrer noopener" className={cls} {...(rest as HTMLAttributes<HTMLAnchorElement>)}>
        {children}
      </a>
    );
  const Tag = as;
  return <Tag className={cls} {...rest}>{children}</Tag>;
}
