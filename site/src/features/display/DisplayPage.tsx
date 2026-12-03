import { useEffect, useState } from 'react';
import { CircuitBoard, Cpu, Grid3X3, Lightbulb, ScanLine } from 'lucide-react';
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router';
import { useData } from '../../lib/data.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { useLevel } from '../../lib/settings.ts';
import { usePane } from '../../lib/split.ts';
import { useMediaQuery } from '../../lib/utils.ts';
import { Badge, Button, Card, EmptyState, Explain, Page, PageHeader, Ref, Section, Segmented, Skeleton, SourceChip } from '../../ui/index.ts';
import { DisplayFace } from './DisplayFace.tsx';
import { DisplayFaults } from './DisplayFaults.tsx';
import { DisplayTest } from './DisplayTest.tsx';
import { DisplayTrace, DrawingCheck } from './DisplayTrace.tsx';
import { PinExplorer } from './PinExplorer.tsx';
import { displayBoard, displayFile, legendAnode, schematicFile, type DisplayData, type DisplaySchematic, type Selection } from './displayData.ts';
import s from './Display.module.css';

const modes: { value: 'map' | 'test'; label: string }[] = [
  { value: 'map', label: 'Trace segments' },
  { value: 'test', label: 'Test patterns' },
];

export function Component() {
  const { data, loading } = useData<DisplayData>(displayFile);
  const { data: schematic } = useData<DisplaySchematic>(schematicFile);
  const [params] = useSearchParams();
  const { hash, search } = useLocation();
  const navigate = useNavigate();
  const pane = usePane();
  const compact = useMediaQuery('(max-width: 600px)');
  const [fullSize, setFullSize] = useState(false);
  const tube = data?.tube;
  const grids = data?.gridAssignment?.grids ?? [];
  const legends = data?.gridAssignment?.iconsArtwork ?? [];
  const grid = grids.find((item) => item.grid === params.get('grid')) ?? grids[0];
  const requestedAnode = params.get('anode');
  const mode = params.get('mode') === 'test' ? 'test' : 'map';
  const pinParam = params.get('pin');
  const activePin = pinParam && /^\d+$/.test(pinParam) ? Number(pinParam) : undefined;
  const letter = grid?.row === 'lower' ? 'B' : 'A';
  const matrix = data?.segmentDesignation?.matrices?.find((item) => item.letter === letter);
  const validAnode = grid?.grid === '16GA' ? legends.some((item) => legendAnode(item) === requestedAnode)
    : matrix?.dots?.some((dot) => dot.anode === requestedAnode);
  const selection = grid && { grid: grid.grid, anode: requestedAnode && validAnode ? requestedAnode : undefined };

  useEffect(() => {
    if (loading || !hash) return;
    const scope = document.querySelector(pane === 'side' ? '[data-pane-scroll]' : '[data-pane="main"]');
    const target = scope?.querySelector(`#${CSS.escape(hash.slice(1))}`);
    if (target instanceof HTMLDetailsElement) target.open = true;
    target?.scrollIntoView({ block: 'start' });
  }, [hash, loading, pane]);

  function updateQuery(update: (query: URLSearchParams) => void, anchor = hash) {
    const query = new URLSearchParams(params);
    update(query);
    navigate({ search: query.toString(), hash: anchor }, { preventScrollReset: true, replace: anchor === hash });
  }

  function choose(next: Selection, anchor = hash || (pane === 'side' ? '#replica' : '')) {
    updateQuery((query) => {
      query.set('grid', next.grid);
      if (next.anode) query.set('anode', next.anode);
      else query.delete('anode');
      query.delete('mode');
    }, anchor);
  }

  function pinUrl(number: number) {
    const query = new URLSearchParams(params);
    query.set('pin', String(number));
    if (selection) query.set('grid', selection.grid);
    return `/display?${query}#pins`;
  }

  const traceParams = new URLSearchParams(selection ? { grid: selection.grid } : {});
  if (selection?.anode) traceParams.set('anode', selection.anode);

  return (
    <Page width="wide" className={s.page}>
      <PageHeader crumbs={[{ label: 'Reference' }, { label: 'Display' }]} title="How the front display works"
        lede="Trace a glowing dot to the pin that drives it, or simulate the amplifier’s display check to see what a healthy tube should show."
        actions={tube && <SourceChip src={tube.src} what="Display tube identification" />} />
      {loading ? <Skeleton height={300} label="Loading display data" /> : !data ? (
        <EmptyState title="Front display data is unavailable" missing={[displayFile + '.json']} />
      ) : (
        <>
          <Section id="replica" title="Front display replica" actions={tube && (
            <div className={s.toolbar}>
              <Button icon={<Cpu />} onClick={() => openInspector(tube.ref, displayBoard)}>{displayBoard} · {tube.ref}</Button>
              <Badge mono>{tube.type}</Badge>
            </div>
          )}>
            <Card pad="none" className={s.bench}>
              <div className={s.benchBar}>
                <Segmented options={modes} label="Display mode" value={mode} onChange={(value) => updateQuery((query) => {
                  if (value === 'test') query.set('mode', value);
                  else query.delete('mode');
                }, pane === 'side' ? '#replica' : '')} />
                <nav className={s.jump} aria-label="On this page">
                  <Link to={{ search, hash: "#faults" }}>Fault guide</Link>
                  <Link to={{ search, hash: "#pins" }}>Pin explorer</Link>
                </nav>
              </div>
              {grid && selection ? mode === 'map' ? (
                <>
                  {compact && !fullSize
                    ? <DisplayFace grids={grids} legends={legends} selected={selection} overview />
                    : <DisplayFace grids={grids} legends={legends} selected={selection} choose={choose}
                        matrices={data.segmentDesignation?.matrices} />}
                  <div className={s.faceCaption}>
                    <p>{compact && !fullSize ? 'Choose a grid or indicator below.'
                      : 'Select a grid, dot or indicator. Scroll within the panel to reach either end.'}</p>
                    {compact && <Button pressed={fullSize} onClick={() => setFullSize(!fullSize)}>Full-size display</Button>}
                    <SourceChip src={data.gridAssignment?.src} what="Grid assignment drawing" />
                  </div>
                  <DisplayTrace data={data} schematic={schematic} grid={grid} selection={selection} choose={choose}
                    pinUrl={pinUrl} traceUrl={`/display?${traceParams}#replica`} />
                </>
              ) : (
                <div className={s.test}>
                  <DisplayTest grids={grids} legends={legends} selection={selection} />
                </div>
              ) : <EmptyState compact title="The grid assignment is unavailable" missing={[displayFile + '.json → gridAssignment']} />}
            </Card>
          </Section>
          <HowItWorks data={data} schematic={schematic} />
          <DisplayFaults data={data} />
          <PinExplorer data={data} schematic={schematic} active={activePin}
            choosePin={(number) => updateQuery((query) => query.set('pin', String(number)), pane === 'side' ? '#pins' : hash)}
            showSignal={(next) => choose(next, '#replica')} pinUrl={pinUrl} />
          <Section title="Source notes" id="display-sources">
            <DrawingCheck data={data} schematic={schematic} />
            <div className={s.toolbar}>
              <Button to={links.schematic(58, { ref: 'V901', board: displayBoard, focus: schematic?.display?.src?.bbox })}>Display and keys schematic</Button>
              <Button to={links.board(42, { ref: 'V901', board: displayBoard })}>Tube and drivers on the board</Button>
            </div>
          </Section>
        </>
      )}
    </Page>
  );
}

function HowItWorks({ data, schematic }: { data: DisplayData; schematic: DisplaySchematic | undefined }) {
  const level = useLevel();
  const general = data.explainProvenance?.beginner;
  const chip = (id: string) => schematic?.regions?.find((item) => item.id === id)?.src;
  return (
    <Section id="how-it-works" title="What makes a dot light">
      <div className={s.theory}>
        <Card>
          <div className={s.theoryHead}><Lightbulb aria-hidden="true" /><h3>Filament</h3></div>
          <Explain reading={false} beginner="Fine wires inside the glass warm up and release electrons. The whole display needs them to glow."
            technician="The filament is the electron-emitting cathode. The heater wires connect to F1 and F2."
            source={{ ...general, src: chip('dsp3-filament-supply'), kind: 'general' }} />
        </Card>
        <Card>
          <div className={s.theoryHead}><Grid3X3 aria-hidden="true" /><h3>Grids</h3></div>
          <Explain reading={false} beginner="A little mesh acts as a gate for each character. One extra gate controls the fixed indicators at both ends."
            technician="The upper line uses 1GA–15GA for text and 16GA for the indicator banks. The lower line uses 1GB–16GB for text."
            text="GRID ASSIGMENT" source={data.gridAssignment} />
        </Card>
        <Card>
          <div className={s.theoryHead}><ScanLine aria-hidden="true" /><h3>Anodes</h3></div>
          <Explain reading={false} beginner="The dots and symbols have a coating that glows when electrons hit it. A dot lights when its gate and its dot line are both on."
            technician="Each text row shares 35 anode lines. In 16GA, P14A–P35A also drive the fixed indicator segments."
            text="ANODE CONNECTION" source={level === 'beginner' ? { ...general, kind: 'general' }
              : { src: data.anodeConnection?.[0]?.rows?.[13]?.src, kind: 'derived', basis: 'The anode table lists all shared dot and indicator assignments.' }} />
        </Card>
      </div>
      <Card className={s.drivers}>
        <div className={s.theoryHead}><CircuitBoard aria-hidden="true" /><h3>Two drivers, one stream of data</h3></div>
        <Explain beginner="The main computer sends instructions one bit at a time over shared wires. One chip draws the upper line and one draws the lower line. They light positions in turn, fast enough to look steady."
          technician="IC902 and IC901 share SCK, SDT and /FLR. CELA selects IC902 and CELB selects IC901. Each driver scans its grids in turn while the shared anode outputs set the dot pattern."
          source={{ ...data.drivers, src: chip('dsp3-cpu-interface') ?? data.drivers?.src }} />
        <div className={s.toolbar}>
          <span>Upper <Ref designator="IC902" board={displayBoard} /></span>
          <span>Lower <Ref designator="IC901" board={displayBoard} /></span>
          <SourceChip src={data.drivers?.src} />
        </div>
      </Card>
    </Section>
  );
}
