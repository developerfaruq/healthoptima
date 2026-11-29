import process from 'node:process';
import console from 'node:console';
import { readFile } from 'node:fs/promises';
import { importSchema } from '../../packages/shared/dist/index.js';

if (process.argv.length < 3) throw new Error('Pass at least one result_batch.json path.');
for (const path of process.argv.slice(2)) {
  const parsed = importSchema.safeParse(JSON.parse(await readFile(path, 'utf8')));
  if (!parsed.success) {
    console.error(path, parsed.error.issues);
    process.exitCode = 1;
  } else {
    console.log(path, 'Zod validated', parsed.data.results.length, 'results');
  }
}
