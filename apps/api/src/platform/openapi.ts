import { z } from 'zod';
import {
  catalogSchema,
  analyticalCategorySchema,
  modeResponseSchema,
  healthSchema,
  intelligenceResponse,
  intelligenceView,
  recoverySchema,
  reviewSchema,
  workforceSchema,
} from '@healthoptima/shared';
const country = {
  name: 'country',
  in: 'query',
  schema: { type: 'string', pattern: '^[A-Z]{3}$', default: 'ALL' },
  description: 'Country code from the selected dataset or ALL.',
};
const period = {
  name: 'period',
  in: 'query',
  schema: { type: 'string', pattern: '^202[0-4] Q[1-4]$', default: '2024 Q4' },
};
const persistence = {
  name: 'persistence',
  in: 'query',
  schema: { type: 'integer', minimum: 1, maximum: 4, default: 2 },
};
const error = z.object({ error: z.string() });
const status = z.object({
  version: z.string(),
  schemaVersion: z.literal(1),
  category: analyticalCategorySchema,
  sha256: z.record(z.string(), z.string()),
  records: z.record(z.string(), z.number()),
  vacancyBurnoutPearson: z.number(),
});
const response = (description: string, model: z.ZodType) => ({
  description,
  content: { 'application/json': { schema: z.toJSONSchema(model) } },
});
function read(operationId: string, summary: string, model: z.ZodType, parameters: object[] = []) {
  return {
    get: {
      operationId,
      summary,
      parameters,
      responses: {
        200: response('Ready', model),
        400: response('Invalid filter', error),
        404: response('Unknown country', error),
        503: response('Dataset unavailable', error),
      },
    },
  };
}
function health(operationId: string, summary: string) {
  return {
    get: {
      operationId,
      summary,
      responses: {
        200: response('Ready', healthSchema),
        503: response('Unavailable', healthSchema),
      },
    },
  };
}
export const openapi = {
  openapi: '3.1.0',
  info: { title: 'HealthOptima API', version: '1.0.0' },
  paths: {
    '/api/health': health('getHealth', 'Service and SQLite availability'),
    '/api/health/ready': health(
      'getReadiness',
      'Configured snapshot and all required analytical views are available',
    ),
    '/api/config': read('getConfiguration', 'Active analytics data mode', modeResponseSchema),
    '/api/datasets/status': read(
      'datasetStatus',
      'Snapshot fingerprints, record counts and pooled survey correlation',
      status,
    ),
    '/api/countries': read(
      'countries',
      'Available countries and comparison quarters',
      catalogSchema,
    ),
    '/api/capacity': read(
      'capacity',
      'Quarterly trend, calendar 2019 baseline and proposed management action',
      reviewSchema,
      [country, period, persistence],
    ),
    '/api/recovery': read(
      'recovery',
      'Regional-record means by pandemic phase over the complete series',
      recoverySchema,
      [country],
    ),
    '/api/intelligence/{view}': read(
      'intelligence',
      'Selected dataset comparisons and paired workforce evidence',
      intelligenceResponse,
      [
        {
          name: 'view',
          in: 'path',
          required: true,
          schema: { type: 'string', enum: intelligenceView.options },
        },
        country,
        {
          name: 'year',
          in: 'query',
          schema: { type: 'integer', minimum: 2018, maximum: 2024 },
          description: 'Optional workforce scatter survey year.',
        },
      ],
    ),
    '/api/workforce': read('workforce', 'Annual regional survey summaries', workforceSchema, [
      country,
    ]),
  },
};
