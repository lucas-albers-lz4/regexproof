import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { stripTypeScriptTypes } from 'node:module';

const pin = '14917fd0f8753933083fd379a7f9a0cc90bcc473';
const path = 'pro/src/commons/utils/stripPhoneSeparators.ts';
const checkout = process.argv[2];
assert.ok(checkout, 'usage: node replay.mjs /path/to/pass-culture-main');
assert.equal(process.versions.node, '24.8.0', 'use the pinned pro/ Node engine');

const source = execFileSync('git', ['-C', checkout, 'show', `${pin}:${path}`], {
  encoding: 'utf8',
});
const implementation = source.replace(/^\/\*\*.*?\*\/\s*/su, '');
assert.equal(
  implementation.trim(),
  String.raw`export const stripPhoneSeparators = (value: string | null | undefined) =>
  value?.replaceAll(/(\s|\.|-)/g, '') ?? ''`,
);
const javascript = stripTypeScriptTypes(implementation);
const encoded = Buffer.from(javascript).toString('base64');
const { stripPhoneSeparators } = await import(`data:text/javascript;base64,${encoded}`);

const explicit = new Set('\t\n\v\f\r\u2028\u2029\ufeff.-');
const expected = (input) =>
  (input ?? '').split('').filter((unit) => !explicit.has(unit) && !/^\p{Zs}$/u.test(unit)).join('');

const alphabet = [];
const removed = [];
for (let code = 0; code <= 0xffff; code += 1) {
  const unit = String.fromCharCode(code);
  alphabet.push(unit);
  const actual = stripPhoneSeparators(unit);
  assert.equal(actual, expected(unit), `UTF-16 unit ${code}`);
  if (actual === '') removed.push(code);
}

const strings = [
  '',
  alphabet.join(''),
  [...alphabet].reverse().join(''),
  '06.12-34 56',
  '\ud83d.\ude00',
  '\ud83d\ude00 - 06',
  '+33\u200901\u300002',
  null,
  undefined,
];
for (const input of strings) {
  assert.equal(stripPhoneSeparators(input), expected(input));
}
console.log(JSON.stringify({
  pin,
  node: process.versions.node,
  code_units: alphabet.length,
  removed_code_units: removed,
  strings_and_nullish_values: strings.length,
  result: 'pass',
}));
