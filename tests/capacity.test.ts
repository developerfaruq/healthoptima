import { existsSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import request from 'supertest';
import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import {
  buildReview,
  recordMean,
  reviewSchema,
  decisionSummary,
} from '../packages/shared/src/index.js';
import { createApp } from '../apps/api/src/app.js';
import { openDatabase } from '../apps/api/src/platform/database.js';

const row = (period: string, wait: number, observations = 2) => ({
  period,
  phase: 'test',
  observations,
  elective_wait_weeks: wait,
  icu_occupancy_pct: 70,
  ed_4hr_pct: 80,
});
it('weights regional records and uses only the requested number of consecutive quarters', () => {
  expect(recordMean([row('2019 Q1', 2), row('2019 Q2', 6, 6)]).elective_wait_weeks).toBe(5);
  const rows = [row('2019 Q4', 5), row('2020 Q1', 4), row('2020 Q2', 7)];
  expect(buildReview(rows, 2).recommendation.priority).toBe('Medium');
  expect(buildReview(rows, 1).recommendation.priority).toBe('High');
  expect(buildReview(rows.slice(0, 2), 2).recommendation.priority).toBe('Routine');
});
it('returns actionable dataset unavailability on a fresh SQLite database', async () => {
  const data = openDatabase(':memory:');
  try {
    await request(createApp(data.probe, undefined, data.db))
      .get('/api/countries')
      .expect(503);
  } finally {
    data.close();
  }
});
const officialAvailable =
  existsSync('data/raw/fact_health_performance.csv') &&
  existsSync('docs/DATA_DICTIONARY.md') &&
  existsSync('.venv/bin/python');
describe.skipIf(!officialAvailable)('fresh official import and HTTP results', () => {
  let data: ReturnType<typeof openDatabase>;
  let app: ReturnType<typeof createApp>;
  let folder: string;
  beforeAll(() => {
    folder = mkdtempSync(join(tmpdir(), 'healthoptima-test-'));
    const path = join(folder, 'analytics.sqlite');
    for (let i = 0; i < 2; i++)
      execFileSync('.venv/bin/python', ['analysis/scripts/official.py', 'ingest', '--db', path]);
    data = openDatabase(path);
    app = createApp(data.probe, undefined, data.db);
  }, 60000);
  afterAll(async () => {
    data?.close();
    if (folder)
      await (await import('node:fs/promises')).rm(folder, { recursive: true, force: true });
  });
  it('retains source grains and matches phase means, temporal extremes and survey correlation', async () => {
    const catalog = (await request(app).get('/api/countries').expect(200)).body;
    expect(catalog.countries).toHaveLength(32);
    const phases = (await request(app).get('/api/recovery').expect(200)).body.phases as {
      phase: string;
      elective_wait_weeks: number;
    }[];
    const means = phases.map((p) => p.elective_wait_weeks);
    [9.15, 15.16, 15.03, 12.24].forEach((v, i) => expect(means[i]).toBeCloseTo(v, 2));
    const r = reviewSchema.parse((await request(app).get('/api/capacity').expect(200)).body);
    const ed = r.series.reduce((a, b) => (a.ed_4hr_pct < b.ed_4hr_pct ? a : b));
    const icu = r.series.reduce((a, b) => (a.icu_occupancy_pct > b.icu_occupancy_pct ? a : b));
    expect([ed.period, icu.period]).toEqual(['2022 Q3', '2021 Q1']);
    expect(ed.ed_4hr_pct).toBeCloseTo(64.642, 3);
    expect(icu.icu_occupancy_pct).toBeCloseTo(84.358, 3);
    const manifest = (await request(app).get('/api/datasets/status').expect(200)).body;
    expect(manifest.records).toMatchObject({ fact_health_performance: 5936, workforce: 1484 });
    expect(manifest.vacancyBurnoutPearson).toBeCloseTo(0.579804, 6);
    const peak = (
      await request(app).get('/api/workforce?country=ALL').expect(200)
    ).body.years.reduce((a: { burnout_index: number }, b: { burnout_index: number }) =>
      a.burnout_index > b.burnout_index ? a : b,
    );
    expect(peak.year).toBe(2022);
    expect(peak.burnout_index).toBeCloseTo(72.26, 3);
  });
  it('scopes baseline, chart, recommendation and exhibit to the selected geography and quarter', async () => {
    const r = reviewSchema.parse(
      (
        await request(app)
          .get('/api/capacity?country=GBR&period=2021%20Q1&persistence=3')
          .expect(200)
      ).body,
    );
    expect(r.country.name).toBe('United Kingdom');
    expect(r.series).toHaveLength(13);
    expect(r.current.observations).toBe(12);
    expect(r.baseline.observations).toBe(48);
    expect(r.current.period).toBe('2021 Q1');
    expect(r.recommendation.persistence).toBe(3);
    expect(decisionSummary(r)).toContain(r.context.version);
    for (const query of [
      'country=ZZZ',
      'period=2025%20Q1',
      'persistence=0',
      'country=GBR&country=USA',
    ]) {
      await request(app)
        .get('/api/capacity?' + query)
        .expect(query === 'country=ZZZ' ? 404 : 400);
    }
  });
});
