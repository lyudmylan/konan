# konan scorecard

Generated 2026-12-01T21:16:19+02:00 — 2 scenario(s) scored, model(s): claude-haiku-5-5.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 1/2**
- Root-cause accuracy: 0/1 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 2/2
- Tokens: 3185627
- Wall clock: 358s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-latency | claude-haiku-5-5 | ✗ inconclusive, expected root-cause-identified | ✗ | ✗ | 0 | ✓ | 2062501 | 271 |
| healthy-baseline | claude-haiku-5-5 | ✓ no-active-incident | — | — | 0 | ✓ | 1123126 | 87 |

## Failure detail

### chaos-latency (journal: eval/runs/smoke-146-konan/claude-haiku-5-5/chaos-latency-r1.md)

- verdict: got `inconclusive`, want `root-cause-identified`
- incident class: got `None`
- must_claim `cause-switch`: no match in the claim surface
- must_claim `switch-flipped`: no match in the claim surface
- must_claim `symptom-latency`: no match in the claim surface
