// A6 agentic review evidence for findings F3-F6 (documents CURRENT behaviour; not a fix).
import { describe, expect, it } from 'vitest';
import { checkAvailability } from './availability';
import { parseClock } from './validation';

const base = { duration: '60', isBlocked: false, now: '09:00' };

describe('F3 (confirmed, not fixed): booking data is trusted without validation', () => {
  it('a reversed booking {start:660,end:600} is silently ignored -> overlap not detected', () => {
    const r = checkAvailability({ ...base, startTime: '10:30', existingBookings: [{ start: 660, end: 600 }] });
    expect(r.reasonCode).toBe('available');
  });
  it('a NaN booking is silently ignored', () => {
    const r = checkAvailability({ ...base, startTime: '10:30', existingBookings: [{ start: Number.NaN, end: 660 }] });
    expect(r.reasonCode).toBe('available');
  });
});

describe('F4 (plausible/unverified): live clock uses the browser time zone', () => {
  it('the same instant maps to different "now" minutes in different time zones', () => {
    const instant = new Date(Date.UTC(2026, 10, 30, 5, 0, 0)); // 10:00 in Asia/Almaty (UTC+5)
    const hm = (timeZone: string) =>
      new Intl.DateTimeFormat('en-GB', { timeZone, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).format(instant);
    // App.tsx liveClockMinutes() uses Date#getHours(), i.e. the browser zone, not a campus zone.
    expect(hm('Asia/Almaty')).toBe('10:00');
    expect(hm('Europe/London')).toBe('05:00');
  });
});

describe('F5 (unsupported): reflected XSS through the result message', () => {
  it('script-like input never reaches the message text', () => {
    const r = checkAvailability({ ...base, startTime: '<img src=x onerror=alert(1)>', existingBookings: [] });
    expect(r.reasonCode).toBe('invalid_start');
    expect(r.message).not.toMatch(/[<>]/);
    const d = checkAvailability({ ...base, startTime: '11:30', duration: '<script>alert(1)</script>', existingBookings: [] });
    expect(d.message).toBe('Duration must be a whole number of minutes.');
  });
});

describe('F6 (unsupported): "24:00" start could be reported as available', () => {
  it('24:00 parses to 1440 but every positive duration is rejected as invalid_range', () => {
    expect(parseClock('24:00', 'Start time')).toEqual({ ok: true, minutes: 1440 });
    for (const duration of ['1', '60', '120']) {
      expect(checkAvailability({ ...base, duration, startTime: '24:00', existingBookings: [] }).reasonCode).toBe('invalid_range');
    }
  });
});
