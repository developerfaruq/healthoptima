import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';
import { openDatabase } from './platform/database.js';
import { readEnv } from './platform/env.js';

const env = readEnv(process.env);
const database = openDatabase(
  env.SQLITE_PATH ??
    (env.NODE_ENV === 'production'
      ? ':memory:'
      : fileURLToPath(new URL('../../../data/processed/healthoptima.sqlite', import.meta.url))),
);
const webRoot = fileURLToPath(new URL('../../web/dist/', import.meta.url));
const server = createApp(
  database.probe,
  env.NODE_ENV === 'production' ? webRoot : undefined,
  database.db,
).listen(env.PORT, env.HOST, () =>
  console.info(`HealthOptima API listening on ${env.HOST}:${env.PORT}`),
);
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => server.close(() => database.close()));
}
