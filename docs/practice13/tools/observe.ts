// Prints the real checkAvailability output for the Practice #13 test-table inputs.
import { checkAvailability } from './src/utils/availability';
const cases = [
  ['R1', '11:30', '0', false], ['R2', '11:30', '120', false], ['R3', '11:30', '121', false],
  ['R4', '10:30', '60', false], ['R5', '11:30', '60', true], ['R6', '11:00', '60', false],
] as const;
const bookings = Object.freeze([Object.freeze({ start: 600, end: 660 })]);
const results: Record<string, unknown> = {};
for (const [id, startTime, duration, isBlocked] of cases) {
  results[id] = { input: { startTime, duration, isBlocked, now: '09:00' }, output: checkAvailability({ startTime, duration, isBlocked, existingBookings: bookings as never, now: '09:00' }) };
}
console.log(JSON.stringify({ bookingsAfter: bookings, results }, null, 2));
