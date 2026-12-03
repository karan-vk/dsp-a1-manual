import { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { useDebounced } from '../../lib/utils.ts';
import { Callout, DataTable, EmptyState, Explain, SourceChip, type Column } from '../../ui/index.ts';
import { BuyButton } from './BuyPanel.tsx';
import { itemsFor, useModern } from './modern.ts';
import { norm, type Catalogue, type CarbonRow, type ChipRow } from './model.ts';
import s from './Parts.module.css';

/** Ordinary resistors are not listed per board: the manual gives two value → part-number tables instead. */
export function ResistorTables({ cat }: { cat: Catalogue }) {
  const t = cat.resistors;
  const { index: modern } = useModern();
  const [q, setQ] = useState('');
  const dq = norm(useDebounced(q, 150)).replace(/\s+/g, '');
  const match = (v: string | null | undefined) => !dq || norm(v).replace(/\s+/g, '').includes(dq);

  const carbonRows = useMemo(
    () => (t?.carbon?.rows ?? []).filter((r) => match(r.value) || match(r.partNo_quarterW_compact) || match(r.partNo_sixthW_compact)),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [t, dq],
  );
  const chipRows = useMemo(
    () => (t?.chip?.rows ?? []).filter((r) => match(r.value) || match(r.partNo)),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [t, dq],
  );

  const carbonNos = (r: CarbonRow) => [r.partNo_quarterW_compact, r.partNo_sixthW_compact, r.partNo_quarterW, r.partNo_sixthW];
  // Ordinary resistors only get a Buy column when the modern-parts data covers them (it may not yet).
  const hasBuy = useMemo(
    () => (t?.carbon?.rows ?? []).some((r) => itemsFor(modern, carbonNos(r)).length > 0) || (t?.chip?.rows ?? []).some((r) => itemsFor(modern, [r.partNo]).length > 0),
    [t, modern],
  );
  const carbonCols = useMemo<Column<CarbonRow>[]>(
    () => [
      { key: 'value', header: 'Value', width: 90, mono: true, value: (r) => r.ohms ?? r.value, render: (r) => r.value },
      {
        key: 'q', header: '1/4 W type', width: 'minmax(120px, 1fr)', mono: true, value: (r) => r.partNo_quarterW_compact ?? '',
        render: (r) => (
          <span title={r.note}>
            {r.partNo_quarterW_compact ?? 'n/a'}
            {r.uncertain && <> <span className={s.mCheck}>check</span></>}
          </span>
        ),
      },
      { key: 'x', header: '1/6 W type', width: 'minmax(120px, 1fr)', mono: true, value: (r) => r.partNo_sixthW_compact ?? r.sixthW_printed ?? '' },
      ...(hasBuy ? [{ key: 'buy', header: '', headerText: 'Buy', width: 56, sortable: false, value: () => '', render: (r: CarbonRow) => <BuyButton partNos={carbonNos(r)} context={`carbon resistor ${r.value}`} /> }] : []),
      { key: 'src', header: '', headerText: 'Source', width: 104, sortable: false, value: () => '', render: (r) => (r.src ? <SourceChip src={r.src} what={`carbon resistor ${r.value}`} /> : null) },
    ],
    [hasBuy],
  );
  const chipCols = useMemo<Column<ChipRow>[]>(
    () => [
      { key: 'value', header: 'Value', width: 90, mono: true, value: (r) => r.ohms ?? r.value, render: (r) => r.value },
      { key: 'type', header: 'Type', width: 110, mono: true, filter: 'select' },
      { key: 'partNo', header: 'Part no.', width: 'minmax(110px, 1fr)', mono: true },
      { key: 'rating', header: 'Rating', width: 80, mono: true, align: 'right' },
      ...(hasBuy ? [{ key: 'buy', header: '', headerText: 'Buy', width: 56, sortable: false, value: () => '', render: (r: ChipRow) => <BuyButton partNos={[r.partNo]} context={`chip resistor ${r.value}`} /> }] : []),
      { key: 'src', header: '', headerText: 'Source', width: 104, sortable: false, value: () => '', render: (r) => (r.src ? <SourceChip src={r.src} what={`chip resistor ${r.value}`} /> : null) },
    ],
    [hasBuy],
  );

  if (!t?.carbon && !t?.chip) {
    return (
      <div className={s.tab}>
        <EmptyState title="The resistor tables are not available" missing={['data/manual/parts-d.json (chipResistors, carbonResistors)']} />
      </div>
    );
  }
  const uncertain = (t.carbon?.rows ?? []).filter((r) => r.uncertain);

  return (
    <div className={s.tab}>
      <Callout tone="info" title="Why resistors need these tables">
        The board lists include only special resistors (fire-proof, fusible, wire-wound, metal). Ordinary carbon resistors
        (1/4 W and 1/6 W) and chip resistors are ordered by value: read the value on the schematic or from the colour bands,
        then find it below. <SourceChip src={{ pdfPage: 62, bbox: [1054, 450, 1209, 135] }} what="note on carbon and chip resistors" />
      </Callout>
      {uncertain.map((r) => (
        <Callout key={r.value} tone="warn" title={`Check the ${r.value} row before ordering`}>
          {r.note} {r.src && <SourceChip src={r.src} what={`carbon resistor ${r.value}`} />}
        </Callout>
      ))}
      <div className={s.filters}>
        <label className={s.search}>
          <Search aria-hidden="true" />
          <span className="visually-hidden">Find a resistance value or part number</span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Value or part number (e.g. 4.7k, 47Ω, HF455100)" />
        </label>
      </div>
      <div className={s.split}>
        {t.carbon && (
          <section className={s.panel}>
            <div className={s.panelHead}>
              <h2>Carbon resistors</h2>
              {t.carbon.src && <SourceChip src={t.carbon.src} what="carbon resistor table" />}
            </div>
            {t.carbon.explain && <Explain beginner={t.carbon.explain.beginner} technician={t.carbon.explain.technician} reading={false} />}
            {t.carbon.partNoPattern?.text && (
              <p className={s.small}>
                {t.carbon.partNoPattern.text}{' '}
                <SourceChip kind={t.carbon.partNoPattern.kind ?? 'derived'} basis={t.carbon.partNoPattern.basis} confidence={t.carbon.partNoPattern.confidence} />
              </p>
            )}
            {(t.carbon.notesDetail ?? []).map((n, i) => (
              <p key={i} className={s.small}>
                <span className="mono">{n.text}</span>: {n.plain}{' '}
                {n.kind && n.kind !== 'manual' && <SourceChip kind={n.kind} basis={n.basis} confidence={n.confidence} />}
              </p>
            ))}
            <DataTable rows={carbonRows} columns={carbonCols} rowKey={(r) => r.value} label="Carbon resistor part numbers" filterable={false}
              exportName="dsp-a1-carbon-resistors" height="min(60vh, 560px)" rowTone={(r) => (r.uncertain ? 'accent' : undefined)} />
          </section>
        )}
        {t.chip && (
          <section className={s.panel}>
            <div className={s.panelHead}>
              <h2>Chip resistors</h2>
              {t.chip.src && <SourceChip src={t.chip.src} what="chip resistor table" />}
            </div>
            {t.chip.explain && <Explain beginner={t.chip.explain.beginner} technician={t.chip.explain.technician} reading={false} />}
            {(t.chip.groups ?? []).map((g) => (
              <p key={g.type} className={s.small}>
                <span className="mono">{g.type}</span> = {g.meaning?.toLowerCase()}{g.rating ? `, ${g.rating}` : ''}.{' '}
                {g.partNoPattern?.text}{' '}
                {g.partNoPattern && <SourceChip kind={g.partNoPattern.kind ?? 'derived'} basis={g.partNoPattern.basis} confidence={g.partNoPattern.confidence} />}
              </p>
            ))}
            <DataTable rows={chipRows} columns={chipCols} rowKey={(r) => r.partNo} label="Chip resistor part numbers" filterable={false}
              exportName="dsp-a1-chip-resistors" height="min(60vh, 560px)" />
          </section>
        )}
      </div>
    </div>
  );
}
