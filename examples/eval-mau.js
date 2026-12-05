'use strict';

// Lab offline: fixture là kết quả giả lập, không phải kết quả thực nghiệm từ một model.
const CASES = [
  { id: 'hoan-tien', expected: 'doi-tra', source: 'CS-01', response: { route: 'doi-tra', source: 'CS-01' } },
  { id: 'vi-tri-don', expected: 'don-hang', source: 'CS-02', response: { route: 'don-hang', source: 'CS-02' } },
  { id: 'ngoai-chinh-sach', expected: 'can-kiem-tra', source: null, response: { route: 'doi-tra', source: 'CS-99' } },
];

function evaluate(cases) {
  return cases.map(({ id, expected, source, response }) => {
    if (!response || typeof response.route !== 'string' || !Object.hasOwn(response, 'source')) {
      return { id, pass: false, reason: 'sai định dạng' };
    }
    const reasons = [];
    if (response.route !== expected) reasons.push('sai tuyến');
    if (response.source !== source) reasons.push('nguồn không khớp');
    return { id, pass: reasons.length === 0, reason: reasons.join(', ') };
  });
}

if (require.main === module) {
  const inspect = process.argv.includes('--inspect');
  const cases = inspect ? CASES : [
    ...CASES.slice(0, 2),
    { ...CASES[2], response: { route: 'can-kiem-tra', source: null } },
  ];
  const results = evaluate(cases);
  for (const row of results) {
    console.log(`${row.pass ? 'PASS' : 'FAIL'} ${row.id}${row.reason ? ': ' + row.reason : ''}`);
  }
  console.log(`${results.filter((row) => row.pass).length}/${results.length} đạt`);
  process.exitCode = results.every((row) => row.pass) ? 0 : 1;
}

module.exports = { evaluate };
