// Small, offline example. The amounts come from public county lists.
// Local aliases preserve the distinction between records without naming a payee.
import { check } from '../lib/checks.mjs'
import assert from 'node:assert/strict'

const records = [
  { record: 'ga-check-a', group: 'ga-payee-day', amount: '3220.48' },
  { record: 'ga-check-b', group: 'ga-payee-day', amount: '3220.48' },
  { record: 'md-case-a', group: 'md-owner-day', amount: '1320.81' },
  { record: 'md-case-b', group: 'md-owner-day', amount: '1320.81' }
]

function review(rows, key) {
  const events = rows.map(row => ({ id: row[key], amount: row.amount }))
  return check('verify_duplicates', { currency: 'USD', events })
}

const grouped = review(records, 'group')
const distinct = review(records, 'record')
// The last row is a simulated second import of the first check.
const replay = review([...records, records[0]], 'record')

assert.deepEqual(grouped.flags.map(flag => flag.rows), [[1, 2], [3, 4]])
assert.equal(grouped.possible_excess_excluding_conflicts, '4541.29')
assert.equal(distinct.status, 'clear')
assert.equal(distinct.possible_excess_excluding_conflicts, '0.00')
assert.deepEqual(replay.flags, [{ kind: 'repeat', rows: [1, 5] }])
assert.equal(replay.possible_excess_excluding_conflicts, '3220.48')

for (const [key, result] of Object.entries({ grouped, distinct, replay })) {
  console.log(key, result.status, result.possible_excess_excluding_conflicts)
}
