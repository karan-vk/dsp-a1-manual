import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { SYMPTOMS } from '../../lib/symptoms.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Callout, Explain, Ref, SourceChip } from '../../ui/index.ts';
import { icLink, prov } from './model.ts';
import type { DiagData, Menu, Prov, Src, SplitRow, StatusBit } from './types.ts';
import s from './Diag.module.css';

interface Props {
  diag: DiagData;
  menu: Menu;
  activeSub: number;
}

function IcPill({ name, catalog }: { name: string; catalog: DiagData['blocksCatalog'] }) {
  const cat = catalog?.find((b) => b.ic === name);
  const m = /^(IC\d+)\b.*P\.C\.B\.\s+([A-Z ]+)\)/.exec(cat?.icRef ?? '');
  return (
    <span className={s.icPill}>
      <Link to={icLink(name)} className="mono">{name}</Link>
      {m?.[1] && m[2] && <Ref designator={m[1]} board={m[2].trim()} showBoard />}
    </span>
  );
}

/** Per menu: what it tests, how good and bad results look, which parts to suspect, all from the manual's tables. */
export function MenuGuide({ diag, menu, activeSub }: Props) {
  const split: SplitRow[] = (diag.usage?.splitTable ?? []).filter((r) => r.menus?.includes(menu.no));
  const troubles = (diag.troubleCauses ?? []).flatMap((t) => (t.causes ?? []).filter((c) => c.menus?.includes(menu.no)).map((c) => ({ t, c })));
  const sym = (name: string) => SYMPTOMS.find((x) => x.manual === name);
  const subs = menu.subMenus ?? [];

  return (
    <article className={s.guide} aria-labelledby={`guide-${menu.no}`}>
      <header className={s.guideHead}>
        <h3 id={`guide-${menu.no}`}>
          <span className="mono">{menu.no}.</span> {menu.title ?? menu.name}
        </h3>
        <SourceChip of={menu} what={`menu ${menu.no}`} />
      </header>
      {menu.titleNote && <p className={s.checkNote}><Badge tone="warn">check</Badge> {menu.titleNote}</p>}

      {menu.no === 2 && (
        <Callout tone="warn" title="Before you listen: two of these tests can be loud or harsh">
          In CDSP DIRECT the Dolby Digital and DTS decoders are bypassed, so an AC-3 or DTS source comes out undecoded as harsh noise: use
          an analog source or ordinary PCM. E. VOL FULL raises the centre output about 16 dB and the rear and front-effect outputs about
          21 dB above normal. Disconnect the loudspeakers and measure at the PRE OUT jacks with a meter or oscilloscope. A route that fails
          points to a section to check, not to a particular bad chip.{' '}
          <SourceChip of={menu} what="menu 2 CAUTION and E. VOL FULL" />{' '}
          <SourceChip kind="derived" basis="Disconnecting the loudspeakers and measuring at PRE OUT is added bench guidance; the manual gives its readings at PRE OUT." confidence="high" />
        </Callout>
      )}

      <div className={s.guideBlock}>
        <h4>What it tests, in plain words</h4>
        <Explain beginner={menu.beginner} technician={menu.technician} text={menu.intro} source={prov(menu, menu.beginnerKind)} />
        {menu.priority && (
          <p className={s.dim}>
            The amplifier picks the input type by itself in this order: {menu.priority.join(' → ')}.
          </p>
        )}
      </div>

      <div className={s.guideBlock}>
        <h4>Sub-menus</h4>
        <ul className={s.subDl}>
          {subs.map((sm, i) => (
            <li key={sm.name} className={cx(i === activeSub && s.subDlOn)}>
              <Link to={links.diagMenu(menu.no, sm.name)} className={cx('mono', s.subDlName)}>{sm.name}</Link>
              <span>{sm.plain ?? sm.text ?? ''}</span>
              <SourceChip of={sm} />
            </li>
          ))}
        </ul>
      </div>

      <div className={s.guideBlock}>
        <h4>Good result and bad result</h4>
        {split.length > 0 ? (
          <div className={s.tableBox}>
            <table className={s.table}>
              <thead>
                <tr>
                  <th scope="col">Part of the amplifier</th>
                  <th scope="col">Good when…</th>
                  <th scope="col">Suspect when…</th>
                </tr>
              </thead>
              <tbody>
                {split.map((r) => (
                  <tr key={r.section}>
                    <th scope="row">{r.section}</th>
                    <td>{r.provedGoodBy}</td>
                    <td>{r.suspectWhen}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className={s.dim}>The manual gives no pass/fail rows for this menu; see below for what to compare.</p>
        )}
        <p className={s.dim}>
          Reading of the manual’s drawings and tables, not a printed list. <SourceChip of={diag.usage} what="fault-splitting guide" />
        </p>
      </div>

      {(troubles.length > 0 || menu.icsUnderTest) && (
        <div className={s.guideBlock}>
          <h4>Which chips or boards to suspect</h4>
          {menu.icsUnderTest && (
            <p>
              Chips this menu is designed to test:{' '}
              {menu.icsUnderTest.map((i) => <span key={i.ic} className={s.inlinePill}><IcPill name={i.ic} catalog={diag.blocksCatalog} /></span>)}
            </p>
          )}
          {troubles.length > 0 && (
            <ul className={s.suspects}>
              {troubles.map(({ t, c }) => {
                const sy = sym(t.symptom);
                return (
                  <li key={`${t.symptom}-${c.title}`}>
                    <div className={s.suspectHead}>
                      <strong>{c.title}</strong>
                      <SourceChip of={c} />
                    </div>
                    <p>{c.plain ?? c.check}</p>
                    <p className={s.suspectMeta}>
                      <span className={s.dim}>When: “{t.plainSymptom ?? t.symptom}”</span>
                      {c.ics?.map((ic) => <IcPill key={ic} name={ic} catalog={diag.blocksCatalog} />)}
                      {sy && <Link to={links.symptom(sy.id)} className={s.inlineLink}>Troubleshoot “{sy.label}” →</Link>}
                    </p>
                  </li>
                );
              })}
            </ul>
          )}
          {diag.troubleCausesFootnote && (
            <p className={s.dim}>{diag.troubleCausesFootnote.plain} <SourceChip of={diag.troubleCausesFootnote} /></p>
          )}
        </div>
      )}

      <Extras diag={diag} menu={menu} activeSub={activeSub} />
    </article>
  );
}

// ---------- menu-specific material ----------

function Extras({ diag, menu, activeSub }: Props) {
  switch (menu.no) {
    case 3:
      return <BitList title="The eight bits menu 3 shows (STATUS:xxxxxxxx, bit 7 on the left)" bits={menu.statusBits} chip={menu.statusBitsNote} note={menu.statusBitsNote?.text} />;
    case 5:
      return <SpeakerTable menu={menu} activeSub={activeSub} />;
    case 6:
      return menu.explanation ? (
        <div className={s.guideBlock}>
          <h4>Good display and bad display</h4>
          <p>{menu.explanation.plain}</p>
          <p className={s.dim}>
            Chips involved: {menu.explanation.ics?.join(', ')}. {menu.explanation.parts?.join(' ')} <SourceChip of={menu.explanation} what="display check explanation" />
          </p>
        </div>
      ) : null;
    case 8:
      return menu.whatIsInitialized ? (
        <div className={s.guideBlock}>
          <h4>What RESERVED wipes</h4>
          <p>{menu.whatIsInitialized.plain}</p>
          {menu.whatIsInitialized.alsoClears && <p className={s.dim}>Also clears: {menu.whatIsInitialized.alsoClears}</p>}
          {menu.defaultNote && <p className={s.checkNote}><Badge tone="warn">check</Badge> {menu.defaultNote}</p>}
          <SourceChip of={menu.whatIsInitialized} />
        </div>
      ) : null;
    case 9:
      return <Menu9 menu={menu} />;
    case 10:
      return <Menu10 menu={menu} />;
    case 11:
      return (
        <div className={s.guideBlock}>
          <h4>Replacing a CPU: the version letters must match</h4>
          {menu.compatibilityRule?.plain && <p>{menu.compatibilityRule.plain}</p>}
          <ul className={s.plainList}>
            {(menu.versionFields ?? []).map((f) => (
              <li key={f.field}>
                <code className={s.chipCode}>{f.label}</code> {f.plain} <SourceChip of={f} />
              </li>
            ))}
          </ul>
          {menu.compatibilityRule && <SourceChip of={menu.compatibilityRule} what="CPU compatibility rule" />}
        </div>
      );
    default:
      void diag;
      return null;
  }
}

function BitList({ title, bits, chip, note }: { title: string; bits?: StatusBit[]; chip?: Prov; note?: string }) {
  if (!bits?.length) return null;
  return (
    <div className={s.guideBlock}>
      <h4>{title}</h4>
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead><tr><th scope="col" className={s.num}>Bit</th><th scope="col">Name</th><th scope="col">1 means</th><th scope="col">0 means</th></tr></thead>
          <tbody>
            {bits.map((b) => (
              <tr key={b.bit}>
                <th scope="row" className={s.num}>{b.bit}</th>
                <td>{b.name ?? 'n/a'}{b.normal != null && <span className={s.dim}> (normally {b.normal})</span>}</td>
                <td>{b.meaning1 ?? 'n/a'}</td>
                <td>{b.meaning0 ?? 'n/a'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className={s.dim}>{note} <SourceChip of={bits[0]} /> {chip && <SourceChip of={chip} />}</p>
      <p><a href="#decoders">Decode a reading →</a></p>
    </div>
  );
}

function SpeakerTable({ menu, activeSub }: { menu: Menu; activeSub: number }) {
  const rows = menu.table ?? [];
  if (!rows.length) return null;
  const keys = menu.tableKeys ?? Object.keys(rows[0] ?? {}).slice(0, 9);
  const head = menu.tableHeader ?? keys;
  return (
    <div className={s.guideBlock}>
      <h4>What each sub-menu changes, and what you should hear</h4>
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr>{head.map((h, i) => <th key={h} scope="col" title={menu.columnsExplain?.[keys[i] ?? '']}>{h}</th>)}<th scope="col">What to expect</th></tr>
          </thead>
          <tbody>
            {rows.map((r, ri) => {
              const shaded = (r.shadedCells as string[] | undefined) ?? [];
              return (
                <tr key={String(r.subMenu)} className={cx(ri === activeSub && s.rowOn)}>
                  {keys.map((k, ci) => (
                    <td key={k} className={cx(ci === 0 && s.mono, shaded.includes(k) && s.cellChanged)}>
                      {ci === 0 ? <Link to={links.diagMenu(5, String(r[k]))}>{String(r[k] ?? '')}</Link> : String(r[k] ?? '')}
                      {shaded.includes(k) && <span className="visually-hidden"> (changed in this row)</span>}
                    </td>
                  ))}
                  <td>{String(r.explain ?? '')}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className={s.dim}>
        Shaded cells are the setting that row changes. DSP OUT is the internal output the L/R test signal is sent to. <SourceChip src={rows[0]?.src as Src | undefined} what="speaker-set table" />
      </p>
      {menu.legend && (
        <dl className={s.legend}>
          {menu.legend.map((l) => (
            <div key={l.term}><dt className="mono">{l.term}</dt><dd>{l.plain ?? l.text}</dd></div>
          ))}
        </dl>
      )}
    </div>
  );
}

function Menu9({ menu }: { menu: Menu }) {
  const sv = menu.standardValues;
  return (
    <div className={s.guideBlock}>
      <h4>Normal readings</h4>
      <p>{menu.scale?.plain} <SourceChip src={menu.src} what="AD DATA scale" /></p>
      <div className={s.twoTables}>
        {sv?.recOut?.rows && (
          <div>
            <p className="label">REC OUT knob position → reading (±4)</p>
            <div className={s.tableBox}>
              <table className={s.table}>
                <thead><tr><th scope="col">Position</th><th scope="col" className={s.num}>Reading</th><th scope="col" className={s.num}>Volts</th></tr></thead>
                <tbody>
                  {sv.recOut.rows.map((r) => (
                    <tr key={r.recOut}><th scope="row">{r.recOut}</th><td className={s.num}>{r.standardValue}</td><td className={s.num}>{r.volts ?? 'n/a'}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            <SourceChip of={sv.recOut} />
          </div>
        )}
        {sv?.key?.rows && (
          <div>
            <p className="label">Panel key held → reading (±4)</p>
            <div className={s.tableBox}>
              <table className={s.table}>
                <thead><tr><th scope="col">Key</th><th scope="col" className={s.num}>Reading</th><th scope="col" className={s.num}>Volts</th></tr></thead>
                <tbody>
                  {sv.key.rows.map((r) => (
                    <tr key={r.key}>
                      <th scope="row">{r.key}{r.meaning ? <span className={s.dim}> ({r.meaning})</span> : null}</th>
                      <td className={s.num}>{r.standardValue}{r.percent == null && <> <Badge tone="warn">check</Badge></>}</td>
                      <td className={s.num}>{r.volts ?? 'n/a'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <SourceChip of={sv.key} />
          </div>
        )}
      </div>
      {sv?.key?.keyNote && (
        <p className={s.checkNote}><Badge tone="warn">check</Badge> {sv.key.keyNote.plain} {sv.key.keyNote.note}</p>
      )}
      {sv?.key?.unlistedSteps?.text && <p className={s.dim}>{sv.key.unlistedSteps.text}</p>}
      {menu.abnormal?.map((a, i) => (
        <p key={i} className={s.dim}>{a.plain} <SourceChip of={a} /></p>
      ))}
      <p><a href="#decoders">Check a reading →</a></p>
    </div>
  );
}

function Menu10({ menu }: { menu: Menu }) {
  const bytes = menu.statusBytes ?? [];
  return (
    <div className={s.guideBlock}>
      <h4>Which bytes the eight screens show</h4>
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead><tr><th scope="col" className={s.num}>Screen</th><th scope="col" className={s.num}>Byte</th><th scope="col">What it is</th><th scope="col">Bit meanings printed?</th></tr></thead>
          <tbody>
            {bytes.map((b) => (
              <tr key={`${b.status}-${b.byte}`}>
                <th scope="row" className={s.num}>({b.status})</th>
                <td className={s.num}>{b.byte}</td>
                <td>{b.name ?? b.heading}</td>
                <td>{b.bitDefinitions === 'not-printed' ? 'No: raw value only' : b.bitDefinitions === 'see-bits' ? 'Yes' : 'n/a'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {menu.iec958Note?.text && <p className={s.dim}>{menu.iec958Note.text} <SourceChip of={menu.iec958Note} /></p>}
      {menu.bsiNote?.text && <p className={s.dim}>{menu.bsiNote.text} <SourceChip of={menu.bsiNote} /></p>}
      <p><a href="#decoders">Decode a byte →</a></p>
    </div>
  );
}
