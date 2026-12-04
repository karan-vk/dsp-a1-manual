import { useDeferredValue, useEffect, useMemo, useRef, useState } from 'react';
import { ArrowUp, Search } from 'lucide-react';
import { Callout, DataTable, Section, Segmented, SourceChip, type Column } from '../../ui/index.ts';
import { useMediaQuery } from '../../lib/utils.ts';
import { Derived, ActionTag } from './bits.tsx';
import { KeyPanel } from './KeyPanel.tsx';
import { RemoteFace } from './RemoteFace.tsx';
import { RemoteViewer3D } from './RemoteViewer3D.tsx';
import { StateBar } from './StateBar.tsx';
import {
  KEY_FLAGS,
  KEY_GROUPS,
  actionColumn,
  codeColumn,
  isDash,
  keyTitle,
  lampsFor,
  type KeyInfo,
} from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './KeysTab.module.css';

export function KeysTab() {
  const { data, model, state, key, pulse, update } = useRemote();
  const [faceMode, setFaceMode] = useState<'3d' | '2d'>('3d');
  const [labels, setLabels] = useState<'names' | 'numbers'>('names');
  const [q, setQ] = useState('');
  const deferred = useDeferredValue(q);
  const panelRef = useRef<HTMLDivElement>(null);
  const faceRef = useRef<HTMLDivElement>(null);
  const narrow = useMediaQuery('(max-width: 979px)');
  const info = key != null ? model.byNo.get(key) ?? null : null;

  // Return to 3D mode when a "Show me" link from Troubleshoot triggers a pulse
  useEffect(() => {
    if (pulse.seq > 0) setFaceMode('3d');
  }, [pulse.seq]);

  const lamps = useMemo(() => (info ? lampsFor(info, state, data) : { lit: [], conditional: [] }), [info, state, data]);
  const lit = useMemo(() => new Set(lamps.lit), [lamps]);
  const cond = useMemo(() => new Set(lamps.conditional.map((c) => c.led)), [lamps]);

  const select = (no: number) => {
    update({ key: no });
    if (narrow) requestAnimationFrame(() => panelRef.current?.scrollIntoView({ block: 'start', behavior: 'smooth' }));
  };

  // arrive at the panel when the page is opened by a deep link on a phone
  const first = useRef(true);
  useEffect(() => {
    if (first.current && key != null && narrow) panelRef.current?.scrollIntoView({ block: 'start' });
    first.current = false;
  }, [key, narrow]);

  const hits = useMemo(() => {
    const t = deferred.trim().toLowerCase();
    if (!t) return [];
    return model.keys
      .filter((k) => String(k.def.no) === t || k.def.name.toLowerCase().includes(t) || (k.def.legendOnRemote ?? '').toLowerCase().includes(t))
      .slice(0, 12);
  }, [deferred, model]);

  return (
    <div className={s.root}>
      <StateBar />
      <div className={s.explorer}>
        <div className={s.faceCol} id="remote-stage" ref={faceRef}>
          {faceMode === '3d' ? (
            <>
              <RemoteViewer3D context="explorer" onSwitchTo2D={() => setFaceMode('2d')} />
              <div className={s.faceTools} data-print="hide">
                <button
                  type="button"
                  className={s.lightKey}
                  aria-pressed={key === 62}
                  onClick={() => select(62)}
                  title="Key 62, on the right-hand side of the case"
                >
                  LIGHT <span className="mono">key 62 · side</span>
                </button>
              </div>
            </>
          ) : (
            <>
              <div className={s.faceTools} data-print="hide">
                <Segmented<'3d' | '2d'>
                  label="Remote view"
                  size="sm"
                  value={faceMode}
                  onChange={setFaceMode}
                  options={[
                    { value: '3d', label: '3D model' },
                    { value: '2d', label: '2D face' },
                  ]}
                />
                <Segmented<'names' | 'numbers'>
                  label="Key labels"
                  size="sm"
                  value={labels}
                  onChange={setLabels}
                  options={[
                    { value: 'names', label: 'Names' },
                    { value: 'numbers', label: 'Numbers' },
                  ]}
                />
                <button
                  type="button"
                  className={s.lightKey}
                  aria-pressed={key === 62}
                  onClick={() => select(62)}
                  title="Key 62, on the right-hand side of the case"
                >
                  LIGHT <span className="mono">key 62 · side</span>
                </button>
              </div>
              <RemoteFace model={model} state={state} selected={key} onSelect={select} lit={lit} conditional={cond} labels={labels} />
              <p className={s.caption}>
                Redrawn from the key positions on the manual’s drawing (page 86). Outlines are illustrative.{' '}
                <SourceChip of={data.keyArrangement} what="key arrangement" />
              </p>
            </>
          )}
          <Legend />
        </div>

        <div className={s.panelCol} ref={panelRef}>
          <div className={s.finder} role="search">
            <label className={s.finderBox}>
              <Search aria-hidden="true" />
              <span className={s.srOnly}>Find a key by name or number</span>
              <input
                type="search"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Find a key by name or number (mute, 28, learn)"
                autoComplete="off"
              />
            </label>
            {hits.length > 0 && (
              <ul className={s.hits} aria-label="Matching keys">
                {hits.map((k) => (
                  <li key={k.def.no}>
                    <button
                      type="button"
                      onClick={() => {
                        select(k.def.no);
                        setQ('');
                      }}
                    >
                      <span className="mono">{k.def.no}</span> {keyTitle(k.def)}
                    </button>
                  </li>
                ))}
              </ul>
            )}
            {deferred.trim() && hits.length === 0 && <p className={s.none}>No key matches “{deferred}”.</p>}
          </div>
          {narrow && info && (
            <button type="button" className={s.back} data-print="hide" onClick={() => faceRef.current?.scrollIntoView({ block: 'start', behavior: 'smooth' })}>
              <ArrowUp aria-hidden="true" /> Back to the remote
            </button>
          )}
          <KeyPanel info={info} />
        </div>
      </div>

      <KeyGroups onPick={select} selected={key} />
      <AllKeys onPick={select} selected={key} />
    </div>
  );
}

function Legend() {
  return (
    <ul className={s.legend} aria-label="Legend">
      <li><span className={s.swSel} aria-hidden="true" /> selected key</li>
      <li><span className={s.swCov} aria-hidden="true" /> under the lid (lid closed)</li>
      <li><span className={s.swLamp} aria-hidden="true" /> lamp lit by this press</li>
      <li><span className={s.swFlag} aria-hidden="true" /> source note to check</li>
    </ul>
  );
}

/** Keys listed by area: the 44 px alternative to tapping the drawing. */
function KeyGroups({ onPick, selected }: { onPick: (n: number) => void; selected: number | null }) {
  const { model } = useRemote();
  return (
    <Section
      title="Every key, by area"
      level={2}
      aside={<Derived page={86} basis="Grouping by position on the key drawing, PDF p.86 (our naming)." />}
      description="Pick a key from the list instead of the drawing."
    >
      <div className={s.groups}>
        {KEY_GROUPS.map((g) => (
          <div key={g.id} className={s.group}>
            <h3 className="label">{g.name}</h3>
            <div className={s.chips}>
              {g.keys
                .map((n) => model.byNo.get(n))
                .filter((k): k is KeyInfo => Boolean(k))
                .map((k) => (
                  <button key={k.def.no} type="button" className={s.chip} aria-pressed={selected === k.def.no} onClick={() => onPick(k.def.no)}>
                    <span className="mono">{k.def.no}</span> {keyTitle(k.def)}
                    {KEY_FLAGS[k.def.no] && <span className={s.dot} role="img" aria-label="has a source note to check" />}
                  </button>
                ))}
            </div>
          </div>
        ))}
      </div>
    </Section>
  );
}

function AllKeys({ onPick, selected }: { onPick: (n: number) => void; selected: number | null }) {
  const { data, model, state } = useRemote();
  const col = actionColumn(state);
  const cc = codeColumn(state);
  const where = state.cover === 'open' ? `lid open, bank ${state.sw2}` : `lid closed, macro ${state.sw3.toLowerCase()}`;
  const rows = model.keys.filter((k) => k.inTables);
  const columns: Column<KeyInfo>[] = [
    { key: 'no', header: 'No.', value: (r) => r.def.no, width: 64, mono: true, sortable: true, filter: false },
    { key: 'name', header: 'Key', value: (r) => keyTitle(r.def), width: 'minmax(150px, 1.4fr)', sortable: true },
    {
      key: 'now',
      header: 'Does now',
      headerText: 'Does now',
      value: (r) => r.action?.cells[col] ?? 'n/a',
      render: (r) => <ActionTag code={r.action?.cells[col]} />,
      width: 118,
      sortable: true,
      filter: 'select',
    },
    {
      key: 'code',
      header: 'Built-in code',
      value: (r) => (isDash(r.fixed?.codes[cc]) ? 'n/a' : r.fixed!.codes[cc]!),
      width: 'minmax(110px, 0.8fr)',
      mono: true,
      sortable: true,
    },
    { key: 'learn', header: 'Learns', value: (r) => (r.learn?.learn === '×' ? 'no' : r.learn?.learn === '○' ? 'yes (1)' : r.learn?.learn === '●' ? 'banks B, C' : ''), width: 124, filter: 'select', sortable: true, hideBelow: 700 },
    { key: 'macro', header: 'Macro', value: (r) => (r.learn?.macro === '○' ? 'yes' : 'no'), width: 104, filter: 'select', sortable: true, hideBelow: 700 },
  ];
  return (
    <Section
      title="All 58 keys at a glance"
      aside={<span className="mono">{where}</span>}
      description="The printed tables on pages 86–87, joined by key number and read at the switch positions above. Click a row to open the key."
      actions={<SourceChip of={data.keyActions} what="key action table" />}
    >
      <DataTable<KeyInfo>
        rows={rows}
        columns={columns}
        rowKey={(r) => String(r.def.no)}
        label="All keys at the current switch positions"
        onRowClick={(r) => onPick(r.def.no)}
        activeKey={selected != null ? String(selected) : null}
        rowHeight={40}
        height="min(60vh, 560px)"
        filterable
        exportName="remote-keys"
        initialSort={{ key: 'no', dir: 'asc' }}
      />
      <Callout tone="info" title="Not in these tables:">
        keys 59 MACRO, 60 LEARN, 62 LIGHT and 64 CLEAR appear on the key drawing but have no row in the fixed-code or action tables (the numbers 61 and 63 are not used).
      </Callout>
    </Section>
  );
}
