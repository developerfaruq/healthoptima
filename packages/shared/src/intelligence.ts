import { z } from 'zod';
import { analyticalCategorySchema } from './provenance.js';

export const intelligenceView = z.enum([
  'recovery',
  'benchmark',
  'expenditure',
  'workforce',
  'disease',
]);
export const intelligenceFilters = z.strictObject({
  country: z
    .string()
    .regex(/^[A-Z]{3}$/)
    .default('ALL'),
  year: z.coerce.number().int().min(2018).max(2024).optional(),
});
const survey = z.object({
  iso3: z.string(),
  country_name: z.string(),
  system_code: z.string(),
  year: z.number().int(),
  burnout_index: z.number().nullable(),
  vacancy_rate_pct: z.number().nullable(),
  doctors_per_1000: z.number().nullable(),
  nurses_per_1000: z.number().nullable(),
});
export const intelligenceSnapshot = z.object({
  context: z.object({
    category: analyticalCategorySchema,
    source: z.string(),
    version: z.string(),
  }),
  findings: z.array(z.string()),
  decisions: z
    .array(
      z.object({
        evidence: z.string(),
        action: z.string(),
        owner: z.string(),
        indicator: z.string(),
        priority: z.string(),
        limitation: z.string(),
      }),
    )
    .default([]),
  tables: z
    .array(
      z.object({
        id: z.string(),
        title: z.string(),
        unit: z.string(),
        time: z.string(),
        group: z.string(),
        method: z.string(),
        source: z.string(),
        chart: z.boolean(),
        rows: z.array(
          z.object({
            period: z.string(),
            group: z.string(),
            value: z.number(),
            records: z.number().int().positive(),
            countries: z.number().int().positive(),
          }),
        ),
      }),
    )
    .min(1),
  surveys: z.array(survey),
});
type Survey = z.infer<typeof survey>;
export const intelligenceResponse = intelligenceSnapshot.extend({
  pairing: z.object({
    observations: z.number().int().nonnegative(),
    pearson: z.number().nullable(),
  }),
});
export type Intelligence = z.infer<typeof intelligenceResponse>;

export function surveyCorrelation(surveys: Survey[]) {
  const pairs = surveys.flatMap(({ vacancy_rate_pct: x, burnout_index: y }) =>
    x === null || y === null ? [] : [{ x, y }],
  );
  const observations = pairs.length;
  if (observations < 2) return { observations, pearson: null };
  const xMean = pairs.reduce((sum, p) => sum + p.x, 0) / observations;
  const yMean = pairs.reduce((sum, p) => sum + p.y, 0) / observations;
  let xx = 0;
  let yy = 0;
  let xy = 0;
  for (const { x, y } of pairs) {
    xx += (x - xMean) ** 2;
    yy += (y - yMean) ** 2;
    xy += (x - xMean) * (y - yMean);
  }
  return {
    observations,
    pearson: xx && yy ? Math.max(-1, Math.min(1, xy / Math.sqrt(xx * yy))) : null,
  };
}
