import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { Download, FileText, Minus, Plus, Printer, ShoppingCart, Trash2 } from 'lucide-react';
import { addToBom, BOM_CSV_HEADER, bomCsvRows, useBom, type BomItem } from '../../lib/bom.ts';
import { boardKey, normRef, refKey } from '../../lib/refs.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import { Badge, Button, Callout, Dialog, EmptyState, Page, PageHeader, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import { bomDesc, bomKeyFor, norm, useCatalogue, type Catalogue, type CatRow } from './model.ts';
import { BuyButton, ExtLink } from './BuyPanel.tsx';
import { CapLists } from './CapLists.tsx';
import { choiceFor, isHttp, seenDate, statusInfo, useModern } from './modern.ts';
import s from './Bom.module.css';

/** Resolve a ?add= token: "MAIN:C380", "MAIN:C553@UA654220", a part number; optional "*N" quantity. */
function resolveToken(cat: Catalogue, raw: string): { row?: CatRow; qty: number; token: string } {
  const m = /^(.*?)(?:\*(\d+))?$/.exec(raw.trim());
  const token = (m?.[1] ?? raw).trim();
  const qty = Math.max(1, Math.min(999, Number(m?.[2] ?? 1)));
  const at = token.indexOf('@');
  const base = at >= 0 ? token.slice(0, at) : token;
  const wantPn = at >= 0 ? norm(token.slice(at + 1)) : null;
  const colon = base.lastIndexOf(':');
  if (colon > 0) {
    const rows = cat.byRef.get(`${boardKey(base.slice(0, colon))}:${normRef(base.slice(colon + 1))}`) ?? [];
    const row = wantPn ? rows.find((r) => norm(r.partNo) === wantPn) : rows[0];
    return { row, qty, token };
  }
  const rows = cat.byPartNo.get(norm(base)) ?? [];
  return { row: rows.find((r) => r.ref) ?? rows[0], qty, token };
}

export function Component() {
  const { cat, loading } = useCatalogue();
  const items = useBom((st) => st.items);
  const update = useBom((st) => st.update);
  const remove = useBom((st) => st.remove);
  const clear = useBom((st) => st.clear);
  const [params, setParams] = useSearchParams();
  const [report, setReport] = useState<{ added: string[]; missing: string[] } | null>(null);
  const [confirmClear, setConfirmClear] = useState(false);
  const handled = useRef<string | null>(null);

  // ?add= deep link: add once, report, then drop the parameter so a reload does not add again.
  const addParam = params.get('add');
  useEffect(() => {
    if (!cat || !addParam || handled.current === addParam) return;
    handled.current = addParam;
    const added: string[] = [];
    const missing: string[] = [];
    for (const tok of addParam.split(',').filter((t) => t.trim())) {
      const { row, qty, token } = resolveToken(cat, tok);
      if (!row) {
        missing.push(token);
        continue;
      }
      addToBom({ key: bomKeyFor(row), partNo: row.partNo, ref: row.ref ?? undefined, board: row.bk, desc: bomDesc(row), qty, source: 'link' });
      added.push(`${row.ref ? `${row.bk} · ${row.ref}` : row.partNo}${qty > 1 ? ` ×${qty}` : ''}`);
    }
    setReport({ added, missing });
    setParams((p) => {
      const n = new URLSearchParams(p);
      n.delete('add');
      return n;
    }, { replace: true });
  }, [cat, addParam, setParams]);

  // scroll to #caps after data loads
  useEffect(() => {
    if (cat && window.location.hash === '#caps') document.getElementById('caps')?.scrollIntoView();
  }, [cat]);

  const rowFor = useMemo(() => {
    const m = new Map<string, CatRow>();
    if (!cat) return m;
    for (const r of cat.rows) {
      m.set(bomKeyFor(r), r);
      if (r.ref) m.set(refKey(r.ref, r.board), m.get(refKey(r.ref, r.board)) ?? r);
    }
    return m;
  }, [cat]);

  const totalQty = items.reduce((n, x) => n + x.qty, 0);
  const safetyCount = items.filter((x) => rowFor.get(x.key)?.safety).length;

  const { index: modern } = useModern();
  const exportRows = () => bomCsvRows(items, (x) => choiceFor(modern, x.partNo), (x) => Boolean(rowFor.get(x.key)?.safety || choiceFor(modern, x.partNo)?.item.safety));
  const header = BOM_CSV_HEADER;
  const exportCsv = () => downloadText('dsp-a1-bom.csv', toCsv(header, exportRows()));
  const exportMd = () => {
    const esc = (v: unknown) => String(v ?? '').replace(/\|/g, '\\|');
    const md = [
      '# DSP-A1 BOM',
      '',
      `${items.length} lines, ${totalQty} parts. Safety-critical (△) parts must be replaced with the same type.`,
      '',
      `| ${header.join(' | ')} |`,
      `| ${header.map(() => '---').join(' | ')} |`,
      ...exportRows().map((r) => `| ${r.map(esc).join(' | ')} |`),
      '',
    ].join('\n');
    downloadText('dsp-a1-bom.md', md, 'text/markdown;charset=utf-8');
  };

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Parts', to: '/parts' }, { label: 'BOM' }]}
        title="BOM (shopping list)"
        lede="Parts you have collected from the parts list, the component inspector, the refurbishment plan and shared links. Set quantities, note a substitute, then export or print. Saved on this device."
        actions={
          <div className={s.headActions} data-print="hide">
            <Button variant="secondary" icon={<Download />} onClick={exportCsv} disabled={!items.length}>Export CSV</Button>
            <Button variant="ghost" icon={<FileText />} onClick={exportMd} disabled={!items.length}>Markdown</Button>
            <Button variant="ghost" icon={<Printer />} onClick={() => window.print()} disabled={!items.length}>Print</Button>
          </div>
        }
      />

      {report && (
        <Callout tone={report.missing.length ? 'warn' : 'ok'} title={report.added.length ? `Added ${report.added.length} item${report.added.length === 1 ? '' : 's'} from the link` : 'Nothing added from the link'}>
          {report.added.length > 0 && <p className={s.p}>{report.added.join(', ')}</p>}
          {report.missing.length > 0 && <p className={s.p}>Not found in the parts lists: <span className="mono">{report.missing.join(', ')}</span></p>}
        </Callout>
      )}

      <Section title="Your list" aside={items.length ? `${items.length} lines · ${totalQty} parts` : undefined}
        actions={items.length ? <span data-print="hide"><Button size="sm" variant="ghost" icon={<Trash2 />} onClick={() => setConfirmClear(true)}>Clear list</Button></span> : undefined}>
        {loading && !cat ? (
          <Skeleton lines={4} />
        ) : items.length === 0 ? (
          <EmptyState title="Your BOM is empty" icon={<ShoppingCart />} actions={<Button to="/parts" variant="primary">Browse parts</Button>}>
            Add parts from the parts list, from any component's inspector, or with the electrolytic-capacitor lists below.
          </EmptyState>
        ) : (
          <>
            {safetyCount > 0 && (
              <Callout tone="warn" title={`${safetyCount} safety-critical line${safetyCount === 1 ? '' : 's'} (△)`}>
                Replace these only with the same type: the exact Yamaha part or one with identical specifications.{' '}
                <SourceChip src={{ pdfPage: 62, bbox: [1054, 307, 1205, 123] }} what="safety warning" />
              </Callout>
            )}
            <ul className={s.items}>
              {items.map((x) => (
                <BomLine key={x.key} item={x} row={rowFor.get(x.key)} onUpdate={(p) => update(x.key, p)} onRemove={() => remove(x.key)} />
              ))}
            </ul>
          </>
        )}
      </Section>

      <Section id="caps" title="Electrolytic capacitor replacement lists"
        description="Every electrolytic capacitor on each board, grouped by value and voltage, with counts: the usual shopping list for a recap.">
        {cat ? <CapLists cat={cat} /> : <Skeleton lines={6} />}
      </Section>

      <Dialog open={confirmClear} onClose={() => setConfirmClear(false)} title="Clear the whole list?"
        footer={
          <>
            <Button variant="ghost" onClick={() => setConfirmClear(false)}>Keep it</Button>
            <Button variant="danger" onClick={() => { clear(); setConfirmClear(false); }}>Clear {items.length} lines</Button>
          </>
        }>
        <p className={s.p}>This removes every line, quantity, note and substitute. It cannot be undone.</p>
      </Dialog>
    </Page>
  );
}

function BomLine({ item, row, onUpdate, onRemove }: { item: BomItem; row?: CatRow; onUpdate: (p: Partial<BomItem>) => void; onRemove: () => void }) {
  const label = item.ref ? `${item.board ? `${item.board} · ` : ''}${item.ref}` : item.partNo ?? item.key;
  const setQty = (n: number) => onUpdate({ qty: Math.max(1, Math.min(9999, Math.round(n) || 1)) });
  const partsLink = row?.ref ? `/parts?board=${encodeURIComponent(row.bk)}&ref=${encodeURIComponent(row.ref)}` : item.partNo ? `/parts?q=${encodeURIComponent(item.partNo)}` : null;
  return (
    <li className={s.item}>
      <div className={s.itemMain}>
        <div className={s.itemTitle}>
          {row?.safety && <span className={s.safety} title="Safety-critical: replace only with the same type">△</span>}
          {partsLink ? <Link to={partsLink} className={s.ref}>{label}</Link> : <span className={s.ref}>{label}</span>}
          {item.partNo && <span className={s.pn}>{item.partNo}</span>}
          {row?.src && <SourceChip src={row.src} what={`${label} parts row`} />}
        </div>
        {item.desc && <span className={s.desc}>{item.desc}</span>}
        {item.source && <span className={s.from}>added from {item.source}</span>}
        <BomBuy item={item} label={label} />
      </div>
      <div className={s.fields}>
        <label className={s.field}>
          <span className="label">Substitute</span>
          <input value={item.substitute ?? ''} onChange={(e) => onUpdate({ substitute: e.target.value })} placeholder={row?.safety ? 'same type only' : 'optional'} />
        </label>
        <label className={s.field}>
          <span className="label">Note</span>
          <input value={item.note ?? ''} onChange={(e) => onUpdate({ note: e.target.value })} placeholder="optional" />
        </label>
      </div>
      <div className={s.qty} role="group" aria-label={`Quantity for ${label}`}>
        <Button iconOnly variant="ghost" icon={<Minus />} onClick={() => setQty(item.qty - 1)} disabled={item.qty <= 1}>Fewer</Button>
        <input className={s.qtyInput} inputMode="numeric" value={item.qty} aria-label="Quantity" onChange={(e) => setQty(Number(e.target.value))} />
        <Button iconOnly variant="ghost" icon={<Plus />} onClick={() => setQty(item.qty + 1)}>More</Button>
        <Button iconOnly variant="ghost" icon={<Trash2 />} onClick={onRemove}>{`Remove ${label}`}</Button>
      </div>
    </li>
  );
}


/** Best option for a BOM line: maker + MPN, price seen, and a link straight to the shop (or a search when there is no option). */
function BomBuy({ item, label }: { item: BomItem; label: string }) {
  const { index } = useModern();
  const c = choiceFor(index, item.partNo);
  if (!c) return null;
  const st = statusInfo(c.item.status);
  const date = seenDate(c.dateSeen);
  const name = [c.maker, c.mpn].filter(Boolean).join(' ');
  return (
    <div className={s.buy} data-print="hide">
      <span className={s.buyLine}>
        <Badge tone={st.tone} solid={c.item.status === 'verified'}>{st.label}</Badge>
        {c.item.safety && <Badge tone="warn">Safety-critical: same type only</Badge>}
        {name ? <span className={s.buyName}>{name}</span> : <span className={s.buyHint}>{c.item.status === 'none' ? 'No modern equivalent' : c.item.status === 'unresolved' ? 'Not identified yet' : 'Search by value'}</span>}
        {c.price && <span className={s.buyHint}><span className="mono">{c.price}</span>{date ? ` seen ${date}` : ''}</span>}
      </span>
      <span className={s.buyLine}>
        {c.url && isHttp(c.url) && c.action && <ExtLink href={c.url} className={s.buyOpen}>{c.action}</ExtLink>}
        <BuyButton partNos={(item.partNo ?? '').split(/\s*\/\s*/)} context={label} />
      </span>
    </div>
  );
}
