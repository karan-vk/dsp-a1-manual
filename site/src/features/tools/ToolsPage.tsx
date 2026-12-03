import { Link, useNavigate, useParams } from 'react-router';
import { EmptyState, Page, PageHeader } from '../../ui/index.ts';
import { AdData, DiagKeys, Protection, Status } from './DiagTools.tsx';
import { IdleCurrent, SpeakerSelector } from './BenchTools.tsx';
import { Decibels, OhmsLaw } from './MathTools.tsx';
import { Capacitor, PartNumbers, Resistor } from './PartsTools.tsx';
import { Field } from './shared.tsx';
import s from './Tools.module.css';

const groups = [
  { label: 'Components', tools: [
    { id: 'resistor', label: 'Resistor colour bands', intro: 'Read the stripes on a resistor and find matching values in the DSP-A1 parts lists.', Tool: Resistor },
    { id: 'capacitor', label: 'Capacitor codes', intro: 'Convert a code or a printed value to capacitance and check what the parts list calls it.', Tool: Capacitor },
    { id: 'part-number', label: 'Yamaha part numbers', intro: 'Look up an order number, a prefix, or the short type codes in the parts list.', Tool: PartNumbers },
  ] },
  { label: 'Measurements', tools: [
    { id: 'idling-current', label: 'Idling current', intro: 'Turn a meter reading into the current flowing through one emitter resistor while the amp is quiet.', Tool: IdleCurrent },
    { id: 'ohms-law', label: 'Ohm’s law and power', intro: 'Solve for voltage, current, or resistance and see how much power a resistor dissipates.', Tool: OhmsLaw },
    { id: 'decibels', label: 'Decibels and voltage', intro: 'Convert a voltage ratio to decibels, or relate dBV and RMS voltage to power into a known load.', Tool: Decibels },
    { id: 'speaker-impedance', label: 'Speaker impedance', intro: 'Compare the ohm rating on each speaker with the limits for the rear-panel selector.', Tool: SpeakerSelector },
  ] },
  { label: 'Self-diagnosis', tools: [
    { id: 'protection', label: 'Protection messages', intro: 'Identify a shutdown message and find the first check to make.', Tool: Protection },
    { id: 'diag-keys', label: 'DIAG key combination', intro: 'See which keys start the built-in diagnostic mode and how to exit it.', Tool: DiagKeys },
    { id: 'diag-status', label: 'DIAG STATUS bytes', intro: 'Turn the two characters on the display into eight individual flags.', Tool: Status },
    { id: 'ad-data', label: 'AD DATA CHK readings', intro: 'Compare a displayed percentage with the service manual’s expected value.', Tool: AdData },
  ] },
];

const tools = groups.flatMap((group) => group.tools);
const toolUrl = (id: string) => '/tools/' + id;

export function Component() {
  const { tool = 'resistor' } = useParams();
  const navigate = useNavigate();
  const chosen = tools.find(({ id }) => id === tool);
  return <Page className={s.page}>
    <PageHeader crumbs={[{ label: 'Diagnose' }, { label: 'Bench tools' }]} title="Decoders & calculators"
      lede="Read component markings, convert meter readings, and look up what the amplifier shows." />
    <div className={s.workspace}>
      <nav className={s.navigation} aria-label="Bench tools">
        {groups.map((group) => <div className={s.navGroup} key={group.label}>
          <span className="label">{group.label}</span>
          {group.tools.map(({ id, label }) => <Link className={s.navLink} key={id} to={toolUrl(id)}
            aria-current={id === tool ? 'page' : undefined}>{label}</Link>)}
        </div>)}
      </nav>
      <div className={s.mobileNav}>
        <Field label="Bench tool">
          <select value={chosen?.id ?? ''} onChange={(event) => navigate(toolUrl(event.target.value))}>
            {!chosen && <option value="" disabled>Choose a tool</option>}
            {groups.map((group) => <optgroup label={group.label} key={group.label}>
              {group.tools.map(({ id, label }) => <option key={id} value={id}>{label}</option>)}
            </optgroup>)}
          </select>
        </Field>
      </div>
      {chosen ? <section key={chosen.id} className={s.panel} aria-labelledby="tool-title">
        <header className={s.panelHead}>
          <h2 id="tool-title">{chosen.label}</h2>
          <p>{chosen.intro}</p>
        </header>
        <chosen.Tool />
      </section> : <EmptyState title="Bench tool not found" actions={<Link to="/tools">Open bench tools</Link>} />}
    </div>
  </Page>;
}
