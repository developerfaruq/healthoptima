import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';
import { openDatabase } from './platform/database.js';
import { readEnv } from './platform/env.js';

const env = readEnv(process.env);
const database = openDatabase(env.SQLITE_PATH);
const webRoot = fileURLToPath(new URL('../../web/dist/', import.meta.url));
const server = createApp(
  database.probe,
  env.NODE_ENV === 'production' ? webRoot : undefined,
).listen(env.PORT, env.HOST, () =>
  console.info(`HealthOptima API listening on ${env.HOST}:${env.PORT}`),
);
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => server.close(() => database.close()));
}
