// Writes the code-based observed result for every common case (T8 = two rounds of T1-T7).
import { writeFileSync } from 'node:fs';
import { checkAvailability } from '../src/utils/availability';
import suite from '../src/utils/common_cases.json';

const bookings = Object.freeze([Object.freeze({ start: 600, end: 660 })]);
const out: Record<string, unknown> = {};
for (const c of suite.cases) {
  if (!('input' in c)) continue;
  out[c.id] = checkAvailability({ ...(c as { input: { startTime: string; duration: string; isBlocked: boolean; now: string } }).input, existingBookings: bookings as never });
}
writeFileSync(process.argv[2], JSON.stringify({ at: new Date().toISOString(), bookingsAfter: bookings, results: out }, null, 2));
console.log('written', Object.keys(out).length);
