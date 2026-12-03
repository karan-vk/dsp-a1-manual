/*
 * Top-bar controls owned by the shell: offline status (with install hint and "download everything"),
 * split view toggle and bench mode (bigger type, wake lock, amber high-contrast theme).
 */
import { useEffect } from 'react';
import { useLocation } from 'react-router';
import { CloudCheck, CloudDownload, CloudOff, Columns2, Download, Glasses, MonitorSmartphone, RefreshCw, Share, Sun } from 'lucide-react';
import { useHistory } from '../lib/history.ts';
import {
  applyUpdate, cancelDownload, downloadEverything, formatBytes, isIos, offlineTotalBytes, promptInstall, refreshCached, useOffline,
} from '../lib/offline.ts';
import { useSettings, type ThemePref } from '../lib/settings.ts';
import { closeSplit, openSplit, SPLIT_MIN_WIDTH, useSplit, withoutSplit } from '../lib/split.ts';
import { cx, useMediaQuery } from '../lib/utils.ts';
import { useWakeLockStatus, WAKE_FALLBACK_NOTE } from '../lib/wakelock.ts';
import { Button, Popover, Segmented } from '../ui/index.ts';
import s from './TopbarControls.module.css';

/* ------------------------------------------------------------------ offline */

function offlineSummary(st: ReturnType<typeof useOffline.getState>): { label: string; tone: 'ok' | 'warn' | 'muted' | 'danger'; icon: 'ok' | 'off' | 'down' } {
  if (!st.online) return { label: st.sw === 'ready' ? 'Offline · saved copy' : 'Offline', tone: st.sw === 'ready' ? 'warn' : 'danger', icon: 'off' };
  if (st.download.running) return { label: `Saving ${st.download.total ? Math.round((st.download.done / st.download.total) * 100) : 0}%`, tone: 'warn', icon: 'down' };
  if (st.sw === 'ready') return { label: 'Offline ready', tone: 'ok', icon: 'ok' };
  if (st.sw === 'installing') return { label: 'Preparing offline', tone: 'muted', icon: 'down' };
  return { label: 'Online only', tone: 'muted', icon: 'off' };
}

export function OfflineStatus() {
  const st = useOffline();
  const sum = offlineSummary(st);
  const Icon = sum.icon === 'ok' ? CloudCheck : sum.icon === 'off' ? CloudOff : CloudDownload;
  return (
    <Popover
      label="Offline and install"
      placement="bottom-end"
      width={340}
      onOpenChange={(o) => o && void refreshCached()}
      trigger={(p) => (
        <button
          {...p}
          ref={p.ref as React.Ref<HTMLButtonElement>}
          type="button"
          className={cx(s.chip, s[sum.tone])}
          aria-label={`${sum.label}. Offline and install options`}
          title={sum.label}
        >
          <Icon size={16} aria-hidden="true" />
          <span className={s.chipText}>{sum.label}</span>
          {st.updateReady && <span className={s.dot} aria-hidden="true" />}
        </button>
      )}
    >
      {() => <OfflinePanel />}
    </Popover>
  );
}

function OfflinePanel() {
  const st = useOffline();
  const m = st.manifest;
  const total = offlineTotalBytes(m);
  const pagesTotal = m?.pages.list.length ?? 0;
  const dataTotal = m?.data.files.length ?? 0;
  const dl = st.download;
  const pct = dl.total ? Math.round((dl.done / dl.total) * 100) : 0;
  const allSaved = st.cached.checked && pagesTotal > 0 && st.cached.pages >= pagesTotal && st.cached.dataFiles >= dataTotal;

  return (
    <div className={s.panel}>
      <div className={s.panelHead}>
        <span className={s.panelTitle}>Use it at the bench, offline</span>
        <span className={s.panelSub}>
          {st.online ? 'You are online.' : 'You are offline. Everything saved on this device still works.'}
        </span>
      </div>

      {st.sw === 'dev' && (
        <p className={s.note}>Offline support runs in the built site (<span className="mono">npm run build</span>, then <span className="mono">npm run preview</span>). It is off in development.</p>
      )}
      {st.sw === 'unsupported' && <p className={s.note}>This browser cannot save the site for offline use.</p>}
      {st.sw === 'error' && <p className={s.note}>Offline saving could not start in this browser (private window or blocked storage).</p>}

      {(st.sw === 'ready' || st.sw === 'installing') && (
        <dl className={s.facts}>
          <div>
            <dt>App</dt>
            <dd>{st.sw === 'ready' ? 'Saved: opens without a connection' : 'Saving…'}</dd>
          </div>
          <div>
            <dt>Data</dt>
            <dd>{st.cached.checked ? `${st.cached.dataFiles} of ${dataTotal} files saved` : 'n/a'}</dd>
          </div>
          <div>
            <dt>Page scans</dt>
            <dd>
              {st.cached.checked ? `${st.cached.pages} of ${pagesTotal} pages saved` : 'n/a'}
              <span className={s.factNote}>Pages you open are saved as you view them.</span>
            </dd>
          </div>
        </dl>
      )}

      {st.sw === 'ready' && (
        <div className={s.block}>
          {dl.running ? (
            <>
              <div className={s.bar} role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct} aria-label="Saving for offline use">
                <span style={{ width: `${pct}%` }} />
              </div>
              <span className={s.factNote}>
                {dl.done} of {dl.total} files · {formatBytes(dl.bytes)} of about {formatBytes(dl.bytesTotal)}
              </span>
              <Button size="sm" variant="secondary" onClick={cancelDownload}>Stop</Button>
            </>
          ) : allSaved ? (
            <p className={s.okLine}><CloudCheck size={16} aria-hidden="true" /> Everything is saved on this device.</p>
          ) : (
            <>
              <Button variant="primary" icon={<Download />} onClick={() => void downloadEverything()} full>
                Download everything{total ? ` (${formatBytes(total)})` : ''}
              </Button>
              <span className={s.factNote}>Every page scan at full zoom and all data. Already-saved files are skipped, so you can stop and resume.</span>
            </>
          )}
          {dl.error && <p className={s.err}>Saving stopped: {dl.error}</p>}
        </div>
      )}

      {st.updateReady && (
        <div className={s.block}>
          <p className={s.note}>A newer version of the manual is ready.</p>
          <Button size="sm" variant="secondary" icon={<RefreshCw />} onClick={() => void applyUpdate()}>Reload to update</Button>
        </div>
      )}

      <InstallHint />
    </div>
  );
}

function InstallHint() {
  const canInstall = useOffline((st) => st.canInstall);
  const installed = useOffline((st) => st.installed);
  if (installed) return <p className={s.okLine}><MonitorSmartphone size={16} aria-hidden="true" /> Installed as an app.</p>;
  return (
    <div className={s.block}>
      <span className={s.blockTitle}>Install as an app</span>
      {canInstall ? (
        <>
          <span className={s.factNote}>Opens in its own window from your home screen or dock, and works offline.</span>
          <Button size="sm" variant="secondary" icon={<MonitorSmartphone />} onClick={() => void promptInstall()}>Install</Button>
        </>
      ) : isIos() ? (
        <span className={s.factNote}>
          In Safari, tap <Share size={13} aria-label="Share" className={s.inlineIcon} /> Share, then <strong>Add to Home Screen</strong>.
        </span>
      ) : (
        <span className={s.factNote}>Use your browser's menu: <strong>Install app</strong> or <strong>Add to Home Screen</strong> (Chrome, Edge, Safari on macOS: File → Add to Dock).</span>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ split */

export function SplitToggle() {
  const wide = useMediaQuery(`(min-width: ${SPLIT_MIN_WIDTH}px)`);
  const phone = useMediaQuery('(max-width: 599px)');
  const path = useSplit((st) => st.path);
  const loc = useLocation();
  // No room in a phone's top bar; the split-view notice there has its own close and "Open it" buttons.
  if ((!wide && !path) || phone) return null;
  const open = () => {
    const here = loc.pathname + withoutSplit(loc.search);
    const recent = useHistory.getState().recent.find((v) => v.path.split('?')[0] !== loc.pathname);
    openSplit(recent?.path ?? (loc.pathname.startsWith('/schematics') ? '/boards' : here === '/schematics' ? '/boards' : '/schematics'));
  };
  return (
    <Button
      variant="ghost"
      iconOnly
      icon={<Columns2 />}
      pressed={Boolean(path)}
      aria-pressed={Boolean(path)}
      onClick={() => (path ? closeSplit() : open())}
      title={path ? 'Close split view' : 'Split view: open a second page beside this one'}
    >
      {path ? 'Close split view' : 'Open split view'}
    </Button>
  );
}

/* ------------------------------------------------------------------ bench */

export function BenchControls() {
  const bench = useSettings((st) => st.bench);
  return (
    <Popover
      label="Bench mode"
      placement="bottom-end"
      width={320}
      trigger={(p) => (
        <button
          {...p}
          ref={p.ref as React.Ref<HTMLButtonElement>}
          type="button"
          className={cx(s.chip, bench && s.on)}
          aria-label={`Bench mode ${bench ? 'on' : 'off'}. Bench options`}
          title="Bench mode: bigger text, screen stays on"
        >
          <Glasses size={16} aria-hidden="true" />
          <span className={s.chipText}>Bench</span>
        </button>
      )}
    >
      {() => <BenchPanel />}
    </Popover>
  );
}

function Switch({ on, onChange, label, hint }: { on: boolean; onChange: (v: boolean) => void; label: string; hint?: string }) {
  return (
    <button type="button" role="switch" aria-checked={on} className={cx(s.switch, on && s.switchOn)} onClick={() => onChange(!on)}>
      <span className={s.switchTrack} aria-hidden="true"><span className={s.switchThumb} /></span>
      <span className={s.switchText}>
        <span className={s.switchLabel}>{label}</span>
        {hint && <span className={s.factNote}>{hint}</span>}
      </span>
    </button>
  );
}

function BenchPanel() {
  const bench = useSettings((st) => st.bench);
  const setBench = useSettings((st) => st.setBench);
  const wake = useSettings((st) => st.wake);
  const setWake = useSettings((st) => st.setWake);
  const theme = useSettings((st) => st.theme);
  const setTheme = useSettings((st) => st.setTheme);
  const wakeStatus = useWakeLockStatus();
  return (
    <div className={s.panel}>
      <div className={s.panelHead}>
        <span className={s.panelTitle}>Bench mode</span>
        <span className={s.panelSub}>For reading at arm's length with a meter in your hand.</span>
      </div>
      <Switch on={bench} onChange={setBench} label="Bigger text and buttons" hint="All text about 20% larger; every button at least 56 px." />
      <Switch on={wake} onChange={setWake} label="Keep the screen awake" hint="While bench mode is on." />
      {bench && wake && (
        <p className={cx(s.wake, wakeStatus === 'on' && s.wakeOn)} aria-live="polite">
          <Sun size={14} aria-hidden="true" />
          {wakeStatus === 'on'
            ? 'The screen will stay on while this page is open.'
            : wakeStatus === 'unsupported' || wakeStatus === 'denied'
              ? WAKE_FALLBACK_NOTE
              : 'Asking the browser to keep the screen on…'}
        </p>
      )}
      <div className={s.block}>
        <span className={s.blockTitle}>Theme</span>
        <Segmented<ThemePref>
          label="Theme"
          size="sm"
          full
          value={theme}
          onChange={setTheme}
          options={[
            { value: 'system', label: 'Auto' },
            { value: 'dark', label: 'Dark' },
            { value: 'light', label: 'Light' },
            { value: 'amber', label: 'Amber', title: 'High contrast: amber on black' },
          ]}
        />
        <span className={s.factNote}>Amber is high contrast, amber on true black: easy on the eyes in a dim workshop.</span>
      </div>
    </div>
  );
}

/** Keeps the cached-pages count fresh after downloads elsewhere (e.g. savePagesOffline from a feature). */
export function useOfflineRefresh() {
  const finished = useOffline((st) => st.download.finished);
  useEffect(() => {
    if (finished) void refreshCached();
  }, [finished]);
}
