import { z } from 'zod';

export const inventoryBatch = z.strictObject({
  supply: z.string().trim().min(1).max(80),
  batch: z.string().trim().min(1).max(80),
  quantity: z.number().int().min(0).max(1e9),
  daily: z.number().nonnegative().max(1e9),
  lead: z.number().int().min(0).max(3650),
  expiry: z.iso.date(),
  unitCost: z.number().nonnegative().max(1e9).optional(),
});

export type InventoryBatch = z.infer<typeof inventoryBatch>;
const timestamp = (day: string) => Date.parse(day + 'T00:00:00Z');

export function reviewInventory(inputs: InventoryBatch[], asOf: string) {
  const start = timestamp(z.iso.date().parse(asOf));
  const supplies = new Map<string, InventoryBatch[]>();
  const batches = z.array(inventoryBatch).max(250).parse(inputs);
  for (const row of batches) {
    const group = supplies.get(row.supply) ?? [];
    if (group.some((existing) => existing.batch === row.batch))
      throw new Error('Batch identifiers must be unique within a supply.');
    if (group.some((existing) => existing.daily !== row.daily || existing.lead !== row.lead))
      throw new Error('Use the same daily consumption and lead time for all batches of a supply.');
    group.push(row);
    supplies.set(row.supply, group);
  }
  return [...supplies].map(([supply, group]) => {
    const first = group[0];
    if (!first) throw new Error('Missing supply batch.');
    const { daily, lead } = first;
    let consumed = 0;
    let usableStock = 0;
    const lots = [...group]
      .sort((a, b) => a.expiry.localeCompare(b.expiry) || a.batch.localeCompare(b.batch))
      .map((lot) => {
        const days = (timestamp(lot.expiry) - start) / 86400000;
        const use = Math.min(lot.quantity, Math.max(0, days * daily - consumed));
        if (days > 0) usableStock += lot.quantity;
        consumed += use;
        const exposed = lot.quantity - use;
        return {
          ...lot,
          days,
          exposed,
          exposure: lot.unitCost === undefined ? null : exposed * lot.unitCost,
        };
      });
    const projectedDemandDays = daily > 0 ? consumed / daily : null;
    const nominalDays = daily > 0 ? usableStock / daily : null;
    return {
      supply,
      lots,
      daysInStock: nominalDays !== null && Number.isFinite(nominalDays) ? nominalDays : null,
      projectedDemandDays,
      reorderReview: projectedDemandDays !== null && projectedDemandDays <= lead,
      stockoutRisk: projectedDemandDays !== null && projectedDemandDays < lead,
    };
  });
}
