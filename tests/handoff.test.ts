import { cpSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { expect, it } from 'vitest';
import { privateExtractSchema } from '../packages/shared/src/index.js';

it('validates a portable analyst handoff and rejects a missing chart observation', () => {
  const dir = mkdtempSync(join(tmpdir(), 'healthoptima-handoff-'));
  try {
    cpSync('analysis/templates/decision', dir, { recursive: true });
    const run = () =>
      spawnSync('python3', ['analysis/scripts/validate_submission.py', dir], { encoding: 'utf8' });
    expect(run().status).toBe(0);
    const path = join(dir, 'metadata.json');
    const bundle = JSON.parse(readFileSync(path, 'utf8'));
    bundle.charts[0].observationIds = ['absent'];
    writeFileSync(path, JSON.stringify(bundle));
    const invalid = run();
    expect(invalid.status).toBe(1);
    expect(invalid.stderr).toContain('existing observation IDs');
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
it.skipIf(!existsSync('data/processed/external-private.json'))(
  'keeps the private extract within its pending-clearance contract',
  () => {
    const extract = privateExtractSchema.parse(
      JSON.parse(readFileSync('data/processed/external-private.json', 'utf8')),
    );
    expect(extract.clearance).toBe('pending');
    for (const s of extract.sources) {
      if (s.status === 'extracted') expect(s.observations.length).toBeGreaterThan(0);
    }
  },
);
