import { useState, type ReactNode } from 'react';
import { ArrowDown, ArrowUp, ChevronLeft, ChevronRight, Minus, Plus, Power, RotateCcw, SkipForward } from 'lucide-react';
import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, Callout, EmptyState, Explain, FLDisplay, Kbd, Segmented, SourceChip } from '../../ui/index.ts';
import { Lattice } from './Lattice.tsx';
import { displayFor, prov, resolveSignalPath } from './model.ts';
import type { Sim } from './sim.ts';
import { SignalPath } from './SignalPath.tsx';
import type { DiagData, SubNote } from './types.ts';
import s from './Diag.module.css';

type Controls = 'unit' | 'remote';

/** The front display plus the keys the manual names for moving around DIAG, and what each screen means. */
export function Simulator({ diag, sim }: { diag: DiagData; sim: Sim }) {
  const [controls, setControls] = useState<Controls>('unit');
  const { s: st, menu, subMenu } = sim;
  const op = diag.operation;
  const history = diag.protection?.displays ?? [];

  // ---- what the display shows ----
  let lines: string[] = ['', ''];
  let probable = false;
  let displayNote: string | undefined;
  let allOn = false;
  let lattice = false;
  let brightness = 1;
  let label: string | undefined;
  if (st.phase === 'opening') {
    const h = history.find((p) => p.id === st.history);
    lines = (h?.flLines ?? diag.opening?.flLines ?? ['', '']).slice();
  } else if (st.phase === 'menu' && menu) {
    if (sim.seqStep) {
      const d = sim.seqStep.display;
      if (d?.type === 'allOn') { allOn = true; brightness = (sim.seqStep.dimmerPercent ?? 100) / 100; label = `All segments lit, dimmer ${sim.seqStep.dimmerPercent ?? 100}%`; }
      else if (d?.type === 'allOff') label = 'All segments off';
      else if (d?.type === 'lattice') lattice = true;
      else if (d?.flLines) lines = d.flLines;
    } else {
      const sh = displayFor(menu, subMenu);
      lines = sh.lines;
      probable = sh.probable;
      displayNote = sh.undrawn ? (sh.note ?? 'The manual draws no display text for this step.') : sh.note;
    }
  }
  const dim = st.phase === 'off' || st.phase === 'ended';
  const path = menu ? resolveSignalPath(sim.menus, menu, subMenu) : undefined;
  const notes: SubNote[] = [...(subMenu?.notes ?? [])];
  if (menu?.no === 8 && menu.relatedCaution && st.phase === 'menu') notes.push({ ...menu.relatedCaution, label: 'CAUTION' });
  const unitMenu = op?.menuSelect?.mainUnit;
  const unitSub = op?.subMenuSelect?.mainUnit;
  const remMenu = op?.menuSelect?.remote;
  const remSub = op?.subMenuSelect?.remote;
  const inMenu = st.phase === 'menu';
  const menuCount = Math.max(sim.menus.length, 1);
  const subCount = menu?.subMenus?.length ?? 1;

  return (
    <div className={s.sim}>
      <div className={s.simMain}>
        <section className={s.panel} aria-label="Front panel simulator">
          {st.phase === 'ended' ? (
            <div className={s.endedBox} role="status">
              <FLDisplay lines={['', '']} label="display after DIAG ended" />
              <p>
                <strong>DIAG has ended.</strong> {st.said} The manual draws no screen for this moment.
              </p>
              {st.preset === 'RESERVED' && (
                <Callout tone="danger" title="Memory wipe booked">
                  You left DIAG with menu 8 on RESERVED, so the backed-up memory (the owner’s settings, and the stored protection history) is initialised the next time the power is switched on.{' '}
                  {diag.menus?.find((m) => m.no === 8)?.whatIsInitialized && <SourceChip of={diag.menus.find((m) => m.no === 8)?.whatIsInitialized} />}
                </Callout>
              )}
              {st.preset === 'unknown' && (
                <Callout tone="warn" title="You never looked at menu 8 (PRESET).">
                  The manual’s CAUTION says to check it before you leave: if it is on RESERVED the owner’s memory is wiped at the next power-on. {diag.cautions?.[0] && <SourceChip of={diag.cautions[0]} />}
                </Callout>
              )}
              <Button variant="primary" icon={<RotateCcw />} onClick={sim.restart}>Start again</Button>
            </div>
          ) : (
            <>
              <div className={cx(s.flWrap, dim && s.flDim)}>
                {lattice ? <Lattice /> : <FLDisplay lines={lines} allOn={allOn} brightness={dim ? 0.12 : brightness} label={label ?? (dim ? 'Front display is dark' : undefined)} />}
              </div>
              <div className={s.flMeta}>
                <span className={s.said} role="status" aria-live="polite">{st.said}</span>
                {inMenu && menu && (
                  <span className={s.where}>
                    <Badge mono>menu {menu.no}/{menuCount}</Badge> <Badge mono>sub {st.sub + 1}/{subCount}</Badge>
                  </span>
                )}
              </div>
              {probable && (
                <p className={s.checkNote}>
                  <Badge tone="warn">check</Badge> The manual does not draw this screen, so the text is the likely layout rather than a copy of the print. {displayNote}
                </p>
              )}
              {!probable && displayNote && inMenu && <p className={s.checkNote}>{displayNote}</p>}
              {inMenu && menu?.no === 6 && st.seq > 0 && (
                <div className={s.seqRow}>
                  <ol className={s.seqList} aria-label="Display check steps">
                    {(menu.sequence ?? []).slice(1).map((step) => (
                      <li key={step.id} className={cx(step.step - 1 === st.seq && s.seqOn)} aria-current={step.step - 1 === st.seq ? 'step' : undefined}>
                        {step.label}
                        {step.durationSeconds ? ` · ${step.durationSeconds} s` : ''}
                        {step.uncertain && <> <Badge tone="warn">check</Badge></>}
                      </li>
                    ))}
                  </ol>
                  <Button size="sm" variant="secondary" icon={<SkipForward />} onClick={sim.seqNext}>Next step</Button>
                </div>
              )}
              {inMenu && menu?.no === 6 && st.seq > 0 && sim.seqStep?.durationNote && <p className={s.checkNote}><Badge tone="warn">check</Badge> {sim.seqStep.durationNote}</p>}
            </>
          )}

          {st.phase !== 'ended' && (
            <div className={s.keys}>
              <div className={s.keysTop}>
                {st.phase !== 'off' ? (
                  <Segmented<Controls>
                  label="Which keys to use"
                  size="sm"
                  value={controls}
                  onChange={setControls}
                  options={[{ value: 'unit', label: 'Amplifier keys' }, { value: 'remote', label: 'Remote control' }]}
                />
                ) : <span />}
                <SourceChip of={op} what="DIAG key operation" />
              </div>

              {st.phase === 'off' && (
                <div className={s.startKeys}>
                  <div className={s.keyGroup}>
                    <span className="label">1 · Hold these two (behind the door)</span>
                    <div className={s.keyRow}>
                      <button type="button" className={cx(s.key, st.holdSet && s.keyDown)} aria-pressed={st.holdSet} onClick={() => sim.toggleHold('set')}>SET MENU +</button>
                      <button type="button" className={cx(s.key, st.holdNext && s.keyDown)} aria-pressed={st.holdNext} onClick={() => sim.toggleHold('next')}>NEXT</button>
                    </div>
                  </div>
                  <div className={s.keyGroup}>
                    <span className="label">2 · Then press</span>
                    <div className={s.keyRow}>
                      <button type="button" className={cx(s.key, s.keyPower, sim.canEnter && s.keyReady)} onClick={sim.power}>
                        <Power size={16} aria-hidden="true" /> POWER (STANDBY/ON)
                      </button>
                    </div>
                  </div>
                  <p className={s.hint}>Tap a key to “hold” it (it stays pressed), then press POWER. Try POWER with only one key held to see what a normal start does.</p>
                  <label className={s.field}>
                    <span className="label">Stored protection history in this amplifier</span>
                    <select value={st.history} onChange={(e) => sim.setHistory(e.target.value)}>
                      <option value="">None stored (DIAGNOSTIC MODE)</option>
                      {history.map((h) => <option key={h.id} value={h.id}>{h.id}</option>)}
                    </select>
                  </label>
                </div>
              )}

              {st.phase === 'opening' && (
                <div className={s.keyRow}>
                  <Button variant="secondary" icon={<SkipForward />} onClick={sim.skipOpening}>Skip the 2-second wait</Button>
                  <Button variant="ghost" icon={<Power />} onClick={sim.power}>POWER (cancel DIAG)</Button>
                </div>
              )}

              {inMenu && controls === 'unit' && (
                <div className={s.keyGrid}>
                  <KeyPair
                    title="Menu: PROGRAM keys"
                    minus={{ label: 'PROGRAM −', aria: `Previous menu (${unitMenu?.reverse ?? 'PROGRAM -'})`, on: () => sim.menuStep(-1), disabled: st.menu <= 1 }}
                    plus={{ label: 'PROGRAM +', aria: `Next menu (${unitMenu?.forward ?? 'PROGRAM +'})`, on: () => sim.menuStep(1), disabled: st.menu >= menuCount }}
                  />
                  <KeyPair
                    title="Sub-menu: SET MENU keys"
                    accent
                    minus={{ label: 'SET MENU −', aria: `Previous sub-menu (${unitSub?.reverse ?? 'SET MENU -'})`, on: () => sim.subStep(-1), disabled: st.sub <= 0 }}
                    plus={{ label: 'SET MENU +', aria: `Next sub-menu (${unitSub?.forward ?? 'SET MENU +'})`, on: () => sim.subStep(1), disabled: st.sub >= subCount - 1 }}
                  />
                  <div className={s.keyGroup}>
                    <span className="label">Other keys</span>
                    <div className={s.keyRow}>
                      <button type="button" className={s.key} onClick={sim.power}><Power size={16} aria-hidden="true" /> POWER</button>
                      <button type="button" className={s.key} onClick={() => sim.say('EFFECT / INPUT MODE: not usable while DIAG runs (manual p.10). Nothing happens.')}>EFFECT / INPUT MODE</button>
                    </div>
                  </div>
                </div>
              )}

              {inMenu && controls === 'remote' && (
                <div className={s.keyGrid}>
                  <KeyPair
                    title="Menu: cursor keys"
                    minus={{ label: <ArrowDown size={18} aria-hidden="true" />, aria: `Previous menu (remote ${remMenu?.reverse ?? 'cursor ▽'})`, on: () => sim.menuStep(-1), disabled: st.menu <= 1 }}
                    plus={{ label: <ArrowUp size={18} aria-hidden="true" />, aria: `Next menu (remote ${remMenu?.forward ?? 'cursor △'})`, on: () => sim.menuStep(1), disabled: st.menu >= menuCount }}
                  />
                  <KeyPair
                    title="Sub-menu: cursor + / −"
                    accent
                    minus={{ label: <Minus size={18} aria-hidden="true" />, aria: `Previous sub-menu (remote ${remSub?.reverse ?? 'cursor −'})`, on: () => sim.subStep(-1), disabled: st.sub <= 0 }}
                    plus={{ label: <Plus size={18} aria-hidden="true" />, aria: `Next sub-menu (remote ${remSub?.forward ?? 'cursor +'})`, on: () => sim.subStep(1), disabled: st.sub >= subCount - 1 }}
                  />
                  <div className={s.keyGroup}>
                    <span className="label">PROGRAM keys: pick a menu number</span>
                    <div className={s.numPad}>
                      {Array.from({ length: menuCount }, (_, i) => i + 1).map((n) => (
                        <button key={n} type="button" className={cx(s.key, s.keyNum, st.menu === n && s.keyOn)} aria-pressed={st.menu === n} onClick={() => sim.programKey(n)}>{n}</button>
                      ))}
                    </div>
                    <p className={s.hint}>Pressing the same number again steps to the next sub-menu (the manual: “PROGRAM key (Press the same No.)”). The manual does not say which remote key stands for menus 10 and 11.</p>
                  </div>
                </div>
              )}
              {inMenu && (
                <p className={s.hint}>
                  At the first or last item the simulator stops: the manual does not say whether the menus wrap round. {op?.stillUsable?.length ? <>Still usable during DIAG: {op.stillUsable.join(', ')}.</> : null}
                </p>
              )}
            </div>
          )}
        </section>

        {inMenu && menu && (
          <>
            <div className={s.permalink}>
              <span className={s.dim}>Link to this screen:</span>{' '}
              <Link to={links.diagMenu(menu.no, subMenu?.name)} className="mono">{`/diag/${menu.no}${subMenu ? `?sub=${encodeURIComponent(subMenu.name)}` : ''}`}</Link>
            </div>

            {path && (
              <section className={s.block2} aria-label="Where the sound goes in this test">
                <header className={s.h2row}>
                  <h2>Where the sound goes in this test</h2>
                </header>
                <SignalPath path={path} sub={subMenu} catalog={diag.blocksCatalog} chipSrc={subMenu?.src} />
              </section>
            )}

            {notes.map((n, i) => (
              <Callout key={i} tone={n.severity === 'data-loss' ? 'danger' : 'warn'} title={n.label ?? 'Caution'}>
                {n.plain ?? n.text} <SourceChip of={n} />
              </Callout>
            ))}
            {subMenu?.severity === 'data-loss' && !notes.length && (
              <Callout tone="danger" title="This setting erases memory">
                {subMenu.plain} <SourceChip of={subMenu} />
              </Callout>
            )}

            <section className={s.proveGrid}>
              <div className={s.proveCol}>
                <header className={s.h2row}>
                  <h2>{menu.no === 9 || menu.no === 10 ? 'What this screen shows' : 'What this test proves'}</h2>
                </header>
                {subMenu?.plain || subMenu?.text ? (
                  <Explain text={subMenu.text ?? undefined} plain={subMenu.plain} source={subMenu.plain ? prov(subMenu, subMenu.plainKind) : subMenu} />
                ) : (
                  <Explain beginner={menu.beginner} technician={menu.technician} source={prov(menu, menu.beginnerKind)} />
                )}
              </div>
              <div className={s.proveCol}>
                <header className={s.h2row}>
                  <h2>What you should measure</h2>
                </header>
                <MeasureTable sub={subMenu} />
              </div>
            </section>
          </>
        )}
      </div>

      <aside className={s.menuList} aria-label="DIAG menus">
        <p className={s.menuListHead}>
          <span className="label">Jump to a menu</span>
          <span className={s.dim}>A shortcut for this page. On the unit you step with the keys.</span>
        </p>
        {(sim.menus.length ? sim.menus : []).map((m) => {
          const open = inMenu && st.menu === m.no;
          return (
            <div key={m.no} className={cx(s.menuItem, open && s.menuItemOpen)}>
              <button
                type="button"
                className={cx(s.menuBtn, open && s.menuBtnOn)}
                aria-expanded={open}
                onClick={() => sim.goto(m.no, 0)}
              >
                <span className="mono">{m.no}. {m.name}</span>
                {open ? <ChevronRight size={16} aria-hidden="true" /> : <ChevronLeft size={16} aria-hidden="true" className={s.chevDim} />}
              </button>
              {open && (
                <ul className={s.subList}>
                  {(m.subMenus ?? []).map((sm, i) => (
                    <li key={sm.name}>
                      <button type="button" className={cx(s.subBtn, st.sub === i && s.subBtnOn)} aria-current={st.sub === i ? 'true' : undefined} onClick={() => sim.goto(m.no, i)}>
                        {sm.name}
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          );
        })}
        {inMenu && (menu?.no === 9 || menu?.no === 10 || menu?.no === 3) && (
          <p className={s.hint}>
            <a href="#decoders">Type what the display shows into the decoder below →</a>
          </p>
        )}
        {!sim.menus.length && <EmptyState compact title="No menu list yet" missing={['data/manual/diag.json › menus']} />}
        <p className={s.hint}>
          <Kbd>PROGRAM +/−</Kbd> change menu, <Kbd>SET MENU +/−</Kbd> change sub-menu. <SourceChip of={op} what="DIAG key operation" />
        </p>
      </aside>
    </div>
  );
}

function KeyPair({ title, minus, plus, accent }: {
  title: string;
  accent?: boolean;
  minus: { label: ReactNode; aria: string; on: () => void; disabled?: boolean };
  plus: { label: ReactNode; aria: string; on: () => void; disabled?: boolean };
}) {
  return (
    <div className={s.keyGroup}>
      <span className="label">{title}</span>
      <div className={s.keyRow}>
        <button type="button" className={s.key} aria-label={minus.aria} disabled={minus.disabled} onClick={minus.on}>{minus.label}</button>
        <button type="button" className={cx(s.key, accent && s.keyAccent)} aria-label={plus.aria} disabled={plus.disabled} onClick={plus.on}>{plus.label}</button>
      </div>
    </div>
  );
}

function MeasureTable({ sub }: { sub: Sim['subMenu'] }) {
  if (!sub) return null;
  const rows = sub.expected ?? [];
  if (!rows.length) {
    return sub.expectedNote ? (
      <p className={s.dim}>{sub.expectedNote} <SourceChip of={sub} /></p>
    ) : (
      <p className={s.dim}>The manual prints no output-level list for this screen.</p>
    );
  }
  const c = sub.conditions;
  return (
    <>
      {c && (
        <p className={s.dim}>
          Input <code className={s.chipCode}>{c.input}</code>{c.inputVolts ? ` (${c.inputVolts})` : ''} · volume <code className={s.chipCode}>{c.volume ?? 'n/a'}</code> · measure at {sub.expectedAt ?? 'PRE OUT'}
        </p>
      )}
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr><th scope="col">{sub.expectedAt ?? 'Pre out'}</th><th scope="col" className={s.num}>Level</th><th scope="col" className={s.num}>≈ volts RMS</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.output}>
                <th scope="row">{r.output}</th>
                <td className={s.num}>{r.level}</td>
                <td className={s.num}>{r.volts ?? 'n/a'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className={s.dim}>
        dBV = decibels relative to 1 V. Volts are converted from the printed level. <SourceChip of={sub} what="expected output levels" />
      </p>
    </>
  );
}
