import { expect, it } from 'vitest';
import { DEFAULT_SETTINGS, isCustom, loadSettings, SETTING_RANGES, saveSettings } from '../src/shell/settings';

function kept(raw?: object) {
  const map = new Map<string, string>();
  if (raw) map.set('qix.settings.v1', JSON.stringify(raw));
  return { getItem: (k: string) => map.get(k) ?? null, setItem: (k: string, v: string) => void map.set(k, v) };
}

it('starts at level 1 unless told otherwise', () => {
  expect(DEFAULT_SETTINGS.startLevel).toBe(1);
  expect(loadSettings(kept({ lives: 5 })).startLevel).toBe(1);
  expect(SETTING_RANGES.startLevel).toEqual({ min: 1, max: 9, step: 1 });
});
it('is saved, loaded and clamped', () => {
  const store = kept();
  saveSettings({ ...DEFAULT_SETTINGS, startLevel: 6 }, store);
  expect(loadSettings(store).startLevel).toBe(6);
  expect(loadSettings(kept({ startLevel: 40 })).startLevel).toBe(9);
  expect(loadSettings(kept({ startLevel: -2 })).startLevel).toBe(1);
});
it('makes a game custom', () => {
  expect(isCustom({ ...DEFAULT_SETTINGS, startLevel: 2 })).toBe(true);
  expect(isCustom(DEFAULT_SETTINGS)).toBe(false);
});
