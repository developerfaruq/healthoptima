import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import request from 'supertest';
import { describe, expect, it } from 'vitest';
import { createApp } from '../apps/api/src/app.js';
import { openDatabase } from '../apps/api/src/platform/database.js';
import {
  decisionSummary,
  intelligenceView,
  intelligenceResponse,
  reviewSchema,
} from '../packages/shared/src/index.js';

describe.skipIf(!existsSync('.venv/bin/python'))('fabricated public snapshot', () => {
  it('reproduces the snapshot and serves all views only in the matching mode', async () => {
    const folder = mkdtempSync(join(tmpdir(), 'healthoptima-demo-test-'));
    try {
      const paths = ['first.sqlite', 'second.sqlite'].map((name) => join(folder, name));
      for (const path of paths)
        execFileSync('.venv/bin/python', ['analysis/scripts/demo.py', '--db', path]);
      const [first, second] = paths;
      if (!first || !second) throw new Error('Test snapshot paths unavailable');
      expect(readFileSync(first).equals(readFileSync(second))).toBe(true);
      const data = openDatabase(first);
      try {
        const demo = request(createApp(data.probe, undefined, data.db, 'demo'));
        await demo.get('/api/config').expect(200, { mode: 'demo' });
        await demo.get('/api/health/ready').expect(200);
        const release = (await demo.get('/api/datasets/status').expect(200)).body;
        expect(release).toMatchObject({
          category: 'demo_synthetic',
          records: { country: 9, health_system: 27, fact_health_performance: 756, workforce: 189 },
        });
        expect(release.version).toMatch(/^demo-/);
        const review = reviewSchema.parse(
          (await demo.get('/api/capacity?country=GBR').expect(200)).body,
        );
        expect(review.context.category).toBe('demo_synthetic');
        expect(review.series).toHaveLength(28);
        expect(review.recommendation.metric).toBe('elective_wait_weeks');
        expect(decisionSummary(review)).toMatch(/Demonstration data.*Proposed management action/);
        for (const view of intelligenceView.options) {
          const response = await demo.get('/api/intelligence/' + view).expect(200);
          const snapshot = intelligenceResponse.parse(response.body);
          expect(snapshot.context.category).toBe('demo_synthetic');
          expect(snapshot.tables.every((table) => table.rows.length > 0)).toBe(true);
        }
        const workforce = (
          await demo.get('/api/intelligence/workforce?country=GBR&year=2024').expect(200)
        ).body;
        expect(workforce.pairing.observations).toBe(3);
        expect(
          workforce.surveys.every((row: { system_code: string }) =>
            row.system_code.startsWith('DEMO-'),
          ),
        ).toBe(true);
        await demo.get('/api/intelligence/sustainability').expect(404);
        const official = request(createApp(data.probe, undefined, data.db, 'official'));
        await official.get('/api/health').expect(200);
        await official.get('/api/health/ready').expect(503);
        await official.get('/api/capacity').expect(503);
        await official.get('/api/intelligence/workforce').expect(503);
      } finally {
        data.close();
      }
    } finally {
      rmSync(folder, { recursive: true, force: true });
    }
  }, 60000);
});
