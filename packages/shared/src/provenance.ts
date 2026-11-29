import { z } from 'zod';

export const analyticalCategorySchema = z.enum(['official_synthetic', 'demo_synthetic']);
export type AnalyticalCategory = z.infer<typeof analyticalCategorySchema>;
export const dataModeSchema = z.enum(['official', 'demo']);
export const modeResponseSchema = z.strictObject({ mode: dataModeSchema });
export const categoryForMode = {
  official: 'official_synthetic',
  demo: 'demo_synthetic',
} as const satisfies Record<z.infer<typeof dataModeSchema>, AnalyticalCategory>;
export const categoryLabels = {
  demo_synthetic: 'Demonstration data',
  official_synthetic: 'Synthetic official challenge data',
  published_estimate: 'Published external estimate',
  observed_external: 'Observed real-world external data',
  user_operational: 'User-supplied operational data',
  hypothetical: 'Hypothetical scenario estimate',
} as const;

export const demoNotice =
  'All analytical measurements are independently fabricated for this public demonstration. Country names are illustrative and the results do not represent real performance or official challenge findings.';
