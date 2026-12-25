import { describe, it, expect } from 'vitest';
import { parsePopupLabels } from '../src/lib/popup-labels.js';

describe('popup labels with =>', () => {
  it('works like ->', () => {
    expect(parsePopupLabels('Phone => Mobile, Mail -> E-mail')).toEqual({ Phone: 'Mobile', Mail: 'E-mail' });
  });
  it('the first ASCII separator counts', () => {
    expect(parsePopupLabels('A => B -> C')).toEqual({ A: 'B -> C' });
    expect(parsePopupLabels('A -> B => C')).toEqual({ A: 'B => C' });
  });
  it('the arrow character still wins', () => {
    expect(parsePopupLabels('A => B → C')).toEqual({ 'A => B': 'C' });
  });
});
