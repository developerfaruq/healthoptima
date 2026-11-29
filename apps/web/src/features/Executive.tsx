import { lazy, Suspense, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Database, ClipboardList, CalendarDays, Activity } from 'lucide-react';
import {
  catalogSchema,
  categoryLabels,
  reviewSchema,
  recordMean,
  metrics,
  metricKeys,
  type Metric,
} from '@healthoptima/shared';
import { Card } from '@/components/ui/card';
import { Exhibit } from './Exhibit';
import { getJson, LoadState } from './query';

const Trend = lazy(() => import('./Trend'));
function signed(value: number) {
  return (value > 0 ? '+' : '') + value.toFixed(2);
}
export function Executive() {
  const [country, setCountry] = useState('GBR'),
    [period, setPeriod] = useState('2024 Q4'),
    [persistence, setPersistence] = useState(2),
    [metric, setMetric] = useState<Metric>('elective_wait_weeks');
  const catalog = useQuery({
    queryKey: ['countries'],
    queryFn: async ({ signal }) => catalogSchema.parse(await getJson('countries', signal)),
  });
  const result = useQuery({
    queryKey: ['capacity', country, period, persistence],
    enabled: !!catalog.data,
    queryFn: async ({ signal }) =>
      reviewSchema.parse(
        await getJson(
          'capacity?' + new URLSearchParams({ country, period, persistence: String(persistence) }),
          signal,
        ),
      ),
  });
  const r = result.data,
    rec = r?.recommendation;
  return (
    <>
      <div className="eyebrow">
        <Activity size={15} />
        Capacity &amp; recovery
      </div>
      <h1>Executive overview</h1>
      <p className="intro">Find the pressure on care delivery and choose a management response.</p>
      {!catalog.data ? (
        <LoadState error={catalog.error} retry={() => void catalog.refetch()} />
      ) : (
        <>
          <div className="controls">
            <label>
              Country
              <select value={country} onChange={(e) => setCountry(e.target.value)}>
                <option value="ALL">All countries</option>
                {catalog.data.countries.map((c) => (
                  <option key={c.iso3} value={c.iso3}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Review quarter
              <select value={period} onChange={(e) => setPeriod(e.target.value)}>
                {catalog.data.periods.map((p) => (
                  <option key={p}>{p}</option>
                ))}
              </select>
            </label>
            <span className="source-tag">
              <Database size={14} />
              {categoryLabels[catalog.data.context.category]}
            </span>
          </div>
          {!r || !rec ? (
            <LoadState error={result.error} retry={() => void result.refetch()} />
          ) : (
            <>
              <div className="kpis">
                {metricKeys.map((k) => {
                  const change = r.current[k] - r.baseline[k];
                  const adverse = k === 'ed_4hr_pct' ? change < 0 : change > 0;
                  const recent = r.series.slice(-8).map((q) => q[k]);
                  const min = Math.min(...recent);
                  const span = Math.max(...recent) - min;
                  return (
                    <Card key={k} className="kpi">
                      <span>{metrics[k].label}</span>
                      <strong>
                        {r.current[k].toFixed(2)}
                        <small>{metrics[k].unit}</small>
                      </strong>
                      <div
                        className={
                          Math.abs(change) < 1e-8 ? '' : adverse ? 'gap-adverse' : 'gap-favorable'
                        }
                      >
                        {signed(change)} {metrics[k].changeUnit} vs 2019
                      </div>
                      <div className="mini-trend" aria-hidden="true">
                        {recent.map((value, index) => (
                          <i
                            key={r.series.at(index - recent.length)?.period}
                            style={{ height: 20 + (span ? (80 * (value - min)) / span : 40) + '%' }}
                          />
                        ))}
                      </div>
                    </Card>
                  );
                })}
              </div>
              <Card className="panel proposal">
                <span className="eyebrow">
                  <ClipboardList size={15} />
                  Proposed management intervention · {rec.priority} priority
                </span>
                <h2>{rec.problem}</h2>
                {rec.metric && (
                  <p>
                    <b>
                      {r.current[rec.metric].toFixed(2)} {metrics[rec.metric].unit}
                    </b>{' '}
                    in {r.current.period}, compared with {r.baseline[rec.metric].toFixed(2)}{' '}
                    {metrics[rec.metric].unit} in 2019. {rec.why}
                  </p>
                )}
                <p>{rec.action}</p>
                <dl>
                  <dt>Responsible stakeholder</dt>
                  <dd>{rec.owner}</dd>
                  <dt>Monitoring indicator</dt>
                  <dd>{rec.indicator}</dd>
                  <dt>Potential benefit</dt>
                  <dd>{rec.benefit}</dd>
                </dl>
                <details>
                  <summary>Priority rule, assumptions and limitations</summary>
                  <p>
                    {rec.rule} {rec.assumptions} {rec.limitations}
                  </p>
                  <label>
                    Consecutive quarters for high priority
                    <select
                      value={persistence}
                      onChange={(e) => setPersistence(Number(e.target.value))}
                    >
                      {[1, 2, 3, 4].map((n) => (
                        <option key={n}>{n}</option>
                      ))}
                    </select>
                  </label>
                </details>
                <small>
                  {categoryLabels[r.context.category]} · {r.context.source}
                </small>
                {(r.proposals ?? []).slice(1).map(
                  (p) =>
                    p.metric && (
                      <details key={p.metric}>
                        <summary>
                          {p.problem} · {p.priority} priority
                        </summary>
                        <p>
                          {r.current[p.metric].toFixed(2)} {metrics[p.metric].unit} in{' '}
                          {r.current.period} versus {r.baseline[p.metric].toFixed(2)} in 2019.{' '}
                          {p.action}
                        </p>
                        <p>
                          Owner · {p.owner}. Monitor · {p.indicator}.
                        </p>
                        <p>
                          {p.rule} {p.limitations}
                        </p>
                      </details>
                    ),
                )}
                <Exhibit review={r} />
              </Card>
              <Card className="panel">
                <div className="panel-heading">
                  <div>
                    <span className="eyebrow">
                      <CalendarDays size={14} />
                      {r.country.name} · through {r.current.period}
                    </span>
                    <h2>Quarterly performance</h2>
                  </div>
                  <label>
                    Measure
                    <select value={metric} onChange={(e) => setMetric(e.target.value as Metric)}>
                      {metricKeys.map((k) => (
                        <option key={k} value={k}>
                          {metrics[k].label}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
                <div className="legend">
                  <span>
                    ━━ {metrics[metric].label} ({metrics[metric].unit})
                  </span>
                  <span>
                    ┄┄ 2019 mean · {r.baseline[metric].toFixed(2)} {metrics[metric].unit}
                  </span>
                </div>
                <Suspense fallback={<p>Loading trend…</p>}>
                  <Trend review={r} metric={metric} />
                </Suspense>
                <small>
                  {categoryLabels[r.context.category]} · {r.context.source}
                </small>
                <details>
                  <summary>Inspect quarterly evidence and methodology</summary>
                  <p>
                    {r.context.method} Source: {r.context.source}. Baseline:{' '}
                    {r.baseline.observations} region-quarter records. Latest selected quarter:{' '}
                    {r.current.observations}.
                  </p>
                  <p className="digest">Release fingerprint: {r.context.version}</p>
                  <div className="table-scroll">
                    <table>
                      <caption>
                        {r.country.name} · {metrics[metric].label} ({metrics[metric].unit})
                      </caption>
                      <thead>
                        <tr>
                          <th>Quarter</th>
                          <th>Phase</th>
                          <th>Mean</th>
                          <th>Records</th>
                        </tr>
                      </thead>
                      <tbody>
                        {r.series.map((q) => (
                          <tr key={q.period}>
                            <td>{q.period}</td>
                            <td>{q.phase}</td>
                            <td>{q[metric].toFixed(2)}</td>
                            <td>{q.observations}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </details>
                <details>
                  <summary>Compare pandemic phases through {r.current.period}</summary>
                  <table>
                    <caption>
                      {metrics[metric].label} ({metrics[metric].unit}) ·{' '}
                      {categoryLabels[r.context.category]}
                    </caption>
                    <thead>
                      <tr>
                        <th>Phase</th>
                        <th>Mean</th>
                        <th>Records</th>
                      </tr>
                    </thead>
                    <tbody>
                      {[...new Set(r.series.map((q) => q.phase))].map((phase) => {
                        const m = recordMean(r.series.filter((q) => q.phase === phase));
                        return (
                          <tr key={phase}>
                            <td>{phase}</td>
                            <td>{m[metric].toFixed(2)}</td>
                            <td>{m.observations}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </details>
              </Card>
            </>
          )}
        </>
      )}
    </>
  );
}
