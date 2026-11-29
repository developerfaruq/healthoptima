import { describe, expect, it } from 'vitest';
import request from 'supertest';
import { createApp } from '../apps/api/src/app.js';
import { openDatabase } from '../apps/api/src/platform/database.js';
import { readEnv } from '../apps/api/src/platform/env.js';
import { healthSchema, importSchema, resultSchema } from '../packages/shared/src/index.js';

describe('service boundary', () => {
  it('checks SQLite and returns the documented outage response after closing it', async () => {
    const db = openDatabase(':memory:');
    const app = createApp(db.probe);
    try {
      const ok = await request(app).get('/api/health').expect(200);
      expect(healthSchema.parse(ok.body).status).toBe('ok');
    } finally {
      db.close();
    }
    const unavailable = await request(app).get('/api/health').expect(503);
    expect(healthSchema.parse(unavailable.body).status).toBe('unavailable');
  });
  it('publishes the health specification and distinguishes missing API routes', async () => {
    const app = createApp(async () => {});
    const spec = await request(app).get('/api/openapi.json').expect(200);
    expect(spec.body.paths['/api/health'].get.responses).toHaveProperty('503');
    await request(app).get('/api/health/ready').expect(503);
    await request(app).get('/api/other').expect('X-Content-Type-Options', 'nosniff').expect(404);
    await request(createApp(async () => {}, '/missing-static-root'))
      .get('/api/health')
      .expect('X-Frame-Options', 'DENY')
      .expect('Content-Security-Policy', /frame-ancestors 'none'/)
      .expect(200);
  });
  it('validates environment at startup', () => {
    expect(readEnv({}).PORT).toBe(3100);
    for (const env of [
      { PORT: '0' },
      { PORT: '3.5' },
      { PORT: '65536' },
      { NODE_ENV: 'prod' },
      { SQLITE_PATH: ' ' },
    ]) {
      expect(() => readEnv(env)).toThrow();
    }
  });
});

// Isolated contract fixture. No fixture is loaded by the application.
const source = {
  category: 'official_synthetic',
  title: 'Test source',
  locator: 'fixture',
  version: 'test',
  attribution: 'Test',
};
const result = {
  id: 'fixture',
  question: 'Test question?',
  metric: 'value',
  value: 0,
  unit: 'weeks',
  period: { start: '2020-01-01', end: '2020-03-31' },
  geography: 'fixture',
  filters: {},
  grain: 'region-quarter',
  observations: 1,
  method: 'mean',
  denominator: 'one record',
  weighting: 'equal records',
  source,
  assumptions: ['fixture'],
  limitations: ['fixture'],
};
const batch = {
  schemaVersion: 1,
  analysisVersion: 'test',
  analyst: 'fixture',
  producedAt: '2026-01-01T00:00:00Z',
  results: [result],
  recommendations: [],
};
describe('analyst handoff', () => {
  it('accepts a versioned batch and rejects duplicate IDs or missing provenance', () => {
    expect(importSchema.safeParse(batch).success).toBe(true);
    expect(importSchema.safeParse({ ...batch, results: [result, result] }).success).toBe(false);
    expect(resultSchema.safeParse({ ...result, source: undefined }).success).toBe(false);
    expect(
      resultSchema.safeParse({ ...result, period: { start: '2021-01-01', end: '2020-01-01' } })
        .success,
    ).toBe(false);
  });
  it('requires estimates to identify inputs, formula and their sources', () => {
    const estimate = { ...result, source: { ...source, category: 'hypothetical' } };
    expect(resultSchema.safeParse(estimate).success).toBe(false);
    const scenario = { formula: 'a', inputs: [{ name: 'a', value: 0, unit: 'weeks', source }] };
    expect(resultSchema.safeParse({ ...estimate, scenario }).success).toBe(true);
    expect(resultSchema.safeParse({ ...result, scenario }).success).toBe(false);
  });
  it('requires recommendation evidence to resolve within the same import', () => {
    const recommendation = {
      id: 'test',
      problem: 'test',
      evidenceIds: ['fixture'],
      metric: 'value',
      priority: 'low',
      priorityRationale: 'fixture',
      rule: 'fixture',
      proposedAction: 'test',
      expectedBenefit: 'test',
      source,
      assumptions: ['test'],
      limitations: ['test'],
    };
    expect(importSchema.safeParse({ ...batch, recommendations: [recommendation] }).success).toBe(
      true,
    );
    expect(
      importSchema.safeParse({
        ...batch,
        recommendations: [{ ...recommendation, evidenceIds: ['missing'] }],
      }).success,
    ).toBe(false);
  });
});
