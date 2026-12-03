import { useState, type FormEvent } from 'react';
import { addLog, logMeasurement, useCaseStore } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { MARKETS } from '../../lib/markets.ts';
import { uid } from '../../lib/persist.ts';
import type { Market } from '../../lib/types.ts';
import { Button, Callout, Dialog, Explain, SourceChip } from '../../ui/index.ts';
import type { FirmwareMenu } from './manual.ts';
import { expectedText, mainInFailed, mainInObservation, mainSymptom, safeLink, type CaseDetails, type Target } from './model.ts';
import s from './Workbench.module.css';

export function UnitDialog({ file, firmware, loading, close }: {
  file?: CaseDetails; firmware?: FirmwareMenu; loading: boolean; close: () => void;
}) {
  const main = firmware?.versionFields?.find((field) => field.label === 'M:');
  const sub = firmware?.versionFields?.find((field) => field.label === 'S:');
  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const value = (key: string) => String(data.get(key) ?? '').trim();
    const title = value('title');
    if (!title) return;
    const store = useCaseStore.getState();
    const id = file?.id ?? store.createCase(title);
    const changes: Partial<CaseDetails> = {
      title,
      unit: {
        market: (value('market') || null) as Market | null,
        serial: value('serial'),
        finish: value('finish'),
        firmwareMain: value('firmwareMain').replace(/^M:\s*/i, ''),
        firmwareSub: value('firmwareSub').replace(/^S:\s*/i, ''),
      },
      purchaseHistory: value('purchaseHistory'),
      repairHistory: value('repairHistory'),
    };
    store.updateCase(id, changes);
    close();
  }
  return (
    <Dialog title={file ? 'Edit unit details' : 'New case'} open onClose={close} wide>
      <form className={s.form} onSubmit={save}>
        <label>Case name<input name="title" defaultValue={file?.title ?? 'My DSP-A1'} required maxLength={120} /></label>
        <div className={s.fields}>
          <label>Market<select aria-label="Market" name="market" defaultValue={file?.unit.market ?? ''}>
            <option value="">Unknown</option>
            {MARKETS.map(({ code, name }) => <option key={code} value={code}>{code} · {name}</option>)}
            {file?.unit.market === 'J' && <option value="J">J</option>}
          </select></label>
          <label>Serial number<input name="serial" defaultValue={file?.unit.serial} /></label>
          <label>Finish<input name="finish" defaultValue={file?.unit.finish} /></label>
        </div>
        <fieldset className={s.fieldset}>
          <legend>Firmware versions</legend>
          {firmware ? (
            <Explain reading={false} beginner="Copy the M: and S: versions from the bottom line of your own unit’s display in DIAG menu 11."
              technician="DIAG 11 VER./EXT reads main and sub CPU firmware from the lower FL row."
              text={firmware.intro} source={firmware} />
          ) : <p className={s.meta}>{loading ? 'Loading DIAG menu 11…' : 'The DIAG menu 11 instructions are not available yet.'}</p>}
          <Button to={links.diagMenu(11)} variant="ghost">Open DIAG menu 11</Button>
          <div className={s.fields}>
            <div><label>Main firmware (M:)<input name="firmwareMain" defaultValue={file?.unit.firmwareMain} /></label>
              {main && <SourceChip of={main} what="Main version field" />}
            </div>
            <div><label>Sub firmware (S:)<input name="firmwareSub" defaultValue={file?.unit.firmwareSub} /></label>
              {sub && <SourceChip of={sub} what="Sub version field" />}
            </div>
          </div>
        </fieldset>
        <label>Purchase history<textarea name="purchaseHistory" rows={2} defaultValue={file?.purchaseHistory} placeholder="When you got it and what you know about its previous owner" /></label>
        <label>Repair history<textarea name="repairHistory" rows={2} defaultValue={file?.repairHistory} placeholder="Past repairs or parts already replaced" /></label>
        <div className={s.actions}><Button type="submit" variant="primary">{file ? 'Save details' : 'Create case'}</Button><Button onClick={close}>Cancel</Button></div>
      </form>
    </Dialog>
  );
}

export function SymptomDialog({ file, close }: { file: CaseDetails; close: () => void }) {
  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = String(new FormData(event.currentTarget).get('symptom') ?? '').trim();
    if (!text) return;
    const store = useCaseStore.getState();
    const current = store.cases[file.id];
    if (current && !current.symptoms.some((item) => item.toLowerCase() === text.toLowerCase())) {
      store.updateCase(file.id, { symptoms: [...current.symptoms, text] });
    }
    close();
  }
  return (
    <Dialog title="Add a symptom" open onClose={close}>
      <form className={s.form} onSubmit={save}>
        <label>What does your amplifier do?
          <input name="symptom" list="case-symptoms" required maxLength={240} />
        </label>
        <datalist id="case-symptoms">
          {[mainSymptom, 'Display flickers', 'Forgets settings when unplugged', 'Shuts off after switching on', 'One speaker is silent']
            .map((item) => <option key={item} value={item} />)}
        </datalist>
        <p className={s.meta}>Choose a common symptom or describe what you see and hear.</p>
        <Button type="submit" variant="primary">Save symptom</Button>
      </form>
    </Dialog>
  );
}

export function LogDialog({ close }: { close: () => void }) {
  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const text = String(data.get('note') ?? '').trim();
    const observation = String(data.get('mainIn') ?? '');
    if (!text && !observation) return;
    if (observation) addLog(observation);
    if (text) addLog(text);
    close();
  }
  return (
    <Dialog title="Add a log entry" open onClose={close}>
      <form className={s.form} onSubmit={save}>
        <label>What did you observe or try?<textarea name="note" rows={4} placeholder="Describe what happened in your own words" /></label>
        <label>MAIN IN test result (if already tested)<select aria-label="MAIN IN test result (if already tested)" name="mainIn">
          <option value="">Choose a result</option>
          <option value={mainInObservation}>Both main channels play</option>
          <option value={mainInFailed}>One or both channels are silent</option>
        </select></label>
        <Button type="submit" variant="primary">Save entry</Button>
      </form>
    </Dialog>
  );
}

export function MeasurementDialog({ targets, initial, close }: { targets: Target[]; initial?: string; close: () => void }) {
  const [node, setNode] = useState(initial ?? '');
  const [error, setError] = useState('');
  const target = targets.find((entry) => entry.node === node);
  const unit = target?.unit;
  const textExpected = !!target?.expected?.text && !unit;
  const custom = node === 'custom';
  const canReadText = custom || node.startsWith('custom:') || textExpected;

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const read = (name: string) => String(data.get(name) ?? '').trim();
    const input = read('reading').replace(/^−/, '-');
    const value = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(input) ? Number(input) : null;
    const label = target?.label ?? read('label');
    if ((!target && !custom) || !label || !input || (value === null && !canReadText) ||
        (value !== null && !Number.isFinite(value))) {
      setError('Enter a test point and a valid reading. For voltages, use a number such as 4.2 or −5.');
      return;
    }
    logMeasurement({
      node: target?.node ?? `custom:${uid()}`,
      label,
      value,
      valueText: value == null ? input : undefined,
      unit: unit ?? read('unit'),
      expected: target?.expected,
      status: target?.rangeUnverified ? 'unknown' : undefined,
      note: read('note') || undefined,
      src: target?.src,
      url: target?.url,
    });
    close();
  }

  return (
    <Dialog title="Log a measurement" open onClose={close}>
      <form className={s.form} onSubmit={save}>
        {!initial && <Callout tone="warn" title="Live circuits can be dangerous">
          Use this form to record a reading you already have. Review <Button to={links.safety()} variant="ghost">Safety first</Button> before taking readings inside the amplifier.
        </Callout>}
        <label>Test point<select aria-label="Test point" name="test-point" value={node} required onChange={(e) => { setNode(e.target.value); setError(''); }}>
          <option value="" disabled>Choose a channel, rail or pin</option>
          {targets.map((entry) => <option key={entry.node} value={entry.node}>{entry.label}</option>)}
          <option value="custom">Other test point</option>
        </select></label>
        {target && <div className={s.meta}>
          <span>{expectedText(target.expected)}</span>{' '}
          {target.src && <SourceChip src={target.src} what={target.label} />}
          {!target.src && !target.expected && safeLink(target.url) && <Button to={target.url} variant="ghost">Open reference</Button>}
        </div>}
        {custom && <div className={s.fields}>
          <label>Test point name<input name="label" required /></label>
          <label>Unit (optional)<input name="unit" placeholder="V, mV or another unit" /></label>
        </div>}
        <label>{unit ? `Your reading (${unit})` : 'Your reading'}
          <input name="reading" required inputMode={canReadText ? 'text' : 'decimal'} autoComplete="off" />
        </label>
        <label>Note (optional)<textarea name="note" rows={2} placeholder="Record the test conditions or anything unusual" /></label>
        {error && <p role="alert" className={s.error}>{error}</p>}
        <Button type="submit" variant="primary">Save reading</Button>
      </form>
    </Dialog>
  );
}
