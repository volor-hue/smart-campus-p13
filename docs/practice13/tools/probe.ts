// AI-review verification probes (read-only against the source; prints real outputs).
import { checkAvailability } from './src/utils/availability';
const b = Object.freeze([Object.freeze({ start: 600, end: 660 })]) as never;
const run = (startTime: string, duration: string | number, isBlocked = false) =>
  checkAvailability({ startTime, duration, isBlocked, existingBookings: b, now: '09:00' });
const probes: Record<string, unknown> = {
  'S1 html-like input "121<script>"': run('11:30', '121<script>'),
  'S1b input " 121 " (spaces)': run('11:30', ' 121 '),
  'S3 huge digits "1000000000000000000000"': run('11:30', '1000000000000000000000'),
  'S3b 400 digits': run('11:30', '9'.repeat(400)),
  'T-gap blocked + 121 (precedence)': run('11:30', '121', true),
  'T-gap negative "-5"': run('11:30', '-5'),
  'T-gap "121.0"': run('11:30', '121.0'),
};
console.log(JSON.stringify(probes, null, 2));
