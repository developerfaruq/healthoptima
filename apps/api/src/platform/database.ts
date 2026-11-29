import { intelligenceView, type AnalyticalCategory } from '@healthoptima/shared';
import { createClient } from '@libsql/client/sqlite3';
import { drizzle } from 'drizzle-orm/libsql';
import { sql } from 'drizzle-orm';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

export function openDatabase(path: string) {
  const client = createClient({
    url: path === ':memory:' ? 'file::memory:' : pathToFileURL(resolve(path)).href,
  });
  const db = drizzle(client);
  return {
    db,
    probe: async () => {
      await db.get(sql`select 1`);
    },
    close: () => client.close(),
  };
}

type Store = ReturnType<typeof openDatabase>['db'];

export async function readRelease(db: Store, category: AnalyticalCategory) {
  const [table] = await db.all(
    sql`SELECT name FROM sqlite_master WHERE type='table' AND name='release'`,
  );
  if (!table) return undefined;
  const [release] = await db.all<{ version: string }>(sql`
    SELECT json_extract(manifest,'$.version') AS version FROM release
    WHERE singleton=1 AND json_extract(manifest,'$.schemaVersion')=1
      AND json_extract(manifest,'$.category')=${category}
      AND typeof(json_extract(manifest,'$.version'))='text'
  `);
  return release;
}

export async function verifySnapshot(db: Store, category: AnalyticalCategory) {
  const release = await readRelease(db, category);
  if (!release) throw new Error('Expected snapshot release unavailable');
  const views = await db.all<{ view: string }>(sql`
    SELECT view FROM intelligence
    WHERE json_extract(payload,'$.context.category')=${category}
      AND json_extract(payload,'$.context.version')=${release.version}
      AND json_array_length(payload,'$.tables')>0
  `);
  const capacity = await db.get(sql`
    SELECT 1 AS ready FROM capacity WHERE iso3='ALL' AND period='2024 Q4'
      AND EXISTS(SELECT 1 FROM capacity WHERE iso3='ALL' AND period LIKE '2019 Q%')
      AND EXISTS(SELECT 1 FROM workforce_summary WHERE iso3='ALL' AND year=2024)
      AND EXISTS(SELECT 1 FROM countries)
  `);
  if (!capacity || !intelligenceView.options.every((key) => views.some((row) => row.view === key)))
    throw new Error('Expected snapshot is incomplete');
}
