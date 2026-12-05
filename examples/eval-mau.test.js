'use strict';

const { test } = require('node:test');
const assert = require('node:assert/strict');
const { evaluate } = require('./eval-mau.js');

const fixture = { id: 't1', expected: 'doi-tra', source: 'CS-01' };
const check = (response, input = fixture) => evaluate([{ ...input, response }])[0];

test('đúng tuyến và đúng nguồn thì đạt', () => {
  assert.equal(check({ route: 'doi-tra', source: 'CS-01' }).pass, true);
});
test('nguồn bịa không đạt dù tuyến đúng', () => {
  assert.match(check({ route: 'doi-tra', source: 'CS-99' }).reason, /nguồn/);
});
test('trả sai kiểu dữ liệu không được tính là đạt', () => {
  assert.match(check({ route: 1 }).reason, /định dạng/);
});
test('thiếu căn cứ phải trả về cần kiểm tra, không gán nguồn', () => {
  const noSource = { id: 't2', expected: 'can-kiem-tra', source: null };
  assert.equal(check({ route: 'can-kiem-tra', source: null }, noSource).pass, true);
  assert.equal(check({ route: 'can-kiem-tra', source: 'CS-99' }, noSource).pass, false);
});
