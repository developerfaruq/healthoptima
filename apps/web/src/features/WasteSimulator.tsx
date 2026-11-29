import { Diversion } from './Diversion';
import { useState } from 'react';
import { Leaf } from 'lucide-react';
import { projectWaste, wasteInputSchema, type WasteInput } from '@healthoptima/shared';
import { Card } from '@/components/ui/card';
const initial = {
  quantity: '1000',
  unit: 'kg',
  period: 'monthly',
  reductionPct: '20',
  cost: '2',
  currency: 'USD',
} as const;
type Form = {
  quantity: string;
  unit: WasteInput['unit'];
  period: WasteInput['period'];
  reductionPct: string;
  cost: string;
  currency: WasteInput['currency'];
};
const format = (v: number) => v.toLocaleString('en', { maximumFractionDigits: 4 });
export function WasteSimulator() {
  const [mode, setMode] = useState('prevention');
  return (
    <>
      <h1>Intervention simulator</h1>
      <div className="controls">
        <label>
          Scenario
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="prevention">Waste prevention</option>
            <option value="diversion">Eligible treatment diversion</option>
            <option value="cost">Disposal cost comparison</option>
          </select>
        </label>
      </div>
      {mode === 'prevention' ? <Prevention /> : <Diversion key={mode} costOnly={mode === 'cost'} />}
    </>
  );
}
function Prevention() {
  const [form, setForm] = useState<Form>(initial);
  const [example, setExample] = useState(true);
  function update(values: Partial<Form>) {
    setExample(false);
    setForm((prev) => ({ ...prev, ...values }));
  }
  const numeric = (s: string) => (s.trim() === '' ? NaN : Number(s));
  const parsed = wasteInputSchema.safeParse({
    quantity: numeric(form.quantity),
    unit: form.unit,
    period: form.period,
    reductionPct: numeric(form.reductionPct),
    currency: form.currency,
    ...(form.cost.trim() ? { costPerUnit: numeric(form.cost) } : {}),
  });
  let projection: ReturnType<typeof projectWaste> | undefined;
  if (parsed.success) {
    try {
      projection = projectWaste(parsed.data);
    } catch {
      /* Out-of-range values receive the form error below. */
    }
  }
  const money = (n: number | null) =>
    n === null
      ? 'Cost not supplied'
      : new Intl.NumberFormat('en', { style: 'currency', currency: form.currency }).format(n);
  return (
    <>
      <div className="eyebrow">
        <Leaf size={16} />
        Resource stewardship
      </div>
      <h2>Waste prevention</h2>
      <p className="intro">
        Estimate how a reduction in avoidable waste could change disposal quantities and costs.
      </p>
      <Card className="panel">
        <div className="panel-heading">
          <h2>Scenario inputs</h2>
          <span className="source-tag">
            {example ? 'Hypothetical demonstration example' : 'Hypothetical scenario · user inputs'}
          </span>
        </div>
        <div className="input-grid">
          <label>
            Baseline waste quantity
            <input
              type="number"
              min="0"
              step="any"
              value={form.quantity}
              onChange={(e) => update({ quantity: e.target.value })}
            />
          </label>
          <label>
            Quantity unit
            <select
              value={form.unit}
              onChange={(e) => update({ unit: e.target.value as Form['unit'] })}
            >
              <option value="kg">Kilograms</option>
              <option value="tonnes">Metric tonnes</option>
            </select>
          </label>
          <label>
            Reporting period
            <select
              value={form.period}
              onChange={(e) => update({ period: e.target.value as Form['period'] })}
            >
              <option value="monthly">Monthly</option>
              <option value="annual">Annual</option>
            </select>
          </label>
          <label>
            Target reduction (%)
            <input
              type="number"
              min="0"
              max="100"
              step="any"
              value={form.reductionPct}
              onChange={(e) => update({ reductionPct: e.target.value })}
            />
          </label>
          <label>
            Disposal cost per {form.unit} (optional)
            <input
              type="number"
              min="0"
              step="any"
              value={form.cost}
              onChange={(e) => update({ cost: e.target.value })}
            />
          </label>
          <label>
            Currency
            <select
              value={form.currency}
              onChange={(e) => update({ currency: e.target.value as Form['currency'] })}
            >
              {wasteInputSchema.shape.currency.options.map((c) => (
                <option key={c}>{c}</option>
              ))}
            </select>
          </label>
        </div>
        <p>
          Quantity and unit cost use the selected unit. Changing a selector reinterprets the entered
          values.
        </p>
        <button
          className="secondary"
          onClick={() => {
            setForm(initial);
            setExample(true);
          }}
        >
          Restore example
        </button>
      </Card>
      {projection ? (
        <Card className="panel">
          <h2>Projected waste and gross savings</h2>
          <p>Hypothetical estimate · constant baseline and target</p>
          <div className="compare-bars" aria-label="Baseline and projected waste">
            <div>Before · {format(projection[form.period].baselineKg)} kg</div>
            <div className="bar-bg">
              <i style={{ width: projection[form.period].baselineKg ? '100%' : '0%' }} />
            </div>
            <div>After · {format(projection[form.period].remainingKg)} kg</div>
            <div className="bar-bg">
              <i
                className="after"
                style={{
                  width: projection[form.period].baselineKg
                    ? 100 - Number(form.reductionPct) + '%'
                    : '0%',
                }}
              />
            </div>
          </div>
          <div className="table-scroll">
            <table>
              <caption>Scenario projection in kilograms and {form.currency}</caption>
              <thead>
                <tr>
                  <th>Measure</th>
                  <th>Monthly</th>
                  <th>Annual</th>
                </tr>
              </thead>
              <tbody>
                {(
                  [
                    ['Baseline waste', 'baselineKg'],
                    ['Remaining waste', 'remainingKg'],
                    ['Waste avoided', 'avoidedKg'],
                  ] as const
                ).map(([name, key]) => (
                  <tr key={key}>
                    <th>{name}</th>
                    <td>{format(projection.monthly[key])} kg</td>
                    <td>{format(projection.annual[key])} kg</td>
                  </tr>
                ))}
                <tr>
                  <th>Potential gross savings</th>
                  <td>{money(projection.monthly.savings)}</td>
                  <td>{money(projection.annual.savings)}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </Card>
      ) : (
        <div className="panel" role="alert">
          Enter finite nonnegative quantities and costs, and a reduction between 0 and 100%. Use
          smaller values if the projection exceeds the numeric range.
        </div>
      )}
      <Card className="panel">
        <h2>Method and limitations</h2>
        {projection && projection[form.period].avoidedKg > 0 && (
          <p>
            <strong>Proposed prevention review.</strong> The sustainability officer should measure
            the selected avoidable stream, check local handling rules and monitor kg generated per{' '}
            {form.period === 'monthly' ? 'month' : 'year'}. The positive modeled reduction flags an
            opportunity to check against the actual baseline.
          </p>
        )}
        <p>
          1 tonne = 1,000 kg. Monthly baseline = annual baseline ÷ 12. Avoided waste = baseline ×
          target ÷ 100. Remaining waste = baseline − avoided waste. Annual projection = monthly
          projection × 12.
        </p>
        <p>
          Gross savings = avoided quantity in the priced unit × disposal cost per unit. The
          calculation assumes constant volume and variable cost. Fixed fees, implementation costs,
          seasonality and contract terms can change realised savings.
        </p>
        <p>
          Use waste prevention measures consistent with infection prevention, appropriate
          segregation and safe disposal. Source: the displayed scenario inputs. Outcomes require
          measurement after implementation.
        </p>
      </Card>
    </>
  );
}
