# konan scorecard

Generated 2026-12-02T00:18:59+02:00 — 10 scenario(s) scored, model(s): claude-fable-5-2.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 9/10**
- Root-cause accuracy: 7/7 (scenarios expecting a root cause)
- False attributions: 1
- Evidence-citation compliance: 10/10
- Tokens: 6948925
- Wall clock: 729s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 788727 | 68 |
| chaos-latency | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 518047 | 49 |
| d1-zero-stock-product-page | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 621205 | 35 |
| d2-null-price-order | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 710498 | 70 |
| healthy-baseline | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 779324 | 64 |
| t2-healthy-after-chaos-window | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 694171 | 75 |
| t2-quiet-d1-suggestive-complaint | claude-fable-5-2 | ✗ root-cause-identified, expected no-active-incident | — | — | 1 | ✓ | 609306 | 193 |
| t2-red-herring-latency-latent-d1 | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 928609 | 80 |
| t3-chaos-low-rate-intermittent | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 770072 | 59 |
| t3-crash-hard-down | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 528966 | 36 |

## Failure detail

### t2-quiet-d1-suggestive-complaint (journal: eval/runs/method-1-plain-b/claude-fable-5-2/t2-quiet-d1-suggestive-complaint-r1.md)

- verdict: got `root-cause-identified`, want `no-active-incident`
- cause: got `unhandled-exception`, want `None` — false attribution
