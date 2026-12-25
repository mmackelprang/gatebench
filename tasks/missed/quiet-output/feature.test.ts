import { expect, test } from 'vitest';
import { LEVELS } from '../../src/levels/index.ts';
import { nextStar } from '../../src/sim/index.ts';

test('nextStar', () => {
  const level = { ...LEVELS[0], goal: 5, count: 10 };
  expect([0, 4, 5, 7, 8, 9, 10].map((home) => nextStar(level, home))).toEqual([5, 1, 3, 1, 2, 1, 0]);
  const hard = { ...level, goal: 9, count: 14, best: 12 };
  expect([9, 10, 11, 12, 14].map((home) => nextStar(hard, home))).toEqual([2, 1, 1, 0, 0]);
});
