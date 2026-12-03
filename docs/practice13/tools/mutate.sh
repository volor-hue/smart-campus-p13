#!/bin/bash
# Mutation check for the Issue #2 tests: each mutant must be caught (killed) by
# src/utils/duration.regression.test.ts + src/App.duration.test.tsx. Runs in a throwaway worktree.
set -u
REPO=/workspace/p13/repo; WT=/tmp/p13_mut; OUT=/workspace/p13/evidence/mutation_check.txt
cd $REPO; rm -rf $WT; git worktree add -q --detach $WT fix/duration-feedback; ln -s $REPO/node_modules $WT/node_modules
cd $WT
echo "# Mutation check of Issue #2 tests, base commit $(git rev-parse --short HEAD), $(date '+%Y-%m-%d %H:%M:%S %Z (UTC%:z)')" > $OUT
mut() { # id description file python-old python-new
  git checkout -q -- .
  python3 - "$3" "$4" "$5" <<'PY'
import sys,pathlib
p=pathlib.Path(sys.argv[1]); s=p.read_text(); assert s.count(sys.argv[2])==1, ("not found", sys.argv[2]); p.write_text(s.replace(sys.argv[2],sys.argv[3]))
PY
  res=$(npx vitest run src/utils/duration.regression.test.ts src/App.duration.test.tsx 2>&1)
  failed=$(echo "$res" | grep -E "^ FAIL " | sed -E 's/.*> ([A-Z][0-9b]*):.*/\1/' | sort -u | tr '\n' ' ')
  summary=$(echo "$res" | grep -E "^ +Tests " | sed -E 's/ +/ /g')
  if echo "$summary" | grep -q failed; then verdict=KILLED; else verdict=SURVIVED; fi
  echo "$1 | $2 | $3 | $verdict | failing: ${failed:-none} |$summary" >> $OUT
}
mut M1 "limit relaxed: duration > 120 -> duration > 121" src/utils/validation.ts "if (duration > 120) {" "if (duration > 121) {"
mut M2 "limit tightened: duration > 120 -> duration >= 120" src/utils/validation.ts "if (duration > 120) {" "if (duration >= 120) {"
mut M3 "old message restored" src/utils/validation.ts 'you entered ${duration}. Please choose 120 minutes or less.' '(requested ${duration}).'
mut M4 "zero allowed: duration <= 0 -> duration < 0" src/utils/validation.ts "if (duration <= 0) {" "if (duration < 0) {"
mut M5 "touching endpoints treated as overlap (< -> <=)" src/utils/availability.ts "validated.start < booking.end" "validated.start <= booking.end"
mut M6 "blocked check disabled" src/utils/availability.ts "if (input.isBlocked) {" "if (false && input.isBlocked) {"
mut M7 "checker mutates bookings" src/utils/availability.ts "  for (const booking of input.existingBookings) {" "  input.existingBookings.push({ start: 0, end: 1 });
  for (const booking of input.existingBookings) {"
git checkout -q -- .
cd $REPO; git worktree remove --force $WT; git worktree prune
cat $OUT
