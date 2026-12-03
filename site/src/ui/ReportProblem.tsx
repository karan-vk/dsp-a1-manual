import { Flag } from 'lucide-react';
import { dataCorrectionUrl } from '../lib/links.github.ts';
import { cx } from '../lib/utils.ts';
import s from './ReportProblem.module.css';

/**
 * "Report a problem with this": opens a prefilled data-correction issue on GitHub in a new tab.
 * The title is `[Data] <label> (pdf p.<page>)`; the issue's page URL and manual page fields are filled in too.
 */
export function ReportProblem({ label, pdfPage, className, children }: { label?: string; pdfPage?: number | null; className?: string; children?: React.ReactNode }) {
  return (
    <a className={cx(s.report, className)} href={dataCorrectionUrl({ label, pdfPage })} target="_blank" rel="noreferrer noopener" data-print="hide">
      <Flag aria-hidden="true" />
      {children ?? 'Report a problem with this'}
      <span className="visually-hidden"> (opens GitHub in a new tab)</span>
    </a>
  );
}
