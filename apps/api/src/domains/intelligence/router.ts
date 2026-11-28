import { Router } from 'express';
import { sql } from 'drizzle-orm';
import {
  intelligenceFilters,
  intelligenceResponse,
  intelligenceSnapshot,
  intelligenceView,
  surveyCorrelation,
} from '@healthoptima/shared';
import type { openDatabase } from '../../platform/database.js';

export function intelligenceRouter(db: ReturnType<typeof openDatabase>['db']) {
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
    const ready = await db.get(
      sql`SELECT name FROM sqlite_master WHERE type='table' AND name='intelligence'`,
    );
    const row = ready
      ? await db.get<{ payload: string }>(
          sql`SELECT payload FROM intelligence WHERE view=${view.data}`,
        )
      : undefined;
    if (!row) {
      res
        .status(503)
        .json({ error: 'Run official dataset ingestion to enable Phase 2 intelligence.' });
      return;
    }
    const snapshot = intelligenceSnapshot.parse(JSON.parse(row.payload));
    const { country, year } = filters.data;
    if (country !== 'ALL' && !snapshot.surveys.some((survey) => survey.iso3 === country)) {
      res.status(404).json({ error: 'Country outside the official dataset.' });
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
