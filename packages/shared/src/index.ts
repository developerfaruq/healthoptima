import { z } from 'zod';

const label = z.string().trim().min(1);
const notes = z.array(label).min(1);
export const categorySchema = z.enum([
  'official_synthetic',
  'observed_external',
  'published_estimate',
  'user_operational',
  'hypothetical',
]);
export const categoryLabels = {
  official_synthetic: 'Synthetic official challenge data',
  published_estimate: 'Published external estimate',
  observed_external: 'Observed real-world external data',
  user_operational: 'User-supplied operational data',
  hypothetical: 'Hypothetical scenario estimate',
} satisfies Record<z.infer<typeof categorySchema>, string>;

export const sourceSchema = z.strictObject({
  category: categorySchema,
  title: label,
  locator: label,
  version: label,
  attribution: label,
});

const period = z
  .strictObject({ start: z.iso.date(), end: z.iso.date() })
  .refine((p) => p.start <= p.end, 'End precedes start');

const scenario = z.strictObject({
  formula: label,
  inputs: z
    .array(
      z.strictObject({
        name: label,
        value: z.number(),
        unit: label,
        source: sourceSchema,
      }),
    )
    .min(1),
});

export const resultSchema = z
  .strictObject({
    id: label,
    question: label,
    metric: label,
    value: z.number(),
    unit: label,
    period,
    geography: label,
    filters: z.record(label, label),
    grain: label,
    observations: z.number().int().positive(),
    method: label,
    denominator: label,
    weighting: label,
    source: sourceSchema,
    assumptions: notes,
    limitations: notes,
    scenario: scenario.optional(),
  })
  .superRefine((result, ctx) => {
    if ((result.source.category === 'hypothetical') !== Boolean(result.scenario)) {
      ctx.addIssue({
        code: 'custom',
        message: 'Scenario inputs and formula require a hypothetical result and vice versa',
      });
    }
  });

export const recommendationSchema = z.strictObject({
  id: label,
  problem: label,
  evidenceIds: notes,
  metric: label,
  priority: z.enum(['low', 'medium', 'high']),
  priorityRationale: label,
  rule: label,
  proposedAction: label,
  expectedBenefit: label,
  source: sourceSchema,
  assumptions: notes,
  limitations: notes,
});

export const importSchema = z
  .strictObject({
    schemaVersion: z.literal(1),
    analysisVersion: label,
    producedAt: z.iso.datetime(),
    analyst: label,
    results: z.array(resultSchema).min(1),
    recommendations: z.array(recommendationSchema),
  })
  .superRefine((batch, ctx) => {
    const ids = new Set(batch.results.map((r) => r.id));
    if (
      ids.size !== batch.results.length ||
      new Set(batch.recommendations.map((r) => r.id)).size !== batch.recommendations.length
    ) {
      ctx.addIssue({ code: 'custom', message: 'Duplicate identifiers within the batch' });
    }
    for (const r of batch.recommendations) {
      if (r.evidenceIds.some((id) => !ids.has(id))) {
        ctx.addIssue({ code: 'custom', message: 'Recommendation points to missing evidence' });
      }
    }
  });

export const healthSchema = z.strictObject({
  status: z.enum(['ok', 'unavailable']),
  service: z.literal('healthoptima-api'),
});
export type DataSource = z.infer<typeof sourceSchema>;
export type AnalyticalResult = z.infer<typeof resultSchema>;
export type Recommendation = z.infer<typeof recommendationSchema>;
export type AnalyticalImport = z.infer<typeof importSchema>;
export * from './capacity.js';
export * from './sustainability.js';
export * from './intelligence.js';
export * from './inventory.js';
