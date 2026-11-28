import { Router } from 'express';
import { z } from 'zod';
import { sql } from 'drizzle-orm';
import {
  buildReview,
  quarterSchema,
  recordMean,
  countrySchema,
  catalogSchema,
  reviewSchema,
} from '@healthoptima/shared';
import type { openDatabase } from '../../platform/database.js';

type Store = ReturnType<typeof openDatabase>['db'];
const selection = z
  .object({
    country: z
      .string()
      .regex(/^[A-Z]{3}$/)
      .default('ALL'),
  })
  .strict();
const reviewSelection = selection.extend({
  period: z
    .string()
    .regex(/^202[0-4] Q[1-4]$/)
    .default('2024 Q4'),
  persistence: z.coerce.number().int().min(1).max(4).default(2),
});
const context = (version: string) => ({
  category: 'official_synthetic' as const,
  source: 'fact_health_performance.csv · health_system.csv · date.csv · country.csv',
  version,
  method:
    'Unweighted mean of regional records. The 2019 baseline pools all four quarters. Elective waits average regional medians. ED and ICU differences use percentage points.',
});
export function capacityRouter(db: Store) {
  const router = Router();
  router.use(
    ['/countries', '/datasets/status', '/workforce', '/capacity', '/recovery'],
    async (_req, res, next) => {
      const schema = await db.all(
        sql`SELECT name FROM sqlite_master WHERE type='table' AND name='release'`,
      );
      if (
        !schema.length ||
        !(await db.all(sql`SELECT singleton FROM release WHERE singleton=1`)).length
      ) {
        res.status(503).json({ error: 'Official dataset awaiting initialization and ingestion.' });
        return;
      }
      next();
    },
  );
  router.get('/datasets/status', async (_req, res) => {
    const row = await db.get<{ manifest: string }>(
      sql`SELECT manifest FROM release WHERE singleton=1`,
    );
    res.json(JSON.parse(row.manifest));
  });
  router.get('/countries', async (_req, res) => {
    const countries = await db.all(sql`SELECT iso3,name FROM countries ORDER BY name`);
    const periods = await db.all<{ period: string }>(
      sql`SELECT period FROM capacity WHERE iso3='ALL' AND period>='2020 Q1' ORDER BY period`,
    );
    const row = await db.get<{ version: string }>(
      sql`SELECT json_extract(manifest,'$.version') AS version FROM release`,
    );
    res.json(
      catalogSchema.parse({
        countries,
        periods: periods.map((p) => p.period),
        context: context(row.version),
      }),
    );
  });
  router.get('/workforce', async (req, res) => {
    const input = selection.safeParse(req.query);
    if (!input.success) {
      res.status(400).json({ error: 'Invalid country' });
      return;
    }
    const rows = await db.all<{
      version: string;
      year: number;
      observations: number;
      burnout_index: number;
      vacancy_rate_pct: number;
    }>(
      sql`SELECT w.*,json_extract(r.manifest,'$.version') AS version FROM workforce_summary w CROSS JOIN release r WHERE iso3=${input.data.country} ORDER BY year`,
    );
    if (!rows[0]) {
      res.status(404).json({ error: 'Unknown country' });
      return;
    }
    res.json({
      country: input.data.country,
      context: {
        ...context(rows[0].version),
        source: 'workforce.csv · country.csv',
        method:
          'Unweighted regional annual Q4 surveys; burnout in index points and vacancies in percent.',
      },
      years: rows.map(({ year, observations, burnout_index, vacancy_rate_pct }) => ({
        year,
        observations,
        burnout_index,
        vacancy_rate_pct,
      })),
    });
  });
  for (const route of ['capacity', 'recovery'] as const) {
    router.get('/' + route, async (req, res) => {
      const input = (route === 'capacity' ? reviewSelection : selection).safeParse(req.query);
      if (!input.success) {
        res.status(400).json({ error: 'Invalid country, period or persistence setting.' });
        return;
      }
      const { country } = input.data;
      const period = 'period' in input.data ? String(input.data.period) : '2024 Q4';
      const rows = await db.all<{
        version: string;
        name: string;
      }>(sql`SELECT c.*,coalesce(n.name,'All countries') AS name,json_extract(r.manifest,'$.version') AS version
        FROM capacity c CROSS JOIN release r LEFT JOIN countries n ON n.iso3=c.iso3 WHERE c.iso3=${country} AND c.period<=${period} ORDER BY c.period`);
      const head = rows[0];
      if (!head) {
        res.status(404).json({ error: 'Country outside the official dataset.' });
        return;
      }
      const series = z.array(quarterSchema).parse(rows);
      const scope = {
        country: countrySchema.parse({ iso3: country, name: head.name }),
        context: context(head.version),
      };
      if (route === 'recovery') {
        const phases = [...new Set(series.map((q) => q.phase))].map((phase) => ({
          phase,
          ...recordMean(series.filter((q) => q.phase === phase)),
        }));
        res.json({ ...scope, phases });
        return;
      }
      const review = buildReview(
        series,
        'persistence' in input.data ? Number(input.data.persistence) : 2,
      );
      res.json(reviewSchema.parse({ ...scope, series, ...review }));
    });
  }
  return router;
}
