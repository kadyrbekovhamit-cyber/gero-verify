import { pathToFileURL } from 'node:url';

// Only compare records already matched by sale and case. Keep the original sign.
function cents(text) {
  if (typeof text !== 'string') throw new TypeError('Expected a USD string');
  const m = /^(-?)\$?(\d+|\d{1,3}(?:,\d{3})+)\.(\d{2})$/.exec(text);
  if (!m) throw new RangeError('Check USD format');
  const n = BigInt(m[2].replaceAll(',', '')) * 100n + BigInt(m[3]);
  return m[1] ? -n : n;
}

export function compareSale({ listed, sale, receipts }) {
  const amount = cents(listed);
  const price = cents(sale);
  if (price <= 0n || amount < 0n) throw new RangeError('Check sale or listing sign');
  const aboveSale = amount > price;
  // This example expects one receipt under a negative-entry convention.
  // Do not sum possible reversals, or substitute a disbursement for a receipt.
  const entries = receipts.map(cents);
  if (entries.length !== 1 || entries[0] >= 0n) {
    return { aboveSale, comparison: 'review-receipts', differenceCents: null };
  }
  const magnitude = -entries[0];
  const difference = amount - magnitude;
  let comparison = 'other-difference';
  if (difference === 0n) comparison = 'equal';
  if (amount === 100n * magnitude) comparison = 'listed-100x';
  return { aboveSale, comparison, differenceCents: difference.toString() };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(compareSale({
    listed: '$16,300,794.00', sale: '$400,000.00', receipts: ['-$163,007.94']
  }));
}
