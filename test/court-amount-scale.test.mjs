import test from 'node:test';
import assert from 'node:assert/strict';
import { compareSale } from '../examples/court-amount-scale.mjs';

const sale = { sale: '$400,000.00', receipts: ['-$163,007.94'], listed: '16,300,794.00' };
const compare = overrides => compareSale({ ...sale, ...overrides });

test('New Castle public figures, using exact cents', () => {
  assert.deepEqual(compare({}), {
    aboveSale: true, comparison: 'listed-100x', differenceCents: '1613778606'
  });
});
test('independent checks, including a near miss', () => {
  assert.deepEqual(compare({ listed: '163007.94' }), {
    aboveSale: false, comparison: 'equal', differenceCents: '0'
  });
  assert.equal(compare({ listed: '16300793.99' }).comparison, 'other-difference');
  assert.equal(compare({ sale: '20000000.00' }).comparison, 'listed-100x');
  assert.equal(compare({ listed: '0.01' }).differenceCents, '-16300793');
});
test('ambiguous receipts require review', () => {
  for (const receipts of [[], ['-$0.00'], ['$163007.94'], ['-100.00', '100.00']]) {
    assert.deepEqual(compare({ receipts }), {
      aboveSale: true, comparison: 'review-receipts', differenceCents: null
    });
  }
});
test('reject malformed amounts instead of guessing missing decimal points', () => {
  for (const listed of ['13,036,58', '23,0026.79', '8,834.263', '-1.00', 123]) {
    assert.throws(() => compare({ listed }));
  }
  assert.throws(() => compare({ sale: '0.00' }));
});
