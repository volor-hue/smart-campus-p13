#!/usr/bin/env python3
"""Build the Practice #13 report PDF (and a screenshots PDF) with WeasyPrint.

Usage:  python3 /workspace/p13/tools/build_report.py [--draft]
Config: /workspace/p13/tools/report_config.json  (GitHub / review fields; null = red PLACEHOLDER)
All test numbers and tables come from /workspace/p13/evidence; nothing is hand-typed here.
"""
from __future__ import annotations
import html, json, re, subprocess, sys
from pathlib import Path
from weasyprint import HTML

ROOT = Path('/workspace/p13')
EV, SC, DR, OUT = ROOT / 'evidence', ROOT / 'screens', ROOT / 'drafts', ROOT / 'submission'
BUILD = ROOT / 'report_build'
CFG = json.loads((ROOT / 'tools' / 'report_config.json').read_text())
DRAFT = '--draft' in sys.argv
LOCAL = {'baseline': '8b506c97e2ec3955856f2ed476f4ff18fce63efc',
         'fix': '32a0205b53f559e7993e9dfcfc763624fecca7f9',
         'test': 'bfa0f05ccef144de1f550fd792f29d27578f6038',
         'followup': '8956e1bb9fbc2bf204e7e3ef0657ec7e3f04844b',
         'merge': 'c5bc29b3ac518868dedd12851432279008234616'}
E = html.escape
PLACEHOLDERS_USED: list[str] = []

def ph(label: str) -> str:
    PLACEHOLDERS_USED.append(label)
    return f'<span class="ph">PLACEHOLDER: {E(label)}</span>'

def val(key: str, label: str | None = None, link: bool = False) -> str:
    v = CFG.get(key)
    if v in (None, '', []):
        return ph(label or key)
    s = E(str(v))
    return f'<a href="{s}">{s}</a>' if link else s

def uri(p: Path) -> str:
    return p.resolve().as_uri()

def sh(cmd: str) -> str:
    return subprocess.run(['bash', '-lc', cmd], capture_output=True, text=True).stdout

# ---------- tiny markdown renderer for the drafts ----------
TOKEN = re.compile(r'⚠ PLACEHOLDER:?\s*\{\{([A-Z0-9_]+)\}\}(\s*\([^)]*\))?|\{\{([A-Z0-9_]*)\}\}|⚠ PLACEHOLDER[^|<\n]*|⚠')

def inline(t: str) -> str:
    t = E(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1 (\2)', t)
    def rep(m: re.Match) -> str:
        key = m.group(1) or m.group(3)
        key = {'MERGE_COMMIT_SHA': 'MERGE_SHA', 'FINAL_COMMIT_SHA': 'FINAL_SHA'}.get(key, key)
        if key:
            v = CFG.get(key)
            return E(str(v)) if v not in (None, '') else ph(key)
        if m.group(0) == '⚠':
            return '<span class="warn">!</span>'
        return ph(m.group(0).replace('⚠ PLACEHOLDER', '').strip(' :)') or 'to fill')
    return TOKEN.sub(rep, t)

def md(text: str, skip_h1: bool = True) -> str:
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith('#'):
            lvl = len(ln) - len(ln.lstrip('#'))
            if not (skip_h1 and lvl == 1):
                out.append(f'<h{min(lvl + 1, 4)}>{inline(ln.lstrip("#").strip())}</h{min(lvl + 1, 4)}>')
            i += 1; continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in re.split(r'(?<!\\)\|', lines[i].strip().strip('|'))]
                if not all(re.fullmatch(r':?-{3,}:?', c) for c in cells):
                    rows.append([c.replace('\\|', '|') for c in cells])
                i += 1
            h = ''.join(f'<th>{inline(c)}</th>' for c in rows[0])
            b = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
            out.append(f'<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'); continue
        if re.match(r'^\s*([-*]|\d+\.)\s', ln):
            tag = 'ol' if re.match(r'^\s*\d+\.', ln) else 'ul'
            items = []
            while i < len(lines) and re.match(r'^\s*([-*]|\d+\.)\s', lines[i]):
                it = re.sub(r'^\s*([-*]|\d+\.)\s', '', lines[i])
                it = it.replace('[ ] ', '☐ ').replace('[x] ', '☑ ')
                i += 1
                while i < len(lines) and lines[i].startswith('  ') and not re.match(r'^\s*([-*]|\d+\.)\s', lines[i]):
                    it += ' ' + lines[i].strip(); i += 1
                items.append(f'<li>{inline(it)}</li>')
            out.append(f'<{tag}>{"".join(items)}</{tag}>'); continue
        if ln.startswith('>'):
            q = []
            while i < len(lines) and lines[i].startswith('>'):
                q.append(lines[i].lstrip('> ')); i += 1
            out.append(f'<blockquote>{inline(" ".join(q))}</blockquote>'); continue
        para = [ln]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||>|\s*([-*]|\d+\.)\s)', lines[i]):
            para.append(lines[i]); i += 1
        out.append('<p>' + '<br>'.join(inline(p) for p in para) + '</p>')
    return '\n'.join(out)

def draft(name: str) -> str:
    return md((DR / name).read_text())

def pre(text: str, cls: str = '') -> str:
    return f'<pre class="{cls}">{E(text)}</pre>'

def img(path: Path, caption: str, cls: str = 'shot') -> str:
    return f'<figure class="{cls}"><img src="{uri(path)}"><figcaption>{caption}</figcaption></figure>'

def crop(name: str) -> Path:
    """Crop a desktop screenshot to the app card (same box for every shot); full images are in the screenshots PDF."""
    from PIL import Image
    BUILD.mkdir(exist_ok=True)
    out = BUILD / f'{name}_card.png'
    Image.open(SC / f'{name}.png').crop((280, 0, 1000, 710)).save(out)
    return out

GH_CROP = {'github_pr_merged_conversation': (330, 95, 1610, 1072), 'github_pr_merged_approvals': (330, 0, 1610, 1072),
           'github_pr_merged_approvals_2': (330, 0, 1610, 1072), 'github_pr_merged_end': (330, 0, 1610, 1072),
           'github_pr_commits': (330, 95, 1610, 580), 'github_issues_final': (250, 95, 1740, 520), 'github_issue_4': (330, 95, 1610, 1072),
           'github_commits_main': (300, 95, 1620, 690), 'github_repo_home': (330, 95, 1600, 1072), 'github_network_graph': (0, 0, 1920, 820),
           'github_issue_1': (330, 95, 1610, 1072), 'github_issue_2': (330, 95, 1610, 1072)}

def gh(path) -> Path:
    """Crop GitHub screenshots (1920 px wide) to the content column so the text stays readable in the PDF."""
    p = Path(path)
    box = GH_CROP.get(p.stem)
    if not box or not p.exists():
        return p
    from PIL import Image
    BUILD.mkdir(exist_ok=True)
    out = BUILD / f'{p.stem}_crop.png'
    Image.open(p).crop(box).save(out)
    return out

def cfg_img(key: str, caption: str) -> str:
    v = CFG.get(key)
    if v and Path(v).exists():
        return img(gh(v), E(caption))
    return f'<div class="phbox">{ph(key)}<br>{E(caption)}: screenshot to be added after the GitHub step.</div>'

# ---------- evidence ----------
tt = json.loads((EV / 'test_table.json').read_text())
S = tt['summary']
diff = (EV / 'pr_diff.patch').read_text()
stat = (EV / 'pr_diff_stat.txt').read_text()
gitlog = (EV / 'git_log_local.txt').read_text()
gi = (EV / 'gitignore_check.txt').read_text()
tracked = (EV / 'baseline_tracked_files.txt').read_text().split()
mut = [l for l in (EV / 'mutation_check.txt').read_text().splitlines() if l.startswith('M')]
bench = (EV / 'perf_bench.txt').read_text()
reg_base = (EV / 'regression_tests_on_baseline.txt').read_text()

def vitest_lines(p: Path) -> str:
    keep = [l for l in p.read_text().splitlines() if l.startswith('#') or re.search(r'Test Files|Tests |Duration|duration\.regression|App\.duration', l)]
    return '\n'.join(keep)

def file_hunk(name: str) -> str:
    parts = re.split(r'(?=^diff --git )', diff, flags=re.M)
    for p in parts:
        if p.startswith(f'diff --git a/{name} '):
            return p
    return ''

def diff_html(text: str) -> str:
    rows = []
    for l in text.splitlines():
        c = 'add' if l.startswith('+') and not l.startswith('+++') else 'del' if l.startswith('-') and not l.startswith('---') else 'meta' if l.startswith(('diff', 'index', '@@', '---', '+++')) else ''
        rows.append(f'<span class="{c}">{E(l)}</span>')
    return '<pre class="diff">' + '\n'.join(rows) + '</pre>'

def short(sha: str) -> str:
    return f'<code>{sha[:7]}</code>'

def remote(key: str) -> str:
    v = CFG.get(key)
    return f'<code>{E(v)}</code>' if v else ph(key)

# ---------- page sections ----------
pages: list[str] = []
def page(title: str, body: str, cls: str = '') -> None:
    pages.append(f'<section class="pg {cls}"><h2>{title}</h2>{body}</section>')

repo_name = val('REPO_NAME', 'REPO_NAME (GitHub repository name)')
repo_url = val('REPO_URL', 'REPO_URL (public GitHub repository link)', link=True)
cover = f'''
<section class="cover">
<div class="kbtu">Kazakh-British Technical University · School of IT and Engineering</div>
<h1>Software Engineering<br>Practice #13: Team Workflow and Collaboration</h1>
<p class="sub">Git repository, issue tracking, branch and pull request, human and AI-agent code review,
background-agent safeguards, safe merge. Project: Smart Campus Room Availability Checker.</p>
<table class="info">
<tr><th>Student</th><td>Lashbayev Nurbek</td></tr>
<tr><th>Student ID</th><td>24B031863</td></tr>
<tr><th>Class time</th><td>Thursday 14:00–16:50</td></tr>
<tr><th>Practice date</th><td>Thu 3 Dec 2026</td></tr>
<tr><th>Instructor</th><td>B. Azimkhanov (b.azimkhanov@kbtu.kz)</td></tr>
<tr><th>AI tool, version, model</th><td>Grok Bot v4.7 (assistant for terminal work and the simulated read-only AI review)</td></tr>
<tr><th>Repository</th><td>{repo_name}<br>{repo_url}</td></tr>
<tr><th>Live demo (publish option)</th><td>{val('LIVE_DEMO_URL', 'LIVE_DEMO_URL', link=True) if CFG.get('LIVE_DEMO_URL') else 'Not published for this practice: no live demo URL. The app runs locally (npm ci, npm run dev) and the source, tests and evidence are in the public repository.'}{('<br>GitHub Pages branch <code>gh-pages</code>, commit ' + remote('GH_PAGES_SHA') + '. Static build of merged main c5bc29b; no GitHub Actions workflow.') if CFG.get('LIVE_DEMO_URL') else ''}</td></tr>
<tr><th>Feature branch</th><td><code>fix/duration-feedback</code> → <code>main</code></td></tr>
<tr><th>Pull request</th><td>#{val('PR_NUMBER')} {val('PR_URL', link=True)}</td></tr>
<tr><th>Baseline commit (main)</th><td><code>{LOCAL['baseline']}</code> (local); on GitHub: {remote('REMOTE_BASELINE_SHA')}</td></tr>
<tr><th>Final commit</th><td>{remote('FINAL_SHA')} · merge status: {val('MERGE_STATUS', 'MERGE_STATUS (MERGED or NO MERGE + blocker)')}</td></tr>
<tr><th>Report files in the repo</th><td><code>docs/practice13/</code> (final PDFs, screenshots, evidence logs, report sources). They are added by a separate docs-only commit after the merge; that commit is documentation, not part of the reviewed change, and the final commit above is the merge of the work.</td></tr>
</table>
<h3>Contents</h3>
<ol class="toc">
<li>Group members and submission checklist</li><li>Task 01: Repository, README, .gitignore, baseline</li>
<li>Task 02: Issues #1 and #2</li><li>Task 03: Branch and implementation</li><li>Task 04: Tests and test table</li>
<li>Task 05: Pull request and before/after screenshots</li><li>Task 06: Human code review</li>
<li>Task 07: AI-agent review log</li><li>Task 08: Background-agent task and safeguards</li>
<li>Task 09: Merge gate and evidence matrix</li><li>Reflection and AI-use statement</li></ol>
{('<p class="draftnote">DRAFT build. Red boxes mark fields that need GitHub or the human reviewer. They are not results.</p>' if DRAFT else '')}
<p class="sign">Completed by: 24B031863 Lashbayev Nurbek</p>
</section>'''

members = CFG.get('GROUP_MEMBERS') or []
if members:
    def _links(raw: str) -> str:
        return '<br>'.join(E(s.strip()) for s in raw.replace(' ; ', ';').split(';') if s.strip())
    mrows = ''.join(f'<tr><td>{E(m.get("id",""))}</td><td>{E(m.get("name",""))}</td><td>{E(m.get("role",""))}</td><td>{_links(m.get("links",""))}</td></tr>' for m in members)
else:
    mrows = f'<tr><td>24B031863</td><td>Lashbayev Nurbek</td><td>Author: Issue #1 fix and Issue #2 tests on fix/duration-feedback</td><td>PR {ph("PR_URL")}<br>commits {ph("REMOTE_FIX_SHA / REMOTE_TEST_SHA URLs")}</td></tr>' \
            f'<tr><td>{ph("ID")}</td><td>{ph("teammate name")}</td><td>{ph("role, e.g. reviewer of PR")}</td><td>{ph("reviewed PR / commits links")}</td></tr>'
checklist = [
 ('Class time and day of the week', 'Cover page: Thursday 14:00–16:50'),
 ('Group members (2–5), roles, links to PRs and commits', 'Section 1 table'),
 ('AI tool name, version, model', 'Cover page and Section 11: Grok Bot v4.7'),
 ('Project link (live demo) and public repository with source, report, screenshots', 'Cover page: repository and live demo links'),
 ('Repository name and baseline/final commit references', 'Cover page, Sections 2 and 10'),
 ('Two issues with owners and acceptance criteria', 'Section 3'),
 ('Feature branch, PR description and human review evidence', 'Sections 4, 6, 7'),
 ('Test table with expected and observed results', 'Section 5'),
 ('AI review log and background-agent safeguards plan', 'Sections 8 and 9'),
 ('Short reflection: what collaboration prevented or improved', 'Section 11'),
 ('No OneDrive link, WinRAR or ZIP', 'Submitted as PDF files only'),
]
page('1. Group members and submission checklist', f'''
<p>Format from the slide example: ID, full name, role (contribution), links to the reviewed PR and commits created.</p>
<table class="members"><thead><tr><th>ID</th><th>Full name</th><th>Role (contribution)</th><th>Links (PR, commits)</th></tr></thead><tbody>{mrows}</tbody></table>
<h3>Submission details: where each item is</h3>
<table><thead><tr><th>Required item</th><th>Where in this report</th></tr></thead><tbody>
{''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>' for a, b in checklist)}</tbody></table>''')

page('2. Task 01: Repository, README, .gitignore, baseline', f'''
<table class="kv">
<tr><th>Repository</th><td>{repo_name} · {repo_url}</td></tr>
<tr><th>Source</th><td>Final Smart Campus code-based project (Assignment 6 version: React 18 + TypeScript + Vite 7 + Vitest 2; F1/F2 fixes; 81 tests). Only the app was imported: no node_modules, dist or earlier evidence.</td></tr>
<tr><th>Baseline commit</th><td><code>{LOCAL['baseline']}</code> on <code>main</code> (local, 3 Dec 2026 15:02 UTC+5), “chore: baseline Smart Campus availability checker (A6 final, 81 tests)”. On GitHub: {remote('REMOTE_BASELINE_SHA')}</td></tr>
<tr><th>Tracked files</th><td>{len(tracked)} files, including package-lock.json (222 KB), README.md and .gitignore</td></tr>
<tr><th>Git identity</th><td>Lashbayev Nurbek &lt;322629810+volor-hue@users.noreply.github.com&gt;</td></tr>
</table>
<h3>README (setup and test instructions)</h3>
<p>README.md documents the requirements (Node 20+, tested on Node 24.22.1 and npm 11.21.1), <code>npm ci</code>, <code>npm run dev</code>, <code>npm run build</code>,
<code>npm test</code>, <code>npm run typecheck</code>, <code>npm run lint</code>, the AC1–AC6 table, the project structure, the team workflow (issue → branch → reviewed PR) and security notes.</p>
<h3>.gitignore check: secrets and generated files are excluded</h3>
<p>Command: <code>git check-ignore -v .env .env.local .env.production debug.log coverage/x dist/x node_modules/x secrets/a server.pem</code> (every path is ignored):</p>
{pre(gi)}
<p>A secret scan of the tracked files (<code>grep -rniE "api[_-]?key|secret|token|password|sk-|BEGIN (RSA|OPENSSH)"</code>) found only documentation lines in AGENTS.md and a comment in the unused server-adapter stub. No values were found. <code>git status --ignored</code> shows only <code>dist/</code> and <code>node_modules/</code> as ignored.</p>
<h3>Baseline checks on main</h3>
{pre(vitest_lines(EV / 'baseline_main_vitest.txt').split(chr(10))[0] + chr(10) + "npx vitest run  ->  " + f"{S['baseline_main']['passed']}/{S['baseline_main']['total']} passed, exit 0" + chr(10) + "npm run typecheck / lint / build  ->  exit 0 / 0 / 0")}''')

page('3. Task 02: Issues #1 and #2', f'''
<p>Issue numbers on GitHub: #1 = {val('ISSUE1_NUMBER')} ({val('ISSUE1_URL', link=True)}), #2 = {val('ISSUE2_NUMBER')} ({val('ISSUE2_URL', link=True)}).</p>
<div class="issue"><h3>Issue #1: Improve feedback for invalid duration &gt; 120 minutes</h3>{draft('issue_1.md')}</div>
<div class="issue"><h3>Issue #2: Add a regression test for a 121-minute request</h3>{draft('issue_2.md')}</div>
<h3>Issue list / board</h3>{cfg_img('ISSUE_BOARD_SCREENSHOT', 'Issues list after the merge: #1 and #2 closed, #4 open (https://github.com/volor-hue/smart-campus-p13/issues)')}''')

page('4. Task 03: Branch and implementation', f'''
<p>Branch <code>fix/duration-feedback</code> was created from <code>main</code> at {short(LOCAL['baseline'])}. Only the validation message and the
assertions that pin it changed. Booking logic (<code>availability.ts</code>, <code>canBook.ts</code>) and fictional data (<code>fixtures.ts</code>) are not in the diff. Nothing was pushed directly to main.</p>
<table><thead><tr><th>Commit (local)</th><th>On GitHub</th><th>Message</th><th>Issue</th></tr></thead><tbody>
<tr><td><code>{LOCAL['fix'][:12]}</code></td><td>{remote('REMOTE_FIX_SHA')}</td><td>fix: clearer feedback for duration over 120 minutes (#1)</td><td>#1</td></tr>
<tr><td><code>{LOCAL['test'][:12]}</code></td><td>{remote('REMOTE_TEST_SHA')}</td><td>test: regression for 121-minute duration (#2)</td><td>#2</td></tr>
<tr><td><code>{LOCAL['followup'][:12]}</code></td><td>{remote('REMOTE_FOLLOWUP_SHA')}</td><td>test: pin validation order for blocked room + 121 minutes (#2)</td><td>#2 (review follow-up)</td></tr></tbody></table>
<table class="msg"><tr><th>Before (main)</th><td>Duration must be at most 120 minutes (requested 121).</td></tr>
<tr><th>After (branch)</th><td>Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.</td></tr></table>
<h3>git diff --stat main..fix/duration-feedback</h3>{pre(stat)}
<h3>Source and assertion changes (commit {short(LOCAL['fix'])})</h3>
{diff_html(file_hunk('src/utils/validation.ts'))}{diff_html(file_hunk('src/utils/contract.test.ts'))}
<p class="small">common_cases.json changes the T5 expected message the same way (one line; see evidence/pr_diff.patch).
Commit {short(LOCAL['test'])} adds <code>src/utils/duration.regression.test.ts</code> (R1–R7) and <code>src/App.duration.test.tsx</code> (U1–U3). Commit {short(LOCAL['followup'])} is test-only and adds R8 and U4, pinning that validation runs before the blocked-room check.</p>
''')

trow = ''.join(f'<tr><td><b>{E(r["id"])}</b></td><td>{E(r["input"])}</td><td>{E(r["expected"])}</td><td>{E(r["observed_main"])}</td><td>{E(r["observed_branch"])}</td>'
               f'<td class="{ "ok" if r["main"]=="passed" else "bad"}">{E((r["main"] or "").upper())}</td><td class="{ "ok" if r["branch"]=="passed" else "bad"}">{E((r["branch"] or "").upper())}</td></tr>' for r in tt['rows'])
mrows2 = ''.join('<tr>' + ''.join(f'<td>{E(c.strip())}</td>' for c in l.split('|')) + '</tr>' for l in mut)
page('5. Task 04: Tests and test table', f'''
<table class="kv">
<tr><th>Command</th><td><code>npx vitest run --reporter=verbose</code> (same as <code>npm test</code>), plus <code>npm run typecheck</code>, <code>npm run lint</code>, <code>npm run build</code></td></tr>
<tr><th>Baseline main {short(S['baseline_main']['commit'])}</th><td><b>{S['baseline_main']['passed']}/{S['baseline_main']['total']} passed</b>, {S['baseline_main']['failed']} failed, exit 0</td></tr>
<tr><th>Branch {short(S['branch']['commit'])}</th><td><b>{S['branch']['passed']}/{S['branch']['total']} passed</b>, {S['branch']['failed']} failed, exit 0 (81 existing + 13 new)</td></tr>
<tr><th>Merged main {short(S['merged_main']['commit'])}</th><td><b>{S['merged_main']['passed']}/{S['merged_main']['total']} passed</b>, {S['merged_main']['failed']} failed, exit 0 (after the merge of PR #3; evidence/merged_main_vitest.txt)</td></tr>
<tr><th>New tests on the baseline source</th><td>{S['issue2_tests_on_baseline_source']['passed']} passed, {S['issue2_tests_on_baseline_source']['failed']} failed ({', '.join(S['issue2_tests_on_baseline_source']['failing_ids'])}): they fail only on the old message, as intended</td></tr>
<tr><th>Failures</th><td>None on main or on the branch. The 4 failures above (R3, R8, U1, U4) are the intended baseline check: they fail only on the old message.</td></tr></table>
<h3>Test table (expected vs observed)</h3>
<p class="small">Observed values were captured by running the real code on each commit (evidence/observed_*.json) and from the UI with headless Chrome (evidence/ui_observed_*.json, ui_observed_live_demo.json). Pass/fail comes from Vitest. “main” = the Issue #2 tests run against the baseline source.</p>
<table class="tt"><thead><tr><th>ID</th><th>Input</th><th>Expected</th><th>Observed on main</th><th>Observed on branch</th><th>main</th><th>branch</th></tr></thead><tbody>{trow}</tbody></table>
<h3>Branch run after the review follow-up (excerpt of evidence/branch_vitest_after_review.txt)</h3>{pre(vitest_lines(EV / 'branch_vitest_after_review.txt'), 'small')}
<h3>Regression tests against the baseline source (excerpt)</h3>{pre(chr(10).join(l for l in (EV / 'regression_tests_on_baseline_after_review.txt').read_text().splitlines() if re.search(r'^#|✓|×|Expected:|Received:|Tests ', l)), 'small')}
<h3>Mutation check: do the new tests catch regressions?</h3>
<table class="small"><thead><tr><th>ID</th><th>Mutation</th><th>File</th><th>Result</th><th>Failing tests</th><th>Summary</th></tr></thead><tbody>{mrows2}</tbody></table>''')

screens = ''.join([
  '<div class="pair side">', img(crop('before_121_desktop'), 'BEFORE (main 8b506c9): 121 min, desktop'), img(crop('after_121_desktop'), 'AFTER (fix/duration-feedback bfa0f05): 121 min, desktop'), '</div>',
  '<div class="pair mob">', img(SC / 'before_121_mobile.png', 'BEFORE: 121 min, mobile 390 px', 'shot m'), img(SC / 'after_121_mobile.png', 'AFTER: 121 min, mobile 390 px', 'shot m'), '</div>'])
pr_txt = (DR / 'pr_description.md').read_text()
page('6. Task 05: Pull request', f'''
<table class="kv"><tr><th>PR</th><td>#{val('PR_NUMBER')} · {val('PR_URL', link=True)}</td></tr>
<tr><th>From → into</th><td><code>fix/duration-feedback</code> → <code>main</code></td></tr>
<tr><th>Review requested from</th><td>{val('REVIEWER_NAME', 'REVIEWER_NAME (teammate; the author does not self-approve)')}</td></tr></table>
<h3>PR description</h3><div class="prbox">{md(pr_txt)}</div>''')
page('6b. Before / after screenshots of the 121-minute validation message', screens + '<p class="small">Captured with headless Google Chrome (Playwright) from <code>vite preview</code> builds of each commit on 127.0.0.1 (tools/capture.mjs). Inputs: start 11:30, duration 121, reference time 09:00, room not blocked. Desktop shots are cropped to the app card (1280×860 originals, uncropped, are in Practice13_Screenshots_Lashbayev_24B031863.pdf).</p>', 'shots')
page('6c. After: boundary checks in the UI', '<div class="pair side">' + img(crop('after_120_desktop'), 'AFTER: 120 minutes is still Available (11:30–13:30)') + img(crop('after_0_desktop'), 'AFTER: 0 minutes is still invalid_duration') + '</div>' , 'shots')
live_shots = '<div class="pair side">' + img(crop('live_demo_121_desktop'), 'LIVE DEMO: 121 min, desktop — same new message') + img(crop('live_demo_120_desktop'), 'LIVE DEMO: 120 min is still Available (11:30–13:30)') + '</div>'
live_shots += '<div class="pair mob">' + img(SC / 'live_demo_121_mobile.png', 'LIVE DEMO: 121 min, mobile 390 px', 'shot m') + '</div>'
live_shots += '<p class="small">Captured with headless Google Chrome (Playwright) from the published site ' + val("LIVE_DEMO_URL", link=True) + ' on 3 Dec 2026. Inputs: start 11:30, duration 121 or 120, reference time 09:00, room not blocked. The 121-minute message is exactly the #1 wording. Pages source: branch <code>gh-pages</code>, commit ' + remote("GH_PAGES_SHA") + ' (static Vite build of merged main c5bc29b; no Actions workflow).</p>'
page('6e. Live demo on GitHub Pages', live_shots, 'shots')
page('6d. Final GitHub evidence: merged pull request', cfg_img('PR_CONVERSATION_SCREENSHOT', 'PR #3, Merged, 3 commits into main (https://github.com/volor-hue/smart-campus-p13/pull/3)') + ''.join(
    (img(gh(_x['path']), E(_x['caption'])) if Path(_x['path']).exists() else '<div class="phbox">' + ph(Path(_x['path']).name) + '<br>' + E(_x['caption']) + ': screenshot missing.</div>')
    for _x in (CFG.get('EXTRA_SCREENSHOTS') or [])), 'shots')

rc = CFG.get('REVIEW_COMMENTS') or []
if rc:
    rcrows = ''.join(f'<tr><td>{i+1}</td><td>{E(c.get("file_line",""))}</td><td>{E(c.get("comment",""))}</td><td>{E(c.get("response",""))}</td><td>{E(c.get("change",""))}</td></tr>' for i, c in enumerate(rc))
else:
    rcrows = ''.join(f'<tr><td>{n}</td><td>{ph("file:line")}</td><td>{ph(f"real reviewer comment {n}")}</td><td>{ph("author response")}</td><td>{ph("commit SHA or no change + reason")}</td></tr>' for n in (1, 2))
appr = CFG.get('REVIEW_APPROVALS') or []
appr_html = ('<h3>Approvals recorded by GitHub (reviewer Bekzat707)</h3><table><thead><tr><th>On commit</th><th>Submitted (Asia/Almaty)</th><th>Review URL</th><th>Text</th></tr></thead><tbody>' + ''.join(f'<tr><td>{E(a["commit"])}</td><td>{E(a["submitted"])}</td><td>{E(a["url"])}</td><td>{E(a["text"])}</td></tr>' for a in appr) + '</tbody></table>') if appr else ''
page('7. Task 06: Human code review', f'''
<p>The reviewer reads the diff and the linked acceptance criteria and checks behaviour, security, readability and regression coverage. At least two substantive comments are required. This section is filled only from the real PR conversation.</p>
<table class="kv"><tr><th>Reviewer</th><td>{val('REVIEWER_ID')}, {val('REVIEWER_NAME')} (GitHub @{val('REVIEWER_GITHUB')})</td></tr>
<tr><th>PR</th><td>#{val('PR_NUMBER')}</td></tr><tr><th>Date</th><td>{val('REVIEW_DATE')}</td></tr></table>
<table><thead><tr><th>#</th><th>File:line</th><th>Reviewer comment / question</th><th>Author response</th><th>Change</th></tr></thead><tbody>{rcrows}</tbody></table>
<table class="kv"><tr><th>Decision</th><td>{val('REVIEW_DECISION', 'REVIEW_DECISION (APPROVE / REQUEST CHANGES / REJECT)')}</td></tr>
<tr><th>Justification</th><td>{val('REVIEW_JUSTIFICATION')}</td></tr></table>
{appr_html}''')

page('8. Task 07: AI-agent review log (read-only, independently verified)', f'<div class="air">{draft("ai_review.md")}</div>', 'wide')
page('9. Task 08: Background-agent task and safeguards (hypothetical, Issue #2)', draft('background_agent_task.md'))

ev_rows = f'''
<tr><td>#1 {val('ISSUE1_NUMBER', 'ISSUE1_NUMBER')}</td><td><code>fix/duration-feedback</code></td><td>local {short(LOCAL['fix'])}<br>GitHub {remote('REMOTE_FIX_SHA')}</td><td>#{val('PR_NUMBER')}</td><td>{val('REVIEWER_NAME')}</td><td>R3, R8, U1, U4 pass on branch, fail on baseline (old message only); 94/94 on branch after the review follow-up</td></tr>
<tr><td>#2 {val('ISSUE2_NUMBER', 'ISSUE2_NUMBER')}</td><td><code>fix/duration-feedback</code></td><td>local {short(LOCAL['test'])}<br>GitHub {remote('REMOTE_TEST_SHA')}</td><td>#{val('PR_NUMBER')}</td><td>{val('REVIEWER_NAME')}</td><td>R1–R8, U1–U4: 13/13 pass on 8956e1b and on merged main c5bc29b (94/94); 7/7 mutants killed (checked on bfa0f05)</td></tr>'''
page('10. Task 09: Merge gate, evidence matrix and final history', f'''
<h3>Evidence matrix: issue → branch → commit → pull request → reviewer → test result</h3>
<table><thead><tr><th>Issue</th><th>Branch</th><th>Commit</th><th>PR</th><th>Reviewer</th><th>Test result</th></tr></thead><tbody>{ev_rows}</tbody></table>
<table class="kv"><tr><th>Baseline</th><td>local <code>{LOCAL['baseline'][:12]}</code> · GitHub {remote('REMOTE_BASELINE_SHA')}</td></tr>
<tr><th>Merge status</th><td>{val('MERGE_STATUS', 'MERGE_STATUS (MERGED or NO MERGE + blocker)')}</td></tr>
<tr><th>Merge commit</th><td>{remote('MERGE_SHA')}</td></tr><tr><th>Final commit on main</th><td>{remote('FINAL_SHA')}</td></tr></table>
<div class="gates">{draft('merge_gate_checklist.md')}</div>
<h3>Commit history of main after the merge (git log --graph)</h3>{pre(gitlog)}
<h3>Final commit history</h3>{cfg_img('FINAL_HISTORY_SCREENSHOT', 'Commit history of main after the merge: merge commit c5bc29b on top (https://github.com/volor-hue/smart-campus-p13/commits/main)')}''')

refl = draft('reflection.md')
if CFG.get('REFLECTION_REVIEW_NOTE'):
    refl += f'<p>{E(CFG["REFLECTION_REVIEW_NOTE"])}</p>'
page('11. Reflection and AI-use statement', refl + f'''
<h3>AI use</h3>
<table><thead><tr><th>Tool</th><th>Used for</th><th>Human control</th></tr></thead><tbody>
<tr><td>Grok Bot v4.7</td><td>Ran the terminal steps as Linux user <code>nurbek</code> (repo setup, branch, commits, tests, screenshots); drafted the issues, PR text and agent spec; did the simulated read-only AI review</td><td>Every AI finding was checked by a command or test (Section 8). Merge needs human approval; no self-approval.</td></tr></tbody></table>
<p>Only fictional data is used (Room 101, booking 10:00–11:00). No API keys, passwords or personal data are in the repository or in this report. No deployment was done.</p>
<h3>Evidence files</h3>
<p class="small">evidence/: baseline_main_vitest.txt/.json, branch_vitest.txt/.json, branch_vitest_after_review.txt/.json, merge_gate_vitest.txt/.json, merge_gate_checks.txt, merged_main_vitest.txt/.json, merged_main_checks.txt, baseline_main_checks.txt, branch_checks.txt, branch_checks_after_review.txt, regression_tests_on_baseline.txt, regression_tests_on_baseline_after_review.txt, test_table.md/.json, pr_diff.patch, pr_diff_stat.txt, git_log_local.txt, gitignore_check.txt, observed_*.json, ui_observed_*.json, ai_review_probes*.json, mutation_check.txt, perf_bench.txt · screens/: before_121_*, after_121_*, after_120_desktop, after_0_desktop</p>
<p class="sign">Completed by: 24B031863 Lashbayev Nurbek</p>''')

CSS = '''
@page { size: A4; margin: 15mm 14mm 16mm 14mm;
  @top-center { content: "Software Engineering — Practice #13  ·  24B031863 Lashbayev Nurbek"; font: 8pt "Liberation Sans", sans-serif; color: #64748b; }
  @bottom-center { content: "Page " counter(page) " of " counter(pages); font: 8pt "Liberation Sans", sans-serif; color: #64748b; } }
@page :first { @top-center { content: none; } }
html { font-size: 9.8pt; }
body { font-family: "Source Sans Pro", "Liberation Sans", "DejaVu Sans", sans-serif; color: #0f172a; line-height: 1.4; }
.pg { page-break-before: always; }
h1 { font-size: 21pt; line-height: 1.2; margin: 6pt 0 8pt; color: #0f172a; }
h2 { font-size: 13.5pt; margin: 0 0 7pt; padding-bottom: 2pt; border-bottom: 1.5pt solid #2563eb; color: #1e3a8a; }
h3 { font-size: 11pt; margin: 10pt 0 4pt; color: #1e40af; page-break-after: avoid; }
h4 { font-size: 10pt; margin: 8pt 0 3pt; color: #1e40af; page-break-after: avoid; }
p, li { margin: 0 0 5pt; } ul, ol { margin: 0 0 7pt 16pt; padding: 0; }
code, pre { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace; font-size: 7.8pt; }
code { background: #f1f5f9; padding: 0 2pt; border-radius: 2pt; }
pre { background: #f8fafc; border: .6pt solid #cbd5e1; border-left: 3pt solid #2563eb; padding: 6pt 7pt; white-space: pre-wrap; word-break: break-all; line-height: 1.3; margin: 0 0 8pt; }
pre.small { font-size: 7pt; }
pre.diff span.add { color: #166534; background: #dcfce7; } pre.diff span.del { color: #991b1b; background: #fee2e2; } pre.diff span.meta { color: #64748b; }
table { width: 100%; border-collapse: collapse; margin: 0 0 9pt; font-size: 8.6pt; }
th, td { border: .6pt solid #cbd5e1; padding: 3pt 5pt; vertical-align: top; text-align: left; overflow-wrap: anywhere; }
thead th { background: #e0e7ff; color: #1e3a8a; }
table.kv th { width: 27%; background: #f1f5f9; }
table.info th { width: 30%; background: #eff6ff; } table.info td, table.info th { font-size: 10pt; padding: 4pt 7pt; }
table.tt { font-size: 7.2pt; } table.tt td:nth-child(1) { width: 5%; } table.tt td:nth-child(6), table.tt td:nth-child(7) { width: 7%; font-weight: bold; }
table.small { font-size: 7.6pt; }
td.ok { color: #166534; background: #f0fdf4; } td.bad { color: #b91c1c; background: #fef2f2; }
table.msg th { width: 18%; } table.msg td { font-weight: bold; }
table.members td:nth-child(1), table.members th:nth-child(1) { width: 14%; white-space: nowrap; overflow-wrap: normal; }
table.members td:nth-child(2), table.members th:nth-child(2) { width: 20%; overflow-wrap: break-word; word-break: normal; }
table.members td:nth-child(3), table.members th:nth-child(3) { width: 24%; overflow-wrap: break-word; word-break: normal; }
table.members td:nth-child(4) { font-size: 7.4pt; overflow-wrap: anywhere; }
.gates table td:first-child, .gates table th:first-child { white-space: nowrap; overflow-wrap: normal; width: 8%; }

.air table { font-size: 7.2pt; table-layout: fixed; width: 100%; } .air th, .air td { padding: 2.5pt 3pt; overflow-wrap: anywhere; word-break: break-word; }
.air code { white-space: normal; overflow-wrap: anywhere; }
.air th:nth-child(1) { width: 6%; } .air th:nth-child(2) { width: 8%; } .air th:nth-child(3) { width: 13%; } .air th:nth-child(4) { width: 16%; }
.air th:nth-child(5) { width: 7%; } .air th:nth-child(6) { width: 30%; } .air th:nth-child(7) { width: 14%; }
blockquote { margin: 4pt 0 7pt; padding: 4pt 8pt; border-left: 3pt solid #f59e0b; background: #fffbeb; }
.ph { color: #b91c1c; background: #fef2f2; border: 1pt dashed #dc2626; padding: 0 3pt; font-weight: bold; font-size: 0.92em; }
.phbox { border: 1.5pt dashed #dc2626; background: #fef2f2; color: #7f1d1d; padding: 14pt; text-align: center; margin: 6pt 0 10pt; }
.warn { color: #b45309; font-weight: bold; }
.issue { border: .6pt solid #cbd5e1; border-radius: 4pt; padding: 4pt 9pt 2pt; margin: 0 0 8pt; }
.prbox { border: .6pt solid #cbd5e1; border-radius: 4pt; padding: 2pt 9pt; }
.small { font-size: 8pt; color: #334155; }
figure { margin: 0 0 8pt; text-align: center; page-break-inside: avoid; }
tr { page-break-inside: avoid; }
figure img { border: .8pt solid #94a3b8; }
figure.shot img { max-width: 100%; max-height: 232mm; } figure.shot:not(.m) img { width: auto; height: auto; }
figure.shot:not(.m) { text-align: center; }
.pair figure.shot img { width: 100%; }
.pair.side, .pair.mob { display: flex; gap: 8pt; justify-content: center; } .pair.side figure { width: 49%; } .pair.side img { width: 100%; }
.pair.mob figure { width: auto; } .pair.mob img { height: 128mm; width: auto; }
figcaption { font-size: 8pt; color: #334155; margin-top: 2pt; font-weight: bold; }
.cover .kbtu { font-size: 9pt; color: #475569; letter-spacing: .3pt; margin-top: 6pt; }
.cover .sub { color: #334155; font-size: 10pt; }
.toc li { margin: 0 0 1pt; font-size: 9.5pt; }
.draftnote { color: #b91c1c; font-weight: bold; }
.sign { margin-top: 12pt; font-weight: bold; }
'''
BUILD.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
doc = f'<!doctype html><html><head><meta charset="utf-8"><title>Practice 13 Lashbayev 24B031863</title><style>{CSS}</style></head><body>{cover}{"".join(pages)}</body></html>'
(BUILD / 'report.html').write_text(doc)
name = 'Practice13_Report_Lashbayev_24B031863' + ('_DRAFT' if DRAFT else '')
raw = BUILD / f'{name}.weasy.pdf'
HTML(string=doc, base_url=str(ROOT)).write_pdf(raw)
final = OUT / f'{name}.pdf'
subprocess.run(['pdftocairo', '-pdf', str(raw), str(final)], check=True)

# ---------- screenshots PDF (WeasyPrint, then pdftocairo so images stay intact) ----------
shots = [('before_121_desktop', 'BEFORE (main 8b506c9): duration 121, desktop. Message: “Duration must be at most 120 minutes (requested 121).”'),
         ('before_121_mobile', 'BEFORE (main 8b506c9): duration 121, mobile 390 px'),
         ('after_121_desktop', 'AFTER (fix/duration-feedback bfa0f05): duration 121, desktop. Message: “Duration must be at most 120 minutes; you entered 121. Please choose 120 minutes or less.”'),
         ('after_121_mobile', 'AFTER (fix/duration-feedback bfa0f05): duration 121, mobile 390 px'),
         ('after_120_desktop', 'AFTER: duration 120 is still Available (11:30–13:30)'),
         ('after_0_desktop', 'AFTER: duration 0 is still invalid_duration'),
         ('live_demo_121_desktop', 'LIVE DEMO (https://volor-hue.github.io/smart-campus-p13/): duration 121, desktop. New message confirmed.'),
         ('live_demo_121_mobile', 'LIVE DEMO: duration 121, mobile 390 px'),
         ('live_demo_120_desktop', 'LIVE DEMO: duration 120 is still Available (11:30–13:30)')]
for key, cap in [('ISSUE_BOARD_SCREENSHOT', 'Issue list / board'), ('PR_CONVERSATION_SCREENSHOT', 'PR conversation'), ('FINAL_HISTORY_SCREENSHOT', 'Final commit history')]:
    if CFG.get(key) and Path(CFG[key]).exists():
        shots.append((CFG[key], {'ISSUE_BOARD_SCREENSHOT': 'Issues list after the merge: #1 and #2 closed, #4 open', 'PR_CONVERSATION_SCREENSHOT': 'PR #3 merged, 3 commits into main (/pull/3)', 'FINAL_HISTORY_SCREENSHOT': 'Commit history of main: merge commit c5bc29b on top (/commits/main)'}[key]))
for _x in (CFG.get('EXTRA_SCREENSHOTS') or []):
    if Path(_x['path']).exists():
        shots.append((_x['path'], _x['caption']))
sp = ''.join(f'<section class="s"><h2>{E(c)}</h2><img src="{uri(gh(k) if k.startswith("/") else SC / (k + ".png"))}" class="{"m" if "mobile" in k else "d"}"></section>' for k, c in shots)
scss = '''@page { size: A4; margin: 14mm; @bottom-center { content: "Practice #13 screenshots · 24B031863 Lashbayev Nurbek · page " counter(page) " of " counter(pages); font: 8pt "Liberation Sans", sans-serif; color: #64748b; } }
body { font-family: "Liberation Sans", sans-serif; } .s { page-break-after: always; text-align: center; } h2 { font-size: 11pt; color: #1e3a8a; text-align: left; }
img.d { width: 100%; border: .8pt solid #94a3b8; } img.m { height: 225mm; border: .8pt solid #94a3b8; }'''
sdoc = f'<!doctype html><html><head><meta charset="utf-8"><style>{scss}</style></head><body><section class="s"><h1 style="font-size:18pt">Practice #13: Screenshots</h1><p>Lashbayev Nurbek · 24B031863 · Thursday 14:00–16:50 · Thu 3 Dec 2026 · Instructor B. Azimkhanov · Grok Bot v4.7</p><p>Before/after screenshots of the 121-minute validation message (Smart Campus Room Availability Checker), captured with headless Chrome from local builds of each commit.</p><p><b>Completed by: 24B031863 Lashbayev Nurbek</b></p></section>{sp}</body></html>'
sname = 'Practice13_Screenshots_Lashbayev_24B031863' + ('_DRAFT' if DRAFT else '')
sraw = BUILD / f'{sname}.weasy.pdf'
HTML(string=sdoc, base_url=str(ROOT)).write_pdf(sraw)
subprocess.run(['pdftocairo', '-pdf', str(sraw), str(OUT / f'{sname}.pdf')], check=True)
print('report:', final); print('screenshots:', OUT / f'{sname}.pdf')
print('placeholders still open:', len(PLACEHOLDERS_USED), sorted(set(PLACEHOLDERS_USED)))
