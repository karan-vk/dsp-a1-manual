import { useId, useState } from 'react';
import { Bookmark, ScanLine } from 'lucide-react';
import { pin, useCase } from '../../lib/case.ts';
import { normSrc } from '../../lib/provenance.ts';
import type { Src } from '../../lib/types.ts';
import { Badge, Button, EmptyState, Figure, Ref, SourceChip } from '../../ui/index.ts';
import {
  displayBoard, displayFile, driverOutput, gridSource, legendAnode, legendLabel, schematicFile,
  type DisplayData, type DisplaySchematic, type Grid, type Selection,
} from './displayData.ts';
import s from './Display.module.css';

export function DisplayTrace({ data, schematic, grid, selection, choose, pinUrl, traceUrl }: {
  data: DisplayData;
  schematic: DisplaySchematic | undefined;
  grid: Grid;
  selection: Selection;
  choose: (selection: Selection) => void;
  pinUrl: (pin: number) => string;
  traceUrl: string;
}) {
  const controlId = useId();
  const [compare, setCompare] = useState(false);
  const activeCase = useCase();
  const traceKey = `display:${grid.grid}:${selection.anode ?? 'grid'}`;
  const saved = activeCase?.pins.some((item) => item.key === traceKey);
  const symbols = grid.grid === '16GA';
  const legends = data.gridAssignment?.iconsArtwork ?? [];
  const dots = data.segmentDesignation?.matrices?.find((matrix) => matrix.letter === (grid.row === 'upper' ? 'A' : 'B'))?.dots ?? [];
  const dot = dots.find((candidate) => candidate.anode === selection.anode);
  const anode = data.anodeConnection?.flatMap((table) => table.rows ?? []).find((row) => row.anode === selection.anode);
  const legend = legends.find((candidate) => legendAnode(candidate) === selection.anode);
  const gridDriver = driverOutput(schematic, grid.grid);
  const anodeDriver = anode && driverOutput(schematic, anode.anode);
  const gridFact = gridSource(data, grid);
  const dotFact = dot && data.segmentDesignation?.src && { ...data.segmentDesignation.src, bbox: dot.bbox };
  const legendFact = legend && data.gridAssignment?.src && { ...data.gridAssignment.src, bbox: legend.bbox };
  const artSource = (symbols ? legendFact : dotFact) ?? gridFact;
  const schematicSource = anodeDriver?.driver.src ?? gridDriver?.driver.src ?? schematic?.display?.src;
  const selectedName = (symbols ? (selection.anode === 'P26A' ? 'S1 · Input names' : legend && legendLabel(legend)) : dot?.name);
  const selectAnode = (value: string) => choose({ grid: grid.grid, anode: value || undefined });
  const s1 = data.gridAssignment?.s1Detail;
  const s1Source = data.gridAssignment?.src && s1?.bbox && { ...data.gridAssignment.src, bbox: s1.bbox };

  return (
    <div className={s.trace}>
      <div className={s.detailPicker}>
        <label htmlFor={`${controlId}-grid`}>Grid</label>
        <select id={`${controlId}-grid`} value={grid.grid} onChange={(event) => choose({ grid: event.target.value })}>
          <optgroup label="Upper line">
            {data.gridAssignment?.grids?.filter((item) => item.row !== 'lower').map((item) => (
              <option key={item.grid} value={item.grid}>{item.grid}{item.grid === '16GA' ? ' · Fixed indicators' : ''}</option>
            ))}
          </optgroup>
          <optgroup label="Lower line">
            {data.gridAssignment?.grids?.filter((item) => item.row === 'lower').map((item) => <option key={item.grid}>{item.grid}</option>)}
          </optgroup>
        </select>
        {symbols ? (
          <>
            <label htmlFor={`${controlId}-indicator`}>Indicator</label>
            <select id={`${controlId}-indicator`} value={selection.anode ?? ''} onChange={(event) => selectAnode(event.target.value)}>
              <option value="">Choose an indicator</option>
              {legends.filter((item, index) => legends.findIndex((other) => legendAnode(other) === legendAnode(item)) === index)
                .map((item) => <option key={item.anode} value={legendAnode(item)}>{legendAnode(item) === 'P26A' ? 'S1 · All input names' : legendLabel(item)}</option>)}
            </select>
          </>
        ) : null}
      </div>
      <div className={s.traceDetails}>
        <div className={s.traceTitle}>
          <h3>{grid.grid}{selectedName ? ` / ${selectedName}` : ''}</h3>
          <Badge tone={symbols ? 'signal' : 'neutral'}>{symbols ? 'Fixed indicators' : `${grid.row === 'upper' ? 'Upper' : 'Lower'} line`}</Badge>
        </div>
        <p className={s.muted}>
          {symbols ? 'One grid switches the indicator banks at both ends.' : 'The grid opens this character position. An anode lights one dot within it.'}{' '}
          <SourceChip src={gridFact} what={grid.covers} />
        </p>
        <div className={s.signalList}>
          <SignalRow label="Grid" signal={grid.grid} tubePin={grid.tubePin} output={gridDriver}
            source={data.pinConnection?.find((item) => item.pin === grid.tubePin)?.src} schematic={schematic} pinUrl={pinUrl} />
          {anode && <SignalRow label="Anode" signal={anode.anode} tubePin={anode.tubePin} output={anodeDriver}
            source={anode.src} schematic={schematic} pinUrl={pinUrl} />}
        </div>
        {!anode && <p className={s.muted}>{selection.anode ? 'The anode connection row is unavailable.'
          : symbols ? 'Choose an indicator to trace its anode.' : 'Choose a dot in the enlarged character to trace its anode.'}</p>}
        {anode && symbols && anode.icon16GA && (
          <p>{selection.anode === 'P26A' ? s1?.meaning?.text ?? anode.icon16GA : anode.icon16GA}{' '}
            <SourceChip of={selection.anode === 'P26A' ? s1?.meaning ?? anode : anode}
              src={selection.anode === 'P26A' ? s1Source ?? anode.src : anode.src} /></p>
        )}
        {anode && !symbols && anode.icon16GA && (
          <p>When <span className="mono">16GA</span> is active, this anode also lights {anode.icon16GA}.{' '}
            <SourceChip of={anode} />{' '}
            <Button onClick={() => choose({ grid: '16GA', anode: anode.anode })}>Show indicator</Button>
          </p>
        )}
        <div className={s.toolbar} data-print="hide">
          <Button icon={<Bookmark />} disabled={saved} onClick={() => pin({
            kind: 'other', key: traceKey,
            label: `V901 · ${grid.grid}${anode ? ` / ${anode.anode}` : ''}`, url: traceUrl,
          })}>{saved ? 'Added to case file' : 'Add to case file'}</Button>
          {artSource && schematicSource && <Button icon={<ScanLine />} pressed={compare} onClick={() => setCompare(!compare)}>Compare drawings</Button>}
        </div>
      </div>
      {!symbols && (dots.length ? (
        <div className={s.zoomDots}>
          <span className={s.pickerLabel} id={`${controlId}-dots`}>Dots in {grid.grid}</span>
          <div className={s.dotPicker} role="group" aria-labelledby={`${controlId}-dots`}>
            {dots.map((item) => {
              const i = (item.row - 1) * 5 + item.column - 1;
              const selectedIndex = dot && (dot.row - 1) * 5 + dot.column - 1;
              return (
                <button type="button" key={item.name} className={s.dotButton}
                  aria-label={`Dot ${item.name} · ${item.anode}`} aria-pressed={dot?.name === item.name}
                  tabIndex={i === (selectedIndex ?? 0) ? 0 : -1}
                  onClick={() => selectAnode(item.anode)}
                  onKeyDown={(event) => {
                    const offset = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -5, ArrowDown: 5 }[event.key];
                    if (!offset) return;
                    const next = i + offset;
                    const nextDot = dots[next];
                    if (!nextDot || (Math.abs(offset) === 1 && item.row !== nextDot.row)) return;
                    event.preventDefault();
                    selectAnode(nextDot.anode);
                    event.currentTarget.parentElement?.querySelectorAll('button')[next]?.focus();
                  }}><span aria-hidden="true" /></button>
              );
            })}
          </div>
          <SourceChip src={dotFact ?? data.segmentDesignation?.src} what="Dot designation" />
        </div>
      ) : <EmptyState compact title="Dot designations are unavailable" missing={['data/manual/display.json → segmentDesignation']} />)}
      {compare && artSource && schematicSource && (
        <div className={s.comparison}>
          <Figure page={artSource.pdfPage} bbox={symbols ? data.gridAssignment?.src?.bbox : data.segmentDesignation?.src?.bbox}
            alt="Factory grid or dot designation artwork" caption="Display artwork" maxHeight={240} />
          <Figure page={schematicSource.pdfPage} bbox={schematicSource.bbox}
            alt="Factory schematic around the selected driver" caption="Driver on the DSP (3) schematic" maxHeight={240} />
        </div>
      )}
    </div>
  );
}

function SignalRow({ label, signal, tubePin, output, source, schematic, pinUrl }: {
  label: string;
  signal: string;
  tubePin: number;
  output: ReturnType<typeof driverOutput>;
  source?: Src;
  schematic: DisplaySchematic | undefined;
  pinUrl: (pin: number) => string;
}) {
  const buffer = schematic?.bufferedLines?.find((line) => line.line === signal);
  const bufferSrc = schematic?.regions?.find((region) => region.id === 'dsp3-anode-buffers')?.src;
  return (
    <div className={s.signalRow}>
      <span className="label">{label}</span>
      <strong className="mono">{signal}</strong>
      <div className={s.signalCell}>
        <Button to={pinUrl(tubePin)}>V901 pin {tubePin}</Button>
        <SourceChip src={source} what={`V901 pin ${tubePin}`} />
      </div>
      <div className={s.signalCell}>
        {output ? (
          <>
            <span><Ref designator={output.driver.ref} board={displayBoard} /> <span className="mono">pin {output.pin.pin}</span></span>
            <SourceChip src={output.driver.src} what={`${output.driver.ref} pin ${output.pin.pin}`} />
          </>
        ) : <span className={s.muted}>{schematic ? 'Driver pin unavailable' : schematicFile + '.json unavailable'}</span>}
        {buffer && <span className={s.muted}>via <Ref designator={buffer.buffer} board={displayBoard} />{' '}
          <SourceChip of={buffer} src={bufferSrc} /></span>}
      </div>
    </div>
  );
}

export function DrawingCheck({ data, schematic }: { data?: DisplayData | null; schematic?: DisplaySchematic | null }) {
  const checks = data?.doubts ?? [];
  const insets = schematic?.insets?.filter((inset) => inset.id.startsWith('lc75710ne') && inset.note) ?? [];
  const heading = data?.gridAssignment?.headingNote;
  if (!checks.length && !insets.length && !heading) return null;
  const cite = (item: string) => {
    if (item === 'driver mapping') return normSrc(data?.drivers?.src);
    if (item === 'icon bboxes') return data?.gridAssignment?.src;
    return data?.pinNotesSrc;
  };
  return (
    <details className={s.disclosure}>
      <summary><Badge tone="warn">Check</Badge> Manual wording and drawing uncertainties</summary>
      <ul className={s.disclosureBody}>
        {checks.map(({ item, note }) => <li key={item}><strong>{item}</strong> · {note} <SourceChip src={cite(item)} /></li>)}
        {heading && <li>{heading} <SourceChip src={data?.gridAssignment?.src} /></li>}
        {insets.map((inset) => <li key={inset.id}><strong>{inset.title}</strong> · {inset.note} <SourceChip of={inset} /></li>)}
      </ul>
      {!data && <EmptyState compact title="Tube notes unavailable" missing={[displayFile + '.json']} />}
    </details>
  );
}
