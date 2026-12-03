import { useState, type ReactNode } from 'react';
import { Bookmark, Download, Layers, Search, ZoomIn } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import type { PartRow } from '../../lib/types.ts';
import { useDocumentTitle } from '../../lib/utils.ts';
import {
  Badge, BoardTag, Button, Callout, Card, DataTable, DeepZoom, Dialog, Drawer, EmptyState, Explain, FLDisplay, Figure,
  Kbd, MarketTag, Page, PageHeader, Popover, Ref, Section, Segmented, Skeleton, SourceChip, Steps, Tabs, Term, Tooltip,
  JourneyStep, JourneySteps, QuestionCard, VideoChip,
  type Column,
} from '../../ui/index.ts';
import s from './Kitchen.module.css';

/**
 * /_kitchen: every shared widget, rendered in both themes side by side (data-theme scoped columns).
 * Feature agents: use this page to check how a widget looks before using it. Not linked from the nav.
 */
export function Component() {
  useDocumentTitle('Kitchen sink');
  const [mode, setMode] = useState<'both' | 'dark' | 'light'>('both');
  const themes = mode === 'both' ? (['dark', 'light'] as const) : ([mode] as const);
  return (
    <Page width="wide">
      <PageHeader
        title="Kitchen sink"
        crumbs={[{ label: 'Bench', to: '/' }, { label: 'Kitchen' }]}
        lede="Every shared widget in src/ui, in both themes. Development reference only."
        actions={
          <Segmented
            label="Themes shown"
            value={mode}
            onChange={setMode}
            options={[
              { value: 'both', label: 'Both' },
              { value: 'dark', label: 'Dark' },
              { value: 'light', label: 'Light' },
            ]}
          />
        }
      />
      <div className={s.cols} data-cols={themes.length}>
        {themes.map((t) => (
          <div key={t} data-theme={t} className={s.col}>
            <span className={s.themeLabel}>{t === 'dark' ? 'Dark · bench' : 'Light · paper'}</span>
            <Widgets theme={t} />
          </div>
        ))}
      </div>
      <Section title="DeepZoom" description="Page viewer used by the original manual, schematics, boards and the source drawer. Follows the app theme; paper toggle in the toolbar.">
        <DeepZoomDemo />
      </Section>
    </Page>
  );
}

function Block({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className={s.block}>
      <h2 className={s.blockTitle}>{title}</h2>
      <div className={s.blockBody}>{children}</div>
    </section>
  );
}

function Widgets({ theme }: { theme: 'dark' | 'light' }) {
  const [tab, setTab] = useState('one');
  const [seg, setSeg] = useState<'a' | 'b' | 'c'>('a');
  const [dialog, setDialog] = useState(false);
  const [drawer, setDrawer] = useState(false);
  const parts = useData('derived/parts');
  const rows: PartRow[] = parts.data?.rows.slice(0, 400) ?? SAMPLE_ROWS;
  const cols: Column<PartRow>[] = [
    { key: 'board', header: 'Board', width: 90, filter: 'select' },
    { key: 'ref', header: 'Ref', width: 80, mono: true },
    { key: 'partNo', header: 'Part no.', width: 110, mono: true },
    { key: 'desc', header: 'Description', width: 200 },
    { key: 'value', header: 'Value', width: 90, mono: true, align: 'right' },
  ];

  return (
    <div className={s.widgets}>
      <Block title="Button">
        <div className={s.row}>
          <Button variant="primary">Primary</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="ghost">Ghost</Button>
          <Button variant="danger">Danger</Button>
          <Button variant="secondary" icon={<Download />}>With icon</Button>
          <Button variant="secondary" iconOnly icon={<ZoomIn />}>Zoom in</Button>
          <Button variant="secondary" pressed icon={<Layers />}>Pressed</Button>
          <Button variant="primary" disabled>Disabled</Button>
          <Button size="sm" variant="secondary">Small</Button>
        </div>
      </Block>

      <Block title="Badge · Kbd · BoardTag · MarketTag">
        <div className={s.row}>
          <Badge>default</Badge>
          <Badge tone="accent">accent</Badge>
          <Badge tone="signal">signal</Badge>
          <Badge tone="warn">warn</Badge>
          <Badge tone="danger">danger</Badge>
          <Badge tone="ok">ok</Badge>
          <Badge tone="accent" solid>solid</Badge>
          <Badge mono>mono 2SC2240</Badge>
        </div>
        <div className={s.row}>
          <Kbd>⌘</Kbd><Kbd>K</Kbd> <Kbd>/</Kbd> <Kbd>SET MENU +</Kbd>
          <BoardTag board="MAIN" />
          <BoardTag board="DSP" link={false} />
          <MarketTag codes={['U', 'C', 'R']} />
          <MarketTag codes={['A', 'B', 'G']} showAll />
        </div>
      </Block>

      <Block title="SourceChip (manual · derived · general · external)">
        <div className={s.row}>
          <SourceChip src={{ pdfPage: 10, manualPage: 8, bbox: [262, 535, 1850, 600] }} what="Idling current" />
          <SourceChip kind="derived" basis="Traced on the MAIN schematic." confidence="high">derived from schematic</SourceChip>
          <SourceChip kind="general" confidence="medium">general practice</SourceChip>
          <SourceChip kind="external" url="https://example.org/" sourceTitle="Example forum thread" quote="Replaced the relay and the clicking stopped." confidence="low" />
        </div>
      </Block>

      <Block title="Callout">
        <Callout tone="warn" title="Before the cover comes off.">Mains voltage and stored charge remain after unplugging.</Callout>
        <Callout tone="danger" title="Lethal voltage.">The primary side carries mains even in standby.</Callout>
        <Callout tone="info" title="Note">The manual numbers pages from the cover.</Callout>
        <Callout tone="ok" title="Done" actions={<Button size="sm" variant="secondary">Undo</Button>}>Idling current set on all seven channels.</Callout>
      </Block>

      <Block title="Card">
        <div className={s.grid2}>
          <Card><strong>Default card</strong><p className={s.dim}>Surface, hairline border.</p></Card>
          <Card tone="selected"><strong>Selected</strong><p className={s.dim}>Amber border.</p></Card>
          <Card tone="signal"><strong>Signal</strong><p className={s.dim}>Active block.</p></Card>
          <Card tone="dashed"><strong>Dashed</strong><p className={s.dim}>Placeholder / not yet.</p></Card>
          <Card to="/original/61"><strong>Link card →</strong><p className={s.dim}>Whole card is a link.</p></Card>
          <Card tone="quiet"><strong>Quiet</strong><p className={s.dim}>No border.</p></Card>
        </div>
      </Block>

      <Block title="Tabs · Segmented">
        <Tabs
          label="Example tabs"
          value={tab}
          onChange={setTab}
          tabs={[
            { id: 'one', label: 'Pinout', count: 64, content: <p className={s.dim}>Tab one content.</p> },
            { id: 'two', label: 'Function', content: <p className={s.dim}>Tab two content.</p> },
            { id: 'three', label: 'Disabled', disabled: true },
          ]}
        />
        <Segmented label="Example" value={seg} onChange={setSeg} options={[{ value: 'a', label: 'Beginner' }, { value: 'b', label: 'Technician' }, { value: 'c', label: 'Original' }]} />
      </Block>

      <Block title="Tooltip · Popover · Dialog · Drawer">
        <div className={s.row}>
          <Tooltip content="Search the manual (⌘K)"><Button variant="secondary" iconOnly icon={<Search />}>Search</Button></Tooltip>
          <Popover label="Example popover" trigger={(p) => <Button {...p} variant="secondary">Popover</Button>}>
            {(close) => (
              <div className={s.pop}>
                <strong>Popover content</strong>
                <p className={s.dim}>Anchored, flips near edges, Esc closes.</p>
                <Button size="sm" onClick={close}>Close</Button>
              </div>
            )}
          </Popover>
          <Button variant="secondary" onClick={() => setDialog(true)}>Dialog</Button>
          <Button variant="secondary" onClick={() => setDrawer(true)}>Drawer</Button>
        </div>
        <Dialog open={dialog} onClose={() => setDialog(false)} title="Dialog title" footer={<Button onClick={() => setDialog(false)}>OK</Button>}>
          <p>Native &lt;dialog&gt;, focus trapped and returned, Esc closes.</p>
        </Dialog>
        <Drawer open={drawer} onClose={() => setDrawer(false)} title="Drawer title" headerExtra={<Button size="sm" variant="ghost" icon={<Bookmark />}>Pin</Button>}>
          <p>Right drawer (bottom sheet on phones).</p>
        </Drawer>
      </Block>

      <Block title="EmptyState · Skeleton">
        <EmptyState title="No substitute recorded for this part yet" missing={['data/research/parts.json']} compact />
        <Skeleton lines={3} />
      </Block>

      <Block title="Explain · Ref · Term">
        <Explain
          beginner="The amplifier shuts itself down to protect itself when too much current flows."
          technician="Over-current detect on the PA emitter resistors trips PRI; µ-COM latches PROTECTION."
          text="When the protection function works, the history of the protection appears on display."
          source={{ src: { pdfPage: 11, manualPage: 9, bbox: [205, 1530, 2010, 270] } }}
        />
        <p>
          Measure across <Ref designator="R333" board="MAIN" showBoard /> and adjust <Ref designator="VR304" board="MAIN" />; the{' '}
          <Term id="idling-current">idling current</Term> target is 2.5–6 mV; follow the safe order on the Adjustments page.
        </p>
      </Block>

      <Block title="FLDisplay">
        <FLDisplay lines={['DSP-A1 SUM:FD80', '  I PROTECTION']} />
        <FLDisplay lines={['', '']} allOn dot={2.5} label="All segments lit" />
        <FLDisplay lines={['   CHURCH IN', '   FREIBURG']} dot={2} blink />
      </Block>

      <Block title="Steps (checkable, persisted)">
        <Steps
          id={`kitchen-${theme}`}
          checkable
          toolbar
          steps={[
            { id: 'a', title: 'Unplug the amplifier and wait 5 minutes.', body: 'The large filter capacitors discharge slowly.', hazard: true },
            { id: 'b', title: 'Remove the top cover (8 screws).', aside: <SourceChip src={{ pdfPage: 8, manualPage: 6 }} /> },
            { id: 'c', title: 'Connect the meter across R333.' },
          ]}
        />
        <Steps
          id={`kitchen-compact-${theme}`}
          compact
          collapsible={{ title: 'First power-up (compact, collapsible)', defaultOpen: true }}
          toolbar={false}
          steps={[
            { id: 'a', title: 'Dim-bulb tester in line.', body: 'A 60–100 W incandescent bulb limits the current if something is shorted.', hazard: true },
            { id: 'b', title: 'Volume at minimum, no speakers.' },
            { id: 'c', title: 'Switch on and watch the bulb.', body: 'A bright glow that stays means stop and unplug.' },
          ]}
        />
        <Explain compact beginner="The relay clicks once the amp is happy." technician="RY301 pulls in ~3 s after power-on when the protection micro sees no DC fault." />
      </Block>

      <Block title="JourneyStep · VideoChip (guided repair, §12)">
        <JourneyDemo />
      </Block>

      <Block title="QuestionCard · AnswerTrail (wizard, §12)">
        <QuestionDemo />
      </Block>

      <Block title="Figure (crop of a page)">
        <Figure page={11} bbox={[334, 1870, 1940, 250]} alt="I PROTECTION display drawing" caption="The I PROTECTION display as drawn in the manual." />
      </Block>

      <Block title="DataTable (virtualized, sortable, filterable, CSV)">
        <DataTable label="Sample parts" rows={rows} columns={cols} rowKey={(r, i) => `${r.board}-${r.ref}-${i}`} height={300} exportName="sample-parts" />
      </Block>
    </div>
  );
}

const DEMO_STEPS = ['unplug', 'test', 'panel', 'board'] as const;
const VIDEO = 'https://www.youtube.com/watch?v=example';

/** Local-state demo (the real pages use useJourney from lib/journey, which saves to the case file). */
function JourneyDemo() {
  const [done, setDone] = useState<Record<string, boolean>>({ test: true });
  const [cur, setCur] = useState<string>('panel');
  const status = (id: string) => (done[id] ? 'done' : id === cur ? 'current' : 'todo') as 'done' | 'current' | 'todo';
  const complete = (id: string) => {
    const d = { ...done, [id]: true };
    setDone(d);
    setCur(DEMO_STEPS.find((x) => !d[x]) ?? '');
  };
  return (
    <JourneySteps>
      <JourneyStep n={1} title="Unplug it and wait" status={status('unplug')} summary="Mains plug out, then leave it alone."
        hazard={<><strong>Unplug it and wait.</strong> Pull the mains plug before any screw comes out.</>}
        onDone={() => complete('unplug')} onStuck={() => {}} onToggle={(v) => setDone({ ...done, unplug: v })} onOpen={() => setCur('unplug')}>
        <p>Do not rely on the power button.</p>
      </JourneyStep>
      <JourneyStep n={2} title="Prove it with the built-in display test" status={status('test')} doneNote="Done. You ran DIAG menu 6 and saw the flicker."
        onToggle={(v) => setDone({ ...done, test: v })} onOpen={() => setCur('test')} />
      <JourneyStep n={3} title="Take off the bottom panel first, then the front" status={status('panel')}
        figures={[<Figure key="f" page={8} bbox={[300, 600, 1800, 1200]} alt="Bottom cover screws" caption="Fig. 1: bottom cover" />]}
        tips={[
          { text: 'The volume knob pulls straight off. A wrap of tape gives you grip.', video: { url: VIDEO, t: '1:50', title: 'Repair video' } },
          { text: 'Three cable ties must be cut. Have new ones ready.' },
        ]}
        source={<SourceChip src={{ pdfPage: 8, manualPage: 6 }} />}
        stuckHelp={<p>Most people miss the screw behind the front panel. It fastens straight into the DSP (3) board.</p>}
        onDone={() => complete('panel')} onStuck={() => {}} onToggle={(v) => setDone({ ...done, panel: v })} onOpen={() => setCur('panel')}>
        <p>Turn the amplifier over on a towel. Remove the bottom panel completely.</p>
      </JourneyStep>
      <JourneyStep n={4} last title="Unplug the cables and lift out the board" status={status('board')} summary="Three ribbon cables, two wire connectors."
        onDone={() => complete('board')} onToggle={(v) => setDone({ ...done, board: v })} onOpen={() => setCur('board')} />
      <li style={{ listStyle: 'none' }}>
        <VideoChip url={VIDEO} t={290} title="Repair video" /> <VideoChip url={VIDEO} label="watch" />
      </li>
    </JourneySteps>
  );
}

function QuestionDemo() {
  const [trail, setTrail] = useState<{ q: string; a: string }[]>([{ q: 'Does the display light up?', a: 'Yes' }]);
  const [v, setV] = useState<string | undefined>();
  return (
    <QuestionCard
      id={`q-${trail.length}`}
      question="Do you hear a click a few seconds after switching on?"
      why="The click is the speaker relay: it tells us the amplifier passed its own checks."
      stage="no-tools"
      progress={`Question ${trail.length + 1}`}
      answers={[
        { value: 'yes', label: 'Yes, a click', hint: 'About 3 seconds after power on' },
        { value: 'no', label: 'No click' },
      ]}
      notSure={{ help: <p>Switch it on in a quiet room with your ear near the top cover, a few centimetres behind the volume knob.</p> }}
      value={v}
      onAnswer={(x) => {
        setV(x);
        setTrail([...trail, { q: 'Click after switching on?', a: x }]);
      }}
      trail={trail.map((t) => ({ question: t.q, answer: t.a }))}
      onEditTrail={(i) => {
        setTrail(trail.slice(0, i));
        setV(undefined);
      }}
    />
  );
}

const SAMPLE_ROWS: PartRow[] = [
  { board: 'MAIN', ref: 'R333', partNo: 'HV752470', desc: 'Metal oxide resistor', value: '0.22 Ω' },
  { board: 'MAIN', ref: 'VR304', partNo: 'VJ864700', desc: 'Semi-fixed resistor', value: '470 Ω' },
  { board: 'DSP', ref: 'IC5', partNo: 'XQ930A00', desc: 'IC YSS249' },
];

/** flip, panOverOverlays (click without blocking drag-pan) and a per-overlay labels override. */
function DeepZoomDemo() {
  const [flip, setFlip] = useState(false);
  const [sel, setSel] = useState<string | null>(null);
  return (
    <DeepZoom
      page={61}
      height={520}
      flip={flip}
      panOverOverlays
      activeId={sel}
      onOverlayClick={(o) => setSel(o.id)}
      overlays={[
        { id: 'r', bbox: [600, 400, 900, 500], label: 'block region (always labelled)', kind: 'region', tone: 'signal', labels: 'always' },
        { id: 'p', at: [1800, 1200], label: 'Q382C', kind: 'point', tone: 'accent' },
        { id: 'h', bbox: [2400, 1500, 600, 300], kind: 'highlight', label: 'highlight' },
      ]}
      toolbarExtra={
        <Button size="sm" variant="ghost" pressed={flip} onClick={() => setFlip(!flip)}>
          {flip ? 'Mirrored' : 'Mirror'}
        </Button>
      }
      label={`Schematic page 73 with sample overlays${flip ? ', mirrored' : ''}${sel ? `, selected ${sel}` : ''}`}
    />
  );
}
