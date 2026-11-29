import { dataModeSchema } from '@healthoptima/shared';
import { z } from 'zod';

const config = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),
  HOST: z.string().trim().min(1).default('127.0.0.1'),
  PORT: z.coerce.number().int().min(1).max(65535).default(3100),
  DATA_MODE: dataModeSchema.default('official'),
  SQLITE_PATH: z.string().trim().min(1).optional(),
});
export function readEnv(env: NodeJS.ProcessEnv) {
  return config.parse(env);
}
