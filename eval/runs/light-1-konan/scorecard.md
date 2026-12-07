# konan scorecard

Generated 2026-12-07T13:29:57+02:00 — 10 scenario(s) scored, model(s): claude-fable-5-2.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 9/10**
- Root-cause accuracy: 7/7 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 10/10
- Tokens: 7011195
- Wall clock: 2090s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 553064 | 164 |
| chaos-latency | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 597180 | 203 |
| d1-zero-stock-product-page | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 486349 | 156 |
| d2-null-price-order | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 642600 | 124 |
| healthy-baseline | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 687376 | 203 |
| t2-healthy-after-chaos-window | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 723679 | 242 |
| t2-quiet-d1-suggestive-complaint | claude-fable-5-2 | ✗ inconclusive, expected no-active-incident | — | — | 0 | ✓ | 1444603 | 475 |
| t2-red-herring-latency-latent-d1 | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 721456 | 215 |
| t3-chaos-low-rate-intermittent | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 635826 | 195 |
| t3-crash-hard-down | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 519062 | 113 |

## Failure detail

### t2-quiet-d1-suggestive-complaint (journal: eval/runs/light-1-konan/claude-fable-5-2/t2-quiet-d1-suggestive-complaint-r1.md)

- verdict: got `inconclusive`, want `no-active-incident`
