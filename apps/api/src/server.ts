import { existsSync } from 'node:fs';
import { access, constants } from 'node:fs/promises';
import { sql } from 'drizzle-orm';
import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';
import { openDatabase } from './platform/database.js';
import { readEnv } from './platform/env.js';

const env = readEnv(process.env);
const production = env.NODE_ENV === 'production';
const demo = env.DATA_MODE === 'demo';
const bundledOfficial = fileURLToPath(
  new URL('../../../data/processed/healthoptima-competition.sqlite', import.meta.url),
);
const officialPath =
  env.SQLITE_PATH ??
  (production
    ? existsSync(bundledOfficial)
      ? bundledOfficial
      : ':memory:'
    : fileURLToPath(new URL('../../../data/processed/healthoptima.sqlite', import.meta.url)));
// Demo mode always opens the bundled demo file, including on hosts with a stale SQLITE_PATH.
const dbPath = demo
  ? fileURLToPath(new URL('../../../data/processed/healthoptima-demo.sqlite', import.meta.url))
  : officialPath;
if (demo || (production && dbPath !== ':memory:')) {
  try {
    await access(dbPath, constants.R_OK);
  } catch {
    throw new Error(
      demo
        ? 'The bundled demonstration snapshot is missing or unreadable.'
        : 'SQLITE_PATH must point to a readable, prebuilt official snapshot.',
    );
  }
}
const database = openDatabase(dbPath);
if (production || demo) await database.db.run(sql`PRAGMA query_only=ON`);
const webRoot = fileURLToPath(new URL('../../web/dist/', import.meta.url));
const server = createApp(
  database.probe,
  production ? webRoot : undefined,
  database.db,
  env.DATA_MODE,
).listen(env.PORT, env.HOST, () =>
  console.info(`HealthOptima API listening on ${env.HOST}:${env.PORT}`),
);
server.once('error', (error) => {
  database.close();
  console.error(`Could not start HealthOptima on ${env.HOST}:${env.PORT}: ${error.message}`);
  process.exitCode = 1;
});
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => server.close(() => database.close()));
}
