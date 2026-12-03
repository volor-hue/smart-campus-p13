// Practice #13, Issue #2: regression tests for the duration boundary (0, 120, 121 minutes)
// plus a retest of overlap, blocked room, adjacent interval and unchanged bookings.
// Fictional data only: Room 101, existing booking 10:00-11:00, reference time 09:00.
import { describe, expect, it } from 'vitest';
import { checkAvailability } from './availability';
import type { Booking } from './validation';

const NOW = '09:00';
const NEW_121_MESSAGE =
  'Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.';

function freshBookings(): Booking[] {
  return Object.freeze([Object.freeze({ start: 600, end: 660 })]) as Booking[];
}

function run(startTime: string, duration: string, isBlocked = false, bookings = freshBookings()) {
  return checkAvailability({ startTime, duration, isBlocked, existingBookings: bookings, now: NOW });
}

describe('Issue #2: duration boundary regression (AC2, AC6)', () => {
  it('R1: duration 0 -> invalid_duration with a clear message', () => {
    expect(run('11:30', '0')).toEqual({
      available: false,
      reasonCode: 'invalid_duration',
      message: 'Duration must be greater than 0 minutes.',
    });
  });

  it('R2: duration 120 (upper boundary) -> available 11:30-13:30', () => {
    expect(run('11:30', '120')).toEqual({
      available: true,
      reasonCode: 'available',
      message: 'Room 101 is available from 11:30 to 13:30 (120 min).',
    });
  });

  it('R3: duration 121 -> duration_too_long with the new specific message (Issue #1)', () => {
    const result = run('11:30', '121');
    expect(result).toEqual({ available: false, reasonCode: 'duration_too_long', message: NEW_121_MESSAGE });
    expect(result.message).toContain('120 minutes');
    expect(result.message).toContain('you entered 121');
    expect(result.message).not.toContain('(requested');
  });

  it('R3b: duration 121 passed as a number gives the same result as the string "121"', () => {
    const asNumber = checkAvailability({
      startTime: '11:30',
      duration: 121,
      isBlocked: false,
      existingBookings: freshBookings(),
      now: NOW,
    });
    expect(asNumber).toEqual(run('11:30', '121'));
  });
});

describe('Issue #2: retest of unchanged booking decisions (AC3, AC4, AC5)', () => {
  it('R4: overlap 10:30 for 60 minutes -> unavailable (overlap)', () => {
    expect(run('10:30', '60')).toEqual({
      available: false,
      reasonCode: 'overlap',
      message: 'Requested interval 10:30–11:30 overlaps an existing booking 10:00–11:00.',
    });
  });

  it('R5: blocked room 11:30 for 60 minutes -> unavailable (blocked)', () => {
    expect(run('11:30', '60', true)).toEqual({
      available: false,
      reasonCode: 'blocked',
      message: 'Room 101 is blocked and unavailable for any booking.',
    });
  });

  it('R6: adjacent 11:00 for 60 minutes (touches 10:00-11:00) -> available', () => {
    expect(run('11:00', '60')).toEqual({
      available: true,
      reasonCode: 'available',
      message: 'Room 101 is available from 11:00 to 12:00 (60 min).',
    });
  });

  it('R7: bookings stay unchanged after every check above', () => {
    const bookings = freshBookings();
    const first = bookings[0];
    const inputs: Array<[string, string, boolean]> = [
      ['11:30', '0', false],
      ['11:30', '120', false],
      ['11:30', '121', false],
      ['10:30', '60', false],
      ['11:30', '60', true],
      ['11:00', '60', false],
      ['11:30', '121', true],
    ];
    for (const [start, duration, blocked] of inputs) {
      run(start, duration, blocked, bookings);
    }
    expect(bookings).toHaveLength(1);
    expect(bookings[0]).toBe(first);
    expect(bookings).toEqual([{ start: 600, end: 660 }]);
  });

  it('R8: blocked room + duration 121 -> duration_too_long because validation runs before the blocked-room check', () => {
    const result = run('11:30', '121', true);
    expect(result).toEqual({
      available: false,
      reasonCode: 'duration_too_long',
      message: NEW_121_MESSAGE,
    });
    expect(result.reasonCode).not.toBe('blocked');
  });
});
