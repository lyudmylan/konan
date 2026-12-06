# Claude Code instructions

For work on this repo, read `AGENTS.md` first — it is how to work in this repo (lab
boundary, workflow, commands). An investigation (`/konan`, `/oncall`, the investigate
skill) is not work on this repo. An investigation does not read it. The investigate skill
and the surface contract hold all that an investigation needs.

`docs/product.md` is the product source of truth — ground planning and scope decisions
in it. The repo follows Charter (`charter.toml`; the section "Charter" of `AGENTS.md`).

Rules that matter in this repo:

- konan touches investigation targets **read-only**; only the eval harness may trigger
  scenarios (see the lab boundary in product.md).
- No custom loop or orchestration code — harness primitives only (architecture stance in
  product.md).
- Artifact-first publishing applies (product.md): a version flips public together with
  its scorecard.
