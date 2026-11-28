import { expect, it } from 'vitest';
import { projectDiversion, reviewInventory } from '../packages/shared/src/index.js';

it('uses locally eligible volumes, rate differences and additional costs for diversion', () => {
  const input = {
    quantity: 5,
    unit: 'tonnes',
    period: 'annual',
    reductionPct: 20,
    currency: 'GBP',
    currentCost: 120,
    alternativeCost: 60,
    eligibilityConfirmed: true,
    emissionFactor: 0.4,
    emissionSource: 'Local assessment',
    implementationCost: 15,
  } as const;
  expect(projectDiversion(input)).toMatchObject({
    category: 'hypothetical',
    divertedKg: 1000,
    gross: 60,
    net: 45,
    emissions: 0.4,
  });
  expect(() => projectDiversion({ ...input, emissionSource: undefined })).toThrow();
  expect(projectDiversion({ ...input, implementationCost: undefined }).net).toBeNull();
});

it('allocates supply exposure by expiry without double-counting shared item demand', () => {
  const first = {
    supply: 'Demo',
    batch: '01',
    quantity: 60,
    daily: 8,
    lead: 16,
    expiry: '2026-01-05',
    unitCost: 2,
  };
  const second = { ...first, batch: '02', quantity: 72, expiry: '2026-03-01', unitCost: undefined };
  const [review] = reviewInventory([second, first], '2026-01-01');
  expect(review).toMatchObject({ daysInStock: 16.5, projectedDemandDays: 13, stockoutRisk: true });
  expect(review?.lots).toMatchObject([
    { batch: '01', exposed: 28, exposure: 56 },
    { batch: '02', exposed: 0, exposure: null },
  ]);
  expect(reviewInventory([{ ...first, daily: 0 }], '2026-01-01')[0]).toMatchObject({
    daysInStock: null,
    projectedDemandDays: null,
    reorderReview: false,
    lots: [{ exposed: 60 }],
  });
  expect(() => reviewInventory([first, first], '2026-01-01')).toThrow(/unique/);
});
