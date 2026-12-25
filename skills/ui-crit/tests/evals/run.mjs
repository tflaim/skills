#!/usr/bin/env node
// Checks that runtime-audit.mjs reports every planted behavior in slop.html and none in clean.html.
import { execFile } from 'node:child_process';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';

const here = (path) => fileURLToPath(new URL(path, import.meta.url));
const temp = mkdtempSync(join(tmpdir(), 'ui-crit-'));
const run = promisify(execFile);
const audit = async (name, ...extra) => {
  const out = join(temp, `${name}${extra.length ? '-compare' : ''}`);
  const { stdout } = await run(process.execPath, [here('../../scripts/runtime-audit.mjs'), new URL(`fixtures/${name}.html`, import.meta.url).href,
    '--out', out, '--row', '.row', '--state', '#late', '--click', '#add', ...extra]);
  console.log(stdout);
  return JSON.parse(readFileSync(join(out, 'report.json'), 'utf8')).checks;
};
const [slop, clean] = await Promise.all([audit('slop'), audit('clean')]);
const swapped = await audit('clean', '--only', 'wiring', '--compare', join(temp, 'slop'));
const expected = ['load-shift-390', 'load-shift-1440', 'overflow', 'covered-controls', 'hover-shift', 'focus', 'row .row', 'state #late', 'click #add'];
const bad = expected.flatMap((name) => [
  ...(slop[name]?.status === 'leads' ? [] : [`slop.html: ${name} was ${slop[name]?.status}`]),
  ...(clean[name]?.status === 'clear' ? [] : [`clean.html: ${name} was ${clean[name]?.status}`]),
]);
if (swapped.wiring.status !== 'leads') bad.push('--compare missed the removed controls');
console.log(bad.length ? `\nFAIL\n${bad.join('\n')}` : `\nPASS: ${expected.length} behaviors found in slop.html, none in clean.html, wiring loss detected`);
process.exit(bad.length ? 1 : 0);
