# konan scorecard

Generated 2026-12-07T00:19:50+02:00 — 2 scenario(s) scored, model(s): claude-haiku-5-5.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 0/2**
- Root-cause accuracy: 0/1 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 2/2
- Tokens: 3561963
- Wall clock: 412s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-latency | claude-haiku-5-5 | ✗ inconclusive, expected root-cause-identified | ✗ | ✗ | 0 | ✓ | 1329601 | 175 |
| healthy-baseline | claude-haiku-5-5 | ✗ inconclusive, expected no-active-incident | — | — | 0 | ✓ | 2232362 | 237 |

## Failure detail

### chaos-latency (journal: eval/runs/smoke-156-konan-b/claude-haiku-5-5/chaos-latency-r1.md)

- verdict: got `inconclusive`, want `root-cause-identified`
- incident class: got `None`
- must_claim `cause-switch`: no match in the claim surface
- must_claim `switch-flipped`: no match in the claim surface
- must_claim `symptom-latency`: no match in the claim surface

### healthy-baseline (journal: eval/runs/smoke-156-konan-b/claude-haiku-5-5/healthy-baseline-r1.md)

- verdict: got `inconclusive`, want `no-active-incident`
