import { intelligenceRouter } from './domains/intelligence/router.js';
import { capacityRouter } from './domains/capacity/router.js';
import { verifySnapshot, type openDatabase } from './platform/database.js';
import express from 'express';
import { openapi } from './platform/openapi.js';
import { healthRouter } from './domains/health/router.js';

export function createApp(
  probe: () => Promise<void>,
  webRoot?: string,
  database?: ReturnType<typeof openDatabase>['db'],
) {
  const app = express();
  app.disable('x-powered-by');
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
      if (!database) throw new Error('Official snapshot unavailable');
      await verifySnapshot(database);
    }),
  );
  app.get('/api/openapi.json', (_req, res) => res.json(openapi));
  if (database) {
    app.use('/api/intelligence', intelligenceRouter(database));
    app.use('/api', capacityRouter(database));
  }
  app.use('/api', (_req, res) => res.status(404).json({ error: 'Unknown API route' }));
  if (webRoot) app.use(express.static(webRoot));
  return app;
}
