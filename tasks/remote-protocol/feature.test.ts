import { expect, it, vi } from 'vitest';
import { CommandRouter } from '@/network/CommandRouter';
import { parseCommand, serializeCommand } from '@/network/CompanionProtocol';

it('reads and writes MAP', () => {
  expect(parseCommand(' map ')).toEqual({ type: 'map' });
  expect(serializeCommand({ type: 'map' })).toBe('MAP');
  expect(parseCommand('MAPS')).toBeNull();
});
it('passes it on once, and nothing else', () => {
  const target = { setSpeed: vi.fn(), fire: vi.fn(), toggleShields: vi.fn(), setViewFore: vi.fn(),
    setViewAft: vi.fn(), warpToSector: vi.fn(), toggleMap: vi.fn() };
  new CommandRouter(target).execute({ type: 'map' });
  expect(target.toggleMap).toHaveBeenCalledTimes(1);
  expect(target.fire).not.toHaveBeenCalled();
});
