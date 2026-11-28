import { useState, type FormEvent } from 'react';
import { inventoryBatch, reviewInventory, type InventoryBatch } from '@healthoptima/shared';
import { Card } from '@/components/ui/card';

const number = (value: number) => value.toLocaleString('en', { maximumFractionDigits: 2 });
const today = new Date().toISOString().slice(0, 10);
const after = (days: number) =>
  new Date(Date.parse(today) + days * 86400000).toISOString().slice(0, 10);

export function Inventory() {
  const [rows, setRows] = useState<InventoryBatch[]>([]);
  const [asOf, setAsOf] = useState(today);
  const [example, setExample] = useState(false);
  const [error, setError] = useState('');
  function add(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const cost = values.get('unitCost');
    try {
      const batch = inventoryBatch.parse({
        supply: values.get('supply'),
        batch: values.get('batch'),
        expiry: values.get('expiry'),
        quantity: Number(values.get('quantity')),
        daily: Number(values.get('daily')),
        lead: Number(values.get('lead')),
        unitCost: cost ? Number(cost) : undefined,
      });
      const next = [...(example ? [] : rows), batch];
      reviewInventory(next, asOf || today);
      setRows(next);
      setExample(false);
      setError('');
      form.reset();
    } catch (err) {
      setError(
        err instanceof Error && err.name !== 'ZodError'
          ? err.message
          : 'Check all batch fields and numeric ranges.',
      );
    }
  }
  return (
    <>
      <h1>Inventory review</h1>
      <p className="intro">
        Review reorder timing and expiry exposure by batch. Enter aggregate supply records only.
        Entries live in this browser view until you leave.
      </p>
      <Card className="panel">
        <h2>Supply batches</h2>
        {example && <p>Adding a batch starts a new ledger with your records.</p>}
        <form onSubmit={add}>
          <div className="input-grid">
            <label>
              Supply identifier
              <input name="supply" required maxLength={80} />
            </label>
            <label>
              Batch identifier
              <input name="batch" required maxLength={80} />
            </label>
            <label>
              Available units
              <input name="quantity" type="number" required min={0} max={1e9} />
            </label>
            <label>
              Average units consumed daily
              <input name="daily" type="number" required min={0} max={1e9} step="any" />
            </label>
            <label>
              Reorder lead time (days)
              <input name="lead" type="number" required min={0} max={3650} />
            </label>
            <label>
              Expiry date
              <input name="expiry" type="date" required />
            </label>
            <label>
              Unit cost (local currency, optional)
              <input name="unitCost" type="number" min={0} max={1e9} step="any" />
            </label>
          </div>
          {error && <p role="alert">{error}</p>}
          <button className="action">Add batch</button>
        </form>
        <div className="controls">
          <label>
            Review date
            <input type="date" value={asOf} onChange={(e) => setAsOf(e.target.value)} />
          </label>
          {!rows.length && (
            <button
              className="secondary"
              onClick={() => {
                setRows([
                  {
                    supply: 'Demo dressing packs',
                    batch: 'DEMO-01',
                    quantity: 60,
                    daily: 8,
                    lead: 16,
                    expiry: after(4),
                    unitCost: 2,
                  },
                  {
                    supply: 'Demo dressing packs',
                    batch: 'DEMO-02',
                    quantity: 72,
                    daily: 8,
                    lead: 16,
                    expiry: after(90),
                    unitCost: 2,
                  },
                ]);
                setExample(true);
                setAsOf(today);
                setError('');
              }}
            >
              Load demonstration
            </button>
          )}
          {!!rows.length && (
            <button
              className="secondary"
              onClick={() => {
                setRows([]);
                setExample(false);
                setError('');
              }}
            >
              Clear ledger
            </button>
          )}
        </div>
      </Card>
      {!asOf ? (
        <p role="status">Enter a review date.</p>
      ) : !rows.length ? (
        <p role="status">Add a batch to see a review.</p>
      ) : (
        reviewInventory(rows, asOf).map((item) => (
          <Card className="panel" key={item.supply}>
            <h2>{item.supply}</h2>
            <small>
              Hypothetical projection ·{' '}
              {example ? 'demonstration records' : 'user-supplied records'}
            </small>
            <p>
              {item.daysInStock === null
                ? 'Current days of stock unavailable'
                : number(item.daysInStock) + ' days from current usable stock'}{' '}
              ·{' '}
              {item.projectedDemandDays === null
                ? 'Verify zero recorded consumption before assessing reorder timing'
                : number(item.projectedDemandDays) +
                  ' days of demand covered after projected expiry'}
            </p>
            {item.reorderReview && (
              <p>
                <strong>
                  {item.stockoutRisk ? 'Priority stockout review.' : 'Reorder review due.'}
                </strong>{' '}
                The inventory manager should verify stock, average usage and supplier lead time.
                Monitor projected days covered against lead time.
              </p>
            )}
            {item.lots.some((lot) => lot.days <= 30 && lot.exposed > 0) && (
              <p>
                <strong>Expiry review.</strong> The inventory manager should verify the flagged
                batch dates and monitor projected unused units. Check local policy before handling
                expired stock.
              </p>
            )}
            <div className="table-scroll">
              <table>
                <caption>Batches in first-expiry-first-out order</caption>
                <thead>
                  <tr>
                    <th>Batch</th>
                    <th>Expiry</th>
                    <th>Quantity</th>
                    <th>Expiry status</th>
                    <th>Units at expiry risk</th>
                    <th>Exposure (local currency)</th>
                    <th>Entry</th>
                  </tr>
                </thead>
                <tbody>
                  {item.lots.map((lot) => (
                    <tr key={lot.batch}>
                      <th scope="row">{lot.batch}</th>
                      <td>{lot.expiry}</td>
                      <td>{lot.quantity}</td>
                      <td>
                        {lot.days <= 0
                          ? 'Expired or due today'
                          : lot.days <= 30
                            ? 'Within 30 days'
                            : 'Beyond 30 days'}
                      </td>
                      <td>{number(lot.exposed)}</td>
                      <td>{lot.exposure === null ? 'Cost unavailable' : number(lot.exposure)}</td>
                      <td>
                        <button
                          aria-label={'Remove ' + lot.batch}
                          className="secondary"
                          onClick={() =>
                            setRows(
                              rows.filter((r) => r.supply !== item.supply || r.batch !== lot.batch),
                            )
                          }
                        >
                          Remove
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        ))
      )}
      <Card className="panel">
        <h2>Method and assumptions</h2>
        <p>
          Current days of stock equals unexpired quantity ÷ average daily consumption. The
          projection allocates steady demand to the earliest-expiring batch first. Each batch covers
          at most the remaining demand before its expiry date. Exposure equals projected unused
          units × optional unit cost.
        </p>
        <p>
          Review reordering when projected days covered reach the entered lead time. Approaching
          expiry uses a 30-day planning window. Variable demand, incoming deliveries, reserves and
          local expiry policies can change the result.
        </p>
      </Card>
    </>
  );
}
