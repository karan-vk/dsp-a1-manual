import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Callout, FLDisplay, Segmented, SourceChip, Tabs } from '../../ui/index.ts';
import { adVolts, bitsToHex, hexToBits, judgeAd, placeInLine } from './model.ts';
import type { Ad9Field, Ad9Page, DiagData, StatusBit } from './types.ts';
import s from './Diag.module.css';

export function Decoders({ diag }: { diag: DiagData }) {
  return (
    <Tabs
      label="Decoders"
      tabs={[
        { id: 'ad', label: 'AD DATA (menu 9)', content: <AdDecoder diag={diag} /> },
        { id: 'status', label: 'STATUS bits (menus 3 and 10)', content: <StatusDecoder diag={diag} /> },
      ]}
    />
  );
}

// ======================= AD DATA =======================

type Verdict = { tone: 'ok' | 'warn' | 'danger'; head: string; body: string };

const parseNum = (v: string): number | null => {
  const t = v.trim();
  if (!/^\d{1,3}$/.test(t)) return null;
  const n = Number(t);
  return n >= 0 && n <= 100 ? n : null;
};
const volts = adVolts;

function AdDecoder({ diag }: { diag: DiagData }) {
  const m9 = diag.menus?.find((m) => m.no === 9);
  const pages = (m9?.pages as Ad9Page[] | undefined)?.filter((p): p is Ad9Page => typeof p === 'object') ?? [];
  const fields = pages.flatMap((p) => (p.fields ?? []).map((f) => ({ ...f, page: p.page })));
  const f = (name: string): Ad9Field | undefined => fields.find((x) => x.name === name);
  const rec = m9?.standardValues?.recOut;
  const key = m9?.standardValues?.key;
  const tol = parseTol(rec?.tolerance) ?? parseTol(key?.tolerance) ?? 4;

  const [vals, setVals] = useState<Record<string, string>>({ REC: '', KEY: '', THM: '', PRD: '', PRV: '' });
  const [recPos, setRecPos] = useState('');
  const [keyPos, setKeyPos] = useState('');
  const set = (k: string, v: string) => setVals((p) => ({ ...p, [k]: v }));

  const verdicts: { name: string; verdict: Verdict | null; pin?: number; message?: string; extra?: string }[] = [];
  const rangeVerdict = (name: 'THM' | 'PRD' | 'PRV'): Verdict | null => {
    const n = parseNum(vals[name] ?? '');
    return n == null ? null : judgeAd(name, n, f(name));
  };
  for (const n of ['THM', 'PRD', 'PRV'] as const) {
    const fld = f(n);
    verdicts.push({ name: n, verdict: rangeVerdict(n), pin: fld?.cpuPin, message: n === 'THM' ? 'TMP PRT' : n === 'PRD' ? 'DC PRT' : 'PS PRT' });
  }

  const recN = parseNum(vals.REC ?? '');
  const recMatches = recN == null ? [] : (rec?.rows ?? []).filter((r) => r.percent != null && Math.abs(r.percent - recN) <= tol);
  const keyN = parseNum(vals.KEY ?? '');
  const keyMatches = keyN == null ? [] : (key?.rows ?? []).filter((r) => r.percent != null && Math.abs(r.percent - keyN) <= tol);
  const recChosen = rec?.rows?.find((r) => r.recOut === recPos);
  const keyChosen = key?.rows?.find((r) => r.key === keyPos);

  const line1 = (page: number) => pages.find((p) => p.page === page)?.flLine1 ?? '';
  const preview = (page: number): string[] => {
    let l2 = ''.padEnd(16, ' ');
    for (const fld of pages.find((p) => p.page === page)?.fields ?? []) {
      const v = vals[fld.name];
      if (v && parseNum(v) != null) l2 = placeInLine(l2, fld.valueCols, String(parseNum(v)));
    }
    return [line1(page).padEnd(16, ' '), l2];
  };

  if (!m9 || !pages.length) return <p className={s.dim}>Menu 9 data is not available yet.</p>;

  const anyVals = Object.values(vals).some((v) => v.trim());
  const input = (name: string, label: string, hint: string) => (
    <label className={s.numField}>
      <span className="label">{label}</span>
      <input
        inputMode="numeric"
        autoComplete="off"
        maxLength={3}
        value={vals[name] ?? ''}
        onChange={(e) => set(name, e.target.value.replace(/[^\d]/g, ''))}
        aria-describedby={`ad-hint-${name}`}
        placeholder="000"
      />
      <span id={`ad-hint-${name}`} className={s.dim}>{hint}</span>
    </label>
  );
  return (
    <div className={s.decoder}>
      <p className={s.lead}>
        Type the numbers menu 9 shows on the front display (0–100, a percentage of 5 V). Leave a box empty if you did not read it.
        <SourceChip src={m9.src} what="AD DATA CHK" />
      </p>
      <div className={s.decoderGrid}>
        <div className={s.inputs}>
          <div className={s.inputsRow}>
            {input('REC', 'REC', 'page 1')}
            {input('KEY', 'KEY', 'page 1')}
            {input('THM', 'THM', 'page 1')}
            {input('PRD', 'PRD', 'page 2')}
            {input('PRV', 'PRV', 'page 2')}
          </div>
          <div className={s.inputsRow}>
            <label className={s.selField}>
              <span className="label">REC OUT knob was set to (optional)</span>
              <select value={recPos} onChange={(e) => setRecPos(e.target.value)}>
                <option value="">I don’t know</option>
                {(rec?.rows ?? []).map((r) => <option key={r.recOut} value={r.recOut}>{r.recOut}</option>)}
              </select>
            </label>
            <label className={s.selField}>
              <span className="label">Key held while reading (optional)</span>
              <select value={keyPos} onChange={(e) => setKeyPos(e.target.value)}>
                <option value="">I don’t know</option>
                {(key?.rows ?? []).map((r) => <option key={r.key} value={r.key} disabled={r.percent == null}>{r.key === 'KEY OFF state' ? 'No key pressed' : r.key}{r.percent == null ? ' (no value printed)' : ''}</option>)}
              </select>
            </label>
          </div>
        </div>
        <div className={s.previews}>
          {[1, 2].map((p) => (
            <div key={p}>
              <span className="label">Page {p} as the display would show it</span>
              <FLDisplay lines={preview(p)} />
            </div>
          ))}
        </div>
      </div>

      {anyVals ? (
        <ul className={s.verdicts} aria-live="polite">
          {recN != null && (
            <li className={cx(s.verdict, recChosen ? (Math.abs((recChosen.percent ?? 0) - recN) <= tol ? s.vOk : s.vBad) : recMatches.length ? s.vOk : s.vWarn)}>
              <strong>REC {recN} <span className={s.dim}>({volts(recN)})</span></strong>
              {recChosen ? (
                Math.abs((recChosen.percent ?? 0) - recN) <= tol
                  ? <p>Matches {recChosen.recOut} (table value {recChosen.standardValue}, within ±{tol}).</p>
                  : <p>Table value for {recChosen.recOut} is {recChosen.standardValue}; {recN} is more than ±{tol} away. The manual says the REC reading fails to operate properly when it is that far off: check the divider resistors and solder joints of the REC OUT selector network.</p>
              ) : recMatches.length ? (
                <p>Within ±{tol} of: {recMatches.map((r) => `${r.recOut} (${r.standardValue})`).join(', ')}. Set the knob there to confirm.</p>
              ) : (
                <p>Not within ±{tol} of any REC OUT value in the table. Positions: {(rec?.rows ?? []).map((r) => `${r.recOut} ${r.standardValue}`).join(' · ')}.</p>
              )}
              <p className={s.dim}>Reading is the REC OUT selector’s resistor network on CPU pin {f('REC')?.cpuPin ?? 33}. <SourceChip of={rec} /></p>
            </li>
          )}
          {keyN != null && (
            <li className={cx(s.verdict, keyChosen ? (Math.abs((keyChosen.percent ?? 0) - keyN) <= tol ? s.vOk : s.vBad) : keyMatches.length ? s.vOk : s.vWarn)}>
              <strong>KEY {keyN} <span className={s.dim}>({volts(keyN)})</span></strong>
              {keyChosen ? (
                Math.abs((keyChosen.percent ?? 0) - keyN) <= tol
                  ? <p>Matches {keyChosen.key === 'KEY OFF state' ? 'no key pressed' : keyChosen.key} (table value {keyChosen.standardValue}, within ±{tol}).</p>
                  : <p>Table value for {keyChosen.key === 'KEY OFF state' ? 'no key pressed' : keyChosen.key} is {keyChosen.standardValue}; {keyN} is more than ±{tol} away. Look at the key divider resistors and solder.</p>
              ) : keyMatches.length ? (
                <p>Within ±{tol} of: {keyMatches.map((r) => `${r.key === 'KEY OFF state' ? 'no key pressed' : r.key} (${r.standardValue})`).join(', ')}.{keyMatches.length > 1 ? ' Several keys give similar readings; hold one key and read again.' : ''}</p>
              ) : (
                <p>Not within ±{tol} of any key in the table. Note the table gives no value for the 10, 20 or 40 steps or for SET MENU +.</p>
              )}
              <p className={s.dim}>100 means no key pressed. <SourceChip of={key} /></p>
            </li>
          )}
          {verdicts.filter((v) => v.verdict).map((v) => (
            <li key={v.name} className={cx(s.verdict, v.verdict?.tone === 'ok' ? s.vOk : v.verdict?.tone === 'warn' ? s.vWarn : s.vBad)}>
              <strong>{v.name} {v.verdict?.head}</strong>
              <p>{v.verdict?.body}</p>
              <p className={s.dim}>
                {v.name} is the main CPU’s pin {v.pin}. <SourceChip of={f(v.name)} />{' '}
                {v.verdict?.tone !== 'ok' && v.message && <Link to={links.protection(v.message)}>See the {v.message} card →</Link>}{' '}
                {v.pin && <Link to={links.ic('function-ic1', v.pin)}>Pin {v.pin} →</Link>}
              </p>
            </li>
          ))}
        </ul>
      ) : (
        <p className={s.dim}>Enter at least one reading to see what it means. Normal values: THM {f('THM')?.normal ?? '6 ~ 40'}, PRD {f('PRD')?.normal ?? '1 ~ 13'}, PRV {f('PRV')?.normal ?? '3 ~ 20'}.</p>
      )}
      <p className={s.dim}>Percent to volts uses the manual’s “5 V as 100%” scale (each point = 0.05 V). A fault in the measuring circuit gives the same numbers as a fault in the thing it measures, so confirm with a meter.</p>
    </div>
  );
}

const parseTol = (t?: string) => {
  const m = /(\d+)/.exec(t ?? '');
  return m ? Number(m[1]) : null;
};

// ======================= STATUS =======================

interface Choice {
  id: string;
  label: string;
  status?: number;
  byte?: number;
  kind: 'bits' | 'menu3' | 'raw';
}
const CHOICES: Choice[] = [
  { id: '1-1', label: 'STATUS (1) · 1st byte', status: 1, byte: 1, kind: 'bits' },
  { id: '1-2', label: 'STATUS (1) · 2nd byte', status: 1, byte: 2, kind: 'bits' },
  { id: '8-2', label: 'STATUS (8) · 2nd byte', status: 8, byte: 2, kind: 'bits' },
  { id: '8-3', label: 'STATUS (8) · 3rd byte', status: 8, byte: 3, kind: 'bits' },
  { id: 'm3', label: 'Menu 3 · STATUS:xxxxxxxx', kind: 'menu3' },
  { id: 'raw', label: 'STATUS (2)–(7) bytes', kind: 'raw' },
];

function StatusDecoder({ diag }: { diag: DiagData }) {
  const m10 = diag.menus?.find((m) => m.no === 10);
  const m3 = diag.menus?.find((m) => m.no === 3);
  const [choiceId, setChoiceId] = useState('1-2');
  const [hex, setHex] = useState('84');
  const [bits, setBits] = useState('10000100');
  const choice = CHOICES.find((c) => c.id === choiceId) ?? CHOICES[0]!;

  const defs: StatusBit[] = useMemo(() => {
    if (choice.kind === 'menu3') return m3?.statusBits ?? [];
    if (choice.kind === 'bits') return (m10?.bits ?? []).filter((b) => b.status === choice.status && b.byte === choice.byte);
    return [];
  }, [choice, m10, m3]);

  const examples = (m10?.howToRead?.examples ?? []).filter((e) => choice.kind === 'bits' && e.status === choice.status && e.byte === choice.byte);

  const onHex = (t: string) => {
    const clean = t.replace(/[^0-9a-fA-F]/g, '').slice(0, 2).toUpperCase();
    setHex(clean);
    const b = hexToBits(clean);
    if (b) setBits(b);
  };
  const toggle = (i: number) => {
    const arr = bits.split('');
    arr[i] = arr[i] === '1' ? '0' : '1';
    const nb = arr.join('');
    setBits(nb);
    setHex(bitsToHex(nb));
  };
  const valid = hexToBits(hex) != null;

  // Where this byte sits on the display (columns from the data), shown with the typed value in place.
  const preview = useMemo(() => {
    if (choice.kind === 'menu3') return m3?.subMenus?.[0]?.flLines?.map((l) => l.padEnd(16, ' ')).slice(0, 2).map((l, i) => (i === 1 ? `STATUS:${bits}`.padEnd(16, ' ') : l));
    if (choice.kind === 'raw') return undefined;
    const sub = m10?.subMenus?.find((x) => x.status === choice.status);
    const byteDef = m10?.statusBytes?.find((b) => b.status === choice.status && b.byte === choice.byte);
    const base = sub?.flLines ?? sub?.flLinesProbable;
    if (!base) return undefined;
    return [base[0] ?? '', placeInLine(base[1] ?? '', byteDef?.flCols, valid ? hex.padStart(2, '0') : '??')];
  }, [choice, m10, m3, bits, hex, valid]);

  const hexTable = m10?.hexTable ?? [];

  return (
    <div className={s.decoder}>
      <p className={s.lead}>
        Menu 10 shows each byte as two hex characters. Type them (or tap the eight bits) to see what every bit means.
        <SourceChip src={m10?.src} what="STATUS menu" />
      </p>
      <div className={s.statusPick}>
        <span className="label">Which screen are you reading?</span>
        <Segmented<string>
          label="STATUS screen"
          size="sm"
          value={choiceId}
          onChange={setChoiceId}
          options={CHOICES.map((c) => ({ value: c.id, label: c.label }))}
        />
      </div>

      <div className={s.byteRow}>
        <label className={s.numField}>
          <span className="label">Hex byte</span>
          <input value={hex} onChange={(e) => onHex(e.target.value)} inputMode="text" autoComplete="off" spellCheck={false} maxLength={2} className="mono" aria-invalid={!valid && hex !== ''} aria-describedby="hex-help" />
          <span id="hex-help" className={s.dim}>00–FF, e.g. 84</span>
        </label>
        <div className={s.bitBox}>
          <span className="label">Bits (tap to flip)</span>
          <div className={s.bitRow} role="group" aria-label="Bits 7 to 0">
            {bits.split('').map((b, i) => (
              <button key={i} type="button" className={cx(s.bit, b === '1' && s.bitOn)} aria-pressed={b === '1'} aria-label={`Bit ${7 - i} is ${b}`} onClick={() => toggle(i)}>
                <span className={s.bitIdx}>{7 - i}</span>
                <span className="mono">{b}</span>
              </button>
            ))}
          </div>
        </div>
        {preview && (
          <div className={s.previewOne}>
            <span className="label">On the display</span>
            <FLDisplay lines={preview} />
          </div>
        )}
      </div>

      {examples.length > 0 && (
        <p className={s.exampleRow}>
          <span className="label">Manual-based examples</span>
          {examples.map((e) => (
            <button key={e.hex} type="button" className={s.exBtn} onClick={() => onHex(e.hex)} title={e.reading}>
              <code>{e.hex}</code>
            </button>
          ))}
        </p>
      )}

      {choice.kind === 'raw' ? (
        <Callout tone="info" title="The manual defines no bits for these bytes">
          STATUS (2) shows the first four IEC958 channel-status bytes, STATUS (3)–(7) the AC-3 bit-stream information, STATUS (8) 1st byte is also unlisted. The values are printed as raw bytes with no bit layout, and the example screens show 00 as a placeholder. A byte that is stable and changes when the source or its sample rate changes is the practical check.{' '}
          <SourceChip src={m10?.src} what="STATUS (2)–(7)" />
          <p className={s.dim}>{m10?.iec958Note?.text}</p>
          <p className={s.dim}>{m10?.bsiNote?.text}</p>
        </Callout>
      ) : defs.length === 0 ? (
        <p className={s.dim}>No bit definitions in the data for this byte.</p>
      ) : valid ? (
        <div className={s.tableBox}>
          <table className={s.table}>
            <thead>
              <tr><th scope="col" className={s.num}>Bit</th><th scope="col" className={s.num}>Value</th><th scope="col">Name</th><th scope="col">Meaning of this value</th></tr>
            </thead>
            <tbody>
              {[...defs].sort((a, b) => b.bit - a.bit).map((d) => {
                const v = bits[7 - d.bit] ?? '0';
                const meaning = v === '1' ? d.meaning1 : d.meaning0;
                const flagNormal = d.normal != null && d.normal !== v;
                return (
                  <tr key={d.bit} className={cx(flagNormal && s.rowWarn)}>
                    <th scope="row" className={s.num}>{d.bit}</th>
                    <td className={cx(s.num, 'mono')}>{v}</td>
                    <td>{d.name ?? <span className={s.dim}>unnamed</span>}</td>
                    <td>
                      {meaning ?? (d.normal != null ? `Normally ${d.normal}.` : d.expansion ? `${d.expansion}. The manual does not state which level means “active”.` : 'The manual does not say what this value means.')}
                      {d.uncertain && <> <Badge tone="warn">check</Badge></>}
                      {flagNormal && <> <Badge tone="warn">manual says normally {d.normal}</Badge></>}
                      {' '}<SourceChip of={d} />
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : (
        <p className={s.dim}>Type one or two hex characters (0–9, A–F) to decode.</p>
      )}

      {valid && choice.id === '1-2' && (
        <p className={s.dim}>
          Reading the second byte: bit 0 = 1 means the digital receiver (YM3436) has not locked on, which is normal for an analog source and a fault when a digital source is playing. Bit 2 = 1 is the healthy state (the printed signal is active-low).{' '}
          <Link to={links.ic('dsp-ic8')}>YM3436 reference →</Link>
        </p>
      )}

      <details className={s.hexDetails}>
        <summary>Hex to bits: how to read a character by hand</summary>
        <ol className={s.plainList}>
          {(m10?.howToRead?.steps ?? []).map((st) => <li key={st}>{st}</li>)}
        </ol>
        <div className={s.hexGrid} role="table" aria-label="Hex digit to four bits">
          {hexTable.map((h) => (
            <div key={h.indicate} role="row" className={s.hexCell}>
              <b className="mono" role="cell">{h.indicate}</b><span className="mono" role="cell">{h.bits}</span>
            </div>
          ))}
        </div>
      </details>
    </div>
  );
}
