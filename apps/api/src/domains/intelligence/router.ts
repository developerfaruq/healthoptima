import { Router } from 'express';
import { sql } from 'drizzle-orm';
import {
  intelligenceFilters,
  type AnalyticalCategory,
  intelligenceResponse,
  intelligenceSnapshot,
  intelligenceView,
  surveyCorrelation,
} from '@healthoptima/shared';
import type { openDatabase } from '../../platform/database.js';

export function intelligenceRouter(
  db: ReturnType<typeof openDatabase>['db'],
  category: AnalyticalCategory,
) {
  const router = Router();
  router.get('/:view', async (req, res) => {
    const view = intelligenceView.safeParse(req.params.view);
    if (!view.success) {
      res.status(404).json({ error: 'Unknown intelligence view.' });
      return;
    }
    const filters = intelligenceFilters.safeParse(req.query);
    if (!filters.success || (view.data !== 'workforce' && Object.keys(req.query).length)) {
      res
        .status(400)
        .json({ error: 'Country and survey year filters apply to the workforce scatter.' });
      return;
    }
    const [ready] = await db.all(
      sql`SELECT name FROM sqlite_master WHERE type='table' AND name='intelligence'`,
    );
    const [row] = ready
      ? await db.all<{ payload: string }>(
          sql`SELECT payload FROM intelligence WHERE view=${view.data}`,
        )
      : [];
    if (!row) {
      res.status(503).json({ error: 'The configured intelligence view is unavailable.' });
      return;
    }
    const snapshot = intelligenceSnapshot.parse(JSON.parse(row.payload));
    if (
      snapshot.context.category !== category ||
      snapshot.context.version !== res.locals.releaseVersion
    ) {
      res
        .status(503)
        .json({ error: 'Intelligence provenance does not match the configured snapshot.' });
      return;
    }
    const { country, year } = filters.data;
    if (country !== 'ALL' && !snapshot.surveys.some((survey) => survey.iso3 === country)) {
      res.status(404).json({ error: 'Country outside the selected dataset.' });
      return;
    }
    const surveys = snapshot.surveys.filter(
      (survey) => (country === 'ALL' || survey.iso3 === country) && (!year || year === survey.year),
    );
    res.json(
      intelligenceResponse.parse({ ...snapshot, surveys, pairing: surveyCorrelation(surveys) }),
    );
  });
  return router;
}
