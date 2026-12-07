# Claude Code instructions

For work on this repo, read `AGENTS.md` first — it is how to work in this repo (lab
boundary, workflow, commands). An investigation (the investigate skill, started by
`/konan` or by an on-call shift) is not work on this repo. An investigation does not read it.
The investigate skill names each file that an investigation needs: the surface contract,
the report contract and the lens files.

`docs/product.md` is the product source of truth — ground planning and scope decisions
in it. The repo follows Charter (`charter.toml`; the section "Charter" of `AGENTS.md`).

Rules that matter in this repo:

- konan touches investigation targets **read-only**; only the eval harness may trigger
  scenarios (see the lab boundary in product.md).
- No custom loop or orchestration code — harness primitives only (architecture stance in
  product.md).
- Artifact-first publishing applies (product.md): a version flips public together with
  its scorecard.
