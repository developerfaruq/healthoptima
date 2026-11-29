import { access, constants } from 'node:fs/promises';
import { sql } from 'drizzle-orm';
import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';
import { openDatabase } from './platform/database.js';
import { readEnv } from './platform/env.js';

const env = readEnv(process.env);
const production = env.NODE_ENV === 'production';
const dbPath =
  env.SQLITE_PATH ??
  (production
    ? ':memory:'
    : fileURLToPath(new URL('../../../data/processed/healthoptima.sqlite', import.meta.url)));
if (production && env.SQLITE_PATH) {
  try {
    await access(dbPath, constants.R_OK);
  } catch {
    throw new Error('SQLITE_PATH must point to a readable, prebuilt official snapshot.');
  }
}
const database = openDatabase(dbPath);
if (production) await database.db.run(sql`PRAGMA query_only=ON`);
const webRoot = fileURLToPath(new URL('../../web/dist/', import.meta.url));
const server = createApp(database.probe, production ? webRoot : undefined, database.db).listen(
  env.PORT,
  env.HOST,
  () => console.info(`HealthOptima API listening on ${env.HOST}:${env.PORT}`),
);
server.once('error', (error) => {
  database.close();
  console.error(`Could not start HealthOptima on ${env.HOST}:${env.PORT}: ${error.message}`);
  process.exitCode = 1;
});
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => server.close(() => database.close()));
}
