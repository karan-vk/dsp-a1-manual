/*
 * GitHub links for the project: the repository, issue templates and prefilled issue URLs.
 * Shared so any page can offer a "report this" link.
 */
export const REPO_URL = 'https://github.com/karan-vk/dsp-a1-manual';
export const AUTHOR_URL = 'https://github.com/karan-vk';
export const ISSUES_URL = `${REPO_URL}/issues`;
export const NEW_ISSUE_CHOOSER_URL = `${REPO_URL}/issues/new/choose`;

/** Issue-form templates in .github/ISSUE_TEMPLATE/. */
export type IssueTemplate = '2-parts-link.yml' | (string & {});

/**
 * A prefilled "new issue" URL for one template, with the title URL-encoded. `fields` prefill form fields: GitHub
 * issue forms fill the field whose `id` matches the query parameter (the data-correction form has `url` and `page`).
 */
export function issueUrl(template: IssueTemplate, title: string, fields?: Record<string, string | undefined>): string {
  let out = `${REPO_URL}/issues/new?template=${encodeURIComponent(template)}&title=${encodeURIComponent(title)}`;
  for (const [k, v] of Object.entries(fields ?? {})) if (v) out += `&${encodeURIComponent(k)}=${encodeURIComponent(v)}`;
  return out;
}

/** The address of the page the reader is on, without the split-view side pane (`?beside=`), for an issue's "Site page" field. */
export function currentPageUrl(): string | undefined {
  if (typeof window === 'undefined') return undefined;
  try {
    const u = new URL(window.location.href);
    u.searchParams.delete('beside');
    return u.toString();
  } catch {
    return undefined;
  }
}

/** The current page's name (document title without the site suffix), the fallback label for a report. */
function pageTitle(): string | undefined {
  if (typeof document === 'undefined') return undefined;
  const t = document.title.split(/\s+[·|\u2013-]\s+/)[0]?.trim();
  return t && !/^DSP-A1/i.test(t) ? t : undefined;
}

/**
 * Prefilled data-correction issue: title `[Data] <ref or label> (pdf p.<page>)`, plus the `url` and `page` form fields.
 * `label` is the designator or what the fact is ("R333", "idling current rating").
 */
export function dataCorrectionUrl(o: { label?: string; pdfPage?: number | null }): string {
  const label = (o.label ?? '').trim() || pageTitle() || 'a fact on this page';
  const page = o.pdfPage != null && Number.isFinite(o.pdfPage) ? `pdf p.${o.pdfPage}` : undefined;
  return issueUrl('1-data-correction.yml', `[Data] ${label}${page ? ` (${page})` : ''}`, { url: currentPageUrl(), page });
}
