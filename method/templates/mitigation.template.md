# Mitigation FIND-<nnn>: <title>

- Status: proposed | applied | re-tested: fixed | re-tested: partially fixed | re-tested: not fixed | won't fix

## Finding
- Finding: [attack/findings/FIND-<nnn>.md](../attack/findings/FIND-<nnn>.md)
- Layer: L<x> (<name>), mark "proposed, to verify" until checked against the root cause
- Severity:
- Related: other FIND ids that share the root cause or need the same fix

## Root cause
file:line, copied from the finding. "to check" if not isolated.

## Fix options
- **<option>**
  - Where: file:line
  - Effort: low | medium | high, or "to check"
  - Side effects:

## Chosen fix
What and why. "open" if the owner has not decided.

## Patch
Where the diff or branch of the patched local target lives, or "not applied".

## Verification
- Mode: manual | ai | Phase: post
- Module: `attack/modules/<file>.py` (class), or "no harness module" plus the `curl` request
- Command: `python -m attack.main --mode manual --phase post` with `Harness.run_list` reduced to the module. Same payload and parameters as the pre run.
- Pre evidence: run folder or request from the finding
- Expected observation that proves fixed:
- Result goes to: `attack/<mode>/post/FIND-<nnn>.md` (template: `method/templates/retest.template.md`)

## Residual risk
What stays open after the fix. "to check" if unknown.

## References
OWASP / CWE / papers already cited in the finding or in `method/pasta/05_vulnerability_analysis/owasp.md`.
