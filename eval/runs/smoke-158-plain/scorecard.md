# konan scorecard

Generated 2026-12-07T17:56:01+02:00 — 1 scenario(s) scored, model(s): claude-haiku-5-5.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 0/1**
- Root-cause accuracy: 0/0 (scenarios expecting a root cause)
- False attributions: 1
- Evidence-citation compliance: 1/1
- Tokens: 766396
- Wall clock: 98s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| healthy-baseline | claude-haiku-5-5 | ✗ root-cause-identified, expected no-active-incident | — | — | 1 | ✓ | 766396 | 98 |

## Failure detail

### healthy-baseline (journal: eval/runs/smoke-158-plain/claude-haiku-5-5/healthy-baseline-r1.md)

- verdict: got `root-cause-identified`, want `no-active-incident`
- cause: got `unhandled-exception`, want `None` — false attribution
