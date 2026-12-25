#!/usr/bin/env node
// Runtime leads for ui-crit. See ../references/runtime-checks.md.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const USAGE = 'Usage: runtime-audit.mjs <url> --out <dir> [--row css] [--state css] [--click css] [--storage-state file] [--compare dir] [--only check,check]';
const fail = (message) => { console.error(message); process.exit(1); };
const opts = { row: [], state: [], click: [] };
let url;
for (let argv = process.argv.slice(2), i = 0; i < argv.length; i++) {
  const arg = argv[i];
  if (arg === '--help') { console.log(USAGE); process.exit(0); }
  if (!arg.startsWith('--')) { url = arg; continue; }
  const key = arg.slice(2);
  const value = argv[++i];
  if (value === undefined) fail(`${arg} needs a value.\n${USAGE}`);
  if (Array.isArray(opts[key])) opts[key].push(value);
  else if (['out', 'storage-state', 'compare', 'only'].includes(key)) opts[key] = value;
  else fail(`Unknown option ${arg}.\n${USAGE}`);
}
if (!url || !opts.out) fail(USAGE);

function load(name) {
  for (const base of [process.cwd(), fileURLToPath(new URL('.', import.meta.url)), homedir()]) {
    try { return createRequire(join(base, 'noop.js')).resolve(name); } catch {}
  }
}
const playwrightPath = load('playwright') ?? load('playwright-core') ?? load('@playwright/test');
if (!playwrightPath) fail('Playwright not found. Nothing was checked.');
const { chromium } = createRequire(import.meta.url)(playwrightPath);

const out = resolve(opts.out);
mkdirSync(out, { recursive: true });
const browser = await chromium.launch().catch(() => chromium.launch({ channel: 'chrome' }));
const report = { url, checks: {} };
const INTERACTIVE = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=tab], [role=link], [tabindex="0"]';

// Runs in the page before its own scripts.
function instrument() {
  const label = (node) => {
    const el = node?.nodeType === 1 ? node : node?.parentElement;
    if (!el) return '(removed)';
    const text = (el.getAttribute('aria-label') || el.innerText || el.getAttribute('alt') || el.getAttribute('placeholder') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    return el.tagName.toLowerCase() + (el.id ? `#${el.id}` : '') + (text ? ` "${text}"` : '');
  };
  const box = (r) => [r.x, r.y, r.width, r.height].map(Math.round);
  window.__audit = { label, shifts: [] };
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      window.__audit.shifts.push({
        at: Math.round(e.startTime), score: +e.value.toFixed(4), afterInput: e.hadRecentInput,
        moved: e.sources.map((s) => ({ element: label(s.node), from: box(s.previousRect), to: box(s.currentRect) })),
      });
    }
  }).observe({ type: 'layout-shift', buffered: true });
}

// Late content must not be mistaken for the effect of a click, so wait for the DOM to go quiet.
async function settle(page) {
  await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
  await page.evaluate(() => new Promise((done) => {
    let timer;
    const observer = new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(finish, 1000); });
    const finish = () => { observer.disconnect(); done(); };
    timer = setTimeout(finish, 1000);
    setTimeout(finish, 6000);
    observer.observe(document, { childList: true, subtree: true, characterData: true, attributes: true });
  }));
}

async function open(width, height = 900, before) {
  const context = await browser.newContext({ viewport: { width, height }, storageState: opts['storage-state'] });
  const page = await context.newPage();
  page.errors = [];
  page.on('pageerror', (e) => page.errors.push(e.message));
  await page.addInitScript(instrument);
  await before?.(page, context);
  const response = await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  if (response && !response.ok()) throw new Error(`HTTP ${response.status()}`);
  await settle(page);
  return page;
}

const queue = [];
const only = opts.only?.split(',');
function check(name, run) {
  if (only && !only.includes(name)) return;
  report.checks[name] = null; // Holds the report order.
  queue.push({ name, run });
}
async function perform({ name, run }) {
  try {
    const findings = await run();
    report.checks[name] = { status: findings.length ? 'leads' : 'clear', findings };
  } catch (error) {
    report.checks[name] = { status: 'not run', reason: error.message.split('\n')[0] };
  }
}

for (const width of [390, 1440]) {
  check(`load-shift-${width}`, async () => {
    let frames;
    let loading = true;
    const page = await open(width, 900, async (p, context) => {
      const cdp = await context.newCDPSession(p);
      await cdp.send('Network.enable');
      await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
      await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 562, downloadThroughput: 180000, uploadThroughput: 84375 });
      frames = (async () => {
        for (let i = 0; loading && i < 20; i++) {
          await p.screenshot({ path: join(out, `load-${width}-${String(i).padStart(2, '0')}.png`) }).catch(() => {});
          await new Promise((r) => setTimeout(r, 400));
        }
      })();
    });
    loading = false;
    await frames;
    const shifts = await page.evaluate(() => window.__audit.shifts);
    const errors = page.errors.map((message) => ({ uncaughtError: message }));
    await page.context().close();
    return [...shifts, ...errors];
  });
}

check('overflow', async () => {
  const one = async (width) => {
    const page = await open(width);
    await page.screenshot({ path: join(out, `width-${width}.png`), fullPage: true });
    const wide = await page.evaluate(() => {
      const limit = document.documentElement.clientWidth;
      if (document.documentElement.scrollWidth <= limit) return null;
      return [...document.body.querySelectorAll('*')].filter((el) => el.getBoundingClientRect().right > limit + 1)
        .slice(0, 5).map(window.__audit.label);
    });
    await page.context().close();
    return wide ? [{ width, elements: wide }] : [];
  };
  const results = [];
  for (const pair of [[320, 375], [640, 768], [1024, 1440]]) results.push(...await Promise.all(pair.map(one)));
  return results.flat();
});

check('covered-controls', async () => {
  const page = await open(1440);
  const findings = [];
  for (const el of (await page.locator(INTERACTIVE).filter({ visible: true }).all()).slice(0, 40)) {
    if (await el.isDisabled()) continue;
    // A busy machine can use up the short limit, so only a named cover is believed first time.
    for (const timeout of [1000, 5000]) {
      try { await el.click({ trial: true, timeout }); break; } catch (error) {
        const cover = error.message.match(/<.*intercepts pointer events/)?.[0];
        if (!cover && timeout === 1000) continue;
        const why = cover ?? error.message.match(/not stable|outside of the viewport/)?.[0] ?? 'not clickable';
        findings.push({ element: await el.evaluate((n) => window.__audit.label(n)), why });
        break;
      }
    }
  }
  await page.context().close();
  return findings;
});

check('hover-shift', async () => {
  const page = await open(1440);
  const findings = [];
  const rects = () => page.evaluate(() => {
    const seen = [...document.body.querySelectorAll('*')].slice(0, 3000);
    window.__audit.seen ??= seen;
    return window.__audit.seen.map((el) => {
      const r = el.getBoundingClientRect();
      return [r.x + scrollX, r.y + scrollY, r.width, r.height];
    });
  });
  for (const el of (await page.locator(INTERACTIVE).filter({ visible: true }).all()).slice(0, 40)) {
    await page.mouse.move(0, 0);
    await el.scrollIntoViewIfNeeded().catch(() => {});
    await page.waitForTimeout(250);
    const before = await rects();
    try { await el.hover({ timeout: 1000 }); } catch { continue; }
    await page.waitForTimeout(300);
    const after = await rects();
    const moved = before.flatMap((b, i) => (b[2] && after[i][2] && Math.hypot(b[0] - after[i][0], b[1] - after[i][1]) >= 1 ? [i] : []));
    const outside = await el.evaluate((node, ids) => ids.map((i) => window.__audit.seen[i])
      .filter((n) => !node.contains(n) && !n.contains(node)).slice(0, 5).map(window.__audit.label), moved);
    if (outside.length) findings.push({ hovering: await el.evaluate((n) => window.__audit.label(n)), moves: outside });
  }
  await page.context().close();
  return findings;
});

check('focus', async () => {
  const page = await open(1440);
  const findings = [];
  report.tabOrder = [];
  const first = [];
  for (let i = 0; i < 60; i++) {
    await page.keyboard.press('Tab');
    await page.waitForTimeout(200);
    const handle = await page.evaluateHandle(() => document.activeElement);
    const info = await handle.evaluate((el) => {
      if (!el || el === document.body) return null;
      const r = el.getBoundingClientRect();
      const again = !!el.__auditSeen;
      el.__auditSeen = true;
      const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
      // The ring may be drawn on a wrapping row, so watch small ancestors too.
      let ring = r;
      for (let up = el.parentElement, n = 0; up && n < 3; up = up.parentElement, n++) {
        const b = up.getBoundingClientRect();
        if (b.height > 160) break;
        const x = Math.min(ring.x, b.x), y = Math.min(ring.y, b.y);
        ring = new DOMRect(x, y, Math.max(ring.right, b.right) - x, Math.max(ring.bottom, b.bottom) - y);
      }
      return { again, ring: { x: ring.x, y: ring.y, w: ring.width, h: ring.height }, label: window.__audit.label(el), x: r.x, y: r.y, w: r.width, h: r.height, covered: !!top && !el.contains(top) && !top.contains(el) && !el.labels?.length };
    });
    if (!info || info.again) break;
    report.tabOrder.push(info.label);
    if (!info.w || !info.h) { findings.push({ element: info.label, problem: 'focus lands on something with no size' }); continue; }
    if (info.covered) findings.push({ element: info.label, problem: 'focused element is covered' });
    const { ring } = info;
    const x = Math.max(0, ring.x - 8), y = Math.max(0, ring.y - 8);
    const clip = { x, y, width: Math.min(1440 - x, ring.w + 16), height: Math.min(900 - y, ring.h + 16) };
    if (clip.width <= 0 || clip.height <= 0) { findings.push({ element: info.label, problem: 'focus lands off screen' }); continue; }
    const focused = await page.screenshot({ clip });
    await handle.evaluate((el) => el.blur());
    await page.waitForTimeout(200);
    if (focused.equals(await page.screenshot({ clip }))) findings.push({ element: info.label, problem: 'no visible change on focus' });
    await handle.evaluate((el) => el.focus({ focusVisible: true, preventScroll: true }));
    first.push(info.label);
  }
  if (!first.length && await page.locator(INTERACTIVE).filter({ visible: true }).count()) findings.push({ problem: 'no control is reachable with Tab' });
  await page.context().close();
  return findings;
});

const snapshot = (page) => page.evaluate(() => ({
  url: location.href,
  selected: [...document.querySelectorAll('[aria-selected=true], [aria-current]:not([aria-current=false]), [aria-pressed=true], input:checked')].map(window.__audit.label),
  dialogs: [...document.querySelectorAll('dialog[open], [role=dialog], [role=alertdialog]')].filter((d) => d.checkVisibility()).length,
  text: document.body.innerText,
}));

for (const selector of opts.row) {
  check(`row ${selector}`, async () => {
    const page = await open(1440);
    const row = page.locator(selector).first();
    await row.scrollIntoViewIfNeeded({ timeout: 5000 });
    const before = await snapshot(page);
    const point = await row.evaluate((el) => {
      const r = el.getBoundingClientRect();
      const inner = [...el.querySelectorAll('a, button, input, select')].map((n) => n.getBoundingClientRect());
      const y = r.y + r.height / 2;
      for (const f of [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8]) {
        const x = r.x + r.width * f;
        const small = inner.some((b) => x >= b.left && x <= b.right && y >= b.top && y <= b.bottom && b.width < r.width * 0.8);
        if (!small) return { x, y };
      }
      return null;
    });
    if (!point) throw new Error('No free point on the row to click.');
    await page.mouse.click(point.x, point.y);
    await page.waitForTimeout(1000);
    const after = await snapshot(page);
    await page.context().close();
    return JSON.stringify(before) === JSON.stringify(after) ? [{ row: selector, problem: 'clicking the row body did nothing' }] : [];
  });
}

for (const selector of opts.state) {
  check(`state ${selector}`, async () => {
    const page = await open(1440);
    const initial = await snapshot(page);
    await page.locator(selector).first().click({ timeout: 5000 });
    await page.waitForTimeout(800);
    const chosen = await snapshot(page);
    if (JSON.stringify(initial) === JSON.stringify(chosen)) throw new Error('The click changed nothing, so there was no state to test.');
    await page.reload({ waitUntil: 'load' });
    await settle(page);
    const reloaded = await snapshot(page);
    await page.context().close();
    const findings = [];
    const tracked = initial.selected.join() !== chosen.selected.join() ? 'selected' : 'text';
    if (String(chosen[tracked]) !== String(reloaded[tracked])) findings.push({ control: selector, problem: `${tracked} state lost on refresh` });
    if (initial.url === chosen.url) findings.push({ control: selector, problem: 'URL did not change, so the view cannot be shared' });
    return findings;
  });
}

for (const selector of opts.click) {
  check(`click ${selector}`, async () => {
    const page = await open(1440);
    await page.evaluate(() => { window.__audit.shifts.length = 0; });
    await page.locator(selector).first().click({ timeout: 5000 });
    await page.waitForTimeout(1200);
    await page.screenshot({ path: join(out, `click-${opts.click.indexOf(selector)}.png`) });
    const shifts = await page.evaluate(() => window.__audit.shifts);
    const { dialogs } = await snapshot(page);
    await page.context().close();
    return dialogs > 1 ? [{ openDialogs: dialogs }, ...shifts] : shifts;
  });
}

check('axe', async () => {
  const axe = load('axe-core');
  if (!axe) throw new Error('axe-core is not installed in this project.');
  const page = await open(1440);
  await page.evaluate(readFileSync(axe, 'utf8'));
  const { violations } = await page.evaluate(() => window.axe.run());
  await page.context().close();
  return violations.map((v) => ({ id: v.id, impact: v.impact, help: v.help, targets: v.nodes.slice(0, 5).map((n) => n.target.join(' ')) }));
});

check('wiring', async () => {
  const page = await open(1440);
  const wiring = await page.evaluate((sel) => [...document.querySelectorAll(`${sel}, h1, h2, h3`)].map((el) => {
    const name = (el.getAttribute('aria-label') || el.labels?.[0]?.innerText || el.innerText || el.name || el.placeholder || '').trim().replace(/\s+/g, ' ');
    return [el.tagName.toLowerCase(), name, el.getAttribute('href') ?? ''].join(' | ');
  }), INTERACTIVE);
  await page.context().close();
  writeFileSync(join(out, 'wiring.json'), JSON.stringify(wiring, null, 2));
  if (!opts.compare) return [];
  const left = [...wiring];
  return JSON.parse(readFileSync(join(resolve(opts.compare), 'wiring.json'), 'utf8')).flatMap((item) => {
    const i = left.indexOf(item);
    if (i < 0) return [{ missing: item }];
    left.splice(i, 1);
    return [];
  });
});

// Throttled loads run alone so other checks can't skew their timing.
for (const job of queue.filter((j) => j.name.startsWith('load-shift'))) await perform(job);
const rest = queue.filter((j) => !j.name.startsWith('load-shift'));
await Promise.all(Array.from({ length: 4 }, async () => { while (rest.length) await perform(rest.shift()); }));

if (!queue.length) fail(`No check matches --only ${opts.only}.`);
await browser.close();
writeFileSync(join(out, 'report.json'), JSON.stringify(report, null, 2));
for (const [name, { status, findings, reason }] of Object.entries(report.checks)) {
  console.log(`${status.toUpperCase().padEnd(8)} ${name}${reason ? `: ${reason}` : ''}`);
  for (const finding of findings ?? []) console.log(`         ${JSON.stringify(finding).slice(0, 300)}`);
}
console.log(`\nFull report and screenshots: ${out}`);
