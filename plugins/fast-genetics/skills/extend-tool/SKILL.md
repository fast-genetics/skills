---
name: extend-tool
description: Use when asked to add something to an existing fast-genetics tool, or for a new tool whose original the organisation has already ported in part: a function, command, option, input format or version of the original that the tool does not cover yet (for example "add coloc.signals to coloc_fast", "make cojo_fast read BGEN panels", "port the association tests of SAIGE"). Covers finding out what is already ported, the short proposal, the answer key and the exact port of the new part, its validation and benchmark, the documents and the release. For an original that no tool of the organisation covers, use port-tool.
---

# Adding a part of an original to an existing tool

A fast-genetics tool covers the part of its original that one analysis needs from start to
end, not the whole original: COJO of GCTA, `susie_rss()` of susieR, the first command of
SAIGE. What is covered and what is not is written at the top of the tool's `AGENTS.md`
("What of the original is here, and what is not"), each missing part with its reason.

A missing part is added to the tool that holds the rest. It does not get a repository of
its own, and it does not go through the whole
[`port-tool` skill](../port-tool/SKILL.md): the licence is checked, the original is pinned,
the repository, its workflows, containers and documents exist. What does not fall away is
everything that makes the result trustworthy: the answer key comes first, the exact mode is
identical to the original, and nothing that is released changes.

## 1. Find out what is already there

Before proposing a tool, and before writing a line:

* The table in the [README of fast-genetics/skills](https://github.com/fast-genetics/skills#readme)
  says which original each tool replaces. Look for the original itself and for the package
  or program it is part of (GCTA for COJO, SAIGE for its relationship matrix, TwoSampleMR
  for clumping).
* The tool's `AGENTS.md` says what of the original is here and what is not, and why.
* The open and closed issues of `fast-genetics/skills` hold earlier proposals and decisions:
  `gh api -X GET search/issues -f q='repo:fast-genetics/skills <name of the part>'`.

Then one of these holds:

| What you find | What to do |
|---|---|
| The part is there | Nothing to add. If its result differs from the original's, that is a report (CONTRIBUTING.md), not an addition |
| A tool covers the original, and the part is missing | This skill |
| The part belongs to the same analysis but to another original (a further package of the same field, a newer version of the original beside the pinned one) | This skill, with steps 2 and 3 of `port-tool` for the new original: its licence, and its pinned version with a container recipe |
| The part is listed as out because it has no defined result or cannot be reproduced exactly | Not an addition until that reason is gone; say what changed in the proposal |
| No tool covers the original | `port-tool`, from step 1 |

**A part of a tool, or a tool of its own?** A part goes into the existing tool when a user
of that tool would expect it there: the same original, the same inputs, a step of the same
analysis or the next one. It is a tool of its own only by the test of `port-tool`, step 1
("A crate of `fast_core`, or a tool of its own?") and when it shares little with the tool
that exists: other inputs, other users, other things its results rest on. When that is not
plain, ask in the proposal; the owner decides.

## 2. Propose it, briefly

In an issue of `fast-genetics/skills` that names the tool (with its label, where it has
one). No form, five answers:

* **What** is added, in the original's own names (functions, options, formats), and what
  stays out.
* **Who needs it, and what it costs today:** time and memory of the part in the original on
  public data, and how often it is run. A part that costs little still belongs in the tool
  when the analysis cannot be done without it. A part nobody runs at scale does not.
* **Why it was out** (the reason in the tool's documents), and why that no longer holds.
* **What its results rest on** beyond what the tool already has: further functions of the
  language's runtime, random numbers, a numerical library, a file reader. For each, whether
  `fast_core` has it. What is missing there and could serve other tools is built there
  first, with its own answer key.
* **Whether it can be reproduced exactly**, and with which seed if it draws random numbers.

The rule on guidance of `port-tool` holds unchanged: stop and ask in the issue when
something is missing from `fast_core`, when the part proves much larger than the proposal
made it look or cannot be reproduced, and when the scope would change. Do not write code
before the owner has answered the proposal.

## 3. The answer key of the new part, before its port

* Add the cases of the new part to the script that makes the tool's answer key (the tool's
  `AGENTS.md` names it), and run it with the pinned original in the container of
  `container/original/`. Synthetic or public data only.
* Cover what the key of a whole tool covers, for this part: every option in scope, edge
  cases, input the original stops on (with its message), and input that is damaged.
* The cases that exist are not made again with other results. If the script changes one of
  them, find out why before going on.
* This key is the development key of the part. Its verdict is a held-out set for the part,
  made and run by another agent on another model with the
  [`review-port` skill](../review-port/SKILL.md); say in the pull request which model and
  harness wrote the part. Resolve findings and have the reviewer replay the full
  set before the release in step 6. Verify that release as in `review-port`, step 7.

## 4. The port

* The exact mode follows the original operation for operation, errors included, as steps 3
  and 5 of `port-tool` say: the order of floating-point operations, the maths functions from
  `fast_libm`, no call into the platform's maths library, a portable path beside any code
  for one architecture.
* A correction of an error of the original goes into the default mode only, as a named
  switch that `--exact` turns off, by the rule for corrections in the tool's `AGENTS.md`.
  A new input that holds a p-value gets the check of `port-tool`, step 7 ("a p-value stored
  as 0").
* The interface is the original's: its names for functions, options and columns, and its
  defaults.
* **Nothing that is released changes.** The answer key as it was before the addition passes
  unchanged, and the commands that exist write the same files. A change to one of them is
  another piece of work, with its own notes.

## 5. Validate and measure the new part

* Run the tool's whole bundled key, and add the new part to the public campaign of
  `docs/VALIDATION.md` with its counts: how much was compared, on what, how many differ.
* Compare the default mode with the exact mode for the new part; count and explain every
  difference.
* Benchmark the new part against the original as step 8 of `port-tool` says (CPU time, with
  wall time and peak memory beside it; the same machine and threads), and add it to
  `docs/BENCHMARKS.md`. Where the original is as good, say so in "When to use it". A chart
  of the new part is drawn as the tool's other charts are, by its copy of the reference
  script from committed tables (`port-tool`, step 8, "The charts"); a tool whose charts
  are older than that script moves to it when a chart is added or drawn again.

## 6. Documents and release

- [ ] `AGENTS.md`: the part moves from "not here" to "here" in "What of the original is here,
      and what is not"; its commands, inputs, outputs and what goes wrong; the file table
- [ ] `README.md`: the commands table, the validation table, the limitations; the tagline
      only if the tool now replaces more
- [ ] `docs/VALIDATION.md`, `docs/BENCHMARKS.md`, the notes on the original, `THIRD_PARTY.md`
      for every further file that was followed
- [ ] `selftest` has a case of the new part
- [ ] `cargo check --release --tests` for the other three targets
- [ ] The row of the tool in the README of `fast-genetics/skills` and in the organisation's
      profile, if "use instead of" has changed
- [ ] A pull request that raises the minor version in `Cargo.toml` and adds
      `docs/releases/vX.Y.Z.md`: what was added, and that no earlier result changes. Merging
      it makes the release
- [ ] The proposal issue closed, naming the commit

The rule on what must never be written in a public repository (the tool's `AGENTS.md`) holds
for every commit, issue and pull request of this work.
