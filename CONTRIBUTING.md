# Contributing to fast-genetics

fast-genetics holds faster drop-in replacements of statistical-genetics tools that give the
original's results. Contributions are welcome: a result that differs from the original, a
fix, a tool you would like to see, or a tool of your own.

## Report a result that differs from the original

This is the most useful report there is. Open an "Output differs from the original" issue in
the tool's repository with the command, the versions of both programs, and the smallest
input that shows it. If the input cannot be shared, say what kind of data it is and which
number differs.

## Propose a tool

Open a "Propose a tool" issue. A good target is widely used, costs enough to hurt, has room
to be faster, is not already ported by someone else, and has a licence that allows it.

## Add a tool

The method is written down in the
[`port-tool` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/SKILL.md),
for people and for AI coding agents alike. A tool is accepted when it meets this bar:

1. **Licence checked first.** The original's licence allows the port, and the README states
   the original, its version and licence, what was ported from source and what was written
   from the paper. Closed binaries are never decompiled.
2. **The original is pinned.** Version, build and dependencies, available as a container.
3. **"The same" is stated.** Byte identical, bit identical, identical for the same random
   seed, identical at printed precision, or statistical agreement, and on which platform.
   The highest level the original allows.
4. **Validated on public data.** The numbers in the README can be reproduced by anyone from
   the scripts in `validation/` and data that can be downloaded. As a guide: thousands of
   real regions or runs from at least two public sources, every option of the ported code
   path, and damaged or unusual input. Runs on private data may be reported in addition,
   marked as such.
5. **A small set runs in CI.** Bundled synthetic cases against stored results of the
   original, without the original installed.
6. **Differences are explained.** Every case where the output is not the original's is
   documented. Errors of the original are written up with an example, and there is a mode
   that reproduces the original exactly.
7. **Honest benchmarks.** Same machine and thread count, time and peak memory, totals over
   the validation and not only the best case.
8. **Nothing restricted in the repository.** No genotypes, per-variant statistics or LD from
   restricted-access data, no cluster paths, no credentials, in any commit.
9. **The uniform README** and repository layout
   ([template](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/references/README_TEMPLATE.md)),
   and a usage skill in [skills](https://github.com/fast-genetics/skills).

Code written by an AI agent is welcome and is held to the same bar. Say in the README who
directed the work: that person answers for it.

## Changes to an existing tool

Open a pull request. A change to a code path that affects results must come with the
validation rerun; say in the pull request what was rerun and what it gave. A new upstream
version is supported by adding it next to the existing ones (as `--susier-version` does),
not by replacing them.

## Licence

Contributions are under the licence of the repository they go into (GPL-3.0-or-later unless
its README says otherwise).
