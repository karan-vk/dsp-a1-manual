import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { boxAround } from '../../lib/provenance.ts';
import { Button, Callout, Card, DeepZoom, Explain, Section, SourceChip } from '../../ui/index.ts';
import type { InsideData } from './data.ts';
import { ScanMap } from './ScanMap.tsx';
import { Inside3D } from './Inside3D.tsx';
import { DataNotice, FactText, PinButton, SpecsPage, electricalSource, useField } from './Shared.tsx';
import s from './Specs.module.css';

const sheets = [
  { n: 1, name: 'Mains input', pcb: 52, schematic: 60, board: 'VIDEO (6)' },
  { n: 2, name: 'Speaker terminals', pcb: 50, schematic: 61, board: 'MAIN (2)' },
  { n: 3, name: 'Video jacks', pcb: 50, schematic: 60, board: 'VIDEO (1)' },
  { n: 4, name: 'Analog audio jacks', pcb: 43, schematic: 54, board: 'DSP (5)' },
  { n: 5, name: 'Main digital board', pcb: 44, schematic: 56, board: 'DSP (1)' },
  { n: 6, name: 'DTS decoder', pcb: 43, schematic: 55, board: 'DSP (2)' },
  { n: 7, name: 'Power-amp supply', pcb: 49, schematic: 61, board: 'MAIN (3)' },
  { n: 8, name: 'Cooling fan', pcb: 49, schematic: 61, board: 'MAIN (3)' },
  { n: 9, name: 'Front-effect power amp', pcb: 51, schematic: 60, board: 'VIDEO (5)' },
  { n: 10, name: 'Low-voltage supply', pcb: 51, schematic: 60, board: 'VIDEO (3)' },
  { n: 11, name: 'Main, center and rear power amps', pcb: 48, schematic: 61, board: 'MAIN (1)' },
  { n: 12, name: 'Input selector and volume', pcb: 45, schematic: 57, board: 'FUNCTION' },
];

export function Component() {
  const state = useData<InsideData>('manual/internal-view');
  const data = state.data;
  const [requested, select] = useField('board', '');
  const [split, setSplit] = useField('view', '');
  const selected = data?.callouts?.find((item) => String(item.n) === requested);
  const sheet = sheets.find((item) => item.n === selected?.n);
  const figure = data?.figure;
  const comparisonPage = split === 'board' ? sheet?.pcb : split === 'schematic' ? sheet?.schematic : undefined;
  const mapItems = (data?.callouts ?? []).map((item) => ({
    id: String(item.n), label: `${item.n}. ${item.label}`, at: item.at,
    focus: boxAround(item.target, 360),
  }));

  return (
    <SpecsPage title="Inside the DSP-A1" lede="Locate the boards, see what they do, and open their circuit drawings."
      actions={<SourceChip src={figure} />}>
      <Callout tone="danger" title="Mains voltage and stored charge">
        Unplug the amplifier before opening it. A qualified technician must verify the circuits are de-energized before touching internal parts.
        {' '}<SourceChip {...electricalSource} sourceTitle="OSHA · Electrical safety-related work practices" />
        {' '}<Button size="sm" to={links.safety()}>Safety first</Button>
      </Callout>
      {figure && mapItems.length && data ? <>
        {data.viewingAssumption && <p className={s.caption}>{data.viewingAssumption.text} <SourceChip of={data.viewingAssumption} /></p>}
        <Inside3D data={data} names={Object.fromEntries(sheets.map((item) => [item.n, `${item.name}.`]))} />
        <div className={comparisonPage ? s.splitGrid : undefined}>
          <ScanMap source={figure} items={mapItems} active={selected ? String(selected.n) : undefined}
            onSelect={(id) => select(id.replace('-target', ''))} label="Top-down internal drawing" tall
            extra={selected ? [{ id: String(selected.n) + '-target', at: selected.target, kind: 'pin', tone: 'accent',
              label: selected.label }] : []}
            controls={<label className={s.fullLabel}>Find a board
              <select value={selected?.n ?? ''} onChange={(event) => select(event.target.value)}>
                <option value="">Select a callout</option>
                {data.callouts?.map((item) => <option key={item.n} value={item.n}>{item.n}. {item.label}</option>)}
              </select></label>}>
            {selected ? <>
              <div className={s.heading}><h2>{sheet?.name ?? selected.label}</h2><SourceChip src={selected.src} /></div>
              <p className="mono">{selected.n} · {selected.label}</p>
              <Explain key={selected.n} beginner={selected.beginner} technician={selected.technician} source={selected}
                text={selected.label} />
              {selected.where && <p>{selected.where} <SourceChip of={selected} /></p>}
              {selected.n === 8 && <p className={s.muted}>The fan outline is faint. Its position follows the end of the leader line.
                {' '}<SourceChip of={selected} /></p>}
              {selected.n === 12 && <p className={s.muted}>The leader bends at its end. The marker follows the heavy line showing the board edge.
                {' '}<SourceChip of={selected} /></p>}
              {sheet && <>
                <div className={s.actions}>
                  <Button to={links.board(sheet.pcb, { board: sheet.board })}>Board page</Button>
                  <Button to={links.schematic(sheet.schematic, { board: sheet.board })}>Schematic</Button>
                </div>
                <label className={s.fullLabel} data-print="hide">Split view
                  <select value={comparisonPage ? split : ''} onChange={(event) => setSplit(event.target.value)}>
                    <option value="">Internal view only</option>
                    <option value="board">Internal view + board</option>
                    <option value="schematic">Internal view + schematic</option>
                  </select>
                </label>
              </>}
              <PinButton label={`Inside · ${selected.label}`} />
            </> : <p className={s.muted}>Tap a callout or pick its number to see the board’s job and location.</p>}
          </ScanMap>
          {comparisonPage && <div className={s.mapMain}>
            <p className="label">{split === 'board' ? 'Board artwork' : 'Schematic'} · <SourceChip src={{ pdfPage: comparisonPage }} /></p>
            <DeepZoom page={comparisonPage} height="clamp(390px, 64vh, 620px)" wheelZoom={false}
              label={`${sheet?.board} ${split} view`} />
          </div>}
        </div>
        <Section title="Other landmarks">
          <div className={s.twoCol}>
            {data.unlabelled?.map((item) => <Card key={item.name}><h3>{item.name}</h3><FactText fact={item} /></Card>)}
          </div>
          {data.boardNaming && <FactText fact={data.boardNaming} />}
          {data.notOnThisDrawing && <FactText fact={data.notOnThisDrawing} />}
        </Section>
      </> : <DataNotice state={state} file="internal-view" title="Internal view callouts" />}
    </SpecsPage>
  );
}
