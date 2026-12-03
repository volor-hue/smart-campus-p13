// Micro-benchmark for the performance-review finding: 200k checks of a 121-minute request.
import { checkAvailability } from './src/utils/availability';
const b = [{ start: 600, end: 660 }];
const N = 200_000; const runs: number[] = [];
for (let r = 0; r < 5; r++) {
  const t0 = performance.now();
  for (let i = 0; i < N; i++) checkAvailability({ startTime: '11:30', duration: '121', isBlocked: false, existingBookings: b, now: '09:00' });
  runs.push(performance.now() - t0);
}
runs.sort((a, c) => a - c);
console.log(JSON.stringify({ iterations: N, runsMs: runs.map((x) => +x.toFixed(1)), medianMs: +runs[2].toFixed(1), perCallUs: +((runs[2] / N) * 1000).toFixed(3) }));
