import { Field, Formula, Result, CaseAction, General, fmt, number, useFields } from './shared.tsx';
import s from './Tools.module.css';

const modes = {
  current: { label: 'Current from voltage and resistance', a: 'Voltage (V)', b: 'Resistance (Ω)', initial: ['2', '8'], unit: 'A', equation: 'I = V / R', solve: (a: number, b: number) => [a / b, a * (a / b)] },
  voltage: { label: 'Voltage from current and resistance', a: 'Current (A)', b: 'Resistance (Ω)', initial: ['0.25', '8'], unit: 'V', equation: 'V = I × R', solve: (a: number, b: number) => [a * b, a * a * b] },
  resistance: { label: 'Resistance from voltage and current', a: 'Voltage (V)', b: 'Current (A)', initial: ['2', '0.25'], unit: 'Ω', equation: 'R = V / I', solve: (a: number, b: number) => [a / b, a * b] },
  divider: { label: 'Voltage divider', a: 'Input voltage (V)', b: 'Upper resistor (Ω)', initial: ['5', '1000'], unit: 'V', equation: 'Vout = Vin × Rlower / (Rupper + Rlower)' },
};

export function OhmsLaw() {
  const { get, set } = useFields();
  const option = get('solve', 'current');
  const key = Object.hasOwn(modes, option) ? option as keyof typeof modes : 'current';
  const mode = modes[key];
  const aText = get('a', mode.initial[0]);
  const bText = get('b', mode.initial[1]);
  const lowerText = get('lower', '1000');
  const a = number(aText);
  const b = number(bText);
  const lower = number(lowerText);
  let values: number[] = [];
  if (a !== null && b !== null && a >= 0 && b > 0) {
    if ('solve' in mode) values = mode.solve(a, b);
    else if (lower !== null && lower > 0) {
      const current = a / (b + lower);
      values = [current * lower, (a - current * lower) * current, current * current * lower];
    }
  }
  const [answer, power, lowerPower] = values;
  const valid = answer !== undefined && values.every(Number.isFinite);
  const result = valid ? fmt(answer) + ' ' + mode.unit : 'n/a';
  const watts = power !== undefined && Number.isFinite(power) ? fmt(power) + ' W' : '';
  const divider = key === 'divider';
  return <div className={s.columns}>
    <div className={s.stack}>
      <Field label="Calculate">
        <select value={key} onChange={(event) => set({ solve: event.target.value, a: null, b: null, lower: null })}>
          {Object.entries(modes).map(([id, entry]) => <option key={id} value={id}>{entry.label}</option>)}
        </select>
      </Field>
      <div className={s.fields}>
        <Field label={mode.a}><input inputMode="decimal" type="number" min="0" step="any" value={aText} onChange={(event) => set({ a: event.target.value })} /></Field>
        <Field label={mode.b}><input inputMode="decimal" type="number" min="0" step="any" value={bText} onChange={(event) => set({ b: event.target.value })} /></Field>
        {divider && <Field label="Lower resistor (Ω)"><input inputMode="decimal" type="number" min="0" step="any" value={lowerText} onChange={(event) => set({ lower: event.target.value })} /></Field>}
      </div>
      <p className={s.help}>{divider ? 'This assumes there is no load connected to the divider output.' : 'Use DC or RMS readings for a resistive load. Enter their magnitudes.'}</p>
    </div>
    <div className={s.stack}>
      <Result label={divider ? 'Divider output' : key} value={result}>
        {valid ? <><div>{divider ? 'Upper resistor ' : 'Power dissipated '}{watts}</div>
          {lowerPower !== undefined && <div>Lower resistor {fmt(lowerPower)} W</div>}</> : 'Enter finite values. Resistance and divisors must be above zero.'}
      </Result>
      <Formula><code>{mode.equation}</code><code>P = V × I = I²R = V²/R</code>
        <General basis="Ohm’s law and electric power for a resistive load." /></Formula>
      {valid && <CaseAction label="Ohm’s law calculation" note={result + ', power ' + watts + (lowerPower !== undefined ? ' / ' + fmt(lowerPower) + ' W' : '')} />}
    </div>
  </div>;
}

const dbModes = [
  { id: 'ratio-db', label: 'Voltage ratio → dB', input: 'Voltage ratio (V₂ / V₁)', initial: '2', unit: 'dB', calc: (n: number) => 20 * Math.log10(n), positive: true },
  { id: 'db-ratio', label: 'dB → voltage ratio', input: 'Gain or loss (dB)', initial: '6', unit: '×', calc: (n: number) => 10 ** (n / 20), positive: false },
  { id: 'dbv-volts', label: 'dBV → voltage and power', input: 'Level (dBV)', initial: '0', unit: 'V RMS', calc: (n: number) => 10 ** (n / 20), positive: false },
  { id: 'volts-dbv', label: 'Voltage → dBV and power', input: 'Voltage (V RMS)', initial: '1', unit: 'dBV', calc: (n: number) => 20 * Math.log10(n), positive: true },
  { id: 'watts-dbv', label: 'Power → voltage and dBV', input: 'Power (W)', initial: '1', unit: 'V RMS', positive: true },
];

export function Decibels() {
  const { get, set } = useFields();
  const mode = dbModes.find((item) => item.id === get('mode')) ?? dbModes[0]!;
  const raw = get('value', mode.initial);
  const input = number(raw);
  const hasLoad = !['ratio-db', 'db-ratio'].includes(mode.id);
  const load = [4, 6, 8].find((ohms) => String(ohms) === get('load')) ?? 8;
  const value = input === null || (mode.positive && input <= 0) ? NaN
    : ('calc' in mode && mode.calc ? mode.calc(input) : Math.sqrt(input * load));
  const volts = mode.id === 'volts-dbv' ? input : value;
  const power = volts === null ? NaN : (volts ** 2) / load;
  const valid = Number.isFinite(value) && (!(mode.unit === 'V RMS' || mode.unit === '×') || value > 0);
  const answer = valid ? fmt(value) + ' ' + mode.unit : 'n/a';
  const secondary = mode.id === 'watts-dbv' ? fmt(20 * Math.log10(value)) + ' dBV' : fmt(power) + ' W into ' + load + ' Ω';
  return <div className={s.columns}>
    <div className={s.stack}>
      <Field label="Convert"><select value={mode.id} onChange={(event) => set({ mode: event.target.value, value: null })}>
        {dbModes.map((entry) => <option key={entry.id} value={entry.id}>{entry.label}</option>)}
      </select></Field>
      <div className={s.fields}>
        <Field label={mode.input}><input inputMode="decimal" value={raw} onChange={(event) => set({ value: event.target.value })} /></Field>
        {hasLoad && <Field label="Resistive load"><select value={load} onChange={(event) => set({ load: event.target.value })}>
          {[4, 6, 8].map((ohms) => <option key={ohms} value={ohms}>{ohms} Ω</option>)}
        </select></Field>}
      </div>
      <p className={s.help}>A dB value compares two levels. A dBV value compares an RMS voltage with 1 V RMS.</p>
    </div>
    <div className={s.stack}>
      <Result label="Converted level" value={answer}>
        {valid ? (hasLoad ? secondary : null) : 'Enter a finite value. Ratios, voltages and power must be above zero.'}
      </Result>
      <Formula><code>dB = 20 log₁₀(V₂ / V₁)</code><code>V₂ / V₁ = 10^(dB / 20)</code>
        {hasLoad && <><code>dBV = 20 log₁₀(Vrms / 1 V)</code><code>P = Vrms² / R • Vrms = √(P × R)</code></>}
        <General basis="Standard voltage-amplitude decibel and RMS power formulas for resistive loads." /></Formula>
      {valid && <CaseAction label="Decibel conversion" note={hasLoad ? answer + ', ' + secondary : answer} />}
    </div>
  </div>;
}
