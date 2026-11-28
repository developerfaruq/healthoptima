import { z } from 'zod';
export const wasteInputSchema = z.strictObject({
  quantity: z.number().nonnegative(),
  unit: z.enum(['kg', 'tonnes']),
  period: z.enum(['monthly', 'annual']),
  reductionPct: z.number().min(0).max(100),
  costPerUnit: z.number().nonnegative().optional(),
  currency: z.enum(['USD', 'GBP', 'EUR', 'NGN', 'INR', 'CAD', 'AUD']),
});
export type WasteInput = z.infer<typeof wasteInputSchema>;
export function projectWaste(raw: WasteInput) {
  const input = wasteInputSchema.parse(raw);
  const kgPerUnit = input.unit === 'tonnes' ? 1000 : 1;
  const monthlyBaseline = (input.quantity * kgPerUnit) / (input.period === 'annual' ? 12 : 1);
  function period(months: number) {
    const baselineKg = monthlyBaseline * months;
    const avoidedKg = baselineKg * (input.reductionPct / 100);
    const remainingKg = baselineKg - avoidedKg;
    const savings =
      input.costPerUnit === undefined ? null : (avoidedKg / kgPerUnit) * input.costPerUnit;
    if (![baselineKg, avoidedKg, remainingKg, savings ?? 0].every(Number.isFinite))
      throw new RangeError('Projection exceeds numeric range');
    return { baselineKg, avoidedKg, remainingKg, savings };
  }
  return {
    category: 'hypothetical' as const,
    currency: input.currency,
    monthly: period(1),
    annual: period(12),
  };
}

const text = z.string().min(1);
export const privateExtractSchema = z.strictObject({
  schemaVersion: z.literal(1),
  clearance: z.literal('pending'),
  sources: z.array(
    z.object({
      source: text,
      status: z.enum(['extracted', 'definitions', 'unrecognized', 'absent', 'invalid']),
      sha256: z
        .string()
        .regex(/^[a-f0-9]{64}$/)
        .optional(),
      sheets: z.array(text).optional(),
      reason: z.string().optional(),
      observations: z.array(
        z.strictObject({
          metric: text,
          geography: text,
          period: text,
          value: z.number(),
          unit: text,
          category: z.enum(['published_estimate', 'observed_external']),
          sheet: text,
          quality: z.string(),
        }),
      ),
    }),
  ),
});

export const diversionInput = wasteInputSchema
  .omit({ costPerUnit: true })
  .extend({
    currentCost: z.number().nonnegative(),
    alternativeCost: z.number().nonnegative(),
    implementationCost: z.number().nonnegative().optional(),
    emissionFactor: z.number().optional(),
    emissionSource: z.string().trim().min(1).optional(),
    eligibilityConfirmed: z.literal(true),
  })
  .refine(
    (input) => (input.emissionFactor === undefined) === (input.emissionSource === undefined),
    'Supply a documented emission factor and source together.',
  );

export function projectDiversion(raw: z.input<typeof diversionInput>) {
  const input = diversionInput.parse(raw);
  const projection = projectWaste({
    quantity: input.quantity,
    unit: input.unit,
    period: input.period,
    reductionPct: input.reductionPct,
    currency: input.currency,
  });
  const divertedKg = projection[input.period].avoidedKg;
  const divertedUnits = divertedKg / (input.unit === 'tonnes' ? 1000 : 1);
  const gross = divertedUnits * (input.currentCost - input.alternativeCost);
  const net = input.implementationCost === undefined ? null : gross - input.implementationCost;
  const emissions =
    input.emissionFactor === undefined ? null : (divertedKg / 1000) * input.emissionFactor;
  if (![gross, net ?? 0, emissions ?? 0].every(Number.isFinite))
    throw new RangeError('Projection exceeds numeric range.');
  return { category: 'hypothetical' as const, divertedKg, gross, net, emissions };
}
