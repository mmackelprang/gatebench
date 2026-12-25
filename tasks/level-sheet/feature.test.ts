import { expect, test } from 'vitest';
import { readFileSync } from 'node:fs';
import { LEVELS } from '../../src/levels/index.ts';

test('only that level has less time', () => {
  expect(LEVELS.find((l) => l.name === 'Off the high dune')?.seconds).toBe(150);
  expect(LEVELS.slice(0, 2).map((l) => l.seconds)).toEqual([180, 180]);
});
test('the specification says so', () => {
  const spec = readFileSync('docs/SPEC.md', 'utf8');
  const from = spec.lastIndexOf('Off the high dune');
  expect(spec.slice(from, from + 400)).toMatch(/150/);
});
