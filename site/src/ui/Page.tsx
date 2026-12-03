import type { ReactNode } from 'react';
import { Link } from 'react-router';
import { cx, useDocumentTitle } from '../lib/utils.ts';
import s from './Page.module.css';

export interface PageProps {
  children: ReactNode;
  /** 'default' 1180 px measure, 'wide' 1480 px (tables, viewers), 'full' edge to edge (no padding). */
  width?: 'default' | 'wide' | 'full';
  className?: string;
}

/** Content column for a route. Every feature page renders inside one. */
export function Page({ children, width = 'default', className }: PageProps) {
  return <div className={cx(s.page, s[width], className)}>{children}</div>;
}

export interface Crumb { label: string; to?: string }
export interface PageHeaderProps {
  title: ReactNode;
  /** Plain-text title for document.title when `title` is not a string. */
  docTitle?: string;
  /** Small mono line above the title (amber). */
  eyebrow?: ReactNode;
  /** Breadcrumbs shown instead of the eyebrow. */
  crumbs?: Crumb[];
  /** Intro paragraph (reading size, ≤ 68ch). */
  lede?: ReactNode;
  /** Right-aligned actions (buttons, SourceChip, status). */
  actions?: ReactNode;
  /** Use the 44 px hero title (home page only). */
  hero?: boolean;
}

export function PageHeader({ title, docTitle, eyebrow, crumbs, lede, actions, hero }: PageHeaderProps) {
  useDocumentTitle(docTitle ?? (typeof title === 'string' ? title : undefined));
  return (
    <header className={s.header}>
      {crumbs && crumbs.length > 0 ? (
        <nav aria-label="Breadcrumb" className={s.crumbs}>
          {crumbs.map((c, i) => (
            <span key={i}>
              {i > 0 && <span aria-hidden="true" className={s.sep}>/</span>}
              {c.to ? <Link to={c.to}>{c.label}</Link> : <span aria-current="page">{c.label}</span>}
            </span>
          ))}
        </nav>
      ) : eyebrow ? (
        <span className={s.eyebrow}>{eyebrow}</span>
      ) : null}
      <div className={s.titleRow}>
        <h1 className={cx(s.title, hero && s.hero)}>{title}</h1>
        {actions && <div className={s.actions}>{actions}</div>}
      </div>
      {lede && <p className={s.lede}>{lede}</p>}
    </header>
  );
}

export interface SectionProps {
  title?: ReactNode;
  id?: string;
  /** Short note beside the title (right-aligned on wide screens). */
  aside?: ReactNode;
  description?: ReactNode;
  actions?: ReactNode;
  children?: ReactNode;
  className?: string;
  /** Heading level (default 2). */
  level?: 2 | 3;
}

export function Section({ title, id, aside, description, actions, children, className, level = 2 }: SectionProps) {
  const H = level === 2 ? 'h2' : 'h3';
  return (
    <section className={cx(s.section, className)} id={id} aria-labelledby={title && id ? `${id}-title` : undefined}>
      {(title || aside || actions) && (
        <div className={s.sectionHead}>
          {title && <H id={id ? `${id}-title` : undefined} className={level === 2 ? s.h2 : s.h3}>{title}</H>}
          {aside && <span className={s.aside}>{aside}</span>}
          {actions && <div className={s.actions}>{actions}</div>}
        </div>
      )}
      {description && <p className={s.description}>{description}</p>}
      {children}
    </section>
  );
}
