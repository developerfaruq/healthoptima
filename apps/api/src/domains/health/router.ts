import { Router } from 'express';
import { healthSchema } from '@healthoptima/shared';

export function healthRouter(probe: () => Promise<void>) {
  const router = Router();
  router.get('/', async (_req, res) => {
    res.set('Cache-Control', 'no-store');
    try {
      await probe();
      res.json(healthSchema.parse({ status: 'ok', service: 'healthoptima-api' }));
    } catch {
      res
        .status(503)
        .json(healthSchema.parse({ status: 'unavailable', service: 'healthoptima-api' }));
    }
  });
  return router;
}
