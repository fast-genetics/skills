---
name: port-tool
description: Use when asked to make a faster or lighter drop-in replacement of an existing statistical-genetics tool (an R or Python package, a slow command-line program, a closed binary) that must reproduce the original's results, or to add a tool to the fast-genetics organisation. Covers choosing the target, the licence check, building the answer key from the original, the exact port, the improved mode, validation on public data, benchmarks, releases and the repository layout.
---

# Porting a tool to fast-genetics

A fast-genetics tool does what an existing tool does, reproduces the results the existing
tool gives, and costs much less to run. It does not change the method. The original's
output on the same input is the answer key, so the port can be checked by comparison and
the only new claims are time and memory.

Every tool has two modes in one program:

| Mode | What it is | How it is checked |
|---|---|---|
| **Exact** | The original, operation for operation, errors included. Its output is the original's output | Against the original: identical |
| **Improved** (the default) | The exact mode, plus the corrections of the original's errors and the speed-ups that leave the original's path of operations | Against the exact mode: every difference counted and explained |

A user who must reproduce a published analysis runs the exact mode (`--exact`; cojo_fast
calls it `--gcta-compat`). Everyone else gets the improved mode.

Model repositories: [cojo_fast](https://github.com/fast-genetics/cojo_fast) (a command-line
program) and [susie_fast](https://github.com/fast-genetics/susie_fast) (an R function).
Read one of them before starting. The rules for contributions are in
[CONTRIBUTING.md](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md).

Work in this order. Do not write code of the port before step 4 is done.

## 1. Choose the target

A target is worth porting when all of these hold. Write the answers down in the proposal
(the "Propose a tool" issue form asks for them).

| Question | Good sign |
|---|---|
| Is it widely used? | A standard step of many pipelines, cited in the thousands |
| Does the cost hurt? | Hours or days per analysis, memory that forces workarounds, or a cheap call made hundreds of thousands of times |
| Is there headroom? | R, Python, Perl, or C++ that rereads its input and recomputes for every call |
| Is it already done? | Search GitHub, crates.io, PyPI and bioRxiv for existing fast ports first |
| Can it be reproduced exactly? | Deterministic, or random with a seed whose generator can be ported |
| May it be ported? | See step 2 |

Poor targets: tools already written for speed by specialists (PLINK, bcftools, REGENIE),
tools whose pain is a web service or data access and not computation, and tools whose
results cannot be reproduced exactly (see step 3).

Port one code path, not the whole package: the function or module people run at scale
(`susie_rss()`, not all of susieR; COJO, not all of GCTA). List what is out of scope.

## 2. Check the licence of the original, first

Find the licence of the exact version to be ported (the `LICENSE` file, the package
`DESCRIPTION`, the download page, the source headers) and of every library whose code will
be followed closely. Then:

| Licence of the original | What is allowed | Licence of the port |
|---|---|---|
| GPL, LGPL, AGPL | Read and port the source | GPL-3.0-or-later (check version compatibility: GPL-2.0-only code cannot go into a GPL-3.0 work) |
| MIT, BSD, Apache-2.0, MPL-2.0 | Read and port the source, keep the copyright notices | GPL-3.0-or-later, the organisation's default |
| Public domain | Anything | GPL-3.0-or-later |
| None stated, "academic use only", "non-commercial", custom terms | Stop and ask the maintainers. Do not read, copy or port the source | to be decided with the maintainers |
| Closed binary | Never decompile or disassemble. Work from the paper and the documentation only, and compare outputs, if the terms of use allow running it for this | GPL-3.0-or-later |

Record the result in the repository:

* `README.md`, section "Upstream and licence": the original's name, version, licence and
  link; what was ported from source and what was written from the paper; the licence of
  the port.
* `THIRD_PARTY.md`: the copyright notice and licence text of every project whose code was
  followed, per source file of the port.
* Ask users to cite the original authors for the method, not the port.

When the licence is unclear, say so to the person directing the work and wait. This table
is a working rule, not legal advice.

## 3. Pin the original and what "reproduced" means

Pin: the version (and commit), how it was built or installed, and everything its numbers
depend on (BLAS, the C maths library, compiler, R or Python version). Build a container of
the original so that anyone can run it.

There is one standard: **the exact mode reproduces the original's results, and anyone can
verify it.** Reproduced means identical: the files the original writes, byte for byte, or,
for a function that returns numbers and not files, every number with the same bits. For a
method that draws random numbers it means identical for the same seed, which requires
porting the original's generator and sampling routines too.

Run the original against itself first: twice on the same input, with other thread counts,
on another machine, with another BLAS. Where the original does not reproduce its own
output, identity is asked on the platform where it does (for example "R with its reference
BLAS on the same machine"), and the README says so and gives the size of the original's
own run-to-run differences.

A tool for which no platform gives identical results is not a fast-genetics tool. Do not
replace identity by a tolerance.

## 4. Build the answer key before the port

The answer key is the original's output on a fixed set of inputs, plus the scripts that
made it. It has three tiers, and the first two are required:

1. **Bundled.** Small synthetic data made by a deterministic script, and the original's
   stored results on it. Runs in seconds in `cargo test` and in CI, without the original
   installed. A `selftest` command of the binary runs a subset.
2. **Public campaign.** Real data that anyone can download (1000 Genomes 30x, the eQTL
   Catalogue, the GWAS Catalog and the like), with scripts in `validation/` that download
   it, run the original and the port, and compare. This is what the README's numbers must
   be reproducible from.
3. **Private data**, optional. More runs on data that cannot be shared add confidence, and
   the README may report them, marked as not reproducible by others. Nothing derived from
   such data is committed (see step 11).

Inputs to cover:

* every option of the code path, alone and in combination (a list of configurations);
* real data of several kinds and sizes, including the known hard regions (the MHC, long
  LD blocks, loci with many signals, the largest genes);
* damaged and unusual input (missing values, duplicates, CRLF, extreme values, an empty
  result) and reference data that does not fit the study;
* failures: where the original stops with an error, the port stops with the same message
  and exit status.

Compare everything the original returns, not a summary. Write the comparison so that the
first difference of a run is reported with its position.

## 5. The exact port, operation for operation

* Follow the original's arithmetic in its order. Floating-point sums are not associative:
  keep the summation order, the precision (R sums in long double), and the library
  functions (`exp`, `log`, `pow` from the system's C library, as the original calls them).
* Port the libraries the result depends on where needed (a sparse solver, an optimiser, a
  random number generator), with their notices in `THIRD_PARTY.md`.
* Keep the interface: the original's option names, defaults, input and output formats, so
  that an existing command or call needs one word changed.
* An option that is not ported stops the program with a message. Nothing is ignored
  silently.
* Reproduce the original's errors too. Each one found is written down for step 7, not
  fixed here.
* When a run differs, find the first number that differs and compare the intermediate
  quantities with an instrumented build of the original. Do not loosen the comparison.

Done when the whole answer key is identical.

## 6. Speed-ups that keep the result (both modes)

These change how the work is organised and not one bit of the result, so they belong to
the exact mode as well.

* Measure first. The usual gains: not rereading input, not recomputing what did not
  change, packed data with population counts, sharing work between the calls of a batch,
  SIMD that gives the same bits, and bounds that avoid an exact computation whose result
  cannot matter.
* Rerun the answer key after every change. A change that alters one bit is reverted, or
  moved to step 7.
* Keep the plain path as an option (no shortcuts, no SIMD) and include it in the
  validation, so that every shortcut is tested against it.
* Add a batch mode for the case the tool exists for: many regions, traits or genes in one
  call.

## 7. The improved mode: corrections and speed-ups that leave the original's path

Now look at the method as a whole and not line by line. Two kinds of change go here, and
only here:

* **Corrections.** The errors of the original found in step 5.
* **Logical speed-ups.** Changes that reach the same answer by another route: another
  factorisation or algorithm, a reordered or blocked sum, a closed form in place of an
  iteration, an earlier exit, single precision where it is provably enough. They are
  mathematically the same method but not the same sequence of operations, so the last
  digits can differ.

Rules:

* The improved mode is the default; `--exact` (or the tool's name for it) turns every
  change of this step off at once. The exact mode stays in the program and in the
  validation for good: it is what makes the improved mode checkable.
* Each change is a separate, named item with its own switch in the code, so that it can be
  tested alone.
* Validate the improved mode against the exact mode on the whole answer key and report,
  per change: the number of runs whose output differs, the largest numerical difference,
  and every case where a discrete result differs (a selected variant, a credible set, a
  significance call). A numerical difference needs a bound and a reason; a discrete
  difference needs an explanation of which answer is right and why.
* A speed-up that changes discrete results and is not a correction is not accepted.
* When a correction changed the result of a run, the log of that run says so.

Write the corrections up for users in the README (step 10), in a folded section "Errors
of the original that are fixed here": one short paragraph per error with what the original
does, what the tool does, and how often it mattered in the validation. The long form, with
a small example on the bundled data and the responsible line of the original's source,
goes to `docs/<TOOL>_NOTES.md`. That is the whole of the reporting: the organisation does
not file reports with the original's maintainers.

Behaviour of the original that is odd but intended is reproduced in both modes and
documented.

## 8. Benchmark

* Same machine, same input, one thread unless stated; wall time, CPU time and peak memory.
  Both modes.
* **Totals:** the whole validation campaign, not the best ratio.
* **Known hard cases:** the regions people dread (the MHC, a locus with hundreds of
  signals, the largest reference panel), by name.
* **Scaling:** time and memory against the size of the problem (number of regions,
  variants per region, samples in the panel, number of signals), from small to the largest
  that was run, for the original and the tool. The chart must show where the gain becomes
  worth having, and where it is not: say when the original is the better choice ("for a
  handful of loci, GCTA is fine").

## 9. Continuous integration, releases and containers

Copy `.github/workflows/ci.yml` and `release.yml`, `container/` and `build.sh` from a model
repository and change the tool's name.

* **CI** (`ci.yml`, on every push and pull request): build, `selftest`, and the bundled
  cases against the stored results of the original. It is small, and it is required: it is
  what allows a change to be merged without a person rereading it, and it shows any
  visitor that the claim still holds.
* **Release** (`release.yml`, on a version tag `v1.2.3`): runs the tests, builds the
  binary on an old glibc (manylinux2014) so that it runs on practically every Linux, runs
  `selftest` on it, attaches it with its checksum to a GitHub release, and pushes the
  container image `ghcr.io/fast-genetics/<tool>:<version>` and `:latest`.
* **Containers.** One Docker image serves both Docker and Apptainer / Singularity
  (`apptainer pull docker://ghcr.io/fast-genetics/<tool>:latest`); no separate Singularity
  build is published. `container/<tool>.def` is kept for clusters that must build from
  source.
* **Visibility.** While a repository is private, its release files and its image can only
  be fetched by members, so the install commands of the README do not work for anyone
  else. When the repository is made public the releases become public with it; the
  container image does not: set the package's visibility to public once, in the package's
  settings on GitHub.
* Nothing in CI may need restricted data or a secret other than the built-in token.

## 10. README and AGENTS.md

`README.md` follows [references/README_TEMPLATE.md](references/README_TEMPLATE.md). In
order, it says: what this is and what it replaces; how it is better (three numbers and one
chart); how to install and run it; whether it is really the same (the validation table);
then, folded, the errors of the original that are fixed, the other details, and the
original's licence.

`AGENTS.md` is the one compact guide for scripts and AI agents, in two parts:

1. **Using the tool:** when to use it and when the original is fine, how to get it, the
   commands, the two modes, inputs and outputs, exit statuses, what goes wrong, what not
   to do. An agent that reads only this file can run the tool correctly.
2. **Improving this repository:** how to build and run the tests; which files hold what;
   the rule that a change to a code path that affects results comes with the validation
   rerun; how to add a correction or a logical speed-up (step 7); how to add a bundled
   case; a link to `CONTRIBUTING.md`.
   It ends with the sections "What must never be written here" (the privacy rule of step
   11, as what a session looks for before every commit, issue and pull request) and "Where
   the work is tracked" (the board, and that all issues are filed in `fast-genetics/skills`),
   both copied from a model repository. `AGENTS.md` is the file every session in the
   repository reads, so the rule has to be there and not only in this skill.

`CLAUDE.md` holds the one line `@AGENTS.md`, so that Claude Code loads the same guide.

There is no agent skill for using a tool: its usage is written once, in `AGENTS.md`. Add a
row for the tool to the table in the README of `fast-genetics/skills` and to the
organisation's profile, nothing else.

## 11. What goes in the repository

```
README.md             the template in references/README_TEMPLATE.md
AGENTS.md             using the tool, and improving the repository
CLAUDE.md             the line @AGENTS.md
CONTRIBUTING.md       three lines pointing to the organisation's rules
THIRD_PARTY.md        notices of the code that was followed
LICENSE               GPL-3.0-or-later unless step 2 says otherwise
src/  tests/          the port; bundled cases against stored results of the original
examples/             a runnable example on public data, with expected output
validation/           scripts of the public campaign; validation/public for its job lists
docs/VALIDATION.md    what was compared, on what, the result, how to repeat it
docs/<TOOL>_NOTES.md  the errors of the original, and what else was learned about it
docs/img/             the charts of the README, light and dark
container/            Dockerfile and Apptainer definition
.github/              workflows (ci.yml, release.yml) and the issue forms
```

Everything here becomes public. Never commit, and never write into an issue, a pull
request, a commit message or a CI log:

* genotypes, per-variant statistics, LD matrices or anything else derived from
  restricted-access data (aggregate counts and timings of private runs are fine);
* paths, user names, project names or job logs of a cluster or a cloud environment;
* credentials, tokens, or the contents of environment variables;
* details of unpublished analyses the data came from.

Before a repository is made public, check every commit of every branch, the release
files, the container image and the texts of issues and pull requests for these.

## 12. Before the tool is announced

- [ ] Licence of the original checked and stated in the README; `THIRD_PARTY.md` complete
- [ ] Original pinned (version, build, dependencies) and available as a container
- [ ] Exact mode identical to the original on the whole answer key; the platform stated
- [ ] Improved mode compared with the exact mode; every difference counted and explained
- [ ] Bundled cases pass in CI without the original installed
- [ ] Public campaign reproducible from `validation/` with public data only
- [ ] Benchmarks: totals, the known hard cases, and scaling, on one stated machine
- [ ] README follows the template, with the folded section on the errors that are fixed
- [ ] `AGENTS.md` has both parts and the section "What must never be written here"
- [ ] The tool has its row in the README of `fast-genetics/skills` and in the profile
- [ ] A release exists; the binary and the container pass `selftest`
- [ ] Nothing restricted or private anywhere in the history, releases, image or texts
- [ ] A row for the tool in the organisation's tables
