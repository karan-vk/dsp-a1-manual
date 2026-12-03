import { useMemo } from 'react';
import { Link, useParams } from 'react-router';
import { ArrowRight, CheckCircle2, CircuitBoard, FileText, Package, Printer, RotateCcw, ShoppingCart, Stethoscope, Workflow } from 'lucide-react';
import { addToBom, useBom } from '../../lib/bom.ts';
import { stepsVersion, useJourney, type JourneyApi } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import { boxAround } from '../../lib/provenance.ts';
import { boardKey } from '../../lib/refs.ts';
import { useCheck, useMarket } from '../../lib/settings.ts';
import { toast } from '../../lib/toast.ts';
import type { Market } from '../../lib/types.ts';
import {
  Badge, Button, Callout, Correction, EmptyState, Explain, Figure, JourneyStep, JourneySteps, MarketTag, Page, PageHeader, Ref, Section, Skeleton,
  SourceChip, VideoChip,
} from '../../ui/index.ts';
import { areaOf } from './GuidesIndex.tsx';
import { Chips, RefText } from './shared/Prov.tsx';
import {
  EVIDENCE, firstSentence, reportsForJourney, safetyOf, srcList, useGuides, useUnitResearch, VIDEO_TITLE, videoBase, type FaultReport, type Guides,
} from './shared/model.ts';
import type { DiagRef, Journey, Part, Step } from './shared/types.ts';
import s from './Guides.module.css';

export const wizardNodeUrl = (node: string) => `/troubleshoot?node=${encodeURIComponent(node)}`;
export const stepKey = (st: Step, i: number) => `s${st.n ?? i + 1}`;

export function Component() {
  const { id = '' } = useParams();
  const { data, loading, missing } = useGuides();
  const j = data?.byId.get(id);
  return (
    <Page width="wide">
      {loading && <Skeleton lines={10} label="Loading the guide" />}
      {missing && (
        <>
          <PageHeader crumbs={[{ label: 'Diagnose' }, { label: 'Repair guides', to: links.guide() }]} title="Repair guide" />
          <EmptyState title="The repair guides are not available yet" missing={['data/synth/journeys.json']} />
        </>
      )}
      {data && !j && (
        <>
          <PageHeader crumbs={[{ label: 'Diagnose' }, { label: 'Repair guides', to: links.guide() }]} title="Guide not found" />
          <EmptyState
            title={`There is no guide called “${id}”`}
            actions={
              <>
                <Button to={links.guide()} variant="primary">All repair guides</Button>
                <Button to={links.symptom()} variant="secondary">Diagnose the fault</Button>
              </>
            }
          />
        </>
      )}
      {data && j && <GuideView key={j.id} j={j} all={data} />}
    </Page>
  );
}

function GuideView({ j, all }: { j: Journey; all: Guides }) {
  const steps = useMemo(() => j.steps ?? [], [j]);
  const ids = useMemo(() => steps.map(stepKey), [steps]);
  // step ids are s1…sN, so a change in the step list (not a wording fix) must reset saved progress
  const version = useMemo(() => stepsVersion(steps.map((st) => st.title ?? '')), [steps]);
  const jr = useJourney(j.id, { kind: 'guide', title: j.title, steps: ids, url: links.guide(j.id), version });
  const unit = useUnitResearch();
  const reports = reportsForJourney(j.id, unit.data);
  const area = areaOf(j.id);
  const boards = j.summary?.boards ?? [];
  const safe = safetyOf(j.safetyLevel);
  const started = Boolean(jr.progress);

  return (
    <>
      <PageHeader
        crumbs={[{ label: 'Diagnose' }, { label: 'Repair guides', to: links.guide() }, ...(area ? [{ label: area.title, to: `${links.guide()}#${area.id}` }] : [])]}
        title={j.title ?? j.id}
        lede={j.summary?.plain}
        actions={
          <span className={s.rows} data-print="hide">
            <Button variant="secondary" icon={<Printer />} onClick={() => window.print()}>
              Print
            </Button>
          </span>
        }
      />

      <SummaryStrip j={j} />

      <div className={s.layout}>
        <div className={s.main}>
          {safe && (
            <Callout
              tone={safe.tone === 'danger' ? 'danger' : safe.tone === 'warn' ? 'warn' : 'info'}
              title={`${safe.label}.`}
              actions={j.safetyLevel !== 'none' ? <Button to={links.safety()} size="sm" variant="secondary">Safety first</Button> : undefined}
            >
              {(j.safety ?? []).length === 0 ? (
                safe.plain
              ) : (
                <ul className={s.safetyList}>
                  {(j.safety ?? []).map((l, i) => (
                    <li key={i}>
                      <RefText text={l.plain} boards={boards} /> <Chips of={l} what="safety" max={1} />
                    </li>
                  ))}
                </ul>
              )}
            </Callout>
          )}

          <div className={s.progressRow} data-print="hide">
            <div className={s.bar} role="progressbar" aria-label="Guide progress" aria-valuemin={0} aria-valuemax={100} aria-valuenow={jr.percent}>
              <div className={s.barFill} style={{ width: `${jr.percent}%` }} />
            </div>
            <span className={s.progressText}>
              {jr.finished ? 'All steps done' : `${jr.doneCount} of ${jr.total} steps done`}
              {started ? ' · saved to your case file' : ''}
            </span>
            {started && (
              <Button size="sm" variant="ghost" icon={<RotateCcw />} onClick={() => jr.reset()}>
                Start over
              </Button>
            )}
          </div>

          {steps.length === 0 ? (
            <EmptyState compact title="This guide has no steps yet" missing={[`data/synth/journeys.json › ${j.id} › steps`]} />
          ) : (
            <JourneySteps label={`Steps of “${j.title}”`}>
              {steps.map((st, i) => (
                <StepView key={ids[i]} j={j} st={st} i={i} id={ids[i]!} jr={jr} last={i === steps.length - 1} />
              ))}
            </JourneySteps>
          )}

          {jr.finished && (
            <Callout tone="ok" title="All steps done.">
              <span className={s.doneBanner}>
                The guide is marked finished in your case file. If the fault is still there, follow one of the branches below.
                <Button size="sm" variant="secondary" to={links.caseFile()}>Open the case file</Button>
              </span>
            </Callout>
          )}

          <Branches j={j} all={all} />

          {reports.length > 0 && <OwnerReports reports={reports} />}

          {j.why && (
            <Section level={2} title="Why this happens" aside={<Chips of={j.why} what="why this happens" max={1} />}>
              <Explain beginner={<RefText text={j.why.beginner} boards={boards} />} technician={j.why.technician ? <RefText text={j.why.technician} boards={boards} /> : undefined} />
            </Section>
          )}

          <Sources j={j} />
        </div>

        <aside className={s.rail} aria-label="For this repair">
          <NeedList j={j} />
          {j.seenItDone && (
            <div className={s.panel}>
              <h2 className={s.panelTitle}>Seen it done</h2>
              <p className={s.panelText}>{j.seenItDone.plain}</p>
              <span className={s.rows}>
                {videoBase(j.seenItDone.url) ? (
                  <VideoChip url={videoBase(j.seenItDone.url)!} t={j.seenItDone.t} label="watch at" title={VIDEO_TITLE} />
                ) : (
                  <Chips of={j.seenItDone} what="seen it done" />
                )}
              </span>
            </div>
          )}
          {j.evidence && (
            <div className={s.panel}>
              <h2 className={s.panelTitle}>
                How sure are we?
                {EVIDENCE[j.evidence.strength ?? ''] && <Badge tone={EVIDENCE[j.evidence.strength ?? '']!.tone}>{EVIDENCE[j.evidence.strength ?? '']!.label}</Badge>}
              </h2>
              {j.evidence.note && <p className={s.panelText}>{j.evidence.note}</p>}
            </div>
          )}
          <Explore j={j} />
          <div className={s.panel} data-print="hide">
            <h2 className={s.panelTitle}>Not sure this is your fault?</h2>
            <p className={s.panelText}>The wizard asks a few simple questions and sends you to the right guide.</p>
            <Button to={j.wizardEntry ? wizardNodeUrl(j.wizardEntry) : links.symptom(j.symptoms?.[0])} variant="secondary" icon={<Stethoscope />}>
              Check with the wizard
            </Button>
          </div>
        </aside>
      </div>
    </>
  );
}

// ---------------------------------------------------------------- summary strip

function SummaryStrip({ j }: { j: Journey }) {
  const sm = j.summary ?? {};
  const boards = sm.boards ?? [];
  const safe = safetyOf(j.safetyLevel);
  return (
    <dl className={s.strip}>
      {sm.skill && (
        <div>
          <dt>Skill</dt>
          <dd>{sm.skill}</dd>
        </div>
      )}
      {sm.time && (
        <div>
          <dt>Time</dt>
          <dd>
            {sm.time} {sm.timeProv && <Chips of={sm.timeProv} what="time estimate" max={1} />}
          </dd>
        </div>
      )}
      {sm.cost && (
        <div>
          <dt>Parts cost</dt>
          <dd>
            {sm.cost} {sm.costProv && <Chips of={sm.costProv} what="cost" max={1} />}
          </dd>
        </div>
      )}
      {boards.length > 0 && (
        <div>
          <dt>{boards.length > 1 ? 'Boards' : 'Board'}</dt>
          <dd className={s.mono}>
            {boards.map((b) =>
              /^(all|none)/i.test(b) ? (
                <span key={b}>{b}</span>
              ) : (
                <Link key={b} className={s.signalText} to={`/boards?board=${encodeURIComponent(boardKey(b))}`}>
                  {b}
                </Link>
              ),
            )}
          </dd>
        </div>
      )}
      {sm.keyCount != null && sm.keyCount !== '' && (
        <div>
          <dt>Count</dt>
          <dd>{String(sm.keyCount)}</dd>
        </div>
      )}
      {safe && (
        <div>
          <dt>Safety</dt>
          <dd>
            <Badge tone={safe.tone === 'ok' ? 'neutral' : safe.tone}>{safe.label}</Badge>
          </dd>
        </div>
      )}
    </dl>
  );
}

// ---------------------------------------------------------------- one step

function DiagLink({ d }: { d: DiagRef }) {
  const no = typeof d.menu === 'number' ? d.menu : undefined;
  const label = no ? `DIAG menu ${no}${d.subMenu ? ` · ${d.subMenu}` : ''}` : `DIAG ${typeof d.menu === 'string' ? d.menu : 'mode'}${d.what ? ` · ${d.what}` : ''}`;
  return (
    <Link to={links.diagMenu(no, no ? d.subMenu : undefined)} className={s.signalText}>
      {label} →
    </Link>
  );
}

const LIVE_HAZARD = 'Live mains work: qualified technician only. Clip leads on with the power off and the capacitors discharged.';

function StepView({ j, st, i, id, jr, last }: { j: Journey; st: Step; i: number; id: string; jr: JourneyApi; last: boolean }) {
  const boards = j.summary?.boards ?? [];
  const status = jr.status(id);
  const figures = (st.figures ?? [])
    .filter((f) => typeof f.pdfPage === 'number')
    .map((f, k) => (
      <Figure key={k} page={f.pdfPage!} bbox={f.bbox} alt={f.caption ?? `Manual page crop for step ${i + 1}`} caption={f.caption} maxHeight={380}
        hotspots={f.highlight ? [{ id: `${id}-f${k}-hl`, bbox: f.highlight, tone: 'accent', label: f.caption }] : undefined} />
    ));
  const tips = (st.tips ?? []).map((t, k) => {
    const base = videoBase(t.url);
    return {
      id: `${id}-t${k}`,
      text: <RefText text={t.text} boards={boards} />,
      video: base ? { url: base, t: t.t, label: 'video', title: VIDEO_TITLE } : undefined,
      source: base ? undefined : <Chips of={t} what="tip" />,
    };
  });
  const tipVideo = (st.tips ?? []).find((t) => videoBase(t.url));
  return (
    <JourneyStep
      n={i + 1}
      id={`step-${i + 1}`}
      title={st.title ?? `Step ${i + 1}`}
      summary={firstSentence(st.plain)}
      doneNote={st.test?.plain ? `Test: ${st.test.plain}` : 'Done.'}
      status={status}
      hazard={st.warning ? <RefText text={st.warning} boards={boards} /> : st.live ? LIVE_HAZARD : undefined}
      figures={figures}
      tips={tips}
      source={<Chips of={st} what={st.title} />}
      onDone={() => jr.complete(id)}
      onStuck={() => jr.stuck(id)}
      onToggle={(v) => jr.setDone(id, v)}
      onOpen={() => jr.setCurrent(id)}
      last={last}
      stuckHelp={
        <div className={s.stuck}>
          <p>Noted in your case file. Ways forward:</p>
          <ul>
            {tipVideo && videoBase(tipVideo.url) && (
              <li>
                Watch this part of the repair video: <VideoChip url={videoBase(tipVideo.url)!} t={tipVideo.t} title={VIDEO_TITLE} />
              </li>
            )}
            {st.figures?.[0]?.pdfPage && (
              <li>
                <Link to={links.original(st.figures[0].pdfPage, st.figures[0].bbox)}>Open the original manual page</Link> and zoom in on the drawing.
              </li>
            )}
            {j.safetyLevel !== 'none' && (
              <li>
                Not comfortable with this step? <Link to={links.safety()}>Read Safety first</Link>, or stop here and take the unit and your <Link to={links.caseFile()}>case file</Link> to a technician.
              </li>
            )}
            <li>
              <Link to={j.wizardEntry ? wizardNodeUrl(j.wizardEntry) : links.symptom(j.symptoms?.[0])}>Re-check the diagnosis with the wizard</Link> in case this is a different fault.
            </li>
          </ul>
        </div>
      }
    >
      <Explain
        beginner={<RefText text={st.plain} boards={boards} />}
        technician={st.technician ? <RefText text={st.technician} boards={boards} /> : undefined}
      />
      {st.test && (st.test.plain || st.test.diag) && (
        <div className={s.test}>
          <span className={s.testHead}>
            <CheckCircle2 size={14} aria-hidden="true" /> Test it
          </span>
          {st.test.plain && <p className={s.testText}>{st.test.plain}</p>}
          {st.test.expect && <p className={s.testText}>Expect: {st.test.expect}</p>}
          {st.test.diag && <DiagLink d={st.test.diag} />}
        </div>
      )}
    </JourneyStep>
  );
}

// ---------------------------------------------------------------- branches

function Branches({ j, all }: { j: Journey; all: Guides }) {
  const list = j.ifNotFixed ?? [];
  if (!list.length) return null;
  return (
    <section className={s.branches} aria-labelledby={`${j.id}-branches`}>
      <h2 id={`${j.id}-branches`} className={s.panelTitle}>
        If that did not fix it
      </h2>
      <ul className={s.branchList}>
        {list.map((b, i) => {
          const g = b.journey ? all.byId.get(b.journey) : undefined;
          const to = b.journey ? links.guide(b.journey) : b.node ? wizardNodeUrl(b.node) : undefined;
          if (!to) return null;
          return (
            <li key={i}>
              <Link to={to} className={s.branch}>
                <span>{b.label ?? g?.title ?? b.journey ?? b.node}</span>
                <span className={s.branchKind}>{b.journey ? 'guide' : 'wizard'}</span>
                <ArrowRight size={16} aria-hidden="true" />
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

// ---------------------------------------------------------------- owner reports

function OwnerReports({ reports }: { reports: FaultReport[] }) {
  return (
    <Section level={2} title="Other owners report…" description="First-hand reports from owners and repairers on forums and in videos. Outside sources: each chip opens the original post.">
      <ul className={s.reports}>
        {reports.map((r) => (
          <li key={r.id} className={s.report}>
            <div className={s.reportHead}>
              <span className={s.reportSym}>{r.symptom}</span>
              <span className={s.rows}>
                {r.model && !/^DSP-A1$/i.test(r.model) && <Badge tone="warn">{r.model}</Badge>}
                {r.confidence && <Badge tone="neutral">confidence {r.confidence}</Badge>}
                {r.corroboration && <Badge tone="neutral">{r.corroboration.replace(/-/g, ' ')}</Badge>}
              </span>
            </div>
            {r.reportedCause && (
              <p>
                <strong>Reported cause:</strong> {r.reportedCause}
              </p>
            )}
            {r.reportedFix && (
              <p>
                <strong>Reported fix:</strong> {r.reportedFix}
              </p>
            )}
            <Correction correction={r.correction} manualEvidence={r.manualEvidence} />
            {r.notes && <p className={s.partRole}>{r.notes}</p>}
            <span className={s.rows}>
              {r.sources.slice(0, 6).map((src, k) => (
                <SourceChip key={k} kind="external" url={src.url} quote={src.quote} sourceTitle={src.title} confidence={r.confidence} what={r.symptom}>
                  {src.site ?? 'external'}
                  {src.date ? ` ${src.date.slice(0, 4)}` : ''} ↗
                </SourceChip>
              ))}
            </span>
          </li>
        ))}
      </ul>
    </Section>
  );
}

// ---------------------------------------------------------------- you will need

function pickVariant(p: Part, mine: Market | null) {
  const vs = p.variants ?? [];
  return vs.find((v) => mine && v.markets?.includes(mine)) ?? (vs.length === 1 ? vs[0] : undefined);
}

function NeedList({ j }: { j: Journey }) {
  const mine = useMarket();
  const bom = useBom((st) => st.items);
  const tools = j.tools ?? [];
  const parts = j.parts ?? [];
  if (!tools.length && !parts.length) return null;
  const inBom = (key: string) => bom.some((b) => b.key === key);
  const add = (p: Part, v?: { partNo?: string; description?: string; type?: string }) => {
    const ref = p.ref ?? '';
    const partNo = v?.partNo ?? p.partNo;
    const key = p.board && ref ? `${boardKey(p.board)}:${ref}` : (partNo ?? ref);
    if (!key) return false;
    addToBom({ key, partNo, ref: ref || undefined, board: p.board ? boardKey(p.board) : undefined, desc: [v?.type ?? p.type, v?.description ?? p.description].filter(Boolean).join(' ') || p.role, source: `guides:${j.id}` });
    return true;
  };
  const addAll = () => {
    let n = 0;
    let unsure = 0;
    for (const p of parts) {
      if (p.variants?.length) {
        const v = pickVariant(p, mine);
        if (!v) {
          unsure++;
          continue;
        }
        if (add(p, v)) n++;
      } else if (add(p)) n++;
    }
    toast(`${n} part${n === 1 ? '' : 's'} added to the shopping list${unsure ? ` · ${unsure} need your market (set “My unit”)` : ''}`, {
      tone: 'ok',
      action: { label: 'Open', to: links.bom() },
    });
  };
  return (
    <div className={s.panel}>
      <h2 className={s.panelTitle}>You will need</h2>
      {tools.length > 0 && (
        <ul className={s.needList} aria-label="Tools">
          {tools.map((t, i) => (
            <NeedItem key={i} list={`guide:${j.id}:need`} id={`tool-${i}`} label={t.name ?? 'Tool'} why={t.why} />
          ))}
        </ul>
      )}
      {parts.length > 0 && (
        <>
          <span className="label">Parts</span>
          <ul className={s.partList}>
            {parts.map((p, i) => {
              const key = p.board && p.ref ? `${boardKey(p.board)}:${p.ref}` : (p.partNo ?? p.ref ?? String(i));
              return (
                <li key={i} className={s.part}>
                  <div className={s.partHead}>
                    <span>
                      {p.ref && p.board ? <Ref designator={p.ref} board={p.board} showBoard /> : <span className={s.partNo}>{p.ref}</span>}
                    </span>
                    <Chips of={p} what={`${p.board ?? ''} ${p.ref ?? ''}`} max={1} />
                  </div>
                  {p.role && <span className={s.partRole}>{p.role}</span>}
                  {p.partNo && (
                    <span className={s.variant}>
                      <span className={s.partNo}>{p.partNo}</span>
                      <span className={s.partRole}>{[p.type, p.description].filter(Boolean).join(' ')}</span>
                      <Button size="sm" variant="ghost" icon={<ShoppingCart />} pressed={inBom(key)} onClick={() => add(p) && toast(`${p.ref ?? p.partNo} added to the shopping list`, { tone: 'ok', action: { label: 'Open', to: links.bom() } })}>
                        {inBom(key) ? 'In list' : 'Add'}
                      </Button>
                    </span>
                  )}
                  {(p.variants ?? []).map((v, k) => (
                    <span key={k} className={`${s.variant} ${appliesToMarket(v.markets, mine) ? '' : s.variantOff}`}>
                      <span className={s.partNo}>{v.partNo}</span>
                      <span className={s.partRole}>{[v.type, v.description].filter(Boolean).join(' ')}</span>
                      <MarketTag codes={v.markets} />
                      {v.printedDescription && v.printedDescription !== v.description && (
                        <span className={s.partRole}>Parts list prints “{v.printedDescription}”.</span>
                      )}
                      {v.note && <span className={s.partRole}>{v.note}</span>}
                      {v.src && srcList(v.src)[0] && <SourceChip src={srcList(v.src)[0]} what={`${p.ref} ${v.partNo ?? ''}`} />}
                      <Button size="sm" variant="ghost" icon={<ShoppingCart />} onClick={() => add(p, v) && toast(`${p.ref} (${v.partNo}) added to the shopping list`, { tone: 'ok', action: { label: 'Open', to: links.bom() } })}>
                        Add
                      </Button>
                    </span>
                  ))}
                  {p.note && <span className={s.partRole}>{p.note}</span>}
                </li>
              );
            })}
          </ul>
          <span className={s.rows} data-print="hide">
            <Button variant="secondary" icon={<ShoppingCart />} onClick={addAll}>
              Add the parts to my shopping list
            </Button>
            <Link to={links.bom()} className={s.signalText}>
              Shopping list →
            </Link>
          </span>
        </>
      )}
    </div>
  );
}

function NeedItem({ list, id, label, why }: { list: string; id: string; label: string; why?: string }) {
  const [done, set] = useCheck(list, id);
  return (
    <li>
      <label className={s.needItem}>
        <input type="checkbox" checked={done} onChange={(e) => set(e.target.checked)} />
        <span className={done ? s.needDone : undefined}>
          {label}
          {why && <small>{why}</small>}
        </span>
      </label>
    </li>
  );
}

// ---------------------------------------------------------------- explore + sources

function Explore({ j }: { j: Journey }) {
  const list = j.explore ?? [];
  if (!list.length) return null;
  return (
    <div className={s.panel}>
      <h2 className={s.panelTitle}>See it on the drawings</h2>
      <ul className={s.explore}>
        {list.map((e, i) => {
          if (e.type === 'part' && e.ref) {
            return (
              <li key={i}>
                <Link to={links.part(e.board ? boardKey(e.board) : undefined, e.ref)}>
                  <Package size={14} aria-hidden="true" /> {e.board ? `${e.board} · ` : ''}
                  {e.ref} in the parts list
                </Link>
              </li>
            );
          }
          const focus = e.bbox ?? (e.at ? boxAround(e.at, 500) : undefined);
          if (e.type === 'board' && e.pdfPage) {
            return (
              <li key={i}>
                <Link to={links.board(e.pdfPage, { board: e.board ? boardKey(e.board) : undefined, focus })}>
                  <CircuitBoard size={14} aria-hidden="true" /> {e.board ?? 'Board'} on the circuit-board drawing
                </Link>
              </li>
            );
          }
          if (e.type === 'schematic' && e.pdfPage) {
            return (
              <li key={i}>
                <Link to={links.schematic(e.pdfPage, { focus })}>
                  <Workflow size={14} aria-hidden="true" /> The circuit on the schematic (pdf p.{e.pdfPage})
                </Link>
              </li>
            );
          }
          return null;
        })}
      </ul>
    </div>
  );
}

function Sources({ j }: { j: Journey }) {
  const list = j.sources ?? [];
  if (!list.length) return null;
  return (
    <Section level={2} title="Sources">
      <ul className={s.sources}>
        {list.map((src, i) => (
          <li key={i}>
            {src.kind === 'external' && src.url ? (
              <>
                <a href={src.url} target="_blank" rel="noreferrer noopener">
                  {src.title ?? src.url} ↗
                </a>
                {src.note ? `: ${src.note}` : ''}
              </>
            ) : (
              <span className={s.rows}>
                <FileText size={14} aria-hidden="true" /> {src.title ?? 'Yamaha DSP-A1 service manual'}
                <Chips of={{ ...src, kind: src.kind === 'external' ? 'external' : 'manual' }} max={6} />
              </span>
            )}
          </li>
        ))}
      </ul>
    </Section>
  );
}

