// @vitest-environment jsdom
// Practice #13, Issue #2: UI regression for the 121-minute validation message.
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import App from './App';
import { EXISTING_BOOKINGS } from '@/data/fixtures';

afterEach(cleanup);

function check(start: string, duration: string) {
  render(<App />);
  fireEvent.change(screen.getByLabelText('Start time'), { target: { value: start } });
  fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: duration } });
  fireEvent.click(screen.getByRole('button', { name: /check availability/i }));
}

describe('Issue #2: UI regression for duration feedback', () => {
  it('U1: 121 minutes shows a Validation Error with the specific message', () => {
    check('11:30', '121');
    const badge = screen.getByTestId('status-badge');
    expect(within(badge).getByText('Validation Error')).toBeTruthy();
    expect(screen.getByTestId('reason-code').textContent).toBe('reason code: duration_too_long');
    expect(screen.getByTestId('message').textContent).toBe(
      'Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.'
    );
  });

  it('U2: 120 minutes is still Available', () => {
    check('11:30', '120');
    expect(within(screen.getByTestId('status-badge')).getByText('Available')).toBeTruthy();
    expect(screen.getByTestId('message').textContent).toBe(
      'Room 101 is available from 11:30 to 13:30 (120 min).'
    );
  });

  it('U3: the fictional booking fixture is unchanged after the UI checks', () => {
    check('11:30', '121');
    expect(EXISTING_BOOKINGS).toEqual([{ start: 600, end: 660 }]);
  });

  it('U4: blocked room + 121 minutes still shows duration_too_long because validation runs before the blocked-room check', () => {
    render(<App />);
    fireEvent.change(screen.getByLabelText('Start time'), { target: { value: '11:30' } });
    fireEvent.change(screen.getByLabelText('Duration (minutes)'), { target: { value: '121' } });
    fireEvent.click(screen.getByLabelText('Room blocked'));
    fireEvent.click(screen.getByRole('button', { name: /check availability/i }));
    const badge = screen.getByTestId('status-badge');
    expect(within(badge).getByText('Validation Error')).toBeTruthy();
    expect(screen.getByTestId('reason-code').textContent).toBe('reason code: duration_too_long');
    expect(screen.getByTestId('message').textContent).toBe(
      'Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.'
    );
  });
});
