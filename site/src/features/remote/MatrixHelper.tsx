import { useMemo } from 'react';
import { Callout, SourceChip } from '../../ui/index.ts';
import { cx } from '../../lib/utils.ts';
import { Derived, Flag, KeyLink, Part } from './bits.tsx';
import type { MatrixLine } from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './MatrixHelper.module.css';

const TEST_POINT: Record<string, string> = { SCN0: 'T1', SEN0: 'T2' };

interface Finding {
  tone: 'info' | 'warn';
  text: React.ReactNode;
}

/**
 * The 8 × 8 key matrix as a tap-to-mark grid. Mark the keys that fail; the helper says whether they share a
 * scan line or sense line (a shared wire, pad row or the controller) or are separate contacts.
 */
export function MatrixHelper() {
  const { data, model, dead, update } = useRemote();
  const km = data.schematic?.keyMatrix;
  const scn = km?.scanLines ?? [];
  const sen = km?.senseLines ?? [];
  const grid = useMemo(() => {
    const g: (number | null)[][] = scn.map(() => sen.map(() => null));
    for (const k of model.keys) {
      if (!k.matrix) continue;
      const i = scn.indexOf(k.matrix.scn);
      const j = sen.indexOf(k.matrix.sen);
      if (i >= 0 && j >= 0) g[i]![j] = k.def.no;
    }
    return g;
  }, [model, scn, sen]);
  const deadSet = useMemo(() => new Set(dead), [dead]);
  const toggle = (no: number) => update({ dead: deadSet.has(no) ? dead.filter((x) => x !== no) : [...dead, no].sort((a, b) => a - b) });
  const findings = useMemo(() => analyse(dead, scn, sen), [dead, scn, sen]);
  const undrawn = km?.positionsNotDrawn?.find((p) => p.key === 27);

  if (!km || scn.length === 0) return <p className={s.small}>The key-matrix data is missing from <span className="mono">data/manual/remote.json</span>.</p>;

  return (
    <div className={s.wrap}>
      <p className={s.p}>
        The keys are wired as a grid. Each key joins one <b>scan</b> wire (rows, driven by the controller) to one <b>sense</b> wire (columns, read by the controller). Tap every key that does not work.{' '}
        <SourceChip of={km} what="key matrix" />
      </p>
      <div className={s.box}>
        <table className={s.grid}>
          <caption className={s.srOnly}>Key matrix: scan lines down, sense lines across. Press a key number to mark it as failing.</caption>
          <thead>
            <tr>
              <th scope="col"><span className={s.srOnly}>Scan line</span></th>
              {sen.map((l) => (
                <th key={l.line} scope="col" title={l.switchContact ? `also reads ${l.switchContact}` : undefined}>
                  <span className="mono">{l.line}</span>
                  <small>pin {l.pin}</small>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {scn.map((r, i) => (
              <tr key={r.line}>
                <th scope="row">
                  <span className="mono">{r.line}</span>
                  <small>pin {r.pin}</small>
                </th>
                {sen.map((c, j) => {
                  const no = grid[i]![j];
                  if (no == null) {
                    const is27 = r.line === 'SCN3' && c.line === 'SEN2' && undrawn;
                    return (
                      <td key={c.line}>
                        <span className={cx(s.empty, is27 && s.is27)} title={is27 ? 'Key 27 ON SCREEN should be here but is not drawn on the schematic' : 'No key drawn here'}>
                          {is27 ? '27?' : '·'}
                        </span>
                      </td>
                    );
                  }
                  const k = model.byNo.get(no)!;
                  const on = deadSet.has(no);
                  return (
                    <td key={c.line}>
                      <button type="button" className={cx(s.cell, on && s.on)} aria-pressed={on} onClick={() => toggle(no)} aria-label={`Key ${no}, ${k.def.name}, ${on ? 'marked as failing' : 'working'}`} title={`${k.def.name} (K${no})`}>
                        {no}
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className={s.foot}>
        <span className={s.small}>
          {sen.filter((l) => l.switchContact).length > 0 && <>The sense lines also read the slide switches (hover a column heading). </>}
          {undrawn && <>The empty <span className="mono">27?</span> position is where key 27 ON SCREEN would be. <Flag id="undrawn-k27" /></>}
        </span>
        {dead.length > 0 && (
          <button type="button" className={s.clear} onClick={() => update({ dead: null })}>
            Clear {dead.length} mark{dead.length === 1 ? '' : 's'}
          </button>
        )}
      </div>

      <div className={s.result} aria-live="polite">
        <h4 className="label">What the pattern suggests</h4>
        {findings.map((f, i) => (
          <Callout key={i} tone={f.tone}>{f.text}</Callout>
        ))}
      </div>
    </div>
  );

  function analyse(deadKeys: number[], scanL: MatrixLine[], senseL: MatrixLine[]): Finding[] {
    const out: Finding[] = [];
    const d = new Set(deadKeys);
    if (d.size === 0) {
      return [{ tone: 'info', text: 'Mark the failing keys above to see whether they share a wire. If you are not sure which, press every key once with the lid open, bank A.' }];
    }
    const nameOf = (n: number) => model.byNo.get(n)?.def.name ?? `key ${n}`;
    const keys = [...d].sort((a, b) => a - b);
    if (d.size === 1) {
      const k = keys[0]!;
      const info = model.byNo.get(k);
      out.push({
        tone: 'info',
        text: (
          <>
            Only <KeyLink no={k}>{nameOf(k)} (key {k})</KeyLink> fails. Everything else on {info?.matrix?.scn.line} and {info?.matrix?.sen.line} works, so the wires are fine: suspect that one contact <Part r={`K${k}`} /> (worn pad, dirt, or a broken track to it).{' '}
            <Derived page={85} basis="A single working neighbour on both of its lines clears the shared wires; the key is the only part unique to it." />
          </>
        ),
      });
      return out;
    }
    const lineHit = (lines: MatrixLine[], kind: 'scan' | 'sense') => {
      for (const l of lines) {
        const inLine = l.keys.filter((x) => d.has(x));
        if (inLine.length === 0) continue;
        const all = inLine.length === l.keys.length;
        const tp = TEST_POINT[l.line];
        if (all && l.keys.length >= 2) {
          out.push({
            tone: 'warn',
            text: (
              <>
                <b>Every key on {l.line} fails</b> ({l.keys.length} keys). They share the {kind} wire <span className="mono">{l.line}</span> (controller pin <span className="mono">{l.pin}</span>
                {tp && <>, test point <Part r={tp} /></>}), so suspect that wire, its joint at the controller, or the controller pin, not eight separate contacts.
                {l.switchContact && <> This wire also reads <span className="mono">{l.switchContact}</span>, so that slider position will not be detected either.</>}{' '}
                <Derived page={85} basis="Matrix traced on the schematic: every key on this line shares one wire to IC1." />
              </>
            ),
          });
        } else if (inLine.length >= 2) {
          out.push({
            tone: 'info',
            text: (
              <>
                {inLine.length} failing keys share {l.line} ({inLine.map((n) => `K${n}`).join(', ')}), but the other {l.keys.length - inLine.length} on that line work, so the wire itself is probably fine. Check those contacts one by one.
              </>
            ),
          });
        }
      }
    };
    lineHit(scanL, 'scan');
    lineHit(senseL, 'sense');
    if (d.size > 24) {
      out.unshift({ tone: 'warn', text: <>More than half the keys fail. Look at the shared fault first: battery, supply, reset and clock. See <b>“The remote does nothing at all”</b>.</> });
    }
    if (out.length === 0) {
      out.push({
        tone: 'info',
        text: (
          <>
            The failing keys ({keys.map((n) => `K${n}`).join(', ')}) do not make up a whole scan or sense line, so they are most likely separate worn or dirty contacts. Keys used most often wear first. <Derived page={85} basis="No shared wire explains them." confidence="medium" />
          </>
        ),
      });
    }
    return out;
  }
}
