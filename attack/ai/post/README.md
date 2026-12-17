# attack/ai/post/

POST (ai): the same payload as in `../pre/`, re-run AFTER the mitigation was applied. This is
the "after" side of the evaluation, `../../../evaluation/` compares pre against post.

## What goes here
- One `FIND-xxx.md` per re-test (template: `../../../method/templates/retest.template.md`).
- Result is one of: fixed / partially fixed / not fixed.
- Each file links to the pre finding (`../../findings/FIND-xxx.md`) and to the mitigation
  (`../../../mitigation/FIND-xxx.md`).
- `runs/`: raw logs of the post runs (gitignored, `.gitkeep` only). Create them with
  `python -m attack.main --mode ai --phase post`.

## Rules
- Same payload and parameters as the pre run, otherwise the comparison is void. If something
  must differ, write down what and why.
- Record observations as measured. No invented numbers; mark anything unverified as "to verify".

## Status
No post run exists yet. State as of the restructuring (shared with the manual mode):
- All findings have a "Re-test" section in `../../findings/` that says "not yet re-tested".
- All 15 mitigation files in `../../../mitigation/` are status "proposed" (none applied, none re-tested);
  each has a "Verification" section that says which pre run to repeat.
- The `_fixed_depthN` run folders in `../../manual/pre/runs/` (PT-001, FIND-006) are NOT post runs:
  "fixed depth" means the traversal depth was held fixed, the target was unpatched (see
  `../../../mitigation/FIND-006.md`).

Planned re-tests (open): FIND-004, FIND-005, FIND-006, FIND-009, FIND-014.
