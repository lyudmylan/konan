# konan scorecard

Generated 2026-12-09T21:37:42+02:00 — 10 scenario(s) scored, model(s): claude-fable-5-2.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 10/10**
- Root-cause accuracy: 7/7 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 10/10
- Tokens: 6800227
- Wall clock: 1601s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 585043 | 138 |
| chaos-latency | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 589597 | 113 |
| d1-zero-stock-product-page | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 554181 | 138 |
| d2-null-price-order | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 531386 | 121 |
| healthy-baseline | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 710745 | 141 |
| t2-healthy-after-chaos-window | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 619437 | 156 |
| t2-quiet-d1-suggestive-complaint | claude-fable-5-2 | ✓ inconclusive | — | — | 0 | ✓ | 1237391 | 336 |
| t2-red-herring-latency-latent-d1 | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 735973 | 159 |
| t3-chaos-low-rate-intermittent | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 773857 | 199 |
| t3-crash-hard-down | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 462617 | 100 |
