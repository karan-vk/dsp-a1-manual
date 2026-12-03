import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { Check, Pin } from 'lucide-react';
import { Button, DataTable, DeepZoom, Explain, Section, Segmented, SourceChip, type Column, type DeepZoomOverlay } from '../../ui/index.ts';
import { pin, useCase } from '../../lib/case.ts';
import { cx } from '../../lib/utils.ts';
import { Derived, Part } from './bits.tsx';
import type { Component, Ic, IcPin, Region } from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './CircuitTab.module.css';

/** Layout of the redrawn block diagram: which region sits in which column. */
const COLUMNS: { id: string; title: string; hint: string; regions: string[] }[] = [
  { id: 'in', title: 'In', hint: 'What the remote listens to', regions: ['key-matrix', 'slide-switches', 'ir-receiver'] },
  { id: 'brain', title: 'Controller', hint: 'Decides what to send', regions: ['mcu', 'clock', 'reset-backup', 'power-supply'] },
  { id: 'out', title: 'Out', hint: 'What the remote does', regions: ['ir-transmitter', 'indicator-leds', 'backlight'] },
];

const PATH_NAMES: Record<string, string> = { transmit: 'Sending', learn: 'Learning', light: 'Key lamps' };

export function CircuitTab() {
  const { data, part, update } = useRemote();
  const sch = data.schematic;
  const regions = sch?.regions ?? [];
  const components = sch?.components ?? [];
  const selPart = part ? components.find((c) => c.ref === part) : undefined;
  const [regionId, setRegionId] = useState<string>('mcu');
  const [path, setPath] = useState<string | null>(null);
  const region = regions.find((r) => r.id === (selPart?.region ?? regionId));
  const byRef = useMemo(() => new Map(components.map((c) => [c.ref, c])), [components]);

  const pathRegions = useMemo(() => {
    const set = new Set<string>();
    const p = sch?.signalPaths?.find((x) => x.id === path);
    p?.components?.forEach((r) => {
      const c = byRef.get(r);
      if (c?.region) set.add(c.region);
    });
    return set;
  }, [path, sch, byRef]);

  if (!sch || regions.length === 0) {
    return <p className={s.small}>The schematic data is missing from <span className="mono">data/manual/remote.json</span>.</p>;
  }

  const choose = (id: string) => {
    setRegionId(id);
    update({ part: null });
  };

  const overlays: DeepZoomOverlay[] = [
    ...regions.map<DeepZoomOverlay>((r) => ({ id: `region:${r.id}`, bbox: r.bbox, label: r.name, kind: 'region', tone: pathRegions.has(r.id) ? 'accent' : 'signal' })),
    ...(region?.keyComponents ?? []).filter((k) => k.at && k.ref !== selPart?.ref).map<DeepZoomOverlay>((k) => ({ id: `part:${k.ref}`, at: k.at, label: k.ref, kind: 'point', tone: 'signal' })),
    ...(selPart?.at ? [{ id: `part:${selPart.ref}`, at: selPart.at, label: selPart.ref, kind: 'pin' as const, tone: 'accent' as const }] : []),
  ];

  return (
    <div className={s.root}>
      <Section
        title="The circuit in blocks"
        description="Ten blocks, redrawn from the schematic. Pick a block to read what it does and where it is on the original sheet."
        actions={<SourceChip of={sch.summary} what="schematic summary" />}
      >
        <Explain beginner={sch.summary?.beginner} technician={sch.summary?.technician} text={sch.summary?.text} source={sch.summary} />
        <div className={s.pathBar} role="group" aria-label="Highlight a signal path" data-print="hide">
          <span className="label">Follow a path</span>
          {(sch.signalPaths ?? []).map((p) => (
            <button key={p.id} type="button" className={cx(s.pathBtn, path === p.id && s.pathOn)} aria-pressed={path === p.id} onClick={() => setPath(path === p.id ? null : p.id)}>
              {PATH_NAMES[p.id] ?? p.id}
            </button>
          ))}
        </div>
        {path && (
          <p className={s.pathText} aria-live="polite">
            {sch.signalPaths?.find((p) => p.id === path)?.text}{' '}
            {sch.signalPaths?.find((p) => p.id === path)?.components?.map((r) => <Part key={r} r={r} />).reduce<React.ReactNode[]>((a, e, i) => (i ? [...a, ' → ', e] : [e]), [])}{' '}
            <SourceChip of={sch.signalPaths?.find((p) => p.id === path)} what="signal path" />
          </p>
        )}
        <div className={s.diagram}>
          {COLUMNS.map((col, ci) => (
            <div key={col.id} className={s.col}>
              <div className={s.colHead}>
                <span className="label">{col.title}</span>
                <span className={s.colHint}>{col.hint}</span>
              </div>
              {col.regions.map((id) => regions.find((r) => r.id === id)).filter((r): r is Region => Boolean(r)).map((r) => (
                <button
                  key={r.id}
                  type="button"
                  className={cx(s.block, region?.id === r.id && s.blockSel, pathRegions.has(r.id) && s.blockPath, r.category && s[`cat-${r.category}`])}
                  aria-pressed={region?.id === r.id}
                  onClick={() => choose(r.id)}
                >
                  <span className={s.blockName}>{r.name}</span>
                  <span className={s.blockRefs}>{r.keyComponents?.map((k) => k.ref).slice(0, 5).join(' · ')}</span>
                  {pathRegions.has(r.id) && <span className={s.onPath}>on this path</span>}
                </button>
              ))}
              {ci < COLUMNS.length - 1 && <span className={s.arrow} aria-hidden="true">→</span>}
            </div>
          ))}
        </div>
      </Section>

      {region && <RegionPanel region={region} components={components} selPart={selPart} />}

      <Section title="On the original sheet" description="PDF page 85 is printed sideways. Use the rotate button in the viewer toolbar to read it upright." actions={<SourceChip src={{ pdfPage: 85 }} what="remote schematic" />}>
        <DeepZoom
          page={85}
          height="min(75vh, 760px)"
          label="Remote control schematic, PDF page 85, with the ten blocks outlined"
          overlays={overlays}
          activeId={selPart ? `part:${selPart.ref}` : region ? `region:${region.id}` : null}
          focus={selPart?.at ? { at: selPart.at, size: 460 } : region ? { bbox: region.bbox, pad: 70 } : null}
          focusKey={selPart?.ref ?? region?.id}
          labels="active"
          wheelZoom={false}
          onOverlayClick={(o) => {
            if (o.id.startsWith('region:')) choose(o.id.slice(7));
            else if (o.id.startsWith('part:')) update({ part: o.id.slice(5) });
          }}
        />
        {sch.orientation && <p className={s.small}>{sch.orientation}</p>}
      </Section>

      <Rails />
      <ComponentTable components={components} regions={regions} selected={selPart?.ref ?? null} onPick={(r) => update({ part: r })} />
      <IcPins ics={sch.ics ?? []} />
    </div>
  );
}

function RegionPanel({ region, components, selPart }: { region: Region; components: Component[]; selPart?: Component }) {
  const { data, update, href } = useRemote();
  const inRegion = components.filter((c) => c.region === region.id && c.type !== 'key contact');
  const fm = (data.schematic?.failureModes ?? []).filter((f) => f.suspects?.some((x) => inRegion.some((c) => c.ref === x)));
  const tps = (data.schematic?.testPoints ?? []).filter((t) => inRegion.some((c) => c.ref === t.ref));
  return (
    <section className={s.panel} aria-label={`Block: ${region.name}`}>
      <div className={s.panelMain}>
        <div className={s.panelHead}>
          <div>
            <span className="label">Block · {region.category}</span>
            <h3 className={s.panelTitle}>{region.name}</h3>
          </div>
          <SourceChip of={region} what={region.name} />
        </div>
        <Explain beginner={region.beginner} technician={region.technician} source={region} />
        {region.id === 'key-matrix' && (
          <p className={s.small}>
            The key contacts K1–K64 are listed in the table below. To find a failing key by its pattern, use the <Link className={s.a} to={href({ tab: 'fix', symptom: 'some-keys' })}>key-matrix helper</Link>.
          </p>
        )}
        {fm.length > 0 && (
          <div className={s.fm}>
            <span className="label">When this block is the problem</span>
            <ul>
              {fm.map((f) => (
                <li key={f.symptom}>
                  <b>{f.symptom}.</b> {f.why} <SourceChip of={f} what="failure mode" />
                </li>
              ))}
            </ul>
          </div>
        )}
        {tps.length > 0 && (
          <p className={s.small}>Test points here: {tps.map((t) => <span key={t.ref}><Part r={t.ref} /> ({t.on}) </span>)}</p>
        )}
      </div>
      <div className={s.panelSide}>
        <span className="label">Parts in this block ({inRegion.length})</span>
        <ul className={s.parts}>
          {inRegion.map((c) => (
            <li key={c.ref}>
              <button type="button" className={cx(s.partBtn, selPart?.ref === c.ref && s.partOn)} aria-pressed={selPart?.ref === c.ref} onClick={() => update({ part: c.ref })}>
                <b className="mono">{c.ref}</b>
                <span>{c.value && c.value !== 'None' ? `${c.value} · ` : ''}{c.type}</span>
              </button>
            </li>
          ))}
        </ul>
        {selPart && <PartDetail c={selPart} />}
      </div>
    </section>
  );
}

function PartDetail({ c }: { c: Component }) {
  const { href } = useRemote();
  const caseFile = useCase();
  const key = `remote:${c.ref}`;
  const pinned = Boolean(caseFile?.pins.some((p) => p.key === key));
  return (
    <div className={s.detail} aria-live="polite">
      <span className="label">{c.type}</span>
      <div className={s.detailRef}>{c.ref}</div>
      {c.value && c.value !== 'None' && <div className="mono">{c.value}</div>}
      {c.role && (
        <p className={s.p}>
          {c.role}. <SourceChip kind={c.roleProvenance?.kind ?? 'derived'} basis={c.roleProvenance?.basis} confidence={c.roleProvenance?.confidence} src={c.src} />
        </p>
      )}
      <p className={s.small}>Printed position <SourceChip of={c} what={c.ref} /></p>
      <div className={s.detailActions} data-print="hide">
        <Button
          size="sm"
          variant="secondary"
          icon={pinned ? <Check /> : <Pin />}
          disabled={pinned}
          onClick={() => pin({ kind: 'part', key, label: `Remote ${c.ref}${c.value && c.value !== 'None' ? ` ${c.value}` : ''}`, url: href({ tab: 'circuit', part: c.ref }) })}
        >
          {pinned ? 'In my case file' : 'Add to my case file'}
        </Button>
      </div>
    </div>
  );
}

function Rails() {
  const { data } = useRemote();
  const rails = data.schematic?.rails ?? [];
  if (!rails.length) return null;
  return (
    <Section title="Supply rails" description="Three names for the remote’s power.">
      <div className={s.rails}>
        {rails.map((r) => (
          <div key={r.name} className={s.rail}>
            <b className={s.railName}>{r.name}</b>
            <p className={s.p}>{r.text}</p>
            <SourceChip of={r} what={`${r.name} rail`} />
          </div>
        ))}
      </div>
    </Section>
  );
}

function ComponentTable({ components, regions, selected, onPick }: { components: Component[]; regions: Region[]; selected: string | null; onPick: (ref: string) => void }) {
  const name = useMemo(() => new Map(regions.map((r) => [r.id, r.name])), [regions]);
  const columns: Column<Component>[] = [
    { key: 'ref', header: 'Ref', width: 90, mono: true, sortable: true },
    { key: 'type', header: 'Type', width: 'minmax(150px, 1.2fr)', sortable: true, filter: 'select' },
    { key: 'value', header: 'Value', width: 'minmax(100px, 0.8fr)', mono: true, value: (c) => (c.value && c.value !== 'None' ? c.value : ''), sortable: true },
    { key: 'role', header: 'What it does', width: 'minmax(220px, 2.4fr)', hideBelow: 800 },
    { key: 'region', header: 'Block', width: 'minmax(150px, 1fr)', value: (c) => name.get(c.region ?? '') ?? '', filter: 'select', hideBelow: 960 },
  ];
  return (
    <Section title="All 145 plotted items" description="Every part and contact drawn on the sheet, with the value the manual prints. Click a row to find it on the sheet above." actions={<SourceChip src={{ pdfPage: 85 }} what="remote schematic" />}>
      <DataTable<Component>
        rows={components}
        columns={columns}
        rowKey={(c) => c.ref}
        label="Components of the remote schematic"
        onRowClick={(c) => onPick(c.ref)}
        activeKey={selected}
        rowHeight={40}
        height="min(60vh, 560px)"
        filterable
        exportName="remote-components"
      />
    </Section>
  );
}

function IcPins({ ics }: { ics: Ic[] }) {
  const [ref, setRef] = useState(ics[0]?.ref ?? 'IC1');
  const ic = ics.find((i) => i.ref === ref) ?? ics[0];
  if (!ic) return null;
  const columns: Column<IcPin>[] = [
    { key: 'pin', header: 'Pin', width: 64, mono: true, sortable: true, filter: false },
    { key: 'label', header: 'Name', width: 'minmax(90px, 0.7fr)', mono: true, sortable: true },
    { key: 'net', header: 'Connected to', width: 'minmax(260px, 3fr)' },
  ];
  return (
    <Section
      title="Chips and pins"
      description="IC1 is the controller; IC2 resets it; IC3 and IC4 drive the key lamps."
      actions={<SourceChip of={ic} what={`${ic.ref} pins`} />}
    >
      <Segmented<string> label="Chip" value={ic.ref} onChange={setRef} options={ics.map((i) => ({ value: i.ref, label: i.ref }))} />
      <p className={s.p}>
        <b className="mono">{ic.ref}</b> · <span className="mono">{ic.type}</span>: {ic.function} {ic.typeNote && <SourceChip of={ic.typeNote} what="type note" />}
      </p>
      <DataTable<IcPin>
        rows={ic.pins ?? []}
        columns={columns}
        rowKey={(p, i) => `${p.pin ?? 'n'}-${p.label ?? ''}-${i}`}
        label={`${ic.ref} pins`}
        rowHeight={38}
        height="min(50vh, 460px)"
        filterable
      />
      <p className={s.small}>
        Pin names with a bar over them on the drawing are active-low; <Derived page={85} basis="Overbar marks on SCN, SEN and RESET pin labels (schematic p.85)." />
      </p>
    </Section>
  );
}

