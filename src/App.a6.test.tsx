// @vitest-environment jsdom
// A6 regression tests for agentic-review findings F1 and F2 (written before the fix; red on the baseline).
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import App from './App';

afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

describe('A6 F1: non-numeric duration reaches the validator', () => {
  it('typing "abc" gives invalid_duration with the whole-number message (T10 via UI)', () => {
    render(<App />);
    fireEvent.change(screen.getByLabelText('Start time'), { target: { value: '11:30' } });
    fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: 'abc' } });
    fireEvent.click(screen.getByRole('button', { name: /check availability/i }));
    expect(screen.getByTestId('reason-code').textContent).toMatch(/invalid_duration/);
    expect(screen.getByTestId('message').textContent).toBe('Duration must be a whole number of minutes.');
  });

  it('typing "1.5" is rejected with the whole-number message', () => {
    render(<App />);
    fireEvent.change(screen.getByLabelText('Start time'), { target: { value: '11:30' } });
    fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: '1.5' } });
    fireEvent.click(screen.getByRole('button', { name: /check availability/i }));
    expect(screen.getByTestId('message').textContent).toBe('Duration must be a whole number of minutes.');
  });
});

describe('A6 F2: live reference time shown to the user stays current', () => {
  it('the live label advances with the clock, so the displayed time equals the time used', () => {
    vi.useFakeTimers({ toFake: ['Date', 'setInterval', 'clearInterval', 'setTimeout', 'clearTimeout'] });
    vi.setSystemTime(new Date(2026, 10, 30, 10, 0, 0));
    render(<App />);
    fireEvent.click(screen.getByRole('radio', { name: /use live clock/i }));
    expect(screen.getByTestId('live-now').textContent).toBe('10:00 (live)');

    act(() => {
      vi.advanceTimersByTime(5 * 60 * 1000);
    });
    expect(screen.getByTestId('live-now').textContent).toBe('10:05 (live)');

    fireEvent.change(screen.getByLabelText('Start time'), { target: { value: '10:03' } });
    fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: '30' } });
    fireEvent.click(screen.getByRole('button', { name: /check availability/i }));
    expect(screen.getByTestId('message').textContent).toBe('Start time 10:03 must be after the current time 10:05.');
  });
});
