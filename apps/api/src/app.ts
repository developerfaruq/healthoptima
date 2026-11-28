import express from 'express';
import { healthSchema } from '@healthoptima/shared';
import { z } from 'zod';
import { healthRouter } from './domains/health/router.js';

const response = (description: string) => ({
  description,
  content: { 'application/json': { schema: { $ref: '#/components/schemas/Health' } } },
});
export const openapi = {
  openapi: '3.1.0',
  info: { title: 'HealthOptima API', version: '0.1.0' },
  paths: {
    '/api/health': {
      get: {
        operationId: 'getHealth',
        summary: 'Check service and SQLite availability',
        responses: { '200': response('Ready'), '503': response('Database unavailable') },
      },
    },
  },
  components: { schemas: { Health: z.toJSONSchema(healthSchema) } },
};

export function createApp(probe: () => Promise<void>, webRoot?: string) {
  const app = express();
  app.disable('x-powered-by');
  app.use('/api/health', healthRouter(probe));
  app.get('/api/openapi.json', (_req, res) => res.json(openapi));
  app.use('/api', (_req, res) => res.status(404).json({ error: 'Unknown API route' }));
  if (webRoot) app.use(express.static(webRoot));
  return app;
}
