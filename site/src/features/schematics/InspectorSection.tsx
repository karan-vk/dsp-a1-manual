/* Section for the shared component inspector: what the schematic says about this part. */
import { useEffect, useState } from 'react';
import { ArrowRight } from 'lucide-react';
import type { InspectorSectionProps } from '../../app/types.ts';
import { links } from '../../lib/links.ts';
import { boardKey } from '../../lib/refs.ts';
import { Button, SourceChip } from '../../ui/index.ts';
import type { SchComponent, SchRegion, SheetModel } from './model.ts';
import { loadSheet } from './sheets.ts';
import s from './Panels.module.css';

export default function InspectorSection({ designator, board, entry }: InspectorSectionProps) {
  const loc = entry?.sch?.[0];
  const [model, setModel] = useState<SheetModel | null | undefined>(undefined);
  useEffect(() => {
    if (!loc) return;
    let live = true;
    loadSheet(loc.pdfPage).then((m) => live && setModel(m), () => live && setModel(null));
    return () => {
      live = false;
    };
  }, [loc?.pdfPage]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!loc) return <p className={s.dimText}>Not located on a transcribed schematic sheet yet.</p>;
  const bk = boardKey(board);
  const c: SchComponent | undefined = model?.components.find((x) => x.ref === designator && boardKey(x.board) === bk) ?? model?.components.find((x) => x.ref === designator);
  const region: SchRegion | undefined = c?.region ? model?.regions.find((r) => r.id === c.region) : undefined;
  const volts = model ? model.voltages.filter((v) => v.ref === designator).slice(0, 6) : [];
  return (
    <div className={s.stack}>
      {region && (
        <p>
          In the block <strong>{region.name}</strong>
          {region.beginner ? <span className={s.dimText}>: {region.beginner.split(/(?<=\.)\s/)[0]}</span> : null}
        </p>
      )}
      {c?.role && !entry?.role && <p>{c.role}</p>}
      {(c?.terminals.length || volts.length) ? (
        <div className={s.tiles}>
          {c?.terminals.map((t) => (
            <div key={t.name} className={s.tileLite}><span className="label">{t.name}</span> <span className="mono">{t.value} V</span></div>
          ))}
          {volts.map((v) => (
            <div key={v.id} className={s.tileLite}><span className="label">{v.where}</span> <span className="mono">{v.value} {v.unit}</span></div>
          ))}
        </div>
      ) : null}
      <div className={s.sourceRow}>
        <Button size="sm" variant="secondary" to={links.schematic(loc.pdfPage, { ref: designator, board: bk })} iconRight={<ArrowRight />}>
          Open on the {model?.short ?? 'schematic'} sheet
        </Button>
        {c?.src && <SourceChip src={c.src} what={`${bk} · ${designator} on the schematic`} />}
      </div>
    </div>
  );
}
