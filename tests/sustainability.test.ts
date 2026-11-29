import { it, expect } from 'vitest';
import { projectWaste, type WasteInput } from '../packages/shared/src/index.js';
const scenario: WasteInput = {
  quantity: 1000,
  unit: 'kg',
  period: 'monthly',
  reductionPct: 20,
  currency: 'USD',
  costPerUnit: 2,
};
it('reproduces the hypothetical waste example in equivalent units and periods', () => {
  const expected = projectWaste(scenario);
  expect(expected.monthly).toEqual({
    baselineKg: 1000,
    avoidedKg: 200,
    remainingKg: 800,
    savings: 400,
  });
  expect(expected.annual).toEqual({
    baselineKg: 12000,
    avoidedKg: 2400,
    remainingKg: 9600,
    savings: 4800,
  });
  expect(
    projectWaste({
      ...scenario,
      quantity: 12,
      period: 'annual',
      unit: 'tonnes',
      costPerUnit: 2000,
    }),
  ).toEqual(expected);
});
it('distinguishes absent and zero price and rejects invalid projections', () => {
  expect(projectWaste({ ...scenario, costPerUnit: undefined }).annual.savings).toBeNull();
  expect(projectWaste({ ...scenario, costPerUnit: 0 }).annual.savings).toBe(0);
  expect(projectWaste({ ...scenario, quantity: 0 }).annual.remainingKg).toBe(0);
  for (const change of [
    { quantity: -1 },
    { reductionPct: 101 },
    { costPerUnit: -1 },
    { quantity: Infinity },
    { quantity: Number.MAX_VALUE },
  ])
    expect(() => projectWaste({ ...scenario, ...change })).toThrow();
});
