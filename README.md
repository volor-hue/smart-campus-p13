# Smart Campus Room Availability Checker

KBTU · AI-Driven Software Engineering · Practice #13 (Team Workflow and Collaboration)
Completed by: 24B031863 Lashbayev Nurbek

A small React + TypeScript + Vite single-page app that checks whether **Room 101**
(fictional Library Study Room) is free for a requested start time and duration.
It only *checks* availability: it never creates, saves or confirms a booking.
All data is fictional: one existing booking 10:00–11:00 (`[{ start: 600, end: 660 }]`),
default reference "current time" 09:00.

## Requirements

- Node.js 20 or newer (tested with Node 24.22.1, npm 11.21.1)
- npm (the committed `package-lock.json` is respected by `npm ci`)

## Setup

```bash
npm ci            # install the exact dependency versions from package-lock.json
```

## Run

```bash
npm run dev       # start the Vite dev server (http://localhost:5173)
npm run build     # production build into dist/ (not committed)
npm run preview   # serve the built app locally
```

## Test and checks

```bash
npm test          # Vitest, all unit, contract, regression and UI (jsdom) tests
npm run typecheck # TypeScript, no emit
npm run lint      # ESLint
```

## Acceptance criteria

| ID  | Rule |
|-----|------|
| AC1 | The start time is in the future (strictly after the reference current time). |
| AC2 | The duration is greater than 0 and at most 120 minutes. |
| AC3 | A request that overlaps an existing booking is unavailable; touching endpoints (e.g. 11:00 after 10:00–11:00) is allowed. |
| AC4 | A blocked room is unavailable for every request. |
| AC5 | The result is clear and checking never changes the existing bookings. |
| AC6 | Invalid inputs show understandable feedback (reason code + message). |

Order of checks: input validation (AC1, AC2, AC6) → blocked room (AC4) → overlap (AC3).

## Project structure

```
index.html                 Vite entry page
src/main.tsx               React bootstrap
src/App.tsx                UI: inputs, Check Availability button, result panel
src/data/fixtures.ts       Fictional room name and existing booking (10:00–11:00)
src/utils/validation.ts    Parsing and validation of start time, duration, reference time (AC1, AC2, AC6)
src/utils/availability.ts  Pure availability engine: validation → blocked → overlap (AC3–AC5)
src/utils/time.ts          Time helpers (minutesToHHMM, parsing)
src/utils/canBook.ts       Boolean booking rule kept from earlier practices
src/utils/common_cases.json Shared test cases T1–T13 with expected results
src/utils/*.test.ts        Contract, boundary, common-suite and review-evidence tests
src/App*.test.tsx          UI tests with React Testing Library (jsdom)
src/llm/                   Optional "Explain availability" mock-LLM module from Practice #11 (not wired to a real model; no API keys)
src/components/            ExplainAvailability component (Practice #11)
scripts/                   Helper scripts used by earlier practices (vite-node)
AGENTS.md                  Rules for AI coding agents working in this repository
```

## Team workflow (Practice #13)

- `main` holds the reviewed baseline. Work happens on feature branches
  (e.g. `fix/duration-feedback`) and reaches `main` only through a reviewed pull request.
- Every change starts from an issue with acceptance criteria; commits reference the issue (`#1`, `#2`).
- A human reviewer must approve before merge; nobody self-approves.

## Security notes

- No secrets, API keys or personal data are stored in this repository.
- `.env*`, logs, `node_modules/`, `dist/` and `coverage/` are git-ignored.
