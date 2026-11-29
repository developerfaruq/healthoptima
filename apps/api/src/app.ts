import { categoryForMode, modeResponseSchema, type dataModeSchema } from '@healthoptima/shared';
import { intelligenceRouter } from './domains/intelligence/router.js';
import { capacityRouter } from './domains/capacity/router.js';
import { readRelease, verifySnapshot, type openDatabase } from './platform/database.js';
import express from 'express';
import { openapi } from './platform/openapi.js';
import { healthRouter } from './domains/health/router.js';

export function createApp(
  probe: () => Promise<void>,
  webRoot?: string,
  database?: ReturnType<typeof openDatabase>['db'],
  mode: (typeof dataModeSchema.options)[number] = 'official',
) {
  const app = express();
  app.disable('x-powered-by');
  const category = categoryForMode[mode];
  app.use((_req, res, next) => {
    res.set({
      'X-Content-Type-Options': 'nosniff',
      'X-Frame-Options': 'DENY',
      'Referrer-Policy': 'no-referrer',
      'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
    });
    if (webRoot)
      res.set(
        'Content-Security-Policy',
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
      );
    next();
  });
  app.use(
    '/api/health',
    healthRouter(probe, async () => {
      if (!database) throw new Error('Snapshot unavailable');
      await verifySnapshot(database, category);
    }),
  );
  app.get('/api/openapi.json', (_req, res) => res.json(openapi));
  app.get('/api/config', (_req, res) => {
    res.set('Cache-Control', 'no-store').json(modeResponseSchema.parse({ mode }));
  });
  if (database) {
    app.use(
      [
        '/api/datasets/status',
        '/api/countries',
        '/api/capacity',
        '/api/recovery',
        '/api/workforce',
        '/api/intelligence',
      ],
      async (_req, res, next) => {
        const release = await readRelease(database, category);
        if (!release) {
          res.status(503).json({ error: 'The configured analytics snapshot is unavailable.' });
          return;
        }
        res.locals.releaseVersion = release.version;
        next();
      },
    );
    app.use('/api/intelligence', intelligenceRouter(database, category));
    app.use('/api', capacityRouter(database, category));
  }
  app.use('/api', (_req, res) => res.status(404).json({ error: 'Unknown API route' }));
  if (webRoot) app.use(express.static(webRoot));
  return app;
}
