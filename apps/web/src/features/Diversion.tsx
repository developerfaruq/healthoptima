import { useRef, useState, type FormEvent } from 'react';
import { diversionInput, projectDiversion, wasteInputSchema } from '@healthoptima/shared';
import { Card } from '@/components/ui/card';

export function Diversion({ costOnly }: { costOnly: boolean }) {
  const [result, setResult] = useState<ReturnType<typeof projectDiversion>>();
  const [context, setContext] = useState({ currency: '', period: '', emissionSource: '' });
  const form = useRef<HTMLFormElement>(null);
  const [demo, setDemo] = useState(false);
  function loadDemo() {
    const element = form.current;
    if (!element) return;
    element.reset();
    const example = {
      quantity: costOnly ? '100' : '500',
      target: '20',
      currentCost: '2',
      alternativeCost: '1',
      implementationCost: '40',
    };
    for (const [name, value] of Object.entries(example)) {
      const input = element.elements.namedItem(name);
      if (input instanceof HTMLInputElement) input.value = value;
    }
    setDemo(true);
    setResult(undefined);
    setError('');
  }
  const [error, setError] = useState('');
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const number = (key: string) => (values.get(key) ? Number(values.get(key)) : undefined);
    const emissionSource = String(values.get('emissionSource') ?? '').trim();
    const parsed = diversionInput.safeParse({
      quantity: number('quantity'),
      unit: values.get('unit'),
      period: values.get('period'),
      reductionPct: costOnly ? 100 : number('target'),
      currency: values.get('currency'),
      currentCost: number('currentCost'),
      alternativeCost: number('alternativeCost'),
      implementationCost: number('implementationCost'),
      eligibilityConfirmed: costOnly || demo || values.has('eligibility'),
      emissionFactor: number('emissionFactor'),
      emissionSource: emissionSource || undefined,
    });
    try {
      if (!parsed.success)
        throw new Error('Check the input ranges and supply a source for any emission factor.');
      setResult(projectDiversion(parsed.data));
      setContext({ currency: parsed.data.currency, period: parsed.data.period, emissionSource });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Check the scenario inputs.');
    }
  }
  const format = (value: number) => value.toLocaleString('en', { maximumFractionDigits: 3 });
  return (
    <>
      <Card className="panel">
        <h2>{costOnly ? 'Disposal cost comparison' : 'Eligible treatment diversion'}</h2>
        <div className="controls">
          <button className="secondary" type="button" onClick={loadDemo}>
            Load demonstration
          </button>
          {demo && (
            <button
              className="secondary"
              type="button"
              onClick={() => {
                form.current?.reset();
                setDemo(false);
                setResult(undefined);
                setError('');
              }}
            >
              Clear demonstration
            </button>
          )}
        </div>
        {demo && (
          <p className="source-tag">Demonstration inputs · eligibility and rates are assumed</p>
        )}
        <form
          ref={form}
          onSubmit={submit}
          onChange={() => {
            setResult(undefined);
            setError('');
          }}
        >
          <div className="input-grid">
            <label>
              {costOnly
                ? 'Quantity affected by the cost change'
                : demo
                  ? 'Assumed eligible waste quantity'
                  : 'Locally verified eligible waste quantity'}
              <input type="number" name="quantity" min="0" step="any" required />
            </label>
            <label>
              Quantity and rate unit
              <select name="unit">
                <option value="kg">Kilograms</option>
                <option value="tonnes">Tonnes</option>
              </select>
            </label>
            <label>
              Period
              <select name="period">
                <option value="monthly">Monthly</option>
                <option value="annual">Annual</option>
              </select>
            </label>
            {!costOnly && (
              <label>
                Eligible quantity to divert (%)
                <input type="number" name="target" min="0" max="100" step="any" required />
              </label>
            )}
            <label>
              Currency
              <select name="currency">
                {wasteInputSchema.shape.currency.options.map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <label>
              Current local disposal cost per unit
              <input type="number" name="currentCost" min="0" step="any" required />
            </label>
            <label>
              Proposed local disposal cost per unit
              <input type="number" name="alternativeCost" min="0" step="any" required />
            </label>
            <label>
              Additional costs for this period (optional)
              <input type="number" name="implementationCost" min="0" step="any" />
            </label>
            {!costOnly && (
              <>
                <label>
                  Net emission factor difference (tCO₂e/tonne, optional)
                  <input type="number" name="emissionFactor" step="any" />
                </label>
                <label>
                  Emission factor source and boundary
                  <input name="emissionSource" maxLength={200} />
                </label>
              </>
            )}
          </div>
          {!costOnly && !demo && (
            <p>
              <label className="check-label">
                <input type="checkbox" name="eligibility" required /> Qualified local personnel
                confirmed treatment eligibility under applicable rules.
              </label>
            </p>
          )}
          <p>
            Use comparable local contract rates for the same quantity unit. Treatment diversion
            changes the route taken by an existing quantity of waste. Confirm the treatment route
            with local specialists before use.
          </p>
          {error && <p role="alert">{error}</p>}
          <button className="action">Calculate scenario</button>
        </form>
      </Card>
      {result && (
        <Card className="panel" role="status">
          <h2>Potential {context.period} change</h2>
          <small>
            Hypothetical scenario · {demo ? 'demonstration inputs' : 'user-supplied inputs'}
          </small>
          {!costOnly && (
            <p>Waste diverted to an eligible treatment route · {format(result.divertedKg)} kg</p>
          )}
          <p>
            Gross disposal savings · {format(result.gross)} {context.currency}
          </p>
          <p>
            Net savings after entered additional costs ·{' '}
            {result.net === null
              ? 'Additional costs unavailable'
              : format(result.net) + ' ' + context.currency}
          </p>
          {result.emissions !== null && (
            <p>
              Potential emissions avoided · {format(result.emissions)} tCO₂e. Factor source ·{' '}
              {context.emissionSource}
            </p>
          )}
        </Card>
      )}
      <Card className="panel">
        <h2>Formulas and limitations</h2>
        <p>
          {costOnly
            ? 'Use the full entered quantity.'
            : 'Diverted quantity = locally eligible quantity × target percentage ÷ 100.'}{' '}
          Gross savings = affected quantity × (current disposal cost − proposed cost). Net savings =
          gross savings − additional entered costs.
        </p>
        {!costOnly && (
          <p>
            Optional emission estimate = diverted tonnes × documented net factor for both routes.
            Use matching boundaries and local applicability.
          </p>
        )}
        <p>
          Contract minimums, taxes, transport and implementation costs can change realized savings.
          Negative savings indicate an increase in cost.
        </p>
      </Card>
    </>
  );
}
