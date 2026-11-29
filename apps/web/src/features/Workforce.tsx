import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { categoryLabels, catalogSchema, workforceSchema } from '@healthoptima/shared';
import { Card } from '@/components/ui/card';
import { getJson, LoadState } from './query';
export function Workforce() {
  const [country, setCountry] = useState('ALL');
  const catalog = useQuery({
    queryKey: ['countries'],
    queryFn: async ({ signal }) => catalogSchema.parse(await getJson('countries', signal)),
  });
  const survey = useQuery({
    queryKey: ['workforce', country],
    enabled: !!catalog.data,
    queryFn: async ({ signal }) =>
      workforceSchema.parse(await getJson('workforce?country=' + country, signal)),
  });
  const r = survey.data,
    peak = r?.years.reduce((a, b) => (b.burnout_index > a.burnout_index ? b : a));
  return (
    <>
      <h1>Workforce pressure</h1>
      <p className="intro">
        Compare staff burnout and funded clinical vacancies across annual Q4 surveys.
      </p>
      {!catalog.data ? (
        <LoadState error={catalog.error} retry={() => void catalog.refetch()} />
      ) : (
        <>
          <div className="controls">
            <label>
              Survey geography
              <select value={country} onChange={(e) => setCountry(e.target.value)}>
                <option value="ALL">All countries</option>
                {catalog.data.countries.map((c) => (
                  <option key={c.iso3} value={c.iso3}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
          {r && peak ? (
            <Card className="panel">
              <span className="eyebrow">
                {categoryLabels[r.context.category]} · {r.context.source}
              </span>
              <h2>Peak burnout in {peak.year}</h2>
              <p>
                The mean annual burnout index reached {peak.burnout_index.toFixed(2)} points across{' '}
                {peak.observations} regional surveys.
              </p>
              <div className="table-scroll">
                <table>
                  <caption>Annual workforce survey · {country}</caption>
                  <thead>
                    <tr>
                      <th>Year</th>
                      <th>Burnout (points)</th>
                      <th>Vacancies (%)</th>
                      <th>Regions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {r.years.map((y) => (
                      <tr key={y.year}>
                        <td>{y.year}</td>
                        <td>{y.burnout_index.toFixed(2)}</td>
                        <td>{y.vacancy_rate_pct.toFixed(2)}</td>
                        <td>{y.observations}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <details>
                <summary>Survey methodology</summary>
                <p>
                  {r.context.method} Surveys repeat across regions. A pooled relationship cannot
                  identify the cause of burnout.
                </p>
                <p className="digest">
                  Source: {r.context.source}. Release {r.context.version}.
                </p>
              </details>
            </Card>
          ) : (
            <LoadState error={survey.error} retry={() => void survey.refetch()} />
          )}
        </>
      )}
    </>
  );
}
