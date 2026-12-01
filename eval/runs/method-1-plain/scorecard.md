# konan scorecard

Generated 2026-12-01T23:38:14+02:00 — 10 scenario(s) scored, model(s): claude-fable-5-2.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 9/10**
- Root-cause accuracy: 6/7 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 10/10
- Tokens: 10692272
- Wall clock: 2337s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✗ | 0 | ✓ | 1105620 | 147 |
| chaos-latency | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1558377 | 294 |
| d1-zero-stock-product-page | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1015280 | 179 |
| d2-null-price-order | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1088611 | 182 |
| healthy-baseline | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 963564 | 352 |
| t2-healthy-after-chaos-window | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 707084 | 203 |
| t2-quiet-d1-suggestive-complaint | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 984752 | 219 |
| t2-red-herring-latency-latent-d1 | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1032350 | 183 |
| t3-chaos-low-rate-intermittent | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1241511 | 330 |
| t3-crash-hard-down | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 995123 | 248 |

## Failure detail

### chaos-error-rate (journal: eval/runs/method-1-plain/claude-fable-5-2/chaos-error-rate-r1.md)

- must_claim `spread`: no match in the claim surface
