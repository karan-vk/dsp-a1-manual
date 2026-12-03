import { useId, useState } from 'react';
import type { InspectorSectionProps } from '../../app/types.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { Button, EmptyState, Skeleton, SourceChip } from '../../ui/index.ts';
import { displayBoard, displayFile, schematicFile, type DisplayData, type DisplaySchematic } from './displayData.ts';
import { DrawingCheck } from './DisplayTrace.tsx';
import { VoltageEntry } from './PinExplorer.tsx';
import s from './Display.module.css';

export default function DisplayInspector({ designator, board }: InspectorSectionProps) {
  if (!['DSP', displayBoard].includes(board) || !['V901', 'IC901', 'IC902'].includes(designator)) return null;
  return <InspectorContent key={designator} designator={designator} />;
}

function InspectorContent({ designator }: { designator: string }) {
  const { data, loading } = useData<DisplayData>(displayFile);
  const { data: schematic, loading: schematicLoading } = useData<DisplaySchematic>(schematicFile);
  const pinControl = useId();
  const [selected, setSelected] = useState(55);
  if (loading || schematicLoading) return <Skeleton lines={2} label="Loading display data" />;
  if (designator === 'V901') {
    return data?.tube ? (
      <div className={s.inspector}>
        <p>The front-panel vacuum fluorescent tube. <span className="mono">{data.tube.type} · {data.tube.partNumber}</span>{' '}
          <SourceChip src={data.tube.src} /></p>
        <div className={s.toolbar}>
          <Button to="/display#replica">Explore grids and indicators</Button>
          <Button to="/display#pins">Pin explorer</Button>
        </div>
        <DrawingCheck data={data} />
      </div>
    ) : <EmptyState compact title="Tube data unavailable" missing={[displayFile + '.json']} />;
  }
  const driver = schematic?.ics?.find((item) => item.ref === designator);
  const crossRef = data?.drivers?.ics?.find((item) => item.ref === designator);
  const driverPin = driver?.pins?.find((item) => item.pin === selected);
  if (!driver && !crossRef) return <EmptyState compact title="Display driver data unavailable" missing={[schematicFile + '.json']} />;
  const mapUrl = driver?.marking === 'A' ? '/display?grid=1GA#replica' : '/display?grid=1GB#replica';
  return (
    <div className={s.inspector}>
      <p><strong className="mono">{driver?.type ?? crossRef?.type}</strong> · {crossRef?.drives}{' '}
        <SourceChip src={driver?.src ?? crossRef?.src} /></p>
      {driver?.pins?.length ? (
        <>
          <div className={s.measurement}>
            <label htmlFor={pinControl}>Driver pin</label>
            <select id={pinControl} value={selected} onChange={(event) => setSelected(Number(event.target.value))}>
              {driver.pins.map((item) => <option key={item.pin} value={item.pin}>{item.pin} · {item.label ?? item.icPinName}</option>)}
            </select>
          </div>
          {driverPin && <p>{driverPin.net} <SourceChip src={driver.src} /></p>}
          {driverPin?.voltage && driverPin.voltage !== '~' && (
            <VoltageEntry key={selected} part={driver.ref} number={selected} signal={driverPin.label ?? driverPin.icPinName ?? ''}
              voltage={driverPin.voltage} src={driver.src} url={links.schematic(58, { board: displayBoard, ref: designator })} />
          )}
        </>
      ) : <EmptyState compact title="Individual driver pins unavailable" missing={[schematicFile + '.json']} />}
      <div className={s.toolbar}>
        <Button to={mapUrl}>Trace this row</Button>
        <Button to={links.schematic(58, { board: displayBoard, ref: designator, focus: driver?.src?.bbox })}>Open schematic</Button>
      </div>
      <DrawingCheck schematic={schematic} />
    </div>
  );
}
