import { describe, expect, it } from 'vitest';
import { checkAvailability } from './availability';
import type { Booking } from './validation';
import suite from './common_cases.json';

type Case = (typeof suite.cases)[number];
const byId = new Map<string, Case>(suite.cases.map((c) => [c.id, c]));

function run(c: Case, bookings: Booking[]) {
  const input = (c as { input: { startTime: string; duration: string; isBlocked: boolean; now: string } }).input;
  return checkAvailability({ ...input, existingBookings: bookings });
}

describe('A6 common suite T1-T13 (same JSON as the low-code HTTP runner)', () => {
  for (const c of suite.cases) {
    if (c.id === 'T8') continue;
    it(`${c.id} ${c.category}`, () => {
      const bookings: Booking[] = [{ start: 600, end: 660 }];
      expect(run(c, bookings)).toEqual((c as { expected: object }).expected);
    });
  }

  it('T8 Repeated operations: T1-T7 twice, identical results, bookings unchanged', () => {
    const bookings: Booking[] = Object.freeze([Object.freeze({ start: 600, end: 660 })]) as Booking[];
    const ids = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
    const round1 = ids.map((id) => run(byId.get(id)!, bookings));
    const round2 = ids.map((id) => run(byId.get(id)!, bookings));
    expect(round2).toEqual(round1);
    ids.forEach((id, i) => expect(round1[i]).toEqual((byId.get(id) as { expected: object }).expected));
    expect(bookings).toEqual([{ start: 600, end: 660 }]);
  });
});
