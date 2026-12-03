import { useState, type ReactNode } from 'react';
import { Check, DoorOpen, Pin, Wrench } from 'lucide-react';
import { Badge, Button, Callout, Explain, SourceChip } from '../../ui/index.ts';
import { pin, useCase } from '../../lib/case.ts';
import { cx } from '../../lib/utils.ts';
import { Derived, Flag, KeyLink, Lamp, ActionTag, Part } from './bits.tsx';
import {
  ACTION_FLAGS,
  KEY_FLAGS,
  KEY_GROUPS,
  actionColumn,
  codeColumn,
  isDash,
  lampsFor,
  parseStep,
  stepLabel,
  type KeyInfo,
  type RemoteState,
} from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './KeyPanel.module.css';

function Sub({ title, children, chip }: { title: string; children: ReactNode; chip?: ReactNode }) {
  return (
    <section className={s.sub}>
      <div className={s.subHead}>
        <h3 className="label">{title}</h3>
        {chip}
      </div>
      {children}
    </section>
  );
}

export function KeyPanel({ info }: { info: KeyInfo | null }) {
  const { data, model } = useRemote();
  if (!info) {
    const n = model.keys.length;
    return (
      <div className={s.panel}>
        <span className="label">Key explorer</span>
        <h2 className={s.idle}>Tap a key on the remote</h2>
        <Explain
          reading
          beginner={`The drawing shows all ${n} numbered keys. Tap one to see what it does with the lid open or closed, which built-in code it sends, whether it can copy a command from another remote, and which key lamps light.`}
          technician={`${n} numbered keys (1–60, 62, 64). Tables on PDF pp. 86–88 are indexed by key number: fixed code by SW 1 × SW 2, action by lid + SW 2 / SW 3, learn and macro eligibility, lighting by Z-point.`}
          source={{ kind: 'derived', basis: 'Key arrangement and tables on PDF pp. 86–88.', confidence: 'high', src: { pdfPage: 86 } }}
        />
        <ul className={s.tips}>
          <li>Use the switches above to set the lid and the sliders; every answer follows them.</li>
          <li>The amber dot on a key means the printed manual is inconsistent about it.</li>
          <li>Keys 59, 60, 62 and 64 (MACRO, LEARN, LIGHT, CLEAR) have no row in the action tables.</li>
        </ul>
        {data.keyArrangement?.annotations?.map((a, i) => (
          <p key={i} className={s.note}>{a.text} <SourceChip of={a} /></p>
        ))}
      </div>
    );
  }
  return <Selected info={info} />;
}

function Selected({ info }: { info: KeyInfo }) {
  const { data, state, update, href } = useRemote();
  const { def } = info;
  const group = KEY_GROUPS.find((g) => g.keys.includes(def.no));
  const covered = Boolean(def.underCover) && state.cover === 'closed';
  const caseFile = useCase();
  const pinKey = `remote:key-${def.no}`;
  const pinned = Boolean(caseFile?.pins.some((p) => p.key === pinKey));
  const flags = KEY_FLAGS[def.no] ?? [];
  const lamps = lampsFor(info, state, data);
  return (
    <div className={s.panel}>
      <header className={s.head}>
        <div className={s.headMain}>
          <span className="label">
            Key {def.no}
            {group ? ` · ${group.name}` : ''}
            {def.underCover ? ' · under the lid' : ''}
          </span>
          <h2 className={s.name}>{def.name}</h2>
          {def.legendOnRemote && def.legendOnRemote !== def.name && <p className={s.legend}>Printed on the remote as{' '}<span className="mono">{def.legendOnRemote}</span></p>}
        </div>
        <div className={s.headSide}>
          <SourceChip of={def} what={`key ${def.no}`} />
          {flags.map((f) => <Flag key={f} id={f} />)}
        </div>
      </header>

      <div className={s.actions} data-print="hide">
        <Button
          size="sm"
          variant="secondary"
          icon={pinned ? <Check /> : <Pin />}
          disabled={pinned}
          onClick={() => pin({ kind: 'other', key: pinKey, label: `Remote key ${def.no} · ${def.name}`, url: href({ tab: 'keys', key: def.no }) })}
        >
          {pinned ? 'In my case file' : 'Add to my case file'}
        </Button>
        {info.matrix && (
          <Button size="sm" variant="ghost" icon={<Wrench />} to={href({ tab: 'fix', symptom: 'some-keys', dead: [def.no], key: def.no })}>
            This key is dead
          </Button>
        )}
      </div>

      {info.inTables ? <PressNow info={info} covered={covered} /> : <SpecialKey info={info} />}

      {info.inTables && (
        <>
          <Sub title="In every mode" chip={info.action && <SourceChip of={info.action} what="key action table" />}>
            <ModeTable info={info} state={state} onPick={(p) => update(p)} />
            <LegendPeek />
          </Sub>
          <Sub title="Built-in code" chip={info.fixed && <SourceChip of={info.fixed} what="fixed code table" />}>
            <CodeGrid info={info} state={state} />
          </Sub>
          <Sub title="Learning and macros" chip={info.learn && <SourceChip of={info.learn} what="learning and macro table" />}>
            <LearnMacro info={info} />
          </Sub>
        </>
      )}

      <Sub title="Key lamps">
        <LampList lamps={lamps} info={info} state={state} />
      </Sub>

      <Sub title="In the circuit" chip={<SourceChip of={data.schematic?.keyMatrix} what="key matrix" />}>
        {info.matrix ? (
          <p className={s.p}>
            This key joins scan line <b className="mono">{info.matrix.scn.line}</b> (controller pin <span className="mono">{info.matrix.scn.pin}</span>) to sense
            line <b className="mono">{info.matrix.sen.line}</b> (pin <span className="mono">{info.matrix.sen.pin}</span>). Its contact is{' '}
            <Part r={`K${def.no}`}>K{def.no}</Part> on the schematic.{' '}
            <Derived page={85} basis="Key matrix traced on the schematic, PDF p.85." />
          </p>
        ) : (
          <p className={s.p}>
            No contact <span className="mono">K{def.no}</span> is drawn on the schematic. <Flag id="undrawn-k27" />
          </p>
        )}
      </Sub>

    </div>
  );
}

// ---------------------------------------------------------------- "what happens now"

function PressNow({ info, covered }: { info: KeyInfo; covered: boolean }) {
  const { model, state, update } = useRemote();
  const col = actionColumn(state);
  const code = info.action?.cells[col];
  const fx = ACTION_FLAGS[code ?? '-'];
  const legend = code ? model.legendAction.get(code) : undefined;
  const fixed = info.fixed?.codes[codeColumn(state)];
  const where = state.cover === 'open' ? `lid open, bank ${state.sw2}` : `lid closed, macro ${state.sw3.toLowerCase()}`;
  return (
    <div className={s.now} aria-live="polite">
      <div className={s.nowHead}>
        <span className="label">If you press it now</span>
        <Badge mono>{where}</Badge>
      </div>
      {covered ? (
        <Callout tone="info" title="Under the lid." actions={<Button size="sm" variant="secondary" icon={<DoorOpen />} onClick={() => update({ cover: 'open' })}>Open the lid</Button>}>
          This key cannot be pressed while the lid is closed, so nothing is sent.
        </Callout>
      ) : (
        <div className={s.nowBody}>
          <ActionTag code={code} active className={s.big} />
          <div className={s.nowText}>
            <p className={s.lead}>{legend?.plain ?? fx?.short ?? 'No entry'}</p>
            {fx && <Outcome info={info} sends={fx.sends} fixed={fixed} />}
            {legend && (
              <p className={s.small}>
                Printed meaning: “{legend.meaning}” <SourceChip of={legend} what="action legend" />
              </p>
            )}
            {code === '-' && !info.def.underCover && <p className={s.small}>The table prints a dash: no action in this position.</p>}
          </div>
        </div>
      )}
      {!covered && info.macro && (code === 'M' || code === 'MS') && <MacroSteps info={info} />}
    </div>
  );
}

function Outcome({ info, sends, fixed }: { info: KeyInfo; sends: string; fixed: string | undefined }) {
  const hasFixed = !isDash(fixed);
  if (sends === 'fixed')
    return hasFixed ? <p className={s.p}>Sends the built-in code <b className="mono">{fixed}</b>. <SourceChip of={info.fixed} what="fixed code" /></p> : <p className={s.p}>The code table prints no built-in code here.</p>;
  if (sends === 'fixedOrLearned')
    return (
      <p className={s.p}>
        If you have taught this slot a command, it sends that. Otherwise it sends the built-in code{' '}
        {hasFixed ? <b className="mono">{fixed}</b> : 'if one is printed (none is printed here, so nothing)'}. <Derived page={87} basis="Action legend B/BS on PDF p.87." />
      </p>
    );
  if (sends === 'learned')
    return (
      <p className={s.p}>
        Sends only a command you have taught it. <b>With nothing learned, the key does nothing</b>, so it looks dead. <Derived page={87} basis="Action legend G/GS: “in case of the non-learning, transmits no code”." />
      </p>
    );
  if (sends === 'macro') return null;
  if (sends === 'none') return <p className={s.p}>Nothing is sent to the amplifier.</p>;
  if (sends === 'source') return <FollowSource info={info} />;
  return null;
}

function FollowSource({ info }: { info: KeyInfo }) {
  const { data, model, state } = useRemote();
  const cols = (data.controlTransmission?.table?.columns ?? []).slice(2);
  const [source, setSource] = useState(cols.includes('CD') ? 'CD' : (cols[0] ?? ''));
  const row = data.controlTransmission?.table?.rows?.find((r) => r.key === info.def.no);
  const cell = row?.cells[source];
  const step = cell ? parseStep(cell) : null;
  const target = step ? model.byNo.get(step.key) : undefined;
  const tcode = target && step?.bank ? target.fixed?.codes[codeColumn({ sw1: state.sw1, sw2: step.bank })] : undefined;
  return (
    <div className={s.follow}>
      <p className={s.p}>
        With the lid closed, this ring key does whatever the <b>selected source</b> needs. Pick the source that is lit on the remote:
      </p>
      <label className={s.sel}>
        <span className="label">Source</span>
        <select value={source} onChange={(e) => setSource(e.target.value)}>
          {cols.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </label>
      <p className={s.p} aria-live="polite">
        {!cell ? 'No mapping is printed.' : isDash(cell) ? <>No command is mapped for <b className="mono">{source}</b>.</> : (
          <>
            For <b className="mono">{source}</b> it sends the command of key {step?.key} {target ? <>(<KeyLink no={step!.key}>{target.def.name}</KeyLink>)</> : null}
            {step?.bank ? <> in bank <b>{step.bank}</b></> : null}
            {tcode && !isDash(tcode) ? <>: built-in code <b className="mono">{tcode}</b></> : null}
            {' '}(or its learned command, if one is stored).
          </>
        )}{' '}
        {row && <SourceChip of={row} what="control transmission" />}
      </p>
    </div>
  );
}

function MacroSteps({ info }: { info: KeyInfo }) {
  const { model } = useRemote();
  const m = info.macro!;
  const used = m.steps.filter((x) => !isDash(x));
  return (
    <div className={s.macro}>
      <span className="label">Factory macro</span>
      <ol>
        {used.map((t, i) => (
          <li key={i}>{stepLabel(t, model)}</li>
        ))}
      </ol>
      {m.plain && <p className={s.small}>{m.plain} <SourceChip of={m} what="macro" /></p>}
    </div>
  );
}

// ---------------------------------------------------------------- tables

function ModeTable({ info, state, onPick }: { info: KeyInfo; state: RemoteState; onPick: (p: Partial<RemoteState>) => void }) {
  const cols: { id: string; head: string; set: Partial<RemoteState> }[] = [
    { id: 'OPEN/A', head: 'A', set: { cover: 'open', sw2: 'A' } },
    { id: 'OPEN/B', head: 'B', set: { cover: 'open', sw2: 'B' } },
    { id: 'OPEN/C', head: 'C', set: { cover: 'open', sw2: 'C' } },
    { id: 'CLOSE/OFF', head: 'Off', set: { cover: 'closed', sw3: 'OFF' } },
    { id: 'CLOSE/QUICK', head: 'Quick', set: { cover: 'closed', sw3: 'QUICK' } },
    { id: 'CLOSE/SLOW', head: 'Slow', set: { cover: 'closed', sw3: 'SLOW' } },
  ];
  const cur = actionColumn(state);
  return (
    <div className={s.tableBox}>
      <table className={s.modes}>
        <caption className={s.srOnly}>What key {info.def.name} does in each of the six modes</caption>
        <thead>
          <tr>
            <th scope="colgroup" colSpan={3}>Lid open: bank</th>
            <th scope="colgroup" colSpan={3}>Lid closed: macro</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            {cols.map((c) => {
              const v = info.action?.cells[c.id];
              const active = cur === c.id;
              return (
                <td key={c.id} className={cx(c.id === 'CLOSE/OFF' && s.split)}>
                  <button type="button" className={cx(s.cell, active && s.cellOn)} aria-pressed={active} onClick={() => onPick(c.set)} title={`Switch the remote to ${c.id.replace('/', ' ')}`}>
                    <span className={s.cellHead}>{c.head}</span>
                    <ActionTag code={v} active={active} />
                    <span className={s.cellShort}>{ACTION_FLAGS[v ?? '-']?.short ?? ''}</span>
                  </button>
                </td>
              );
            })}
          </tr>
        </tbody>
      </table>
    </div>
  );
}

function LegendPeek() {
  const { data } = useRemote();
  const legend = data.keyActions?.legend ?? [];
  if (!legend.length) return null;
  return (
    <details className={s.legend2}>
      <summary>What do the letters mean?</summary>
      <dl>
        {legend.map((l) => (
          <div key={l.code}>
            <dt><ActionTag code={l.code} /></dt>
            <dd>{l.plain ?? l.meaning} <SourceChip of={l} what="action legend" /></dd>
          </div>
        ))}
      </dl>
    </details>
  );
}

function CodeGrid({ info, state }: { info: KeyInfo; state: RemoteState }) {
  const { data } = useRemote();
  const cols = ['A', 'B', 'C'] as const;
  const rows = ['SET MENU', 'PARAMETER'] as const;
  const cur = codeColumn(state);
  const row = info.fixed;
  const printed = row ? Object.values(row.codes).find((c) => !isDash(c)) : undefined;
  const fam = printed ? data.fixedCodes?.codeFamilies?.find((f) => f.prefix && printed.startsWith(f.prefix)) : undefined;
  if (!row) return <p className={s.small}>The manual gives no fixed-code row for this key.</p>;
  return (
    <>
      <div className={s.tableBox}>
        <table className={s.codes}>
          <caption className={s.srOnly}>Built-in code by SW 1 and SW 2</caption>
          <thead>
            <tr>
              <th scope="col">SW 1 \ SW 2</th>
              {cols.map((c) => <th key={c} scope="col">{c}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r}>
                <th scope="row">{r === 'SET MENU' ? 'Set menu' : 'Parameter'}</th>
                {cols.map((c) => {
                  const id = `${r}/${c}`;
                  const v = row.codes[id];
                  return (
                    <td key={c} className={cx(s.code, cur === id && s.codeOn, isDash(v) && s.dash)}>
                      {isDash(v) ? 'none' : v}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className={s.small}>
        {data.fixedCodes?.codeFormat?.text ?? 'Three hexadecimal pairs per command.'} A dash in the printed table means no built-in code in that position: the key only sends something there if you have taught it.{' '}
        {fam && <>Prefix <span className="mono">{fam.prefix}</span>: {fam.text} <SourceChip of={fam} /></>}
      </p>
    </>
  );
}

function LearnMacro({ info }: { info: KeyInfo }) {
  const { data, model } = useRemote();
  const l = info.learn;
  const lg = data.learningMacro?.legend ?? [];
  const learnL = l ? lg.find((x) => x.group === 'LEARN' && x.code === l.learn) : undefined;
  const macroL = l ? lg.find((x) => x.group === 'MACRO' && x.code === l.macro) : undefined;
  if (!l) return <p className={s.small}>No learning / macro row is printed for this key.</p>;
  const fm = info.macro;
  return (
    <dl className={s.kv}>
      <dt>Can it learn?</dt>
      <dd>
        <Badge tone={l.learn === '×' ? 'neutral' : 'signal'} mono>{l.learn === '×' ? 'No' : l.learn === '○' ? 'Yes · 1 slot' : 'Yes · banks B, C'}</Badge>{' '}
        {learnL?.plain}
        {l.learn === '●' && <> <Flag id="learn-switch" /></>}
      </dd>
      <dt>Part of a macro?</dt>
      <dd>
        <Badge tone={l.macro === '○' ? 'signal' : 'neutral'} mono>{l.macro === '○' ? 'Yes' : 'No'}</Badge> {macroL?.plain}
        {fm && (
          <>
            {' '}
            Factory sequence: {fm.steps.filter((x) => !isDash(x)).map((t) => stepLabel(t, model)).join(' → ')}.
          </>
        )}
      </dd>
    </dl>
  );
}

// ---------------------------------------------------------------- lamps and special keys

function LampList({ lamps, info, state }: { lamps: ReturnType<typeof lampsFor>; info: KeyInfo; state: RemoteState }) {
  const { data } = useRemote();
  const row = state.cover === 'open' ? info.openLights : info.closedLights;
  const isLight = info.def.no === 62;
  return (
    <div className={s.lamps}>
      {lamps.lit.length > 0 || lamps.conditional.length > 0 ? (
        <div className={s.lampRow}>
          {lamps.lit.map((l) => <Lamp key={l} id={l} on />)}
          {lamps.conditional.map((l) => (
            <span key={l.led} className={s.cond} title={`Only if key ${l.cond} has a learned command`}>
              <Lamp id={l.led} /> <span className="mono">if {l.cond} learned</span>
            </span>
          ))}
        </div>
      ) : (
        <p className={s.small}>No lamps listed. {lamps.note}</p>
      )}
      {lamps.note && (lamps.lit.length > 0 || lamps.conditional.length > 0) && <p className={s.small}>{lamps.note}</p>}
      <p className={s.small}>
        {isLight ? (
          <>{data.allKeyLighting?.plain} <SourceChip of={data.allKeyLighting} what="all-key lighting" /></>
        ) : (
          <>
            {row ? <SourceChip of={row} what="lighting table" /> : null} The lit lamps are on the picture. Lamps drawn in a dashed ring light only if a command has been learned on the named key. How long they stay lit is not stated in the manual.
          </>
        )}
      </p>
    </div>
  );
}

function SpecialKey({ info }: { info: KeyInfo }) {
  const { data, state } = useRemote();
  const no = info.def.no;
  return (
    <div className={s.now}>
      <div className={s.nowHead}><span className="label">What the manual says</span></div>
      {no === 62 ? (
        <>
          <Explain
            reading
            text={data.allKeyLighting?.text}
            plain={data.allKeyLighting?.plain}
            source={data.allKeyLighting}
          />
          <p className={s.p}>
            With the lid {state.cover}: <b className="mono">{data.allKeyLighting?.table?.rows?.[0]?.cells[state.cover === 'open' ? 'OPEN' : 'CLOSE']}</b>.{' '}
            {data.allKeyLighting?.explain?.text} <SourceChip of={data.allKeyLighting?.explain} />
          </p>
        </>
      ) : (
        <>
          <p className={s.lead}>
            <b className="mono">{info.def.name}</b> is on the key drawing but has no row in the fixed-code, action or learning tables.
          </p>
          <p className={s.p}>
            The service pages show the LEARN and CLEAR buttons but give no button-by-button programming procedure, so this site does not invent one.{' '}
            <Derived page={87} basis="Key drawing p.86 and tables pp.86–87 list keys 1–58 only." />
          </p>
        </>
      )}
    </div>
  );
}

