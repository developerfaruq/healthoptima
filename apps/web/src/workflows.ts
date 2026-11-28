import { Activity, UsersRound, Landmark, Leaf } from 'lucide-react';

export const workflows = [
  {
    id: 'capacity',
    title: 'Capacity & recovery',
    icon: Activity,
    owner: 'Hospital administrator',
    question: 'Where has access to urgent or planned care fallen behind?',
    evidence:
      'Regional ICU occupancy, ED four-hour performance, elective waits and beds per 1,000.',
    steps: [
      'Compare each country with its pre-pandemic baseline.',
      'Inspect quarterly ED performance alongside elective waits.',
      'Select a region for a local review of patient flow.',
    ],
    limitation:
      'Regional median waits can identify pressure. Estimating the number of waiting patients requires a waiting-list count.',
  },
  {
    id: 'workforce',
    title: 'Workforce pressure',
    icon: UsersRound,
    owner: 'Operations manager',
    question: 'Which regions warrant a staffing review?',
    evidence: 'Annual Q4 surveys of staffing density, funded vacancies and staff burnout.',
    steps: [
      'Select comparable regions and survey years.',
      'Review vacancies alongside burnout and staffing density.',
      'Request a local staffing review with the evidence attached.',
    ],
    limitation:
      'Survey observations repeat across regions and years. The association alone cannot establish why staff report burnout.',
  },
  {
    id: 'benchmark',
    title: 'Country benchmarking',
    icon: Landmark,
    owner: 'Healthcare policymaker',
    question: 'Which peer systems should inform a recovery review?',
    evidence:
      'Comparable country summaries of performance, healthcare expenditure and recorded disease.',
    steps: [
      'Set the peer group and period.',
      'Compare country means with equal country weight.',
      'Document spending, outcomes and differences in coverage.',
    ],
    limitation:
      'Spending is annualised USD per person. Peer comparisons need context on prices, age structure and recording practices.',
  },
  {
    id: 'resources',
    title: 'Resource stewardship',
    icon: Leaf,
    owner: 'Sustainability officer',
    question: 'Which resource-saving action can we quantify?',
    evidence:
      'Permissioned facility indicators, user-supplied stock records or a scenario with explicit inputs.',
    steps: [
      'Identify the source, facility coverage and units.',
      'Review supply availability, waste or resource use.',
      'Estimate a change and document the assumptions behind it.',
    ],
    limitation:
      'The official files contain no inventory, procurement, energy, water or waste measurements.',
  },
] as const;
