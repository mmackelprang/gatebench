import { expect, it } from 'vitest';
import { helpGroups, KEY_BINDINGS } from '../../src/input/KeyBindings';
import { GameCommand } from '../../src/types';

const command = (code: string) => KEY_BINDINGS.filter(b => b.codes.includes(code)).map(b => b.command);

it('sets the speed from both rows of digits', () => {
  for (let speed = 0; speed <= 9; speed++) {
    expect(command(`Numpad${speed}`)).toEqual([GameCommand.Speed0 + speed]);
    expect(command(`Digit${speed}`)).toEqual([GameCommand.Speed0 + speed]);
  }
});
it('leaves the help alone', () => {
  const flight = helpGroups('mission', false).find(g => g.name === 'FLIGHT')!;
  expect(flight.lines.filter(l => l.action === 'SPEED')).toEqual([{ keyLabel: '0-9', action: 'SPEED' }]);
});
