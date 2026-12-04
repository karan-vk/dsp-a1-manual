import { useState, type KeyboardEvent, type MouseEvent, type ReactNode } from 'react';
import { Link } from 'react-router';
import { Check, ExternalLink, Flag, ShoppingBag } from 'lucide-react';
import { issueUrl } from '../../lib/links.github.ts';
import { PartPreview } from '../../lib/three3d/parts/PartPreview.tsx';
import type { ModernItem, ModernLink, ModernOption } from '../../lib/types.ts';
import { cx, useMediaQuery } from '../../lib/utils.ts';
import { Badge, Callout, Drawer } from '../../ui/index.ts';
import { bestOption, cautionFor, isHttp, itemsFor, priceText, searchLinks, seenDate, statusInfo, useModern } from './modern.ts';
import s from './Buy.module.css';

/** External link with the attributes every outbound link here carries. */
export function ExtLink({ href, className, children, title }: { href: string; className?: string; children: ReactNode; title?: string }) {
  if (!isHttp(href)) return <span className={className}>{children}</span>;
  return (
    <a href={href} target="_blank" rel="noopener noreferrer nofollow" className={cx(s.ext, className)} title={title}>
      {children}
      <ExternalLink aria-hidden="true" />
      <span className="visually-hidden"> (opens in a new tab)</span>
    </a>
  );
}

/** The title for a "report a problem" issue: `[Parts] MAIN C21 0.047F 5.5V`. */
export const reportTitle = (context: string) => `[Parts] ${context}`.replace(/\s+/g, ' ').trim();

function LinkRow({ l, mpn }: { l: ModernLink; mpn?: string | null }) {
  const price = priceText(l);
  const seen = seenDate(l.accessed);
  const verified = Boolean(l.linkVerified);
  return (
    <li className={s.link}>
      <ExtLink href={l.url} className={s.shop}>
        <span className="visually-hidden">Open {mpn ? `${mpn} ` : ''}at </span>
        {l.distributor}
      </ExtLink>
      {verified ? (
        <span className={s.ok}><Check aria-hidden="true" /> link checked</span>
      ) : (
        <span className={s.muted} title={l.linkUnverifiedReason ?? l.reason ?? 'The page was not opened to confirm it names this part.'}>link not checked</span>
      )}
      {price && (
        <span className={s.price}>
          <span className="mono">{price}</span>{seen ? <span className={s.muted}> seen {seen}</span> : null}
        </span>
      )}
      {l.stock && <span className={s.muted}>{l.stock}</span>}
      {(l.note || l.reason) && <span className={s.note}>{l.note ?? l.reason}</span>}
    </li>
  );
}

function OptionCard({ o, best }: { o: ModernOption; best: boolean }) {
  const links = (o.links ?? []).filter((l) => isHttp(l.url));
  return (
    <li className={cx(s.option, best && s.best)}>
      <div className={s.optHead}>
        <span className={s.mpn}>{[o.maker, o.mpn ?? o.series].filter(Boolean).join(' ') || 'Part not named'}</span>
        <span className={s.optMeta}>
          {best && <Badge tone="accent">Best match</Badge>}
          {!best && <span className={s.muted}>Option {o.rank}</span>}
          {o.confidence && <Badge tone={o.confidence === 'high' ? 'ok' : o.confidence === 'low' ? 'warn' : 'neutral'}>{o.confidence} confidence</Badge>}
        </span>
      </div>
      {o.series && o.mpn && <span className={s.muted}>Series {o.series}</span>}
      {o.specs && <p className={cx(s.specs, 'mono')}>{o.specs}</p>}
      {o.why && <p className={s.p}><strong>Why it fits:</strong> {o.why}</p>}
      {o.fitNotes && <p className={s.p}><strong>Check before ordering:</strong> {o.fitNotes}</p>}
      {links.length > 0 ? (
        <ul className={s.links} aria-label={`Where to buy ${o.mpn ?? 'this option'}`}>
          {links.map((l, i) => <LinkRow key={`${l.distributor}-${i}`} l={l} mpn={o.mpn} />)}
        </ul>
      ) : (
        <p className={s.muted}>No shop page recorded for this option yet. Use the search links below.</p>
      )}
    </li>
  );
}

function ItemBlock({ item, heading }: { item: ModernItem; heading: boolean }) {
  const st = statusInfo(item.status);
  const best = bestOption(item);
  const options = [...(item.options ?? [])].sort((a, b) => (a.rank ?? 99) - (b.rank ?? 99));
  const search = searchLinks(item, best?.search);
  const cautions = [...new Set(search.map((x) => cautionFor(item, x)).filter((c): c is string => Boolean(c)))];
  const aliCaution = search.find((x) => /aliexpress/i.test(x.site));
  const partInput = {
    type: item.type,
    desc: item.desc || item.plain,
    partNo: item.partNos[0],
    ref: item.refs?.[0]?.split(':').pop(),
  };
  return (
    <div className={s.item}>
      <div className={s.itemHead}>
        {heading ? <h3 className={s.h3}>{item.plain}</h3> : <p className={s.plain}>{item.plain}</p>}
        <div className={s.itemMeta}>
          <Badge tone={st.tone} solid={item.status === 'verified'}>{st.label}</Badge>
          <span className={cx('mono', s.pns)}>{item.partNos.join(' · ')}</span>
          {item.extra && <span className={s.muted}>from the refurbishment plan</span>}
        </div>
      </div>

      <PartPreview input={partInput} trigger="click" compact height="150px" title="Package preview" />

      {item.safety && (
        <Callout tone="warn" title="Safety-critical part">
          <p className={s.cp}>{item.safetyNote ?? 'Replace only with the same type: the exact Yamaha part, or one whose specifications are identical.'}</p>
          <p className={s.cp}>Marketplace listings are not offered for this part.</p>
        </Callout>
      )}

      {item.status === 'none' && (
        <Callout tone="info" title="No modern equivalent">
          <p className={s.cp}>{st.plain}</p>
        </Callout>
      )}
      {item.status === 'unresolved' && (
        <Callout tone="info" title="Not identified yet">
          <p className={s.cp}>Nothing here is a recommendation. Keep the Yamaha part number, and if you find the answer, please report it with the link below.</p>
        </Callout>
      )}
      {item.status === 'common' && <p className={s.p}>{st.plain}</p>}

      {options.length > 0 && (
        <ul className={s.options} aria-label="Replacement options">
          {options.map((o, i) => <OptionCard key={`${o.rank}-${i}`} o={o} best={o === best && options.length > 0 && item.status !== 'none'} />)}
        </ul>
      )}

      {item.notes && <p className={s.p}><strong>Notes:</strong> {item.notes}</p>}

      {search.length > 0 && (
        <div className={s.searchBlock}>
          <p className={s.searchRow}>
            <span className={s.searchLabel}>Search:</span>
            {search.map((x, i) => (
              <span key={x.site}>
                {i > 0 && <span aria-hidden="true"> · </span>}
                <ExtLink href={x.url} className={s.searchLink} title={cautionFor(item, x) ?? (x.query ? `Search for: ${x.query}` : undefined)}>{x.site}</ExtLink>
              </span>
            ))}
          </p>
          <p className={s.muted}>These are searches, not checked listings.</p>
          {aliCaution && cautions.length > 0 && <p className={s.caution}><strong>AliExpress:</strong> {cautionFor(item, aliCaution)}</p>}
          {cautions.filter((c) => c !== (aliCaution ? cautionFor(item, aliCaution) : undefined)).map((c) => <p key={c} className={s.caution}>{c}</p>)}
        </div>
      )}
    </div>
  );
}

export interface BuyPanelProps {
  items: ModernItem[];
  /** What the report title should say: "MAIN C21 0.047F 5.5V". */
  context: string;
  /** Link to the full table filtered to this part. */
  tableQuery?: string;
}

/** The body of the buy popover: everything about what to buy for one part (or one capacitor group). */
export function BuyPanel({ items, context, tableQuery }: BuyPanelProps) {
  return (
    <div className={s.panel}>
      <p className={s.title}><ShoppingBag aria-hidden="true" /> Buy a modern replacement</p>
      {items.map((it) => <ItemBlock key={it.specId} item={it} heading={items.length > 1} />)}
      <div className={s.footer}>
        <ExtLink href={issueUrl('2-parts-link.yml', reportTitle(context))} className={s.report}>
          <Flag aria-hidden="true" /> Wrong part or broken link? Report it
        </ExtLink>
        <Link to={`/parts/modern${tableQuery ? `?q=${encodeURIComponent(tableQuery)}` : ''}`} className={s.all}>All modern replacements</Link>
      </div>
    </div>
  );
}

export interface BuyButtonProps {
  /** Yamaha part numbers this row stands for (a capacitor group may have several). */
  partNos: (string | null | undefined)[];
  /** Report title context, for example "MAIN C21 0.047F 5.5V". */
  context: string;
  /** Show the text label next to the icon (detail panels) instead of a bare icon (table rows). */
  label?: boolean;
  size?: 'sm' | 'md';
}

const statusWorst = (items: ModernItem[]) => {
  // Show the most hopeful status when a group mixes: verified > candidate > common > none > unresolved.
  const order = ['verified', 'candidate', 'common', 'none', 'unresolved'];
  return [...items].sort((a, b) => order.indexOf(a.status) - order.indexOf(b.status))[0]!;
};

/**
 * The compact Buy affordance: an icon button with a status dot. Opens a popover with the options.
 * Renders nothing when the part has no entry in the modern-parts data.
 */
export function BuyButton({ partNos, context, label, size = 'sm' }: BuyButtonProps) {
  const { index } = useModern();
  const [open, setOpen] = useState(false);
  const narrow = useMediaQuery('(max-width: 720px)');
  const items = itemsFor(index, partNos);
  if (items.length === 0) return null;
  const head = statusWorst(items);
  const st = statusInfo(head.status);
  const name = `Buy a modern replacement for ${context}: ${st.label}`;
  // The button sits inside clickable table rows: keep its clicks and keys away from the row.
  const stop = (e: MouseEvent | KeyboardEvent) => e.stopPropagation();
  return (
    <span className={s.wrap} onClick={stop} onKeyDown={stop} data-print="hide">
      <button
        type="button"
        className={cx(s.trigger, label && s.withLabel, size === 'md' && s.md)}
        aria-label={name}
        aria-haspopup="dialog"
        aria-expanded={open}
        title={`${st.label}. Buy a modern replacement`}
        onClick={() => setOpen(true)}
      >
        <ShoppingBag aria-hidden="true" />
        <span className={s.dot} data-status={head.status} aria-hidden="true" />
        {label && <span className={s.triggerText}>Modern replacement</span>}
      </button>
      <Drawer
        open={open}
        onClose={() => setOpen(false)}
        side={narrow ? 'bottom' : 'right'}
        width="min(500px, 100vw)"
        title={<span className="mono">{context}</span>}
      >
        <BuyPanel items={items} context={context} tableQuery={head.partNos[0]} />
      </Drawer>
    </span>
  );
}

/** One line for detail panels: status badge, the best option's name, and the button that opens the full panel. */
export function BuySummary({ partNos, context }: { partNos: (string | null | undefined)[]; context: string }) {
  const { index, loading } = useModern();
  const items = itemsFor(index, partNos);
  if (loading || items.length === 0) return null;
  const head = statusWorst(items);
  const st = statusInfo(head.status);
  const best = head.status === 'none' || head.status === 'unresolved' ? undefined : bestOption(head);
  return (
    <div className={s.summary}>
      <Badge tone={st.tone} solid={head.status === 'verified'}>{st.label}</Badge>
      {best && <span className={cx('mono', s.summaryName)}>{[best.maker, best.mpn ?? best.series].filter(Boolean).join(' ')}</span>}
      <BuyButton partNos={partNos} context={context} label size="md" />
    </div>
  );
}
