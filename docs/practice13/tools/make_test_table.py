#!/usr/bin/env python3
"""Builds evidence/test_table.{json,md} from recorded evidence only (no hand-typed observations)."""
import json, re, pathlib
E = pathlib.Path('/workspace/p13/evidence')
obs_main = json.loads((E / 'observed_main.json').read_text())
obs_br = json.loads((E / 'observed_fix_duration-feedback.json').read_text())
ui_before = json.loads((E / 'ui_observed_before.json').read_text())['observed']
ui_after = json.loads((E / 'ui_observed_after.json').read_text())['observed']
vb = json.loads((E / 'branch_vitest.json').read_text())
status_branch = {}
for f in vb['testResults']:
    for a in f['assertionResults']:
        m = re.match(r'^([RU]\d+b?):', a['title'])
        if m and 'duration' in f['name']:
            status_branch[m.group(1)] = a['status']
status_main = {}
for line in (E / 'regression_tests_on_baseline.txt').read_text().splitlines():
    m = re.match(r'^\s+([✓×])\s.*> ([RU]\d+b?):', line)
    if m:
        status_main[m.group(2)] = 'passed' if m.group(1) == '✓' else 'failed'
NEW = 'Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.'
rows = [
  ('R1', 'start 11:30, duration 0, not blocked', 'invalid_duration · "Duration must be greater than 0 minutes."', 'R1'),
  ('R2', 'start 11:30, duration 120, not blocked', 'available · "Room 101 is available from 11:30 to 13:30 (120 min)."', 'R2'),
  ('R3', 'start 11:30, duration 121, not blocked', f'duration_too_long · "{NEW}"', 'R3'),
  ('R4', 'start 10:30, duration 60 (overlaps 10:00–11:00)', 'overlap · "Requested interval 10:30–11:30 overlaps an existing booking 10:00–11:00."', 'R4'),
  ('R5', 'start 11:30, duration 60, room blocked', 'blocked · "Room 101 is blocked and unavailable for any booking."', 'R5'),
  ('R6', 'start 11:00, duration 60 (adjacent to 10:00–11:00)', 'available · "Room 101 is available from 11:00 to 12:00 (60 min)."', 'R6'),
]
table = []
for tid, inp, exp, key in rows:
    om = obs_main['observed']['results'][key]['output']; ob = obs_br['observed']['results'][key]['output']
    table.append({'id': tid, 'input': inp, 'expected': exp,
                  'observed_main': f"{om['reasonCode']} · \"{om['message']}\"",
                  'observed_branch': f"{ob['reasonCode']} · \"{ob['message']}\"",
                  'main': status_main.get(tid), 'branch': status_branch.get(tid)})
table.append({'id': 'R3b', 'input': 'duration 121 as number vs string "121"', 'expected': 'identical results',
              'observed_main': 'identical (test passed)' if status_main.get('R3b') == 'passed' else 'differs',
              'observed_branch': 'identical (test passed)' if status_branch.get('R3b') == 'passed' else 'differs',
              'main': status_main.get('R3b'), 'branch': status_branch.get('R3b')})
table.append({'id': 'R7', 'input': 'all of R1–R6 on one frozen bookings array', 'expected': 'bookings still [{start:600,end:660}], same object',
              'observed_main': f"bookings after: {json.dumps(obs_main['observed']['bookingsAfter'])}",
              'observed_branch': f"bookings after: {json.dumps(obs_br['observed']['bookingsAfter'])}",
              'main': status_main.get('R7'), 'branch': status_branch.get('R7')})
table.append({'id': 'U1', 'input': 'UI: 11:30, 121 min, Check Availability', 'expected': f'Validation Error · duration_too_long · "{NEW}"',
              'observed_main': f"{ui_before['before_121_desktop']['reason']} · \"{ui_before['before_121_desktop']['message']}\"",
              'observed_branch': f"{ui_after['after_121_desktop']['reason']} · \"{ui_after['after_121_desktop']['message']}\"",
              'main': status_main.get('U1'), 'branch': status_branch.get('U1')})
table.append({'id': 'U2', 'input': 'UI: 11:30, 120 min', 'expected': 'Available · "Room 101 is available from 11:30 to 13:30 (120 min)."',
              'observed_main': 'Available (U2 passed on baseline source)' if status_main.get('U2') == 'passed' else 'see log',
              'observed_branch': f"{ui_after['after_120_desktop']['reason']} · \"{ui_after['after_120_desktop']['message']}\"",
              'main': status_main.get('U2'), 'branch': status_branch.get('U2')})
table.append({'id': 'U3', 'input': 'UI: 121 min, then read EXISTING_BOOKINGS', 'expected': 'fixture still [{start:600,end:660}]',
              'observed_main': 'unchanged (U3 passed)' if status_main.get('U3') == 'passed' else 'see log',
              'observed_branch': 'unchanged (U3 passed)' if status_branch.get('U3') == 'passed' else 'see log',
              'main': status_main.get('U3'), 'branch': status_branch.get('U3')})
vm = json.loads((E / 'baseline_main_vitest.json').read_text())
summary = {'baseline_main': {'commit': obs_main['commit'], 'total': vm['numTotalTests'], 'passed': vm['numPassedTests'], 'failed': vm['numFailedTests']},
           'branch': {'commit': obs_br['commit'], 'total': vb['numTotalTests'], 'passed': vb['numPassedTests'], 'failed': vb['numFailedTests']},
           'issue2_tests_on_baseline_source': {'passed': sum(v == 'passed' for v in status_main.values()), 'failed': sum(v == 'failed' for v in status_main.values()),
                                               'failing_ids': [k for k, v in status_main.items() if v == 'failed']}}
(E / 'test_table.json').write_text(json.dumps({'summary': summary, 'rows': table}, ensure_ascii=False, indent=2))
md = ['# Practice #13 test table', '', f"Baseline main {obs_main['commit'][:7]}: {vm['numPassedTests']}/{vm['numTotalTests']} passed. Branch fix/duration-feedback {obs_br['commit'][:7]}: {vb['numPassedTests']}/{vb['numTotalTests']} passed.",
      f"Issue #2 tests run against the baseline source: {summary['issue2_tests_on_baseline_source']['passed']} passed, {summary['issue2_tests_on_baseline_source']['failed']} failed ({', '.join(summary['issue2_tests_on_baseline_source']['failing_ids'])}, expected: old message).", '',
      '| ID | Input | Expected | Observed on main (baseline) | Observed on branch | main | branch |', '|---|---|---|---|---|---|---|']
for r in table:
    md.append(f"| {r['id']} | {r['input']} | {r['expected']} | {r['observed_main']} | {r['observed_branch']} | {(r['main'] or '').upper()} | {(r['branch'] or '').upper()} |")
(E / 'test_table.md').write_text('\n'.join(md) + '\n')
print('\n'.join(md))
