import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { resolve, join } from 'node:path';
import assert from 'node:assert/strict';

const root = resolve(import.meta.dirname, '..');
const dist = join(root, 'dist');
function files(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap(item => item.isDirectory() ? files(join(dir, item.name)) : [join(dir, item.name)]);
}
const pages = files(dist).filter(path => path.endsWith('.html') && !path.endsWith('/404.html'));
const required = ['/', '/installation/', '/models/', '/neurons/', '/populations/', '/network/', '/adaptation/', '/evaluation/', '/reproducibility/', '/troubleshooting/', '/datasets/', '/api/', '/api/models/', '/api/step/', '/api/runtime/', '/api/network/', '/api/adaptation/', '/api/data/', '/api/evaluate/', '/axobench/error-anatomy/', '/axobench/skill/', '/axobench-api/metric-set/', '/axobench-api/hub/'];
for (const path of required) assert(existsSync(join(dist, path, 'index.html')), `Missing page: ${path}`);
// First-generation pages and training guides stay removed.
const removed = ['/training/', '/inference/', '/connected-populations/', '/history-scan/', '/sparse-events/', '/cuda-graphs/', '/api/connected-population/', '/api/lite/', '/api/mamba/', '/api/connectors/', '/api/training/', '/api/cli/'];
for (const path of removed) assert(!existsSync(join(dist, path, 'index.html')), `Removed page is built: ${path}`);
assert.equal(readFileSync(join(dist, 'CNAME'), 'utf8').trim(), 'axo.axym.org');
assert(existsSync(join(dist, 'pagefind/pagefind.js')), 'Search index missing');
assert(!existsSync(join(dist, 'report/main.pdf')), 'The report PDF must not be self-hosted');
assert(readFileSync(join(dist, 'index.html'), 'utf8').includes('class="overview-figure"'), 'Comparison figure missing from the overview');
for (const name of ['central-comparison.svg', 'central-comparison-dark.svg', 'central-comparison.png']) assert(existsSync(join(dist, 'figures', name)), `figures/${name} missing`);
assert(readFileSync(join(dist, 'sitemap.xml'), 'utf8').includes('https://axo.axym.org/api/'), 'API omitted from sitemap');
assert(!existsSync(join(dist,'brand/axym-logo.svg')), 'Axym logo asset must not be deployed');
assert(!existsSync(join(dist,'brand/axym-logo-192.png')), 'Axym touch logo must not be deployed');
assert(!existsSync(join(dist,'favicon.svg')), 'Axym logo favicon must not be deployed');
assert(!existsSync(join(dist,'favicon.ico')), 'Axym logo favicon must not be deployed');
let codeBlocks = 0;
const errors = [];
const stale = /create_population|AxoSimLite|AxoSimPopulation|AxoMamba|SupportP4|axosim-setup|axosim-evaluate-model|ConnectedPopulation|HistoryScan/;
for (const file of pages) {
  const html = readFileSync(file, 'utf8');
  const route = '/' + file.slice(dist.length+1).replace(/index\.html$/, '');
  assert(!html.includes('axym-logo'), `${route}: Axym logo remains in rendered HTML`);
  assert(!html.includes('rel="icon"'), `${route}: logo favicon remains in rendered HTML`);
  assert(!html.includes('rel="apple-touch-icon"'), `${route}: touch logo remains in rendered HTML`);
  assert.equal((html.match(/<h1\b/g)||[]).length, 1, `${route}: expected one h1`);
  assert(html.includes('data-pagefind-body'), `${route}: not indexed`);
  if (stale.test(html)) errors.push(`${route}: first-generation API name ${html.match(stale)[0]}`);
  assert(html.includes(`href="https://axo.axym.org${route}"`), `${route}: canonical mismatch`);
  for (const match of html.matchAll(/(?:href|src)="(\/[^"<>]*)"/g)) {
    const raw = match[1].replaceAll('&amp;', '&');
    const url = new URL(raw, 'https://axo.axym.org');
    let destination = join(dist, decodeURIComponent(url.pathname));
    if (url.pathname.endsWith('/')) destination = join(destination, 'index.html');
    if (!existsSync(destination)) { errors.push(`${route}: missing ${raw}`); continue; }
    if (url.hash && destination.endsWith('.html')) {
      const target = readFileSync(destination, 'utf8');
      const id = decodeURIComponent(url.hash.slice(1));
      if (!target.includes(`id="${id}"`)) errors.push(`${route}: missing anchor ${raw}`);
    }
  }
  const pres = [...html.matchAll(/<pre\b[^>]*>([\s\S]*?)<\/pre>/g)];
  codeBlocks += pres.length;
  for (const pre of pres) {
    if (!pre[0].includes('astro-code')) errors.push(`${route}: unhighlighted code block`);
  }
}
assert.equal(errors.length, 0, errors.join('\n'));
assert(codeBlocks >= 20, `Only ${codeBlocks} code blocks; lifecycle documentation incomplete`);
console.log(`Verified ${pages.length} routes, ${codeBlocks} highlighted code blocks, internal links/anchors, canonical URLs, removed pages, figure, and search index.`);
