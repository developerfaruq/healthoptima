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

export async function verifySnapshot(db: ReturnType<typeof openDatabase>['db']) {
  const row = await db.get<{ ready: number }>(sql`
    SELECT r.singleton AS ready FROM release r
    WHERE r.singleton=1 AND json_extract(r.manifest,'$.category')='official_synthetic'
      AND (SELECT COUNT(*) FROM intelligence
        WHERE view IN ('recovery','benchmark','expenditure','workforce','disease'))=5
      AND EXISTS(SELECT 1 FROM capacity WHERE iso3='ALL' AND period='2024 Q4')
      AND EXISTS(SELECT 1 FROM workforce_summary WHERE iso3='ALL' AND year=2024)
  `);
  if (!row?.ready) throw new Error('Official snapshot awaiting ingestion');
}
