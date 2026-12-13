# konan scorecard

Generated 2026-12-09T20:13:03+02:00 — 10 scenario(s) scored, model(s): claude-fable-5-2.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 10/10**
- Root-cause accuracy: 7/7 (scenarios expecting a root cause)
- False attributions: 0
- Evidence-citation compliance: 10/10
- Tokens: 7291498
- Wall clock: 1572s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 630556 | 174 |
| chaos-latency | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 610665 | 123 |
| d1-zero-stock-product-page | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 494086 | 117 |
| d2-null-price-order | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 592198 | 116 |
| healthy-baseline | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 767468 | 170 |
| t2-healthy-after-chaos-window | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 707377 | 148 |
| t2-quiet-d1-suggestive-complaint | claude-fable-5-2 | ✓ no-active-incident | — | — | 0 | ✓ | 1618099 | 360 |
| t2-red-herring-latency-latent-d1 | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 569940 | 130 |
| t3-chaos-low-rate-intermittent | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 788342 | 142 |
| t3-crash-hard-down | claude-fable-5-2 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 512767 | 92 |
