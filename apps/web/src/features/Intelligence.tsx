import { lazy, Suspense, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  categoryLabels,
  intelligenceResponse,
  type Intelligence,
  type intelligenceView,
} from '@healthoptima/shared';
import { Card } from '@/components/ui/card';
import { Workforce } from './Workforce';
import { getJson, LoadState } from './query';

const Chart = lazy(() => import('./IntelligenceChart'));
const format = (n: number | null) =>
  n?.toLocaleString('en', { maximumFractionDigits: 3 }) ?? 'Unavailable';
type View = (typeof intelligenceView.options)[number];

function Series({
  table,
  category,
}: {
  table: Intelligence['tables'][number];
  category: Intelligence['context']['category'];
}) {
  const [group, setGroup] = useState('');
  const groups = [...new Set(table.rows.map((r) => r.group))].sort();
  const rows = table.rows.filter((r) => !group || r.group === group);
  return (
    <Card className="panel">
      <div className="panel-heading">
        <h2>
          {table.title} <small>({table.unit})</small>
        </h2>
        {groups.length > 1 && (
          <label>
            {table.group}
            <select value={group} onChange={(e) => setGroup(e.target.value)}>
              <option value="">All shown</option>
              {groups.map((g) => (
                <option key={g}>{g}</option>
              ))}
            </select>
          </label>
        )}
      </div>
      {table.chart && rows.length > 0 && (
        <Suspense fallback={<p>Loading chart…</p>}>
          <Chart table={table} group={group} />
        </Suspense>
      )}
      <small>
        {categoryLabels[category]} · {table.source}
      </small>
      <details open={!table.chart}>
        <summary>Values, coverage and method</summary>
        <p>{table.method}</p>
        {rows.length === 0 ? (
          <p>No evidence for this selection.</p>
        ) : (
          <div className="table-scroll">
            <table>
              <caption>
                {table.title} ({table.unit})
              </caption>
              <thead>
                <tr>
                  <th>{table.time}</th>
                  <th>{table.group}</th>
                  <th>Value</th>
                  <th>Records</th>
                  <th>Countries</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.group + r.period}>
                    <td>{r.period}</td>
                    <th scope="row">{r.group}</th>
                    <td>{format(r.value)}</td>
                    <td>{r.records}</td>
                    <td>{r.countries}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </details>
    </Card>
  );
}

function WorkforceScatter({ data }: { data: Intelligence }) {
  const [country, setCountry] = useState('ALL');
  const [year, setYear] = useState('');
  const [showRows, setShowRows] = useState(false);
  const countries = [...new Map(data.surveys.map((r) => [r.iso3, r.country_name]))].sort((a, b) =>
    a[1].localeCompare(b[1]),
  );
  const filtered = useQuery({
    queryKey: ['intelligence', 'workforce', country, year],
    enabled: country !== 'ALL' || Boolean(year),
    queryFn: async ({ signal }) => {
      const params = new URLSearchParams({ country });
      if (year) params.set('year', year);
      return intelligenceResponse.parse(await getJson('intelligence/workforce?' + params, signal));
    },
  });
  const selected = country === 'ALL' && !year ? data : filtered.data;
  return (
    <Card className="panel">
      <h2>Vacancies and burnout by regional survey</h2>
      <div className="controls">
        <label>
          Country
          <select value={country} onChange={(e) => setCountry(e.target.value)}>
            <option value="ALL">All countries</option>
            {countries.map(([iso, name]) => (
              <option key={iso} value={iso}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Survey year
          <select value={year} onChange={(e) => setYear(e.target.value)}>
            <option value="">All years</option>
            {[...new Set(data.surveys.map((r) => r.year))].map((y) => (
              <option key={y}>{y}</option>
            ))}
          </select>
        </label>
      </div>
      {!selected ? (
        <LoadState error={filtered.error} retry={() => void filtered.refetch()} />
      ) : (
        <>
          <p aria-live="polite">
            <strong>Pearson r {format(selected.pairing.pearson)}</strong> ·{' '}
            {selected.pairing.observations} valid paired surveys
          </p>
          {selected.pairing.observations ? (
            <Suspense fallback={<p>Loading scatter plot…</p>}>
              <Chart surveys={selected.surveys} />
            </Suspense>
          ) : (
            <p>No paired surveys in this selection.</p>
          )}
          <small>
            {categoryLabels[selected.context.category]} · {selected.context.source}
          </small>
          <details onToggle={(event) => setShowRows(event.currentTarget.open)}>
            <summary>Inspect regional survey records</summary>
            {showRows && (
              <div className="table-scroll">
                <table>
                  <caption>Q4 regional surveys</caption>
                  <thead>
                    <tr>
                      <th>Region</th>
                      <th>Year</th>
                      <th>Vacancies (%)</th>
                      <th>Burnout</th>
                      <th>Doctors / 1,000</th>
                      <th>Nurses / 1,000</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selected.surveys.map((r) => (
                      <tr key={r.system_code + r.year}>
                        <th scope="row">{r.system_code}</th>
                        <td>{r.year}</td>
                        <td>{format(r.vacancy_rate_pct)}</td>
                        <td>{format(r.burnout_index)}</td>
                        <td>{format(r.doctors_per_1000)}</td>
                        <td>{format(r.nurses_per_1000)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </details>
        </>
      )}
    </Card>
  );
}
function SpendingComparison({ data }: { data: Intelligence }) {
  const keys = [
    'health_spend_per_capita_usd',
    'elective_wait_weeks',
    'ed_4hr_pct',
    'icu_occupancy_pct',
  ];
  const tables = keys.map((key) => data.tables.find((table) => table.id === key));
  const years = [...new Set(tables[0]?.rows.map((row) => row.period))];
  const [selection, setSelection] = useState('');
  const year = selection || years.at(-1);
  return (
    <Card className="panel">
      <div className="panel-heading">
        <h2>Spending alongside care performance</h2>
        <label>
          Calendar year
          <select value={year} onChange={(e) => setSelection(e.target.value)}>
            {years.map((y) => (
              <option key={y}>{y}</option>
            ))}
          </select>
        </label>
      </div>
      <div className="table-scroll">
        <table>
          <caption>UK and equal-weighted EU peers · {year}</caption>
          <thead>
            <tr>
              <th>Metric</th>
              <th>UK</th>
              <th>EU peers</th>
              <th>UK minus EU</th>
            </tr>
          </thead>
          <tbody>
            {tables.map((table) => {
              if (!table) return null;
              const uk = table.rows.find((r) => r.group === 'UK' && r.period === year)?.value;
              const eu = table.rows.find((r) => r.group === 'EU peers' && r.period === year)?.value;
              return (
                <tr key={table.id}>
                  <th scope="row">
                    {table.title} ({table.unit})
                  </th>
                  <td>{format(uk ?? null)}</td>
                  <td>{format(eu ?? null)}</td>
                  <td>
                    {format(uk === undefined || eu === undefined ? null : uk - eu)}{' '}
                    {table.unit === '%' ? 'pp' : table.unit}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <small>
        {categoryLabels[data.context.category]} · {data.context.source}
      </small>
    </Card>
  );
}
export function IntelligencePage({ view, title }: { view: View; title: string }) {
  const result = useQuery({
    queryKey: ['intelligence', view],
    queryFn: async ({ signal }) =>
      intelligenceResponse.parse(await getJson('intelligence/' + view, signal)),
  });
  return (
    <>
      <h1>{title}</h1>
      {!result.data ? (
        <LoadState error={result.error} retry={() => void result.refetch()} />
      ) : (
        <>
          <Card className="panel">
            <h2>Interpret the evidence</h2>
            {result.data.findings.map((f) => (
              <p key={f}>{f}</p>
            ))}
            <small>
              {categoryLabels[result.data.context.category]} · {result.data.context.source}
            </small>
          </Card>
          {result.data.decisions.map((d) => (
            <Card key={d.action} className="panel proposal">
              <h2>Proposed management review</h2>
              <p>
                <strong>{d.evidence}</strong>
              </p>
              <p>{d.action}</p>
              <dl>
                <dt>Owner</dt>
                <dd>{d.owner}</dd>
                <dt>Monitor</dt>
                <dd>{d.indicator}</dd>
              </dl>
              <p>
                {d.priority} {d.limitation}
              </p>
              <small>
                {categoryLabels[result.data.context.category]} · {result.data.context.source}
              </small>
            </Card>
          ))}
          {view === 'workforce' && (
            <>
              <WorkforceScatter data={result.data} />
              <details>
                <summary>Country survey summary</summary>
                <Workforce />
              </details>
            </>
          )}
          {view === 'expenditure' && <SpendingComparison data={result.data} />}
          {result.data.tables.map((table) => (
            <Series key={table.id} table={table} category={result.data.context.category} />
          ))}
        </>
      )}
    </>
  );
}
