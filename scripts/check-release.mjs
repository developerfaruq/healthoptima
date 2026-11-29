import assert from 'node:assert/strict';
import process from 'node:process';
import { setTimeout as delay } from 'node:timers/promises';

const base = new globalThis.URL(process.argv[2] ?? 'http://127.0.0.1:13100');
const get = (path) =>
  globalThis.fetch(new globalThis.URL(path, base), {
    signal: globalThis.AbortSignal.timeout(5000),
  });

async function status(path, expected) {
  const response = await get(path);
  assert.equal(response.status, expected, path);
  return response;
}

for (let attempt = 0; ; attempt += 1) {
  if (
    await get('/api/health/ready').then(
      (response) => response.ok,
      () => false,
    )
  )
    break;
  if (attempt === 30) throw new Error('Configured snapshot readiness did not reach HTTP 200.');
  await delay(250);
}
await status('/api/health', 200);
const shell = await status('/', 200);
assert.match(shell.headers.get('content-security-policy') ?? '', /frame-ancestors 'none'/);
assert.equal(shell.headers.get('x-content-type-options'), 'nosniff');
assert.equal(shell.headers.get('x-frame-options'), 'DENY');
const script = (await shell.text()).match(/src="(\/assets\/[^"]+\.js)"/)?.[1];
assert.ok(script, 'Compiled JavaScript entry');
await status(script, 200);
for (const path of [
  '/data/raw/country.csv',
  '/data/external/nhs-eric',
  '/data/processed/external-private.json',
  '/healthoptima.sqlite',
  '/data/processed/healthoptima-demo.sqlite',
  '/data/processed/healthoptima-competition.sqlite',
  '/data/processed/healthoptima-competition.sqlite.sha256',
  '/data/healthoptima.sqlite',
  '/api/intelligence/sustainability',
])
  await status(path, 404);
await status('/api/intelligence/workforce?country=GBR&year=2025', 400);
await status('/api/capacity?country=GBR&country=CAN', 400);
const report = await (await status('/api/datasets/status', 200)).json();
const { mode } = await (await status('/api/config', 200)).json();
assert.ok(mode === 'demo' || mode === 'official');
const category = mode === 'demo' ? 'demo_synthetic' : 'official_synthetic';
assert.equal(report.category, category);
assert.equal(report.records.workforce, mode === 'demo' ? 189 : 1484);

const views = [
  '/api/capacity?country=GBR',
  '/api/intelligence/recovery',
  '/api/intelligence/benchmark',
  '/api/intelligence/expenditure',
  '/api/intelligence/workforce',
  '/api/intelligence/workforce?country=GBR&year=2024',
  '/api/intelligence/disease',
];
const concurrency = 12;
const samples = 240;
const timings = [];
const start = globalThis.performance.now();
await Promise.all(
  Array.from({ length: concurrency }, (_, worker) =>
    (async () => {
      for (let index = worker; index < samples; index += concurrency) {
        const before = globalThis.performance.now();
        const response = await status(views[index % views.length], 200);
        const payload = await response.json();
        assert.equal(payload.context.category, category);
        timings.push(globalThis.performance.now() - before);
      }
    })(),
  ),
);
timings.sort((a, b) => a - b);
process.stdout.write(
  JSON.stringify({
    mode,
    samples,
    concurrency,
    durationMs: Math.round(globalThis.performance.now() - start),
    p95Ms: Number(timings[Math.ceil(samples * 0.95) - 1].toFixed(2)),
    maxMs: Number(timings.at(-1).toFixed(2)),
    version: report.version,
  }) + '\n',
);
