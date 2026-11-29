import { z } from 'zod';
import { analyticalCategorySchema, categoryLabels, demoNotice } from './provenance.js';

export const metrics = {
  elective_wait_weeks: { label: 'Elective wait', unit: 'weeks', changeUnit: 'weeks' },
  ed_4hr_pct: { label: 'ED within four hours', unit: '%', changeUnit: 'pp' },
  icu_occupancy_pct: { label: 'ICU occupancy', unit: '%', changeUnit: 'pp' },
} as const;
export type Metric = keyof typeof metrics;
export const metricKeys = Object.keys(metrics) as Metric[];
export const valuesSchema = z.object({
  icu_occupancy_pct: z.number(),
  ed_4hr_pct: z.number(),
  elective_wait_weeks: z.number(),
});
export const quarterSchema = valuesSchema.extend({
  period: z.string(),
  phase: z.string(),
  observations: z.number().int().positive(),
});
export type Quarter = z.infer<typeof quarterSchema>;
export function recordMean(rows: Quarter[]) {
  const observations = rows.reduce((sum, r) => sum + r.observations, 0);
  if (!observations) throw new Error('No observations for comparison');
  const mean = (metric: Metric) =>
    rows.reduce((sum, r) => sum + r[metric] * r.observations, 0) / observations;
  return {
    observations,
    icu_occupancy_pct: mean('icu_occupancy_pct'),
    elective_wait_weeks: mean('elective_wait_weeks'),
    ed_4hr_pct: mean('ed_4hr_pct'),
  };
}

const actions = {
  elective_wait_weeks: {
    problem: 'Longer waits for planned treatment',
    why: 'Patients face a longer wait for scheduled care.',
    action: 'Review cancellations and unused staffed theatre sessions with scheduling leads.',
    owner: 'Elective care manager',
    benefit: 'Identify bookable sessions and avoidable scheduling delays.',
    indicator: 'Regional median elective wait (weeks)',
  },
  ed_4hr_pct: {
    problem: 'Fewer ED patients complete care within four hours',
    why: 'The share completing an ED visit within four hours has fallen.',
    action: 'Review arrival, assessment and discharge delays with the ED operations team.',
    owner: 'Emergency department operations lead',
    benefit: 'Identify the stage where a local patient-flow review could improve access.',
    indicator: 'ED visits completed within four hours (%)',
  },
  icu_occupancy_pct: {
    problem: 'Higher average ICU occupancy',
    why: 'Higher occupancy warrants a check on local staffed capacity and demand.',
    action: 'Review staffed beds, transfers and occupancy by shift with the capacity team.',
    owner: 'Capacity manager',
    benefit: 'Identify where staffing and demand need closer review.',
    indicator: 'Occupied ICU beds (%)',
  },
};
export function buildReview(series: Quarter[], persistence: number) {
  if (!Number.isInteger(persistence) || persistence < 1 || persistence > 4)
    throw new Error('Choose 1–4 quarters');
  const baseline = recordMean(series.filter((q) => q.period.startsWith('2019 ')));
  const current = series.at(-1);
  if (!current) throw new Error('Missing quarter');
  const adverse = (r: Quarter, k: Metric) =>
    (r[k] - baseline[k]) * (k === 'ed_4hr_pct' ? -1 : 1) > 1e-8;
  const recent = series.filter((q) => q.period >= '2020 Q1').slice(-persistence);
  function recommendation(metric: Metric | null) {
    const fields = metric
      ? actions[metric]
      : {
          problem: 'No adverse gap on the three measures',
          why: 'The selected quarter meets or improves on its 2019 comparison in the chosen directions.',
          action: 'Continue quarterly monitoring and check local variation.',
          owner: 'Hospital operations manager',
          benefit: 'Detect emerging pressure earlier.',
          indicator: 'Elective waits, ED performance and ICU occupancy',
        };
    const priority = metric
      ? recent.length === persistence && recent.every((q) => adverse(q, metric))
        ? 'High'
        : 'Medium'
      : 'Routine';
    return {
      ...fields,
      metric,
      priority,
      persistence,
      rule: 'The headline review prioritizes elective waits, then ED performance, then ICU occupancy. High priority requires consecutive adverse quarters.',
      limitations:
        'Regional means conceal local variation. These comparisons cannot establish causes, patients waiting or the effect of an intervention.',
      assumptions:
        'Calendar 2019 is the reference period. Direction and persistence are management review assumptions.',
    };
  }
  const proposals = metricKeys.filter((key) => adverse(current, key)).map(recommendation);
  return { baseline, current, recommendation: proposals[0] ?? recommendation(null), proposals };
}

export const countrySchema = z.object({ iso3: z.string(), name: z.string() });
export const contextSchema = z.object({
  category: analyticalCategorySchema,
  source: z.string(),
  version: z.string(),
  method: z.string(),
});
export const catalogSchema = z.object({
  countries: z.array(countrySchema),
  periods: z.array(z.string()),
  context: contextSchema,
});
const capacityProposal = z.object({
  metric: z.enum(['elective_wait_weeks', 'ed_4hr_pct', 'icu_occupancy_pct']).nullable(),
  problem: z.string(),
  why: z.string(),
  action: z.string(),
  owner: z.string(),
  benefit: z.string(),
  indicator: z.string(),
  priority: z.string(),
  persistence: z.number(),
  rule: z.string(),
  assumptions: z.string(),
  limitations: z.string(),
});
export const reviewSchema = z.object({
  country: countrySchema,
  context: contextSchema,
  series: z.array(quarterSchema).min(1),
  current: quarterSchema,
  baseline: valuesSchema.extend({ observations: z.number() }),
  recommendation: capacityProposal,
  proposals: z.array(capacityProposal).optional(),
});
export type CapacityReview = z.infer<typeof reviewSchema>;
export function decisionSummary(r: CapacityReview) {
  const a = r.recommendation;
  return [
    `HealthOptima management exhibit — ${r.country.name} · ${r.current.period}`,
    `${categoryLabels[r.context.category]} | Proposed management action`,
    ...(r.context.category === 'demo_synthetic' ? [demoNotice] : []),
    '',
    ...metricKeys.map(
      (k) =>
        `${metrics[k].label}: ${r.current[k].toFixed(2)} ${metrics[k].unit}; 2019 baseline ${r.baseline[k].toFixed(2)}; change ${(r.current[k] - r.baseline[k]).toFixed(2)} ${metrics[k].changeUnit}.`,
    ),
    '',
    `Review priority: ${a.priority}. ${a.problem}.`,
    a.why,
    `Proposed action: ${a.action}`,
    `Owner: ${a.owner}`,
    `Potential benefit: ${a.benefit}`,
    `Monitor: ${a.indicator}`,
    '',
    a.rule,
    `Persistence setting: ${a.persistence} quarters.`,
    a.assumptions,
    a.limitations,
    ...(r.proposals ?? [])
      .slice(1)
      .map(
        (p) =>
          `Additional proposed review: ${p.problem} (${p.priority}). ${p.action} Owner: ${p.owner}. Monitor: ${p.indicator}.`,
      ),
    r.context.method,
    `Region-quarter observations: ${r.current.observations} selected, ${r.baseline.observations} baseline.`,
    `Source: ${r.context.source} | release ${r.context.version}`,
  ].join('\n');
}

export const workforceSchema = z.object({
  country: z.string(),
  context: contextSchema,
  years: z
    .array(
      z.object({
        year: z.number().int(),
        observations: z.number().int().positive(),
        burnout_index: z.number(),
        vacancy_rate_pct: z.number(),
      }),
    )
    .min(1),
});
export const recoverySchema = z.object({
  country: countrySchema,
  context: contextSchema,
  phases: z.array(
    valuesSchema.extend({ phase: z.string(), observations: z.number().int().positive() }),
  ),
});
