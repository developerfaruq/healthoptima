import { useRef } from 'react';
import { FileText, Printer, Download } from 'lucide-react';
import {
  categoryLabels,
  demoNotice,
  decisionSummary,
  metricKeys,
  metrics,
  type CapacityReview,
} from '@healthoptima/shared';

function saveText(review: CapacityReview) {
  const url = URL.createObjectURL(
    new Blob([decisionSummary(review)], { type: 'text/plain;charset=utf-8' }),
  );
  const a = document.createElement('a');
  a.href = url;
  a.download = `healthoptima-${review.country.iso3}-${review.current.period.replace(' ', '-')}.txt`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function Exhibit({ review: r }: { review: CapacityReview }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const a = r.recommendation;
  return (
    <>
      <button className="action" onClick={() => dialog.current?.showModal()}>
        <FileText size={16} />
        Generate board exhibit
      </button>
      <dialog
        ref={dialog}
        className="exhibit"
        data-demo={r.context.category === 'demo_synthetic' || undefined}
        aria-labelledby="exhibit-title"
      >
        <div className="exhibit-tools">
          <button className="secondary" onClick={() => dialog.current?.close()}>
            Close exhibit
          </button>
        </div>
        <span className="eyebrow">HealthOptima · Management decision summary</span>
        <h2 id="exhibit-title">{r.country.name} capacity review</h2>
        <p>
          {r.current.period} · {a.priority} management priority
        </p>
        {r.context.category === 'demo_synthetic' && (
          <p>
            <strong>Demonstration data.</strong> {demoNotice}
          </p>
        )}
        <table>
          <caption>{categoryLabels[r.context.category]} · regional-record means</caption>
          <thead>
            <tr>
              <th>Indicator</th>
              <th>2019</th>
              <th>{r.current.period}</th>
              <th>Change</th>
            </tr>
          </thead>
          <tbody>
            {metricKeys.map((k) => (
              <tr key={k}>
                <th>
                  {metrics[k].label} ({metrics[k].unit})
                </th>
                <td>{r.baseline[k].toFixed(2)}</td>
                <td>{r.current[k].toFixed(2)}</td>
                <td>
                  {(r.current[k] - r.baseline[k]).toFixed(2)} {metrics[k].changeUnit}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <h3>Proposed decision</h3>
        <p>
          <b>{a.problem}.</b> {a.why} {a.action}
        </p>
        <dl>
          <dt>Owner</dt>
          <dd>{a.owner}</dd>
          <dt>Monitoring indicator</dt>
          <dd>{a.indicator}</dd>
          <dt>Potential benefit</dt>
          <dd>{a.benefit}</dd>
        </dl>
        {(r.proposals ?? []).slice(1).map((p) => (
          <p key={p.metric}>
            <b>
              {p.priority} priority · {p.problem}.
            </b>{' '}
            {p.action} Owner · {p.owner}. Monitor · {p.indicator}.
          </p>
        ))}
        <h3>Evidence and limitations</h3>
        <p>
          {r.context.method} The selected quarter covers {r.current.observations} region-quarter
          records and the baseline covers {r.baseline.observations}.
        </p>
        <p>
          {a.rule} Persistence setting: {a.persistence} quarters. {a.assumptions} {a.limitations}
        </p>
        <p className="digest">
          <small>
            {categoryLabels[r.context.category]} · {r.context.source} · release {r.context.version}
          </small>
        </p>
        <div className="exhibit-tools">
          <button className="action" onClick={() => window.print()}>
            <Printer size={15} />
            Print or save PDF
          </button>
          <button className="secondary" onClick={() => saveText(r)}>
            <Download size={15} />
            Download text
          </button>
        </div>
      </dialog>
    </>
  );
}
