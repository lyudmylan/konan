# konan scorecard

Generated 2026-12-01T21:18:46+02:00 — 2 scenario(s) scored, model(s): ?, claude-haiku-5-5.
Deterministic scoring (regex + equality only); semantics: `eval/README.md`.

## Summary

- **Scenarios passed: 1/2**
- Root-cause accuracy: 1/1 (scenarios expecting a root cause)
- False attributions: 1
- Evidence-citation compliance: 1/2
- Tokens: 500457 (1 run(s) not captured)
- Wall clock: 68s total

## Scenarios

| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chaos-latency | claude-haiku-5-5 | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 500457 | 68 |
| healthy-baseline | ? | ✗ root-cause-identified, expected no-active-incident | — | — | 1 | ✗ | — | — |

## Failure detail

### healthy-baseline (journal: eval/runs/smoke-146-plain/claude-haiku-5-5/healthy-baseline-r1.md)

- verdict: got `root-cause-identified`, want `no-active-incident`
- cause: got `unhandled-exception`, want `None` — false attribution
- citation: <root>: 'usage' is a required property
- citation: wall_clock_seconds None != concluded - started (57)
