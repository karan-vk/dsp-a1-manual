import { useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { Badge, Callout, Explain, Section, SourceChip } from '../../ui/index.ts';
import { ActionTag, Derived, Flag, KeyLink, Lamp, Part } from './bits.tsx';
import { isDash, parseStep, stepLabel, codeColumn } from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './ConceptsTab.module.css';

/** 28,29,30,31,40 -> "28–31, 40" */
function ranges(nums: number[]): string {
  const a = [...nums].sort((x, y) => x - y);
  const out: string[] = [];
  for (let i = 0; i < a.length; ) {
    let j = i;
    while (j + 1 < a.length && a[j + 1] === a[j]! + 1) j++;
    out.push(j > i ? `${a[i]}–${a[j]}` : `${a[i]}`);
    i = j + 1;
  }
  return out.join(', ');
}

const Block = ({ children }: { children: ReactNode }) => <div className={s.block}>{children}</div>;

export function ConceptsTab() {
  return (
    <div className={s.root}>
      <Overview />
      <Sliders />
      <Modes />
      <Learning />
      <Macros />
      <Lamps />
      <Disagreements />
    </div>
  );
}

// ---------------------------------------------------------------- 1

function Overview() {
  const { data } = useRemote();
  const m = data.model;
  return (
    <Section title="The remote in one minute" id="overview">
      <div className={s.two}>
        <Block>
          <Explain beginner={data.overview?.beginner} technician={data.overview?.technician} text={data.overview?.text} source={data.overview} />
          <ul className={s.jobs}>
            <li><b>Send.</b> A press makes the controller flash an infrared lamp in a pattern the amplifier understands. <Part r="D1" /></li>
            <li><b>Learn.</b> A separate light sensor watches another remote so this one can copy a command. <Part r="D2" /></li>
            <li><b>Light.</b> Small lamps behind the keys show what is selected, and a visible indicator blinks when it sends. <Part r="D3" /></li>
          </ul>
          <p className={s.small}>The visible TRANSMIT lamp and the invisible infrared lamp are separate circuits: one working does not prove the other. <Derived page={85} basis="D3 is driven by IC1 PA0 through R3; D1 by RMOUT through R4 and Q1 (schematic p.85, T21 notes)." /></p>
        </Block>
        <Block>
          <h3 className="label">Identity</h3>
          <dl className={s.kv}>
            <dt>Handset type</dt>
            <dd><b className="mono">{m?.type ?? 'n/a'}</b> <SourceChip src={m?.typeSrc} what="accessories list" /></dd>
            <dt>Assembly part no.</dt>
            <dd><b className="mono">{m?.partNo ?? 'n/a'}</b> <Link className={s.link} to={`/parts?q=${m?.partNo ?? ''}`}>find in parts</Link> <SourceChip src={m?.src} what="remote assembly" /></dd>
            <dt>Maker’s code</dt>
            <dd><span className="mono">{m?.makerCode ?? 'n/a'}</span> {m?.makerCodeNote && <SourceChip of={m.makerCodeNote} />}</dd>
            <dt>Batteries</dt>
            <dd>{m?.batteries?.text ?? 'n/a'}, <span className="mono">{m?.batteries?.type}</span> <SourceChip src={m?.batteries?.src} what="battery" /></dd>
            <dt>Controller</dt>
            <dd><span className="mono">{data.schematic?.ics?.find((i) => i.ref === 'IC1')?.type}</span> <SourceChip src={{ pdfPage: 85 }} what="IC1" /></dd>
          </dl>
        </Block>
      </div>
    </Section>
  );
}

// ---------------------------------------------------------------- 2

function Sliders() {
  const { data } = useRemote();
  const sw = data.keyArrangement?.switches ?? [];
  const wiring = data.schematic?.switchWiring ?? [];
  return (
    <Section title="The lid and the three sliders" id="sliders" description="Four switches decide what a key press sends. They are the “modes” of this remote.">
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr>
              <th scope="col">Switch</th>
              <th scope="col">Positions</th>
              <th scope="col">What it does</th>
              <th scope="col">Controller reads it on</th>
            </tr>
          </thead>
          <tbody>
            {sw.map((x) => {
              const w = wiring.find((y) => y.ref.replace(' ', '') === x.name.replace(' ', ''));
              return (
                <tr key={x.name}>
                  <th scope="row" className="mono">{x.name}</th>
                  <td className="mono">{x.positions?.join(' · ')}</td>
                  <td>{x.plain} <SourceChip of={x} what={x.name} /></td>
                  <td className="mono">
                    {w?.contacts
                      ? Object.entries(w.contacts).map(([k, v]) => `${k} → ${v}`).join('; ')
                      : 'n/a'}{' '}
                    {w && <SourceChip of={w} what={`${x.name} wiring`} />}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className={s.rules}>
        <Block>
          <h3 className="label">Lid open</h3>
          <p className={s.p}>The <b>bank</b> slider (<span className="mono">SW 2</span> A / B / C) decides. Bank A sends the amplifier’s built-in commands; B and C are the two banks that can hold commands you taught it (most keys under the lid). The set-menu / parameter slider (<span className="mono">SW 1</span>) picks the code family the four ring keys send.</p>
          <Link className={s.link} to="?tab=keys&cover=open">Try it on the keys →</Link>
        </Block>
        <Block>
          <h3 className="label">Lid closed</h3>
          <p className={s.p}>The <b>macro</b> slider (<span className="mono">SW 3</span>) decides. <b>Off</b> = every key sends its single command. <b>Quick</b> or <b>Slow</b> = the source keys and the power keys send a whole sequence (see below). The ring keys follow the selected source.</p>
          <Link className={s.link} to="?tab=keys&cover=closed">Try it on the keys →</Link>
        </Block>
      </div>
      <p className={s.small}>
        Column headings come from the key-action table: lid open × SW 2 (A, B, C), lid closed × SW 3 (OFF, QUICK, SLOW); SW 1 is “don’t care” there. <SourceChip of={data.keyActions} what="key action table" />
      </p>
    </Section>
  );
}

// ---------------------------------------------------------------- 3

function Modes() {
  const { data, model, state } = useRemote();
  const t = data.controlTransmission?.table;
  const cols = (t?.columns ?? []).slice(2);
  const [source, setSource] = useState(cols.includes('CD') ? 'CD' : (cols[0] ?? ''));
  return (
    <Section
      title="Source modes: what the ring keys follow"
      id="modes"
      description="With the lid shut, press a source key (TAPE, CD, TUNER …) and the four OPERATION CONTROL keys on the ring change meaning to suit that source."
      actions={<SourceChip of={data.controlTransmission} what="control transmission" />}
    >
      {!t ? (
        <p className={s.small}>No control-transmission table in the data.</p>
      ) : (
        <>
          <Explain beginner={data.controlTransmission?.plain} text={data.controlTransmission?.text} source={data.controlTransmission?.explain} />
          <label className={s.sel}>
            <span className="label">Selected source</span>
            <select value={source} onChange={(e) => setSource(e.target.value)}>
              {cols.map((c) => <option key={c}>{c}</option>)}
            </select>
          </label>
          <div className={s.tableBox}>
            <table className={s.table}>
              <caption className={s.srOnly}>Command each ring key sends for the selected source</caption>
              <thead>
                <tr>
                  <th scope="col">Ring key</th>
                  <th scope="col">Sends the command of</th>
                  <th scope="col">Built-in code</th>
                </tr>
              </thead>
              <tbody>
                {t.rows?.map((r) => {
                  const cell = r.cells[source];
                  const st = cell ? parseStep(cell) : null;
                  const target = st ? model.byNo.get(st.key) : undefined;
                  const code = target && st?.bank ? target.fixed?.codes[codeColumn({ sw1: state.sw1, sw2: st.bank })] : undefined;
                  return (
                    <tr key={r.key}>
                      <th scope="row"><KeyLink no={r.key}>{r.name}</KeyLink></th>
                      <td>{isDash(cell) ? <span className={s.dim}>nothing for this source</span> : <>{stepLabel(cell!, model)} <span className="mono">({cell})</span></>}</td>
                      <td className="mono">{isDash(code) ? 'none' : code} <SourceChip of={r} /></td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {data.controlTransmission?.legend?.map((l, i) => (
            <p key={i} className={s.small}><span className="mono">{l.text}</span>: {l.plain} <SourceChip of={l} /></p>
          ))}
          <p className={s.small}>Code column follows the SW 1 setting on the key explorer ({state.sw1.toLowerCase()}). A learned command replaces the built-in one where the key can learn.</p>
        </>
      )}
    </Section>
  );
}

// ---------------------------------------------------------------- 4

function Learning() {
  const { data, model } = useRemote();
  const rows = data.learningMacro?.rows ?? [];
  const one = rows.filter((r) => r.learn === '○').map((r) => r.key);
  const two = rows.filter((r) => r.learn === '●').map((r) => r.key);
  const none = rows.filter((r) => r.learn === '×').map((r) => r.key);
  const legend = data.learningMacro?.legend ?? [];
  const L = (c: string) => legend.find((l) => l.group === 'LEARN' && l.code === c);
  return (
    <Section title="Learning a command from another remote" id="learning" actions={<SourceChip of={data.learningMacro} what="learning table" />}>
      <div className={s.two}>
        <Block>
          <Explain
            reading
            beginner="Learning means pointing another remote at this one and teaching it a command, like copying a phone number. The copy is stored on the remote and sent back out when you press the key. A button that has not been taught anything sends nothing, so some keys look dead until they are taught."
            technician="D2 senses incoming IR, C9 couples it to IC1 RMIN; IC1 stores the pulse train. TV POWER and VCR POWER have one slot each. Keys 28–58 have two slots (SW 2 = B and C); bank A always uses the factory code. VDDR is held up through D6/C2 so memory survives a battery swap."
            source={{ kind: 'derived', src: { pdfPage: 87 }, basis: 'Learning legend p.87 and receiver/hold-up circuit p.85.', confidence: 'high' }}
          />
          <ul className={s.cats}>
            <li>
              <Badge tone="signal" mono>○ one slot</Badge> keys {ranges(one)}: {one.map((n) => model.byNo.get(n)?.def.name).join(', ')}. {L('○')?.plain} <SourceChip of={L('○')} />
            </li>
            <li>
              <Badge tone="signal" mono>● banks B and C</Badge> keys {ranges(two)}. {L('●')?.plain} <Flag id="learn-switch" /> <SourceChip of={L('●')} />
            </li>
            <li>
              <Badge mono>× never</Badge> keys {ranges(none)}. {L('×')?.plain} <SourceChip of={L('×')} />
            </li>
          </ul>
        </Block>
        <Block>
          <h3 className="label">What happens to an empty slot</h3>
          <ul className={s.cats}>
            <li><ActionTag code="B" /> <b>learned or built-in</b>: with nothing taught, the built-in command is sent.</li>
            <li><ActionTag code="G" /> <b>learned only</b>: with nothing taught, <b>nothing is sent</b>: TV POWER and VCR POWER work this way.</li>
            <li><ActionTag code="A" /> <b>built-in only</b>: never learns.</li>
          </ul>
          <p className={s.small}>Letters from the key-action legend. <SourceChip of={data.keyActions?.legend?.find((l) => l.code === 'G')} what="action legend" /></p>
          <Callout tone="info" title="Not in the service manual.">
            The service pages show the LEARN and CLEAR keys but give no button-by-button teaching procedure, no memory type, and no backup time. This site does not invent them.{' '}
            <Derived page={87} basis="Learning legend and key drawing; the schematic draws no separate memory chip." />
          </Callout>
        </Block>
      </div>
    </Section>
  );
}

// ---------------------------------------------------------------- 5

function Macros() {
  const { data, model } = useRemote();
  const rows = data.macroTransmission?.table?.rows ?? [];
  return (
    <Section
      title="Macros: several commands from one press"
      id="macros"
      actions={<SourceChip of={data.macroTransmission} what="macro transmission" />}
    >
      <Explain
        reading
        beginner="A macro sends a short list of commands one after another when you press a single key, for example CD: switch the amplifier on, choose CD, then press play. Close the lid and move the macro slider (SW 3) to Quick or Slow to use them."
        technician="Closed lid, SW 3 = QUICK or SLOW, keys 1–11, 13, 14 only. Up to seven ordered steps, each a fixed or learned code. QUICK and SLOW share the printed sequences; the service pages give no step interval."
        text={data.macroTransmission?.text}
        source={data.macroTransmission?.explain}
      />
      <div className={s.tableBox}>
        <table className={s.table}>
          <caption className={s.srOnly}>Factory macro sequences</caption>
          <thead>
            <tr>
              <th scope="col">Key</th>
              <th scope="col">Steps, in order</th>
              <th scope="col">In plain words</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.key}>
                <th scope="row"><KeyLink no={r.key}>{r.name}</KeyLink></th>
                <td>
                  <ol className={s.steps}>
                    {r.steps.filter((x) => !isDash(x)).map((t, i) => <li key={i} className="mono" title={stepLabel(t, model)}>{t}</li>)}
                  </ol>
                </td>
                <td>{r.plain} <SourceChip of={r} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data.macroTransmission?.legend?.map((l, i) => (
        <p key={i} className={s.small}><span className="mono">{l.text}</span>: {l.plain} <SourceChip of={l} /></p>
      ))}
      <p className={s.small}>Steps that need TV POWER (key 15) or VCR POWER (key 16) send nothing until those keys have been taught a command.</p>
    </Section>
  );
}

// ---------------------------------------------------------------- 6

function Lamps() {
  const { data, model } = useRemote();
  return (
    <Section title="Key lamps" id="lamps" actions={<SourceChip of={data.lightingPoint} what="lighting tables" />}>
      <div className={s.two}>
        <Block>
          <Explain
            reading
            beginner="Small lamps behind the keys show what is selected. With the lid open, the bank slider decides which group lights. With the lid closed, the ring and the source keys light to match the selected source. Pressing the LIGHT key on the side lights them all; press it again to switch them off."
            technician="Z1–Z16 key lamps (IC3/IC4 74HC164 via shared Q2, PA6), Z17–Z19 zone lamps (PA1–PA3 direct). LIGHT (key 62): open = Z1–Z19, closed = Z1–Z16. Lamps printed K××-Y light only if that key has a learned code."
            text={data.lightingPoint?.summary?.text}
            source={data.lightingPoint?.summary}
          />
          <p className={s.small}>{data.allKeyLighting?.explain?.text} <SourceChip of={data.allKeyLighting?.explain} /></p>
        </Block>
        <Block>
          <h3 className="label">Lamp points</h3>
          <div className={s.lampWrap}>
            {model.lamps.map((l) => (
              <span key={l.id} className={s.lampItem}>
                <Lamp id={l.id} />
                {l.uncertain && <Flag id="z10-z11-drawing" />}
              </span>
            ))}
          </div>
          <p className={s.small}>Z17, Z18 and Z19 are the TAPE, CD and TUNER zone lamps. <SourceChip src={{ pdfPage: 85 }} what="zone lamps" /> Z11 is not located on the key drawing.</p>
        </Block>
      </div>
    </Section>
  );
}

// ---------------------------------------------------------------- 7

const TITLES: Record<string, { title: string; keys?: number[] }> = {
  'undrawn-k27': { title: 'Key 27 ON SCREEN has no contact on the schematic', keys: [27] },
  'z10-z11-drawing': { title: 'Lamp Z11 is missing from the key drawing', keys: [10, 11] },
  'fixed-key-28': { title: 'Key 28 PLAY: the two printed codes look inconsistent', keys: [28] },
  'learn-switch': { title: 'The learning legend names the wrong slider' },
  'action-41-42': { title: 'Keys 41 and 42: the action letters may be swapped', keys: [41, 42] },
  'lighting-cd': { title: 'CD lamp is printed as Z1 with the lid closed', keys: [2] },
};

function Disagreements() {
  const { data } = useRemote();
  const list = data.discrepancies ?? [];
  return (
    <Section
      title="Where the manual disagrees with itself"
      id="discrepancies"
      description="Six places where two printed pages do not match. The site keeps the printed value everywhere and marks it with “check”. Verify on the real remote before relying on these."
    >
      <ol className={s.disc}>
        {list.map((d) => {
          const t = TITLES[d.id];
          return (
            <li key={d.id} id={`disc-${d.id}`}>
              <div className={s.discHead}>
                <strong>{t?.title ?? d.id}</strong>
                <SourceChip of={d} what="source discrepancy" />
              </div>
              <p className={s.p}>{d.text}</p>
              {t?.keys && <p className={s.small}>Open in the explorer: {t.keys.map((k, i) => <span key={k}>{i > 0 && ', '}<KeyLink no={k} /></span>)}</p>}
            </li>
          );
        })}
      </ol>
      <h3 className="label">Other limits of the manual</h3>
      <ul className={s.cats}>
        <li>The RESET drawing in the battery compartment is shown, but how it connects and whether it erases learned commands is not stated. <SourceChip src={data.schematic?.figures?.[0]?.src} what="reset drawing" /></li>
        <li>The circuit identifies IC2 only as “2.1 V” and gives no memory type or backup duration for IC1. <SourceChip src={{ pdfPage: 85 }} what="IC2" /></li>
        <li>No key-lamp timeout is given. <SourceChip of={data.allKeyLighting?.explain} /></li>
        <li>The Markets column is blank for the remote and its mechanical parts. <SourceChip of={data.partsTable} what="parts table" /></li>
      </ul>
    </Section>
  );
}
