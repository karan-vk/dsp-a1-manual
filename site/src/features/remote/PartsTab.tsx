import { useState } from 'react';
import { Link } from 'react-router';
import { Plus, Check } from 'lucide-react';
import { Badge, Button, Callout, Correction, DataTable, Figure, Section, Segmented, SourceChip, type Column, type CorrectionData, type EvidenceItem } from '../../ui/index.ts';
import { addToBom, useBom } from '../../lib/bom.ts';
import { links } from '../../lib/links.ts';
import { useData } from '../../lib/data.ts';
import { cx } from '../../lib/utils.ts';
import { Derived } from './bits.tsx';
import type { PartRow } from './model.ts';
import { RemoteViewer3D } from './RemoteViewer3D.tsx';
import { useRemote } from './useRemote.tsx';
import s from './PartsTab.module.css';

export function PartsTab() {
  const { data, ref, update } = useRemote();
  const parts = data.parts ?? [];
  const ev = data.explodedView;
  const sel = ref;
  const setSel = (next: string | null) => update({ ref: next });
  const [viewKind, setViewKind] = useState<'3d' | 'scan'>('3d');
  const items = useBom((st) => st.items);
  const inBom = (p: PartRow) => items.some((i) => i.key === `remote:${p.partNo}`);
  const mech = parts.filter((p) => !p.isAssembly);
  const assembly = parts.find((p) => p.isAssembly);

  const columns: Column<PartRow>[] = [
    { key: 'ref', header: 'Ref', width: 56, mono: true, value: (p) => p.ref ?? 'n/a', sortable: true, filter: false },
    {
      key: 'partNo',
      header: 'Part no.',
      width: 'minmax(110px, 0.8fr)',
      mono: true,
      render: (p) => (
        <span>
          {p.new && <span title="New part" aria-label="new part">★ </span>}
          {p.partNo}
        </span>
      ),
      value: (p) => p.partNo,
      sortable: true,
    },
    { key: 'desc', header: 'Description', width: 'minmax(150px, 1.2fr)', value: (p) => [p.desc, p.desc2].filter(Boolean).join(' '), sortable: true },
    { key: 'explain', header: 'Plain words', width: 'minmax(180px, 1.6fr)', hideBelow: 760 },
    { key: 'remarks', header: 'Remarks', width: 'minmax(120px, 1fr)', mono: true, value: (p) => p.remarks ?? '', hideBelow: 960 },
    {
      key: 'bom',
      header: '',
      headerText: 'Add to list',
      width: 120,
      filter: false,
      value: (p) => (inBom(p) ? 'added' : ''),
      render: (p) => (
        <Button
          size="sm"
          variant="ghost"
          icon={inBom(p) ? <Check /> : <Plus />}
          disabled={inBom(p)}
          onClick={(e) => {
            e.stopPropagation();
            addToBom({ key: `remote:${p.partNo}`, partNo: p.partNo, ref: p.ref ?? undefined, board: 'REMOTE', desc: [p.desc, p.desc2].filter(Boolean).join(' '), source: 'remote' });
          }}
        >
          {inBom(p) ? 'In list' : 'Add'}
        </Button>
      ),
    },
  ];

  return (
    <div className={s.root}>
      <Section
        title="Exploded view"
        description={ev?.description ?? 'Match the numbered circles to the parts table.'}
        actions={
          <div className={s.asmActions}>
            <Segmented<'3d' | 'scan'>
              label="Exploded view display"
              size="sm"
              value={viewKind}
              onChange={setViewKind}
              options={[
                { value: '3d', label: '3D exploded' },
                { value: 'scan', label: 'Manual scan' },
              ]}
            />
            <SourceChip of={ev} what="exploded view" />
          </div>
        }
      >
        {ev?.bbox ? (
          <div className={s.exploded}>
            {viewKind === '3d' ? (
              <RemoteViewer3D
                context="parts"
                selectedRef={sel}
                onPickPartRef={(r) => setSel(r)}
              />
            ) : (
              <Figure
                page={ev.src && typeof ev.src === 'object' && !Array.isArray(ev.src) ? ev.src.pdfPage : 89}
                bbox={ev.bbox}
                alt="Exploded drawing of the remote: front lid, hinge brackets and pins, body and battery cover, with numbered circles"
                maxHeight={620}
                hotspots={(ev.balloons ?? []).map((b, i) => ({
                  id: `${b.ref}-${i}`,
                  at: b.at,
                  label: `Part ${b.ref}`,
                  tone: sel === b.ref ? ('accent' as const) : ('signal' as const),
                  onClick: () => setSel(b.ref),
                }))}
              />
            )}
            <div className={s.legend}>
              <h3 className="label">Circled numbers</h3>
              <ul>
                {mech.map((p) => (
                  <li key={p.partNo}>
                    <button type="button" className={cx(s.ref, sel === p.ref && s.refOn)} aria-pressed={sel === p.ref} onClick={() => setSel(p.ref)}>
                      <b className="mono">{p.ref}</b> {p.desc}{p.desc2 ? ` ${p.desc2}` : ''}
                    </button>
                  </li>
                ))}
              </ul>
              {ev.balloonNote && <p className={s.small}>{ev.balloonNote}</p>}
              {sel && (
                <p className={s.pick} aria-live="polite">
                  {mech.filter((p) => p.ref === sel).map((p) => (
                    <span key={p.partNo}>
                      <b className="mono">{p.partNo}</b>: {p.explain}
                    </span>
                  ))}
                </p>
              )}
            </div>
          </div>
        ) : (
          <p className={s.small}>No exploded-view data.</p>
        )}
      </Section>

      <Section title="Parts of the handset" description="The service manual lists the complete remote and seven case parts. The electronics are identified by their position on the schematic, not by order numbers." actions={<SourceChip of={data.partsTable} what="parts table" />}>
        {assembly && (
          <div className={s.assembly}>
            <div>
              <span className="label">Complete assembly</span>
              <div className={s.asm}>{assembly.partNo}</div>
              <p className={s.small}>{assembly.desc} · <span className="mono">{assembly.desc2}</span> {assembly.new && <Badge mono tone="accent">★ new</Badge>}</p>
            </div>
            <div className={s.asmActions}>
              <SourceChip src={assembly.src} what="remote assembly" />
              <Link className={s.a} to={links.partsQuery(assembly.partNo)}>Look up in parts</Link>
            </div>
          </div>
        )}
        <DataTable<PartRow>
          rows={mech}
          columns={columns}
          rowKey={(p) => p.partNo}
          label="Mechanical parts of the remote"
          onRowClick={(p) => setSel(p.ref)}
          activeKey={mech.find((p) => p.ref === sel)?.partNo ?? null}
          rowHeight={44}
          height={mech.length * 44 + 56}
        />
        {data.partsTable?.footnote && <p className={s.small}>★ {data.partsTable.footnote.plain ?? data.partsTable.footnote.text}</p>}
        {data.partsTable?.notes?.map((n, i) => (
          <p key={i} className={s.small}>
            {n.text} <SourceChip of={n} />
          </p>
        ))}
        {mech.find((p) => p.partNo === 'CX680060') && (
          <Callout tone="info" title="Misread-prone number.">
            The Remarks entry for bracket A reads <span className="mono">503RRC00401R</span>. The scan confirms 503, where text recognition also proposed 505.{' '}
            <SourceChip src={mech.find((p) => p.partNo === 'CX680060')?.src} what="bracket A" />
          </Callout>
        )}
      </Section>

      <Replacement />
    </div>
  );
}

interface Claim {
  id: string;
  claim?: string;
  detail?: string;
  confidence?: 'high' | 'medium' | 'low';
  caveat?: string;
  correction?: CorrectionData;
  manualEvidence?: EvidenceItem[];
  sources?: { url: string; title?: string; quote?: string; accessed?: string }[];
}

/** Outside knowledge about replacement handsets, from research/unit.json, always with the external chip. */
function Replacement() {
  const { data, loading, missing } = useData<{ facts?: Claim[] }>('research/unit');
  const list = data?.facts ?? [];
  const c = list.find((x) => x.id === 'parts-remote');
  if (loading) return null;
  if (missing || !c) return null;
  const src = c.sources?.[0];
  return (
    <Section title="Replacement handsets" description="From outside the service manual.">
      <div className={s.ext}>
        <p className={s.p}>{c.claim}</p>
        {c.detail && <p className={s.small}>{c.detail}</p>}
        {c.caveat && <p className={s.small}>{c.caveat}</p>}
        <Correction correction={c.correction} manualEvidence={c.manualEvidence} />
        {src && <SourceChip kind="external" url={src.url} sourceTitle={src.title} quote={src.quote} confidence={c.confidence} basis={c.detail} />}
      </div>
      <p className={s.small}>
        <Derived page={89} basis="The service parts list gives only the complete assembly VZ338400 and seven case parts." confidence="high" /> Check the part number on your own handset before buying a substitute.
      </p>
    </Section>
  );
}
