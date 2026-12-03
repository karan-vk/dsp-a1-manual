import { useRef, useState, type ChangeEvent } from 'react';
import { Link, useSearchParams } from 'react-router';
import { useBom, type BomItem } from '../../lib/bom.ts';
import { useCase, useCaseStore } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { downloadText } from '../../lib/utils.ts';
import { Button, Callout, Card, Dialog, EmptyState, Page, PageHeader, Section, SourceChip } from '../../ui/index.ts';
import { LogDialog, MeasurementDialog, SymptomDialog, UnitDialog } from './Forms.tsx';
import { useManual } from './manual.ts';
import { Comparison, Readings, withSavedExpectation } from './Readings.tsx';
import {
  dateLabel, expectedText, journeyList, journeyProgressText, latest, matches, measuredText, parseCase, pinIdentity, result, safeLink, suggestion, timeline, unitFields,
  type CaseDetails, type Target,
} from './model.ts';
import s from './Workbench.module.css';

type Action = 'new' | 'edit' | 'symptom' | 'log' | 'export';
const bomPage = '/parts/bom';

function measurementTargets(source: ReturnType<typeof useManual>, readings: CaseDetails['measurements']): Target[] {
  const canonical = [...source.idle, ...source.rails, ...source.pinnedIcTargets];
  const items = new Map(canonical.map((entry) => [entry.node, withSavedExpectation(entry, readings)]));
  for (const m of [...readings].reverse()) {
    const identity = pinIdentity(m);
    const node = identity?.node ?? m.node;
    if (items.has(node) || canonical.some((entry) => matches(entry, m))) continue;
    items.set(node, { ...m, node, url: safeLink(m.url) ?? (identity && links.ic(identity.id, identity.pin)) });
  }
  return [...items.values()];
}

function Shopping({ items }: { items: BomItem[] }) {
  return (
    <section className={s.panel} aria-labelledby="case-shopping">
      <h2 id="case-shopping">Shopping list</h2>
      {items.length ? <ul className={s.shopping}>
        {items.map((item) => <li key={item.key}>
          <div>
            <span>{item.desc || item.partNo || item.ref || item.key}</span>
            {item.partNo && item.partNo !== item.desc && <small className="mono">{item.partNo}</small>}
            {item.substitute && <small>Substitute · {item.substitute}</small>}
            {item.note && <small>{item.note}</small>}
          </div>
          <span className="mono">×{item.qty}</span>
        </li>)}
      </ul> : <>
        <p className={s.meta} data-print="hide">Add a part from the catalog or component inspector to start your list.</p>
        <p className={s.printOnly}>No parts on the list.</p>
      </>}
      <p className={s.meta}>This list is shared across your cases.</p>
      <div data-print="hide"><Button to={bomPage}>{items.length ? 'Open the full list' : 'Open shopping list'}</Button></div>
    </section>
  );
}

const KIND_LABEL: Record<string, string> = { guide: 'Repair guide', wizard: 'Diagnosis wizard', procedure: 'Procedure', tracer: 'Signal tracer', other: 'Walkthrough' };

/** Guides and wizard runs recorded in this case, so the report shows how far the repair got. */
function Journeys({ file }: { file: CaseDetails }) {
  const list = journeyList(file);
  if (!list.length) return null;
  return (
    <section className={s.panel} aria-labelledby="case-journeys">
      <h2 id="case-journeys">Guides and wizard runs</h2>
      <ul className={s.pins}>{list.map((j) => {
        const url = safeLink(j.url);
        const title = j.title ?? KIND_LABEL[j.kind] ?? j.id;
        return <li key={j.id}>
          <div>
            <span className={s.meta}>{KIND_LABEL[j.kind] ?? 'Walkthrough'}</span>{' '}
            {url ? <Link to={url} className={s.textLink}>{title}</Link> : <strong>{title}</strong>}
            <p className={s.meta}>{journeyProgressText(j)} · {dateLabel(j.updated)}</p>
          </div>
        </li>;
      })}</ul>
    </section>
  );
}

function PinnedLinks({ file }: { file: CaseDetails }) {
  return (
    <section className={s.panel} aria-labelledby="case-pinned">
      <h2 id="case-pinned">Pinned references</h2>
      {file.pins.length ? <ul className={s.pins}>{file.pins.map((p) => {
        const url = safeLink(p.url);
        return <li key={p.id}>
          <div>{url ? <Link to={url} className={s.textLink}>{p.label}</Link> : <strong>{p.label}</strong>}
            {p.note && <p className={s.meta}>{p.note}</p>}
          </div>
          <Button variant="ghost" className={s.remove} data-print="hide" aria-label={`Unpin ${p.label}`}
            onClick={() => useCaseStore.getState().updateCase(file.id, { pins: file.pins.filter((pin) => pin.id !== p.id) })}>Unpin</Button>
        </li>;
      })}</ul> : <>
        <p className={s.meta} data-print="hide">Pin a part, schematic view, IC pin or repair guide as you browse. It will be here when you need it.</p>
        <p className={s.printOnly}>None pinned.</p>
        <div className={s.actions} data-print="hide"><Button to={links.guide()} variant="ghost">Browse repair guides</Button></div>
      </>}
    </section>
  );
}

function Timeline({ file, open }: { file: CaseDetails; open: () => void }) {
  const entries = timeline(file);
  return (
    <Section title="Timeline" id="case-timeline" actions={<span data-print="hide"><Button onClick={open}>Add a log entry</Button></span>}>
      {entries.length ? <ol className={s.timeline}>{entries.map((entry) => (
        <li key={`${entry.type}:${entry.id}`}>
          <time dateTime={entry.at}>{dateLabel(entry.at)}</time>
          <div>
            {entry.type === 'note' ? <p className={s.multiline}>{entry.text}</p> : <>
              {safeLink(entry.url) ? <Link to={entry.url!} className={s.textLink}>{entry.label}</Link> : <strong>{entry.label}</strong>}
              <p className={s.timelineReading}><span className="mono">{measuredText(entry)}</span>
                <span className={s.meta}>Expected: {expectedText(entry.expected)}</span>
                <Comparison measurement={entry} />
                {entry.src && <SourceChip src={entry.src} what={entry.label} />}
              </p>
              {entry.note && <p className={s.multiline}>{entry.note}</p>}
            </>}
          </div>
        </li>
      ))}</ol> : <EmptyState title="Nothing in the log yet" compact>
        Note what you tried and what happened. Your measurements will appear here automatically.
      </EmptyState>}
    </Section>
  );
}

function markdown(file: CaseDetails, items: BomItem[], targets: Target[]) {
  const escape = (value: string) => value.replace(/[&<>]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[char]!)
    .replace(/[\\`*_\[\]#|]/g, '\\$&').replace(/\r?\n/g, ' ');
  const notes = timeline(file).map((entry) => entry.type === 'note'
    ? `- ${dateLabel(entry.at)} · ${escape(entry.text)}`
    : `- ${dateLabel(entry.at)} · ${escape(entry.label)}: ${escape(measuredText(entry))}. Expected: ${escape(expectedText(entry.expected))}. ${result(entry)}.${entry.note ? ` ${escape(entry.note)}` : ''}`);
  const checks = targets.map((target) => {
    const m = latest(target, file.measurements);
    return `- ${escape(target.label)} · Expected: ${escape(expectedText(target.expected))}. Measured: ${m ? escape(measuredText(m)) : 'Unrecorded'}. ${result(m, target.expected, target.rangeUnverified)}.`;
  });
  return [
    `# ${escape(file.title)} · DSP-A1 repair report`, '',
    `Updated ${dateLabel(file.updated)}`, '',
    '## Unit details', '', ...unitFields(file).map(([label, value]) => `- ${label}: ${escape(value)}`), '',
    `Purchase history: ${escape(file.purchaseHistory || 'Unrecorded')}`, '',
    `Repair history: ${escape(file.repairHistory || 'Unrecorded')}`, '',
    '## Symptoms', '', ...(file.symptoms.length ? file.symptoms.map((text) => `- ${escape(text)}`) : ['No symptoms recorded.']), '',
    '## Measurements', '', ...checks, '',
    '## Timeline', '', ...(notes.length ? notes : ['No entries.']), '',
    '## Pinned references', '', ...(file.pins.length ? file.pins.map((p) => `- ${escape(p.label)}${p.note ? ` · ${escape(p.note)}` : ''}`) : ['No references pinned.']), '',
    '## Shopping list (shared across cases)', '', ...(items.length ? items.map((item) =>
      `- ${item.qty} × ${escape([item.desc, item.partNo, item.substitute, item.note].filter(Boolean).join(' · ') || item.key)}`) : ['No parts added.']), '',
  ].join('\n');
}

export function Component() {
  const file: CaseDetails | null = useCase();
  const cases = Object.values(useCaseStore((state) => state.cases));
  const items = useBom((state) => state.items);
  const [params, setParams] = useSearchParams();
  const [action, setAction] = useState<Action>();
  const [measure, setMeasure] = useState<{ node?: string }>();
  const [importMessage, setImportMessage] = useState<{ error: boolean; text: string }>();
  const input = useRef<HTMLInputElement>(null);
  const manual = useManual(file?.pins ?? [], file?.measurements ?? []);
  const targets = measurementTargets(manual, file?.measurements ?? []);
  const next = file && suggestion(file, targets.map((target) => ({ target, measurement: latest(target, file.measurements) })));
  const measureRequested = params.get('action') === 'measure';

  function close() {
    setAction(undefined);
    setMeasure(undefined);
    if (measureRequested) setParams((before) => {
      const after = new URLSearchParams(before);
      after.delete('action');
      return after;
    }, { replace: true });
  }

  async function importFile(event: ChangeEvent<HTMLInputElement>) {
    const selected = event.currentTarget.files?.[0];
    event.currentTarget.value = '';
    if (!selected) return;
    try {
      const text = await selected.text();
      const store = useCaseStore.getState();
      const restored = parseCase(text, store.cases);
      store.importCase(restored);
      setImportMessage({ error: false, text: `Imported “${restored.title}” as a case.` });
    } catch (error) {
      setImportMessage({ error: true, text: error instanceof Error ? error.message : 'The file could not be read.' });
    }
  }

  function exportCase(kind: 'json' | 'md') {
    if (!file) return;
    const stem = file.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'dsp-a1-case';
    if (kind === 'json') downloadText(`${stem}.json`, JSON.stringify(file, null, 2), 'application/json');
    else downloadText(`${stem}.md`, markdown(file, items, targets), 'text/markdown;charset=utf-8');
    close();
  }

  return (
    <Page width="wide" className={s.page}>
      <PageHeader title={file?.title ?? 'Case file'} eyebrow={<>
          <span data-print="hide">My workbench · saved on this device</span>
          <span className={s.printOnly}>DSP-A1 repair report</span>
        </>}
        lede={!file ? 'Keep your amplifier’s symptoms, test results and repair notes together as you work.' : undefined}
        actions={file && <div className={s.actions} data-print="hide">
          <Button onClick={() => window.print()}>Print report</Button>
          <Button onClick={() => setAction('export')}>Export</Button>
          <Button variant="primary" onClick={() => setMeasure({})}>Log a measurement</Button>
        </div>} />

      {file && <ul className={s.unitTags} aria-label="Unit details">
        {unitFields(file).map(([label, value]) => <li key={label}><span>{label}</span> {value}</li>)}
      </ul>}

      <input type="file" accept=".json,application/json" ref={input} hidden onChange={importFile} aria-label="Import a case JSON file" />
      {importMessage && <div data-print="hide"><Callout tone={importMessage.error ? 'warn' : 'ok'} title={importMessage.error ? 'Could not import case' : undefined}>
        <span role={importMessage.error ? 'alert' : 'status'}>{importMessage.text}</span>
      </Callout></div>}

      {!file ? (
        <div className={s.welcome}>
          <Card tone="default" pad="lg" className={s.welcomeCard}>
            <h2>Start with what you notice</h2>
            <p>Give this repair a name and write down what the amplifier is doing. You can add the serial number, firmware versions and meter readings later.</p>
            <div className={s.actions}>
              <Button variant="primary" onClick={() => setAction('new')}>Create your first case</Button>
              <Button onClick={() => input.current?.click()}>Import JSON</Button>
            </div>
          </Card>
          <div className={s.panel}>
            <h2>Where to begin</h2>
            <p>If you’re unsure what to check, the diagnosis wizard starts with what you can see and hear.</p>
            <Button to={links.symptom()} variant="ghost">Open the diagnosis wizard</Button>
          </div>
        </div>
      ) : (
        <>
          <div className={s.caseBar} data-print="hide">
            <label>Active case
              <select aria-label="Active case" value={file.id} onChange={(event) => {
                useCaseStore.getState().setActive(event.target.value);
                setImportMessage(undefined);
              }}>
                {cases.map((item) => <option value={item.id} key={item.id}>
                  {item.title}{cases.some((other) => other.id !== item.id && other.title === item.title) && ` · ${item.id.slice(-6)}`}
                </option>)}
              </select>
            </label>
            <Button onClick={() => setAction('new')}>New case</Button>
            <Button onClick={() => setAction('edit')}>Edit unit details</Button>
            <Button onClick={() => input.current?.click()}>Import JSON</Button>
          </div>
          <section className={s.symptoms} aria-labelledby="case-symptoms-label">
            <h2 id="case-symptoms-label">Symptoms</h2>
            {file.symptoms.length ? <ul>{file.symptoms.map((item) => <li key={item}>
              <span>{item}</span>
              <Button data-print="hide" variant="ghost" iconOnly icon={<span aria-hidden="true">×</span>}
                onClick={() => useCaseStore.getState().updateCase(file.id, { symptoms: file.symptoms.filter((text) => text !== item) })}>
                { `Remove symptom: ${item}` }
              </Button>
            </li>)}</ul> : <p className={s.meta}>Nothing recorded yet. Add what you see or hear.</p>}
            <Button data-print="hide" className={s.dashedButton} onClick={() => setAction('symptom')}>Add a symptom</Button>
          </section>

          <div className={s.layout}>
            <div className={s.mainColumn}>
              <Callout tone="warn" title="Live circuits and stored charge" className={s.safety}
                actions={<Button to={links.safety()} variant="secondary">Read safety first</Button>}>
                Record readings you already have. The amplifier carries dangerous voltages, even after it’s unplugged.
              </Callout>
              <Readings manual={manual} measurements={file.measurements} open={(node) => setMeasure({ node })} />
              <Timeline file={file} open={() => setAction('log')} />
            </div>
            <aside className={s.sideColumn} aria-label="Repair context">
              <section className={`${s.panel} ${s.suggestion}`} aria-labelledby="case-next">
                <h2 id="case-next">Suggested next step</h2>
                {next ? <>
                  <p>{next.text}</p>
                  <span className={s.printOnly}>{next.basis}</span>
                  <span data-print="hide"><SourceChip kind="derived" basis={next.basis} src={next.src} /></span>
                  <div data-print="hide"><Button to={next.to}>{next.action}</Button></div>
                </> : <p className={s.meta}>Add a symptom, log what you tried, or save a reading to get a suggestion based on your case.</p>}
              </section>
              <Journeys file={file} />
              <PinnedLinks file={file} />
              <Shopping items={items} />
              <section className={s.panel} aria-labelledby="case-history">
                <h2 id="case-history">Unit history</h2>
                <dl className={s.history}>
                  <dt>Purchase</dt><dd className={s.multiline}>{file.purchaseHistory || 'No purchase history recorded.'}</dd>
                  <dt>Repairs</dt><dd className={s.multiline}>{file.repairHistory || 'No repair history recorded.'}</dd>
                </dl>
              </section>
            </aside>
          </div>
        </>
      )}

      {(action === 'new' || (action === 'edit' && file)) && <UnitDialog file={action === 'edit' ? file ?? undefined : undefined}
        firmware={manual.firmware} loading={manual.firmwareLoading} close={close} />}
      {file && action === 'symptom' && <SymptomDialog file={file} close={close} />}
      {file && action === 'log' && <LogDialog close={close} />}
      {(measure || measureRequested) && <MeasurementDialog targets={targets} initial={measure?.node} close={close} />}
      {file && action === 'export' && <Dialog title="Export case" open onClose={close}>
        <div className={s.form}>
          <p>The JSON file contains this case and can be imported into the workbench. The Markdown report is a readable summary with the shared shopping list.</p>
          <div className={s.actions}>
            <Button variant="primary" onClick={() => exportCase('json')}>Download JSON</Button>
            <Button onClick={() => exportCase('md')}>Download Markdown</Button>
          </div>
        </div>
      </Dialog>}
    </Page>
  );
}
