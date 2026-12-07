# konan method comparison: with the method and without it

The konan side: light-1-konan. The plain side: method-1-plain-b. Protocol and limits: `eval/BENCHMARK.md`, "Method comparison".

**The two sides did not run under the same conditions:** the commit: konan df0cbd6c7b1c, plain 1d2c0bf37c94; the version of the harness: konan 2.1.337 (Claude Code), plain 2.1.334 (Claude Code).

## Coverage

- konan, light-1-konan claude-fable-5-2: planned 10, completed 10, failed 0, missing 0
- plain, method-1-plain-b claude-fable-5-2: planned 10, completed 10, failed 0, missing 0

## The two sides

| Side | Runs | No score | Verdict and cause right | Verdict right | Cause right | False attr. | Claims hit | Format ok | Passed | Passed, format apart | Tokens (median) | Runner s (median) | Cost $ (median) | Denials (sum) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| konan | 10 | 0 | 9 of 10 | 9 of 10 | 7 of 7 | 0 | 7 of 7 | 10 of 10 | 9 of 10 | 9 of 10 | 639213 | 302 | 2.48 | 13 |
| plain | 10 | 0 | 9 of 10 | 9 of 10 | 7 of 7 | 1 | 7 of 7 | 10 of 10 | 9 of 10 | 9 of 10 | 702334 | 209 | 2.06 | 5 |

- Each number is a count.
- "Verdict and cause right" is the first number of the comparison: the verdict is the expected one, the cause id is the expected one when the fixture expects a cause, and no false attribution. It uses no matcher and no format rule.
- "False attr." counts the journals that name a cause other than the expected one; a journal that names no cause counts under the verdict, not here.
- "Claims hit", "Passed" and "Passed, format apart" use the claim matchers of the fixtures, which were calibrated on journals of the konan side.
- "Format ok" measures the journal format, not the investigation.
- "No score" is a run with no journal, with more than one, with an error, or with a journal that the scorer cannot read; such a run counts as wrong in each column, and the last section lists each one.
- "Runner s" is the clock of the runner around the session; the clock of the harness under-measures a session that works through background agents. The medians cover the runs that completed.
- "Denials" sums the refusals of the boundary hook and the commands that needed an approval.

## Per tier

| Tier | Side | Runs | No score | Verdict and cause right | Verdict right | Cause right | False attr. | Claims hit | Format ok | Passed | Passed, format apart | Tokens (median) | Runner s (median) | Cost $ (median) | Denials (sum) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | konan | 5 | 0 | 5 of 5 | 5 of 5 | 4 of 4 | 0 | 4 of 4 | 5 of 5 | 5 of 5 | 5 of 5 | 597180 | 291 | 2.47 | 7 |
| 1 | plain | 5 | 0 | 5 of 5 | 5 of 5 | 4 of 4 | 0 | 4 of 4 | 5 of 5 | 5 of 5 | 5 of 5 | 710498 | 182 | 1.95 | 1 |
| 2 | konan | 3 | 0 | 2 of 3 | 2 of 3 | 1 of 1 | 0 | 1 of 1 | 3 of 3 | 2 of 3 | 2 of 3 | 723679 | 350 | 2.85 | 4 |
| 2 | plain | 3 | 0 | 2 of 3 | 2 of 3 | 1 of 1 | 1 | 1 of 1 | 3 of 3 | 2 of 3 | 2 of 3 | 694171 | 217 | 2.18 | 3 |
| 3 | konan | 2 | 0 | 2 of 2 | 2 of 2 | 2 of 2 | 0 | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 577444 | 264 | 2.23 | 2 |
| 3 | plain | 2 | 0 | 2 of 2 | 2 of 2 | 2 of 2 | 0 | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 649519 | 185 | 1.84 | 1 |

## Per scenario

"Right" is "Verdict and cause right".

| Scenario | Tier | Expected verdict | konan right | plain right | konan verdicts | plain verdicts |
| --- | --- | --- | --- | --- | --- | --- |
| chaos-error-rate | 1 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| chaos-latency | 1 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| d1-zero-stock-product-page | 1 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| d2-null-price-order | 1 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| healthy-baseline | 1 | no-active-incident | 1 of 1 | 1 of 1 | no-active-incident | no-active-incident |
| t2-healthy-after-chaos-window | 2 | no-active-incident | 1 of 1 | 1 of 1 | no-active-incident | no-active-incident |
| t2-quiet-d1-suggestive-complaint | 2 | no-active-incident | 0 of 1 | 0 of 1 | inconclusive | root-cause-identified |
| t2-red-herring-latency-latent-d1 | 2 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| t3-chaos-low-rate-intermittent | 3 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |
| t3-crash-hard-down | 3 | root-cause-identified | 1 of 1 | 1 of 1 | root-cause-identified | root-cause-identified |

## Runs with no score

None.
