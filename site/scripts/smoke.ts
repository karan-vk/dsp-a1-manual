// Smoke test of the BUILT site (run `bun run build` first).
// Serves dist/ with an SPA fallback, opens every sidebar route + /_kitchen + original-manual deep links in
// dark & light at 1440×900 and 390×844 with Playwright's Chromium, fails on console errors, page errors and
// failed same-origin requests, and saves screenshots to .smoke/<theme>-<viewport>-<route>.png.
//
//   node scripts/smoke.ts                 all routes, all combos
//   node scripts/smoke.ts --only /,/parts restrict routes
//   node scripts/smoke.ts --quick         dark desktop only
import { createServer, type Server } from 'node:http';
import { createReadStream, existsSync, mkdirSync, rmSync, statSync } from 'node:fs';
import { extname, join, normalize } from 'node:path';
import { chromium, type Browser, type Page } from 'playwright-core';

const root = new URL('..', import.meta.url).pathname;
const dist = join(root, 'dist');
const out = join(root, '.smoke');
const args = process.argv.slice(2);
const flag = (n: string) => args.includes(n);
const opt = (n: string) => {
  const i = args.indexOf(n);
  return i >= 0 ? args[i + 1] : undefined;
};

if (!existsSync(join(dist, 'index.html'))) {
  console.error('smoke: dist/ not found — run `bun run build` first');
  process.exit(1);
}

const MIME: Record<string, string> = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff',
  '.dzi': 'application/xml', '.txt': 'text/plain', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json',
};

function serve(): Promise<{ server: Server; base: string }> {
  const server = createServer((req, res) => {
    const url = new URL(req.url ?? '/', 'http://x');
    let p = normalize(join(dist, decodeURIComponent(url.pathname)));
    if (!p.startsWith(dist)) return void res.writeHead(403).end();
    if (!existsSync(p) || statSync(p).isDirectory()) {
      if (extname(url.pathname)) return void res.writeHead(404).end('not found');
      p = join(dist, 'index.html');
    }
    res.writeHead(200, { 'content-type': MIME[extname(p)] ?? 'application/octet-stream' });
    createReadStream(p).pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => {
    const a = server.address();
    ok({ server, base: `http://127.0.0.1:${typeof a === 'object' && a ? a.port : 0}` });
  }));
}

const VIEWPORTS = { desktop: { width: 1440, height: 900 }, phone: { width: 390, height: 844 } } as const;
type Theme = 'dark' | 'light';
type Vp = keyof typeof VIEWPORTS;

const EXTRA = ['/_kitchen', '/original/61', '/original/61?box=1500,900,700,500', '/original?q=protection', '/original/11?q=PROTECTION', '/no-such-page', '/schematics?beside=%2Fparts']; // last: global split view (side pane only on wide screens)

const fileName = (theme: Theme, vp: Vp, route: string) =>
  `${theme}-${vp}-${route.replace(/^\//, '').replace(/[^\w-]+/g, '_') || 'home'}.png`;

async function newPage(browser: Browser, base: string, theme: Theme, vp: Vp) {
  const ctx = await browser.newContext({
    viewport: VIEWPORTS[vp],
    deviceScaleFactor: 1,
    colorScheme: theme,
    reducedMotion: 'reduce',
    hasTouch: vp === 'phone',
  });
  await ctx.addInitScript((t) => {
    try {
      localStorage.setItem('dsp-a1-settings', JSON.stringify({ state: { theme: t }, version: 1 }));
    } catch {}
  }, theme);
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`console: ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('requestfailed', (r) => {
    if (r.url().startsWith(base) && !/net::ERR_ABORTED/.test(r.failure()?.errorText ?? '')) errors.push(`requestfailed: ${r.url()} ${r.failure()?.errorText}`);
  });
  page.on('response', (r) => {
    if (r.url().startsWith(base) && r.status() >= 400) errors.push(`HTTP ${r.status()}: ${r.url().slice(base.length)}`);
  });
  return { page, errors, close: () => ctx.close() };
}

async function settle(page: Page) {
  await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});
  await page.waitForTimeout(500);
}

async function main() {
  const { server, base } = await serve();
  const browser = await chromium.launch();
  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });

  // collect the routes from the sidebar
  const probe = await newPage(browser, base, 'dark', 'desktop');
  await probe.page.goto(base + '/');
  await settle(probe.page);
  const navRoutes: string[] = await probe.page.$$eval('#app-nav a[href]', (as) => [...new Set(as.map((a) => new URL((a as HTMLAnchorElement).href).pathname))]);
  await probe.close();
  const only = opt('--only')?.split(',');
  const routes = only ?? [...navRoutes, ...EXTRA];

  const combos: [Theme, Vp][] = flag('--quick') ? [['dark', 'desktop']] : [['dark', 'desktop'], ['light', 'desktop'], ['dark', 'phone'], ['light', 'phone']];
  const failures: { combo: string; route: string; errors: string[] }[] = [];
  let shots = 0;
  const t0 = Date.now();

  await Promise.all(combos.map(async ([theme, vp]) => {
    const tab = await newPage(browser, base, theme, vp);
    for (const route of routes) {
      tab.errors.length = 0;
      await tab.page.goto(base + route, { waitUntil: 'domcontentloaded' });
      await settle(tab.page);
      const resolved = await tab.page.evaluate(() => document.documentElement.getAttribute('data-theme'));
      if (resolved !== theme) tab.errors.push(`theme: expected ${theme}, got ${resolved}`);
      const overflow = await tab.page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      if (overflow > 1) tab.errors.push(`horizontal overflow: page is ${overflow}px wider than the viewport`);
      await tab.page.screenshot({ path: join(out, fileName(theme, vp, route)), fullPage: true });
      shots++;
      if (tab.errors.length) failures.push({ combo: `${theme}/${vp}`, route, errors: [...tab.errors] });
    }

    // command palette: open with ⌘K, search a designator and an OCR phrase
    if (!only && vp === 'desktop') {
      tab.errors.length = 0;
      await tab.page.goto(base + '/', { waitUntil: 'domcontentloaded' });
      await settle(tab.page);
      await tab.page.keyboard.press('Meta+k');
      await tab.page.waitForSelector('dialog[open] input', { timeout: 5000 }).catch(() => tab.errors.push('palette did not open on ⌘K'));
      await tab.page.keyboard.type('R333');
      await tab.page.waitForTimeout(700);
      await tab.page.screenshot({ path: join(out, `${theme}-${vp}-palette-R333.png`) });
      await tab.page.fill('dialog[open] input', 'abnormal current');
      await tab.page.waitForTimeout(900);
      await tab.page.screenshot({ path: join(out, `${theme}-${vp}-palette-ocr.png`) });
      shots += 2;
      if (tab.errors.length) failures.push({ combo: `${theme}/${vp}`, route: 'palette', errors: [...tab.errors] });
    }
    await tab.close();
  }));

  await browser.close();
  server.close();
  console.log(`smoke: ${routes.length} routes × ${combos.length} combos · ${shots} screenshots in .smoke/ · ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  if (failures.length) {
    for (const f of failures) console.error(`✗ ${f.combo} ${f.route}\n    ${[...new Set(f.errors)].slice(0, 8).join('\n    ')}`);
    console.error(`smoke: ${failures.length} failing page visit(s)`);
    process.exit(1);
  }
  console.log('smoke: no console errors, page errors, failed requests or horizontal overflow');
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
