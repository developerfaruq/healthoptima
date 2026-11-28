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
