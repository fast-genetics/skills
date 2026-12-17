---
name: port-tool
description: Use when asked to make a faster or lighter drop-in replacement of an existing statistical-genetics tool (an R or Python package, a slow command-line program, a closed binary) that must reproduce the original's results, or to add a tool to the fast-genetics organisation. Covers the aim, choosing the target and its scope, what identity rests on, when to ask for guidance, the licence check, building the answer key from the original, the exact port, the improved mode, validation on public data, simulated data for scale, the held-out review, benchmarks, releases and the repository layout.
---

# Porting a tool to fast-genetics

**The aim.** Established, trusted tools made cheap enough to run, and documented well enough,
that people and AI agents can do analyses that were too costly before. Identity with the
original is the means, not the aim: it is what makes a faster tool trustworthy without anyone
having to validate the method again. Every rule below serves one of the two: the analysis
becomes affordable, and its results can be trusted as the original's are.

A fast-genetics tool does what an existing tool does, reproduces the results the existing
tool gives, and costs much less to run. It does not change the method. The original's
output on the same input is the answer key, so the port can be checked by comparison and
the only new claims are time and memory.

**Identity and platforms, once.** On the reference platform, Linux x86-64, the exact mode is
identical to the original, with no tolerance. On the other platforms (macOS on Apple silicon,
Windows x86-64, Linux arm64) it agrees with the reference platform's results within a stated
and tested tolerance, or is identical. Step 3 gives the rules; nothing else in this skill
changes them.

Every tool has two modes in one program:

| Mode | What it is | How it is checked |
|---|---|---|
| **Exact** | The original, operation for operation, errors included. Its output is the original's output | Against the original: identical |
| **Improved** (the default) | The exact mode, plus the corrections of the original's errors and the speed-ups that leave the original's path of operations | Against the exact mode: every difference counted and explained |

A user who must reproduce a published analysis runs the exact mode (`--exact`). Everyone
else gets the improved mode.

Model repositories: [cojo_fast](https://github.com/fast-genetics/cojo_fast) (a command-line
program) and [susie_fast](https://github.com/fast-genetics/susie_fast) (an R function).
Read one of them before starting. The rules for contributions are in
[CONTRIBUTING.md](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md).

Work in this order. Do not write code of the port before step 4 is done.

## 1. Choose the target

**First, is the original already here in part?** A tool of the organisation covers the part
of its original that one analysis needs, not the whole original. Look for the original, and
for the package or program it belongs to, in the table of the
[README of fast-genetics/skills](https://github.com/fast-genetics/skills#readme) and in
"What of the original is here, and what is not" of that tool's `AGENTS.md`. If a tool holds
part of it, the missing part is added to that tool with the
[`extend-tool` skill](../extend-tool/SKILL.md), not made as a new tool with this one.

A target is worth porting when all of these hold. Write the answers down in the proposal
(the "Propose a tool" issue form asks for them).

| Question | Good sign |
|---|---|
| Is it widely used? | A standard step of many pipelines, cited in the thousands |
| Does the cost hurt? | Hours or days per analysis, memory that forces workarounds, or a cheap call made hundreds of thousands of times |
| Is there headroom? | R, Python, Perl, or C++ that rereads its input and recomputes for every call |
| Is it already done? | Search GitHub, crates.io, PyPI and bioRxiv for existing fast ports first |
| Can it be reproduced exactly? | Deterministic, or random with a seed whose generator can be ported |
| What does identity cost? | Little of what the results rest on is left to port (see below) |
| May it be ported? | See step 2 |

Poor targets: tools already written for speed by specialists (PLINK, bcftools, REGENIE),
tools whose pain is a web service or data access and not computation, and tools whose
results cannot be reproduced exactly (see step 3).
A poor target as a whole can hold a good one: a use the original serves badly, such as
many small runs on one panel, each of which loads it again (clumping thousands of traits
with PLINK, one run per trait). Propose that use, with its measurement against the
original's fastest way of doing it, not the whole tool.

### Scope is the user's goal, not one function

Package what someone who sets out to do the analysis needs from start to end, in one tool,
so that the whole analysis becomes cheap and not one step of it. For fine-mapping that is
the LD matrix and the fit (`susie_fast ld` and `finemap`); for conditional analysis the
panel, the selection and the joint fit (COJO, not all of GCTA); for Mendelian randomisation
clumping, harmonisation, the estimators and the sensitivity tests. A step that costs little
in the original belongs in the tool when the analysis cannot be done without it: a user who
has to go back to the original for one step has gained little.

Write down what is in scope and what is out, with the reason for each item out. The usual
reasons: the cost is a web service or data access, not computation (queries of a remote
database); it is presentation (plots, reports); it is another original with its own licence
and answer key (a wrapped package); it cannot be reproduced exactly (a random method whose
generator cannot be ported); or nobody runs it at scale. Out of scope is not forbidden: an
item can be proposed later and added to the tool, by the `extend-tool` skill.

### What identity rests on

Before the proposal is accepted, find out what identity will need, not only whether it is
possible. The port has to reproduce everything the result rests on, and that is often more
than the original's own code:

| What the result rests on | Examples | Ask |
|---|---|---|
| The language's runtime | R's `long double` sums, `mean`, `var`, `lm`, `optim`, `density`, `quantile`, `solve`; Python's and NumPy's summation order | Which functions does the code path call, and in which precision? |
| Random numbers | R's Mersenne Twister, `rnorm` by inversion, `sample()` with its rejection sampling; NumPy's generators | Which generator and which sampling routines, and in which order are the draws taken? |
| Numerical libraries | the reference BLAS and LAPACK in R's order, Eigen, a sparse solver, an optimiser, DCDFLIB | Which routines, and does the result depend on their order of operations? |
| The C library | `exp`, `log`, `pow`, `printf` of numbers | Which functions decide a printed digit or a discrete result? |

For each item, write in the proposal where it will come from: already in the organisation's
shared library, `fast_core`
([fast-genetics/skills, issue 19](https://github.com/fast-genetics/skills/issues/19));
in another tool and not yet moved there; or missing. A missing item that other tools could
use (anything of a language's runtime, a generator, a numerical routine, a file reader)
belongs in `fast_core`, with its own answer key, and not in the tool: built there once, it
makes every later tool cheaper. For mr_fast, rewriting the part of R the originals rest on
was the largest single cost, and it was built inside the tool.

**A crate of `fast_core`, or a tool of its own?** What results rest on is a crate of
`fast_core`; what a person runs to reach a goal is a tool with its own repository (decided in
[issue 32](https://github.com/fast-genetics/skills/issues/32)). A part is made as a tool,
through this whole skill, only when all three hold:

* someone would run it by itself, through the original's own command or function;
* the original is slow enough for that user that a benchmark can show a gain;
* it covers what that user needs from start to end (the scope rule above), not only the
  routines some other tool happened to call.

Otherwise it is a crate. A crate holds the part of its original that the tools call
(`fast_numpy` is what LDSC calls of NumPy, not NumPy); its answer key against the pinned
original is its validation (`docs/VALIDATION.md` of `fast_core`), and it has no command
line, benchmark, container or binary. A language's runtime, a numerical library and a file
reader are crates by this test.

When a tool is accepted by this test and `fast_core` holds crates of its original, the
crates move into the tool's repository, and the other tools take them from there by a
pinned tag. PLINK is the case: a `plink_fast`, once proposed and accepted, takes
`fast_plink` and `fast_plink2`, and mr_fast and susie_fast then pin its tag beside
`fast_core`'s. Such a move has conditions:

* The crates move when the tool's repository exists and has released them, not before.
  `fast_core` keeps them in its earlier tags, which never change, and drops them from `main`
  in the release after every tool that used them has moved.
* Nothing changes a bit in the move: the crate's answer key moves with it, and each tool
  that changes its dependency shows its own key identical.
* A repository that other tools depend on tests those crates on all four platforms before
  each release, as `fast_core` does. This is the one case in which a tool's workflow runs
  on macOS, Windows and Linux arm64.
* A crate that moves must not depend on a crate of `fast_core` whose types it hands on, or
  a tool that pins the two tags gets two copies of them. (`fast_plink` and `fast_plink2`
  depend on none.)

Everything else stays in `fast_core` under one tag: a released routine never changes a bit,
so a newer tag costs a tool nothing.

Do not estimate the work in days or sessions: such guesses are not a measurement. The list
above, with what is missing, is what the decision rests on.

### Ask for guidance

The agent stops and asks the person directing the work, in the proposal issue, and waits for
the answer, when:

* the result rests on something missing from `fast_core` that other tools could use: ask
  whether to build it in `fast_core` first (the usual answer), in the tool, or not at all;
* the work turns out to need something that is not on the list of the proposal;
* an item in scope proves much larger than the list made it look, or cannot be reproduced
  exactly;
* the scope would change, in either direction.

The question says what was found and what it needs, gives the options (build it in
`fast_core`; build it in the tool; move an item out of scope, with its reason; give up the
target) and the agent's recommendation with its reasons. Do not build a foundation inside a
tool, narrow the scope, or go on past such a point without the answer.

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
* Ask users to cite the original's papers, first and always: the README ends with "How to
  cite" (step 10).
* Where the licence allows the port, nothing is asked of the original's authors, and nobody
  writes to them as part of this method, with one exception: an error found in the original
  is written down in the tool's notes, and one that meets the rule of step 7 ("Reporting an
  error to the original") is reported as an issue in the original's repository.

When the licence is unclear, say so to the person directing the work and wait. This table
is a working rule, not legal advice.

## 3. Pin the original and what "reproduced" means

Pin: the version (and commit), how it was built or installed, and everything its numbers
depend on (BLAS, the C maths library, compiler, R or Python version).

**The original's container is a recipe in the repository** (`container/original/`), with the
pinned versions, for whoever wants to run the original. That is all that is asked: nobody
has to build it, no workflow builds it, and no image of the original is published. The
container that is built, checked and published is the tool's own (step 9).

There is one standard: **the exact mode reproduces the original's results, and anyone can
verify it.** Reproduced means identical: the files the original writes, byte for byte, or,
for a function that returns numbers and not files, every number with the same bits. For a
method that draws random numbers it means identical for the same seed, which requires
porting the original's generator and sampling routines too, and taking the draws in the
original's order.

Run the original against itself first: twice on the same input, with other thread counts,
and with another BLAS (a user of R or Python often has another one without knowing it, and
it is the usual reason for a result that differs in the last digits). A second machine is
not asked for. Where the original does not reproduce its own
output, identity is asked on the platform where it does (for example "R with its reference
BLAS on the same machine"), and the README says so and gives the size of the original's
own run-to-run differences.

A tool for which no platform gives identical results is not a fast-genetics tool.

### The reference platform and the other platforms

This is the one rule on identity and platforms; the rest of the skill refers to it.

**Linux x86-64 is the reference platform.** There the exact mode is identical to the
original, as above, and there is no tolerance: not for a last digit, not for a hard case.
Every tool also builds from source, natively, on **macOS on Apple silicon (arm64), Windows
x86-64 and Linux arm64**. No binary is released for them: whoever needs one runs
`cargo build --release` and then `selftest`, which checks the build on that machine. On
these platforms the results are compared with the results of the reference platform, not
with the original, within a stated tolerance that the bundled cases test wherever they are
run (by the user who builds there; no workflow of a tool runs on these platforms):

| What | Rule on a platform that is not the reference |
|---|---|
| Discrete results: selected variants, credible sets and their members, significance calls, convergence, iteration counts, statuses, error messages and exit statuses, row order, which values are NA | identical |
| Numbers on a bounded scale: PIPs, alpha, coverage, purity, correlations, frequencies | absolute difference at most 1e-9 |
| Every other reported number: effects, standard errors, ELBO, log Bayes factors, p-values | relative difference at most 1e-9 (`abs(x - ref) <= 1e-9 * max(abs(ref), s)`, where `s` is a scale stated per column, so that values near zero are not compared to the last digit) |

Each tool states, in `docs/VALIDATION.md`, which output columns follow which rule and the
scale of each. A discrete result decided by a near-tie (a purity within 1e-9 of
`--min-abs-corr`, a change of the ELBO within 1e-9 of `--tol`) could legitimately go the
other way on another platform; the bundled cases are chosen so that none of their decisions
is that close, and the test checks the margin on the reference platform.

Why not identical everywhere: the original's own last digits differ between platforms. The
C maths library (`exp`, `log`, `pow`) is another one on each system; `long double` is 80
bits on x86-64 and 64 bits on Apple silicon (128 bits, in software, on Linux arm64), so R's
long-double sums give other bits there. Identity on another platform would need a second
validation against the original run on that platform, and the original is often not
available there at all.

A platform may still be identical to the reference: where the port carries a portable
path that gives the reference's bits (software 80-bit sums, a port of the maths functions
used), and the bundled cases and a sample of the public campaign come out bit-identical to
the reference results, the README lists it as identical. Otherwise it is listed as "within
1e-9". A tool that takes the maths functions, the long-double arithmetic and the NaN rules
from `fast_core` (step 5), and has no other platform-dependent arithmetic, gets the
reference's bits on every platform: that is the usual case now, and the tolerance is the
floor for what remains.

### Random methods

Identity for the same seed is the proof that the port is right. A random result cannot be
compared with the original's by any tolerance: two correct implementations with different
draws differ by the Monte Carlo error, which hides an error of the port of the same size.
With the same draws, every number must agree to the bit, and any difference is an error of
the port. That is what the exact mode is for, and it is checked on the whole answer key.

It is not a promise that users need from the default mode. The original's stream of random
numbers is often an accident of its implementation (one stream over all the calls of a
session, so that a result depends on what ran before it), and keeping it would forbid
batching, threads and any reordering. The improved mode may therefore draw differently, and
then promises this, stated in the README:

* the same generator and the same distributions as the original, so the method is the same;
* reproducible: the same input, seed and version give the same result, whatever the thread
  count, the batch size or the order of the jobs; each unit of work (a pair, a region, a
  gene) has its own stream derived from the seed and the unit's name, not from its position;
* not identical to the original's draws: a user who needs the original's numbers runs
  `--exact`, which keeps the original's single stream and its order;
* checked statistically against the exact mode: over many seeds, the distributions of the
  reported numbers (estimates, p-values, counts) agree, and the comparison is in
  `docs/VALIDATION.md`.

A change of draws is a change of step 7, with its own switch and its count of what changed.

## 4. Build the answer key before the port

The answer key is the original's output on a fixed set of inputs, plus the scripts that
made it. It has four tiers, and the first two are required:

1. **Bundled.** Small synthetic data made by a deterministic script, and the original's
   stored results on it. Runs in seconds in `cargo test` and in CI, without the original
   installed. A `selftest` command of the binary runs a subset. Both run on every platform
   of step 3: on the reference platform they ask for identity, elsewhere they apply the
   tolerance, and `selftest` prints which of the two it checked.
2. **Public campaign.** Real data that anyone can download (1000 Genomes 30x, the eQTL
   Catalogue, the GWAS Catalog and the like), with scripts in `validation/` that download
   it, run the original and the port, and compare. This is what the README's numbers must
   be reproducible from.
3. **Simulated data at scale**, where the gain only shows at a size no public data has (a
   biobank). A cohort made by a committed, seeded script, so that anyone can make it again.
   It supports claims about time and memory; see "Simulated data for scale" below.
4. **Private data**, optional. More runs on data that cannot be shared add confidence, and
   the README may report them, marked as not reproducible by others. Nothing derived from
   such data is committed (see step 11).

Inputs to cover:

* every function and option in scope (step 1), alone and in combination (a list of
  configurations), and the steps chained as a user chains them;
* real data of several kinds and sizes, including the known hard regions (the MHC, long
  LD blocks, loci with many signals, the largest genes);
* damaged and unusual input (missing values, duplicates, CRLF, extreme values, an empty
  result) and reference data that does not fit the study;
* failures: where the original stops with an error, the port stops with the same message
  and exit status.

Compare everything the original returns, not a summary. Write the comparison so that the
first difference of a run is reported with its position.

For each public interface advertised as compatible, substitute the port in a representative
workflow and verify that the result can be used the same way. For each headline claim,
introduce a difference that should violate it and confirm that the comparison detects it.
Limit the published claim to what the comparison checks.

### The development key and the held-out set

Everything above is the **development key**: the porter builds it, sees it, and works
against it. A port can fit its own key, so the verdict on a tool does not come from it.

* **The held-out set is made by someone else:** another agent, with no memory of the
  porting work, on another model than the one that ported, from the original's
  documentation and the scope table of `AGENTS.md` alone, before it reads the port's tests.
  The porter does not make it, does not choose its cases and does not see it before it has
  been run.
* **The porter starts it. It is a step of making the tool, not something to wait for.** When
  the development key and the public campaign pass, the porting session starts the reviewer
  itself, as a separate agent:
  * a fresh agent, not a copy of this session: it gets a brief and nothing of the
    conversation. On another model where the harness offers one (of another maker where one
    is available); where it offers none, say so in the report and ask the person who directs
    the work whether a review on the same model will do for now.
  * **The brief** names what the reviewer may read (sections 2 and 3 of
    [`review-port`](../review-port/SKILL.md): the original's documentation, the scope table
    and the interface in `AGENTS.md`, `container/original/`), what it may not open before
    its set is fixed (`tests/`, `validation/`, `docs/`, the source, the README, the issue),
    where the pinned original and the public data are, and a work directory of its own. It
    says nothing about which cases the key holds, what was hard, or what is expected to
    pass. An agent on the same machine can open the forbidden paths, so the brief forbids
    them by name and the reviewer confirms in its report that it opened none.
  * **In two phases.** First the reviewer makes its set, runs the original on it, and
    returns the SHA-256 of its manifest, without having run the tool. The porter posts that
    hash in the tool's issue. Only then is the same reviewer told where the tool's binary
    is, runs it once, and reads the port (sections 4 and 5 of `review-port`).
  * **The porter posts the first-run result in the issue before fixing anything**, as it
    came, failures first. A result that is reported only after the fixes is not a first run.
  * The reviewer reports and does not fix. The porter fixes at the cause, adds the failing
    calls and the classes the reviewer's set had and the key lacked to the bundled key, and
    has the same reviewer run its whole unchanged set again, on a binary that is not
    rebuilt meanwhile, and read the changed code: fixes made in a hurry have errors of
    their own (the first review run this way found two in the fixes).
  * A finding about a claim ("the log holds every line that...") is answered by making
    the tool do what is claimed or by making the claim exact, and the account says which.
    It is not answered by widening the filter of the comparison without saying so.
  A review asked for by a maintainer, or of a pull request from someone else, is the same
  method started from the other side. Follow [`review-port`, steps 6 and 7](../review-port/SKILL.md#6-check-and-fix-the-findings)
  through verification of the release. Include fixes in the planned release when the
  tool or extension is still in development.
* **What the porter owes the reviewer:** the scope table and the interface in `AGENTS.md`
  exact enough to call the tool from them alone, the recipe of the original's container
  (step 3), and the name of the model and the harness that wrote the port, in the pull
  request or the proposal issue. Where the session may not write the name of its own model
  into a repository, the person who directs the work adds it.
* **It is run once, and the first run is the result.** `docs/VALIDATION.md` reports it in a
  section "Held-out review": how many calls, how many identical on the first run, what was
  fixed, and the result after the fixes.
* **A failure is fixed at its cause.** The failing calls go into the bundled key. A fix
  that makes the reported input pass and nothing else is not a fix.
* **A used set is spent.** It is committed under `validation/heldout/` and becomes part of
  the development key. A later review (a new major version, a part added with
  `extend-tool`) makes a new one.

### Simulated data for scale

Some gains show only at the size of a biobank, and no public data of that size exists. Then
the third tier is used. Its rules:

* **A committed, seeded script makes the data,** and nothing of the data is committed: the
  script, the list of cohorts with their settings, and for every cohort the hash of its
  files (`validation/synthetic/`). A reader makes the cohort again and checks the hash.
  Where the generator's stream is not promised across versions (numpy's is not), the version
  is written beside the hash.
* **The reference script is [references/simulate.py](references/simulate.py)** (numpy only): a PLINK fileset of any
  size with subpopulations, admixture, families, duplicates, missing genotypes and two
  frequency spectra; with `--ld`, linkage disequilibrium between neighbouring loci; with
  `--traits`, simulated traits and the table of summary statistics of each. Copy it into
  the tool and extend it there; do not write another. What it cannot do is written at its
  top: its LD is not that of a real population, so a tool whose cost or result depends on
  real haplotypes (long blocks, the MHC) keeps those claims on the public campaign, or
  resamples a public panel.
* **Decide per tool what makes a cohort realistic enough,** by asking what changes the cost
  of the method, and make each of those a setting that is named and varied. For a kinship
  estimator it was the frequency spectrum, the share of missing genotypes (the original's
  time doubled as soon as one genotype of a chunk was missing) and the number of
  subpopulations; relatedness changed no cost, but a cohort without relatives does not
  exercise the range of values. For fine-mapping it would be the variants per region, the
  strength of LD and the number of signals. A cohort that leaves such a setting at one
  value measures one case.
* **The size is chosen from the machine the work runs on.** Measure first: the memory the
  process may use (the limit of its job or container, not the machine's total), the cores,
  the free disk, and the time there is. `simulate.py --plan` prints these and what the
  simulation itself needs, and the script refuses a run that does not fit. What the tools
  need is found on a ladder: start small, double the size, record time and peak memory of
  each program at each rung, and before the next rung estimate it from the last two; stop a
  program where the estimate passes the machine or the hour of step 8. The largest rung is
  what the machine allows, and the page says which machine that was.
* **Where the original cannot run the whole cohort, it runs a part of the same cohort.**
  For time: the first loci (or regions, or people) of it, where its cost per unit is
  constant, which is shown on the rungs it can run and not assumed; the figure for the
  whole is then an estimate and marked as one (step 8). For identity at that number of
  people: a part small enough for the original, compared in full.
* **Every number from it is labelled as simulated,** wherever it is quoted: the README, the
  charts (in the title or the axis), `docs/BENCHMARKS.md`, `AGENTS.md`, a release note.

**What it supports.** Time and memory. The tool's claim of identity with the original
rests on the bundled cases and the public campaign, and the README does not cite simulated
data for it. The comparison is run on the simulated cohorts all the same, wherever the
original can run, and reported in `docs/VALIDATION.md` as an additional check on simulated
data: it costs little, and size finds errors that small data cannot show (a fast
implementation in single precision agreed with its original to 1e-6 at 3,000 people and
was off by 0.02 at 20,000). At sizes the original cannot reach, fast tools can only be
compared with each other: say that, and say what the comparison rests on (the tool was
identical to the original up to the largest size the original ran).

## 5. The exact port, operation for operation

* Follow the original's arithmetic in its order. Floating-point sums are not associative:
  keep the summation order, the precision (R sums in long double), and the library
  functions as the reference platform computes them: `exp`, `log`, `pow` and the other maths
  functions from `fast_libm` (glibc's, on every platform; never `f64::exp` and the like,
  which call the platform's own library), long-double sums from `fast_base::ld`, and where
  NA and NaN meet in double arithmetic, `fast_base::x86`.
* Port the libraries the result depends on where needed (a sparse solver, an optimiser, a
  random number generator), with their notices in `THIRD_PARTY.md`. Take what `fast_core`
  already has, by a pinned tag (`fast_rlib = { git = "https://github.com/fast-genetics/fast_core",
  tag = "vX.Y.Z" }`, with `Cargo.lock` committed). A routine that is missing and that other
  tools could use is added to `fast_core` with its own answer key, in a pull request there
  (released by merging it), and the tool moves to the new tag. A routine of `fast_core` is
  never copied into a tool and never changed for one: one that must follow another version
  of the original goes beside the old one, under the version's name.
* Raising a pin later is not a change to a result path of the tool: the shared crate
  guarantees that a released routine never changes a bit (a rewrite there needs a test of
  the old form against the new on fresh random inputs, and its CI refuses a changed line in
  a released key). It comes with the tool's bundled key and nothing more, and the pull
  request for it is opened by the shared crate's release, in every repository that pins an
  older tag. The rule is in `CONTRIBUTING.md`, "Raising a pin"; a tool's `AGENTS.md` repeats
  it in one bullet.
* Keep the interface: the original's option names, defaults, input and output formats, so
  that an existing command or call needs one word changed.
* An option that is not ported stops the program with a message. Nothing is ignored
  silently.
* No code that only builds on x86-64 without a portable path. Inline assembly (`asm!`, the
  x87 instructions behind R's long-double sums) and vector instructions
  (`std::arch::x86_64`, AVX2, BMI2) sit behind `#[cfg(target_arch = "x86_64")]`, with a
  portable Rust path next to them. The x87 sums already exist with their portable path in
  `fast_base::ld`; use them rather than new assembly. A portable path for vector code gives
  the same bits (it is the plain path of step 6). A portable path for what the hardware
  computes differently (x87 long double) gives the reference's bits if it emulates it, and
  is within the tolerance above if not. The bundled tests run the portable paths on x86-64
  too, behind a switch, so that CI on Linux x86-64 checks them without a macOS runner. *
  Reproduce the original's errors too. Each one found is written down for step 7, not fixed
  here. * When a run differs, find the first number that differs and compare the
  intermediate quantities with an instrumented build of the original. Do not loosen the
  comparison.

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

### Look for: a p-value stored as 0

One thing is looked for in every original, whether or not step 5 met it. A table of a large
study stores a p-value below the smallest double (4.9e-324, |z| above about 38) as 0. A tool
that derives a quantity from the stored p-value then loses, or ties, exactly its strongest
variants: a correlation taken from p has no value, an order by p puts them all in first
place and the tie rule decides between them, a filter on p drops or stops on them. Found in
TwoSampleMR (the Steiger test drops every variant with a p-value of 0 and stops when the
outcome has one) and in PLINK's clumping as ieugwasr calls it (the lead variant among them
is the first in the panel, not the strongest).

* **The check.** List every place where the original reads a stored p-value, and write
  down for each: what does it do when the p-value is 0, and when several are 0? Put a
  p-value of 0, and several, into the answer key (step 4), so that the exact mode is held
  to what the original does with them.
* **The rule for the default mode.** A quantity is never derived from a stored p-value when
  the effect and its standard error are in the table: it comes from the effect and the
  standard error, and from the p-value only where those are unusable. Where the text of the
  input still holds what the double lost (`1e-400`), the text may decide before the effect
  does. The exact mode keeps what the original does.
* A use that only compares p with a threshold needs no change: 0 passes it as the true
  value would. A stop with a message on a p-value of 0 is not silent and may stay, if the
  documentation tells the user to give effects instead.
* Each such change is a named change like any other of this step, with its switch, its line
  in the log and its count. Where the original's authors chose the p-value on purpose it is
  a choice of method and not the correction of a slip: the maintainer decides it first, and
  the notes mark it as a decision.
* A tool that reads no p-value says so in its `AGENTS.md`, in one sentence, with a test
  where a p column exists and must not matter.

Write the corrections up for users in the README (step 10), in the folded section "The n
errors we identified in the original, and corrected": one short paragraph per error with what the original
does, what the tool does, and how often it mattered in the validation. The long form, with
a small example on the bundled data and the responsible line of the original's source,
goes to `docs/<TOOL>_NOTES.md`.

Behaviour of the original that is odd but intended is reproduced in both modes and
documented.

### Reporting an error to the original

Most of what is found is not worth a maintainer's time, and a stream of small reports from
an organisation that ports many tools would be read as noise. Only the most severe errors
are reported, by this rule.

**Reported**, when either holds:

1. The original gives a wrong number or a wrong selection without a stop, and without a
   warning that names the problem, on input that a user can reach through documented options.
2. A documented feature cannot run at all: every call stops.

and the trigger is realistic: the error occurred at least once on public data, or the
input that sets it off is what the original's own readers and documented workflow produce,
or what users plainly write (a p-value of 0, a default option, a common file layout). An
input that only a contrived table reaches (an extra column that the original's own readers
drop, effects that are exactly constant across variants, data the original's own
preparation step would have cleaned) is not enough, however silent the wrong result.

The first kind goes first: where a tool has both, the silent wrong results are reported
before the features that cannot run.

**Not reported:**

* a stop on malformed input, cosmetic output, behaviour the original documents;
* an output that shows the failure (`nan` or an empty result in every row), so that nobody
  takes it for a result;
* a choice of method: what the notes mark as a decision of ours and not a slip of the
  original;
* a difference in the last digits or between platforms that changes no discrete result;
* an error of a pipeline step around the original that is not the original's own code;
* an error whose trigger is not realistic in the sense above: the mark says which input it
  needs (`not reported: needs input the original's own route does not produce`);
* what the input no longer holds. A p-value below the smallest double arrives as 0, and no
  tool can order such values by a strength the file has lost. What the original then does
  with the 0 that it could avoid (removing the variant, taking the first of several) is
  judged by the rule like anything else.

Once the trigger is realistic, how often the error occurs does not decide whether it is
reported. The count on public data is stated in the report, and decides which report is sent
first.

**The mark.** Every error in `docs/<TOOL>_NOTES.md`, corrected or not, has a line
`**Upstream:**` under its heading with one of:

* `report`: it meets the rule and is not filed yet;
* `reported: <link>`, with the date, once it is;
* `not reported: <reason>`, the reason being one of the list above, `no issue tracker`,
  `already reported by others: <link>`, `the original asks for reports elsewhere: <link>`,
  `<version> is no longer maintained: <link>`, or `needs input the original's own route does
  not produce`;
* `fixed upstream in <version>`.

Before an error is marked `report`, read the current source of the original's default
branch and search its issues: what is fixed or reported there is not reported again. Read
also the original's own guidance on where and how to report, and check that the version
followed still receives fixes ([references/UPSTREAM_REPORT.md](references/UPSTREAM_REPORT.md),
"Before drafting").

**Filing.** A report is an issue in the original's GitHub repository, and nothing else: no
e-mail, no other channel, no pull request unless the original's maintainers ask for one.
Where the original has no GitHub repository or its issues are closed, the mark is `not
reported: no issue tracker`. The agent that ports the tool sets the marks and names those
marked `report` to the maintainer; it may draft the report and runs its example on the
pinned version. A maintainer of the organisation reads the draft and approves it; the agent
then files it from the maintainer's own GitHub account. No agent files a report that a
maintainer has not approved, and the
held-out reviewer reports nothing to the original (`review-port`).

The form of a report, and the rules for its text, are in
[references/UPSTREAM_REPORT.md](references/UPSTREAM_REPORT.md): a block at the top that
says a model wrote the report, who we are in one line, and that the error was found by
comparing our port's output with the original's; then a standard bug report (summary,
environment, steps to reproduce with an example that needs the original only, expected,
actual, how often); the suggested fix and the cause folded below, for whoever fixes it.

## 8. Benchmark

* **What is recorded.** For every run of the original and of the tool, on the same machine
  and the same input, one thread each unless stated: CPU time (user plus system), wall time
  and peak memory. Both modes.
* **CPU time is what is compared.** The headline number, the ratios, the totals and the
  charts are in CPU time. Wall time and peak memory stand beside it in the tables. The
  reasons:
  * Wall time also counts waiting: for a network file system, and for whatever else runs on
    the machine. The original and the tool do not wait equally. An original that reads a
    whole genotype file for every run waits for storage far longer than a tool that reads
    only the variants the run needs, so on shared storage wall time overstates the gain, by
    an amount that belongs to the storage and not to the two programs. (Measured: with four
    runs side by side on a network share, GCTA spent about half of its wall time waiting.)
  * CPU time is the work that was done. It is nearly the same on an idle and on a busy
    machine, on a local disk and on a share, so the next person can repeat the number.
  * Core hours are what a cluster charges and what an estimate of energy use (Green
    Algorithms) is computed from.
* **When wall time may lead.** Only if the inputs were on a local disk or in the file cache
  and nothing else ran on the machine, and the page says so. For a run with several threads
  give both: CPU time summed over the threads is what the run costs, wall time is what the
  user waits.
* **Runs side by side.** Benchmark runs may share a machine if every program uses one
  thread, there is a free core for every run, and the runs together fit in memory with room
  to spare; a run that needs a large share of the memory runs alone, and nothing runs beside
  a run with several threads. Peak memory of a run is not affected by its neighbours.
* **Say how it was measured.** `docs/BENCHMARKS.md` names the machine (CPU model, cores,
  memory), where the data were (local disk or network share), and how many runs were made at
  once.
* **Totals:** the whole validation campaign, not the best ratio.
* **No run of a day.** No single run of the original is longer than about 24 hours. Where
  it would be, the original is measured on the smaller cases and the larger ones are
  extrapolated from them, marked as extrapolated wherever the number appears (a dotted line
  and a hollow point in a chart, "≈" before the value, the word in a table). Extrapolate
  only where the measured points show a clear trend; otherwise the original's line ends at
  its last measured point. The tool itself, in both modes, is run on every case: the sizes
  that only the tool reaches are the ones a reader most wants to see.
* **The headline is measured.** The run of the headline chart is sized so that every
  program in it finishes within that limit, and every bar is a measurement. If the original
  turns out slower than expected, the headline run is made smaller (fewer regions, fewer
  people); it is never completed by an estimate. The number beside the bars and the number
  in the tagline are the ratio of two measured times.
* **The headline is one run a user recognises,** stated in a user's terms: "one GWAS, the
  whole genome", "one GWAS against every gene of 10 data sets". Where several tools can
  share data they do (the same GWAS, the same LD reference), so that a reader can compare
  pages. Whether it times the whole run or the model fit alone follows where the original
  spends its time: the model fit alone where the fit is the cost (fine-mapping), the whole
  run from reading the tables to the result where the work around the call is the cost
  (colocalisation). The line under the chart's title says which.
* **Sizes that people use.** The number of people, variants, regions or traits in a chart is
  what users of the original really run, and it is looked up, not assumed: in the original's
  papers and in studies that used it, with the paper named in `docs/BENCHMARKS.md`. A size
  beyond current practice may be shown to say how far the tool reaches, and the page says
  that it is beyond what the literature shows.
* **Other fast rewrites** of the same method are measured where the organisation's list
  names one for the tool ([#99](https://github.com/fast-genetics/skills/issues/99)): on the
  same machine, data and number of cores, with its version on every label, and with its
  agreement with the original stated beside its time. A newer major version of the original
  is not another rewrite. Where the list names none, the page claims nothing about other
  tools. The page says where another rewrite is the faster one.
* **Memory** is recorded for every run. It gets a chart on the README only where it decides
  whether a run is possible at all (a matrix that grows with the square of the number of
  people); otherwise it stands in `docs/BENCHMARKS.md`.
* **Known hard cases:** the regions people dread (the MHC, a locus with hundreds of
  signals, the largest reference panel), by name.
* **Scaling:** time and memory against the size of the problem (number of regions,
  variants per region, samples in the panel, number of signals), from small to the largest
  that was run, for the original and the tool. The chart must show where the gain becomes
  worth having, and where it is not: say when the original is the better choice ("for a
  handful of loci, GCTA is fine").
* **Scaling beyond the public data.** Where the largest public data are too small to show
  the gain, the scaling section continues on simulated cohorts (step 4, "Simulated data for
  scale"): sizes on a ladder up to what the machine allows, the settings that change the
  cost varied one at a time, the original measured where it can run and extrapolated beyond,
  each extrapolation marked. A chart or table on simulated data says so in its title or
  subtitle, and the totals of the public campaign are not mixed with them. The page gives the command that makes each cohort and its hash.

### The charts

Every tool's charts look the same, so that a reader who has seen one can read the next.
The style is that of the earlier tools, and it is written once, in
[references/plot_bench.py](references/plot_bench.py): copy the script to
`validation/bench/` and do not edit it. What is the tool's own is a small config beside it
(the tool's name, the original's, the names of the modes, the titles, the tables) and the
tables themselves; the script's header says what their columns are, and
`plot_bench.py --example DIR` writes a config and tables to start from. It needs Python
with matplotlib and nothing else.

* **Drawn from committed tables, never by hand.** The result tables of the benchmark are
  committed (`docs/results/`); the charts are drawn from them by the committed script and
  config, and a second run writes the same bytes. A chart whose numbers cannot be traced
  to a table in the repository is not shown. After a new benchmark the tables, the charts
  and the numbers in the captions change in one commit.
* **Two kinds.**
  * *The headline chart,* for the top of the README: one comparison, horizontal bars in this
    order: the original, another fast rewrite (if the list names one), the tool with
    `--exact`, the tool. At the left of each bar the program with its version, at the right
    its time. Beside the bars one large "N× faster", the original's time divided by the
    tool's, computed by the script. Where the original's bar would make the others too short
    to tell apart, it is drawn with a break and the others share a scale of their own; the
    break mark says so and no sentence is added. A tool with one mode has no `--exact` bar.
  * *Line charts,* two side by side under the headline and more in `docs/BENCHMARKS.md`:
    time against one thing a user can have more of, a point at every size that was run. The
    sizes are spaced by their logarithm; the time axis is plain, in the unit that fits, and
    changes to steps of ten (1 s, 10 s, 1 min, 10 min, 1 h, 10 h) only where the tool's line
    would otherwise lie flat on the bottom. The axis ends above the highest point. The last
    value of every line stands in a margin to the right of the plot, never on a line or a
    point. The tool with `--exact` is in every chart, dashed and drawn over the default, so
    that both are seen where they take the same time; another rewrite is a line of its own.
  * *A memory chart* must not be mistaken for a time chart: a light grey plot, square
    markers, and the word "MEMORY" in a corner of the plot.
* **Colours by role, the same in every chart of every tool.** Light page, then dark page:

  | Role | Light | Dark |
  |---|---|---|
  | the original | `#898781` | `#898781` |
  | the tool with `--exact` | `#7fb2ee` | `#1f4f8f` |
  | the tool's default mode (the blue of the README's badges) | `#2a78d6` | `#3987e5` |
  | an estimate of the original | `#c4c2bc` | `#55534e` |
  | another program | `#c98a2b` | `#b9802b` |
  | background | `#ffffff` | `#0d1117` |
  | text; subtitle and axes; grid | `#1f2328`; `#59636e`; `#e7e7e4` | `#f0f6fc`; `#9198a1`; `#30363d` |

  Text is in the ink of the page, never in the colour of a series.
* **Title and subtitle.** A short bold title that names the run ("One GWAS, the whole
  genome", "Larger LD reference"), and below it one grey line that says the data: which
  GWAS or data set, how many people in the LD reference, and whether the data are simulated.
  The unit and the cores are said once, in the caption under the charts ("Computing time on
  one processor core, all programs on the same machine with the same input"), not in every
  chart. No frame, no legend box, no grid in a bar chart; in a line chart horizontal grid
  lines only, and one legend row under a pair of charts.
* **Simulated data and extrapolations are marked in the chart itself.** A chart on
  simulated data has the word "simulated" in its title or subtitle (the script stops
  without it). An extrapolated run of the original (step 8, "No run of a day") is a dotted
  line from the last measured point on and a hollow point with a dotted border, its value
  carries "≈", and the legend has the entry "extrapolated, not run". The hollow point means
  extrapolated and nothing else. Only the original, or another program, is ever
  extrapolated, and never in the headline chart.
* **Light and dark.** Every chart is written as `docs/img/<name>-light.svg` and
  `<name>-dark.svg`, 760 units wide, and shown through `<picture>` at `width="760"`. The
  text of a chart stays text in the SVG, in the reader's own interface font (the stack
  GitHub uses), so it is sharp at any size and can be searched; no position in a chart
  depends on a font's measures.
* **Look at them.** Render every chart, light and dark, in a browser beside a chart of
  another tool of the organisation before committing: a label that runs out of the picture
  or into another is found by looking and by nothing else.
* **A chart explains itself.** Every bar has its program and version beside it and every
  line is in the legend, so no sentence below a chart has to say what the colours are. The
  `alt` text of the picture gives the chart in words, with its numbers, for a reader who
  cannot see it. Which table a chart was drawn from is said in `docs/BENCHMARKS.md`.

## 9. Continuous integration, releases and containers

Copy [references/ci.yml](references/ci.yml) and [references/release.yml](references/release.yml)
to `.github/workflows/`, and `container/` and `build.sh` from a model repository, and replace
the tool's name.

### CI and releases

* **CI** (`ci.yml`, on a push to `main`, on every pull request, and on demand): one job on
  Linux x86-64 with the secret scan, the build, `selftest`, and the bundled cases against the
  stored results of the original. It is small, and it is required: it is what allows a
  change to be merged without a person rereading it, and it shows any visitor that the claim
  still holds. A branch without a pull request is tested on demand (the command is at the
  top of `ci.yml`).
* **Release** (`release.yml`): a release is made by merging a pull request that raises
  `version` in `Cargo.toml` and adds its notes, `docs/releases/vX.Y.Z.md` (what changed, and
  any result that changes). The same pull request puts the new version into the sentences of
  the README's "How to cite", and changes what they say the default mode changes if the
  release changes that. On every pull request the shared job `release-version` of
  `fast-genetics/.github` checks that a new version has its notes. When a new version
  reaches `main`, the workflow builds the binary for the reference platform
  (`<tool>-x86_64-linux`, in manylinux2014, for glibc 2.17 or newer), runs the bundled cases
  and `selftest` on it, builds the Apptainer image, and the shared job `release-publish`
  tags the commit `v1.2.3` and publishes the release with the notes, the binary, the image
  and their checksums; then the Docker image is pushed. Nobody makes a tag by hand. A
  library without binaries (`fast_core`) does the same from its `ci.yml`.
* **What a release does not hold: binaries for the other platforms.** A user on macOS,
  Windows or Linux arm64 builds from source (`cargo build --release`, a Rust toolchain is
  all it needs) and runs `selftest`; their agent does both in a minute. What protects them
  is the bundled answer key, `selftest` on their own machine, and the CI of `fast_core`,
  which runs every routine the results rest on on all four platforms before each of its
  releases. A release run on four platforms cost 60 to 100 billed minutes and waited for a
  macOS runner; it bought little beyond that.
* **No workflow of a tool runs on macOS, Windows or Linux arm64**, on a release or by hand
  (decided 3 December, issue 26). The one exception is a tool whose repository holds crates
  that other tools depend on (step 1, "A crate of `fast_core`, or a tool of its own?"): it
  tests those crates on all four platforms before a release. The other platforms are tested where the shared routines
  live, in `fast_core`. What a tool has of its own that depends on the platform (vector
  instructions, file reading at an offset) has a portable path beside it that the tests run
  on Linux x86-64 behind a switch, and `cargo check --target` for the other three targets
  finds what does not compile there. That is weaker than running the tests there: say so in
  the tool's validation document, and do not write "tested on all platforms".
* Started by hand (Actions tab, or the command at the top of `release.yml`), the workflow
  builds and tests the Linux x86-64 binary and the Apptainer image and publishes nothing:
  the way to try a change to the build or to the container recipe before a release.
* Nothing in CI may need restricted data or a secret other than the built-in token.

### Containers

* **The Docker image** `ghcr.io/fast-genetics/<tool>:<version>` and `:latest` is built and
  pushed by `release.yml`. It needs only the built-in token, and the image is built from the
  tagged source where anyone can see it. It serves Docker and Apptainer alike
  (`apptainer pull docker://ghcr.io/fast-genetics/<tool>:latest`).
* **The Apptainer image** `<tool>-<version>-x86_64.sif` is built by `release.yml` too (the
  job `apptainer`): it installs Apptainer on the runner, builds the image from
  `container/<tool>.def` and the sources of the commit, runs `selftest` in it, prints
  `apptainer inspect --all` to the log, and hands the image to `release-publish`, which
  attaches it to the release with its checksum. Nobody builds an image by hand. Started by
  hand, the workflow builds and checks the image and publishes nothing: do this once when
  `container/<tool>.def` is written or changed. The image is kept as a file of the GitHub
  release of its version, and nowhere else. A release file can be at most 2 GiB.
* **The container of the original** (step 3) is the recipe in `container/original/` and
  nothing more. It is not built in CI, and no image of it is published or kept: not as a
  release file, not as a package. Whoever wants the original builds it from the recipe.
* `container/<tool>.def` stays in the repository for clusters that must build from source.
* **Visibility.** The repositories are public, and so are their release files. The
  container image is not public by itself: after the first release, set the package's
  visibility to public once, in the package's settings on GitHub. The organisation must
  allow public packages for this (organisation settings, Packages); until that is done the
  image can be pulled by members only, and the binary and the `.sif` file of the release
  are what everyone else uses. Check it without logging in
  (`apptainer pull docker://ghcr.io/fast-genetics/<tool>:latest` on a machine with no
  GitHub login).

### A new repository is public from its first day

A repository of the organisation is created public, so that nothing has to be switched,
checked and unlocked later. The rule of step 11 therefore holds from the first commit: there
is no private phase in which something can be written and cleaned up afterwards.

**Who creates it.** Where the agent runs with the owner's own GitHub login (a terminal on
their machine), it creates the repository itself, public, with `main` as its first branch:
`gh repo create fast-genetics/<tool> --public`, then
`gh api -X PATCH repos/fast-genetics/<tool> -F delete_branch_on_merge=true`, and the first
push goes to `main`. A cloud session cannot: it may create only a private repository, may not
change a repository's settings, and pushes to its own working branch, which then becomes the
default branch of an empty repository. There, before the first push, say so to the owner and
give them the three settings to make by hand (Settings, General: default branch `main` once
it exists, "Automatically delete head branches" on, visibility public), or ask them to
create the repository public themselves and attach it. Do not start work in a private
repository and leave the switch for later: a job queued while the repository is private can
wait for a runner that never comes (macOS), and no tool can pin a tag of a private repository.

Its settings, made once when it is created:

* visibility public; "Automatically delete head branches" on (Settings, General);
* after the first release, the container package set to public (see "Visibility" above).
  GitHub creates a package private whatever the repository is, and offers no way to change
  that from a workflow, so this is one click per tool.

### CI minutes

The repositories are public, so their runs on standard runners are free. GitHub counts
every job in whole minutes, rounded up, and multiplies by its runner: Linux 1, Windows 2,
macOS 10. The rules below stay, because they keep runs short.

* **There is no budget per tool.** A tool uses the minutes its work needs. As measured on
  the model repositories, a CI run costs 2 to 3 billed minutes, a release (Linux only)
  about 20. No workflow of a tool uses a macOS or Windows runner.
* What the templates do to keep runs short, and what a change to them must keep: push runs
  only on `main`, so that a pull request is tested once and not twice; a newer push cancels
  the run in progress; one CI job and not several, since each is rounded up; the Rust build
  is cached; every job has a `timeout-minutes`; nothing runs on macOS, Windows or arm64.
* Push a piece of work when it is done, not after every commit: each push to a pull request
  is a run.
* **Check** the minutes of a tool with
  [references/ci_minutes.sh](references/ci_minutes.sh) (`ci_minutes.sh fast-genetics/<tool>`
  for this month, `... 2026-11` for another; it needs `gh` and read access), at every
  release, and report the number. The organisation's total is on GitHub, in the
  organisation's Settings, Billing and licensing, Usage (owners only).

## 10. README and AGENTS.md

`README.md` follows [references/README_TEMPLATE.md](references/README_TEMPLATE.md). In
order, it has: the title, a tagline of one line ("GCTA-COJO, about 50 times faster."), the
badges and a horizontal rule; two short paragraphs on what the tool does and what you can
do with it; the headline chart, two line charts side by side and one caption (step 8);
"Two ways to run it", a table of the default and `--exact` with what each gives, without
advice on which to choose; how to install and run it; whether it is really the same (one
sentence and a table of two or three rows); then, folded under "Details": the errors we
identified in the original and corrected, more benchmarks, how it was tested, which systems
were tested, commands and options, how it is fast, what is here and what is not; the
original and its licence; "How to cite"; and the list of documents. "How to cite" names the
original's papers with links to their DOIs and gives one sentence to copy; the exact wording
for each mode, which says for the default what it changes, is in `docs/DETAILS.md`. The
credit goes to the original's authors; the sentence makes plain which program gave the
numbers.

### Plain words

The README is read by people who use the original and have never seen its code or ours. It
is written for them ([#98](https://github.com/fast-genetics/skills/issues/98)); the precise
and technical account is in `docs/` and `AGENTS.md`, and nothing is lost by keeping it there.

* **Say it as a user would.** Short sentences. What the tool does is given as the question
  it answers, with an example ("It asks whether two traits, for example a disease and the
  expression of a gene, share a cause in a region of the genome").
* **Words of the field, not of the project.** On the README:

  | Not | But |
  |---|---|
  | panel, reference panel | LD reference |
  | loci | regions |
  | byte for byte, bit for bit | exactly the same files, the same numbers |
  | hard cases | difficult regions |
  | port, ported | rewrite, rewritten |
  | N× less CPU time | N times faster |
  | CPU time (user plus system) on one thread | computing time on one processor core |
  | wall time | time on the clock |
  | campaign, answer key, bundled cases, reference platform | (not on the README; say what was run: "real data", "constructed test cases", "Linux on Intel or AMD processors") |
  | the improved mode, the exact mode | `{tool}_fast`, `{tool}_fast --exact` |

  A term that the original's users use daily stays (clumping, credible set, instrument,
  annotation, null model), with half a sentence of explanation at its first use where a
  user of one part of the original may not know it.
* **Not on the README at all:** names and versions of compilers and libraries, source files
  and line numbers, function names of the tool's own code, `Note:` lines, exit statuses,
  hashes. They are in `docs/` and `AGENTS.md`.
* **One word for one thing, across all tools.** A "data set" is a whole study or tissue; the
  data of one gene in it is a "trait". One GWAS region set against one trait is a
  "comparison". Do not write "gene" where any trait is meant.
* **Say what is acted on.** One clumps the results of a trait, not a gene; one fine-maps a
  region, not a data set.
* **Errors of the original** are "errors we identified in {the original}", never "known
  errors": the original's maintainers may not know of them.
* **No verdicts.** The page does not say which program or which mode is better, and gives no
  advice on which to use. It says what each gives and how long each takes. It does say, in
  "More benchmarks", when the original is fine and where the tool is the slower or heavier
  one.
* **Versions on every program** in a chart, the original's and another rewrite's alike. A
  program without a version number is given by the date of the revision that was run
  ("popkin-suite (March 2026)"), and the revision itself is in `docs/BENCHMARKS.md`.
* **Read the finished page once as that reader,** from the top, and remove what they would
  not understand or not need.

`AGENTS.md` is the one compact guide for scripts and AI agents, in two parts:

1. **Using the tool:** when to use it and when the original is fine, how to get it, the
   commands, the two modes, inputs and outputs, exit statuses, what goes wrong, what not
   to do. An agent that reads only this file can run the tool correctly.
   It begins with the section **"What of the original is here, and what is not"**: a table
   of the original's parts (its commands, functions, input formats, versions), each marked
   as here or not here, with the reason for every part that is not, and how to have one
   added (the `extend-tool` skill). A tool is rarely the whole original, and a reader must
   not have to find that out from an error. The README says the same in one sentence under
   its two opening paragraphs and in its folded section "What is here and what is not".
2. **Improving this repository:** how to build and run the tests; which files hold what;
   the rule that a change to a code path that affects results comes with the validation
   rerun, and that raising the tag of a shared crate is not such a change (it comes with
   the bundled key; `CONTRIBUTING.md`, "Raising a pin"); how to add a correction or a logical speed-up (step 7); how to add a bundled
   case; a link to `CONTRIBUTING.md`.
   It ends with the sections "What must never be written here" (the privacy rule of step
   11, as what a session looks for before every commit, issue and pull request), copied
   from a model repository, and "Contributing, and where the work is tracked", which is a
   link to the organisation's `CONTRIBUTING.md` and nothing more: where issues are filed,
   how work is tracked and who merges a pull request are written there once, and no
   repository repeats or changes them. `AGENTS.md` is the file every session in the
   repository reads, so the privacy rule has to be there in full and not only in this skill.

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
Cargo.toml            fast_core by a pinned tag; Cargo.lock committed
LICENSE               GPL-3.0-or-later unless step 2 says otherwise
src/  tests/          the port; bundled cases against stored results of the original
examples/             a runnable example on public data, with expected output
validation/           scripts of the public campaign; validation/public for its job lists;
                      validation/synthetic for the simulator, its cohort lists and hashes;
                      validation/heldout for the sets of the reviews, once they are spent
docs/VALIDATION.md    what was compared, on what, the result, how to repeat it
docs/<TOOL>_NOTES.md  the errors of the original, each with its mark (step 7), and what else was learned
docs/results/         the result tables of the benchmark, from which the charts are drawn
docs/img/             the charts, light and dark, drawn by validation/bench/plot_bench.py
                      (the copy of references/plot_bench.py) and never edited by hand
container/            Dockerfile and Apptainer definition; container/original/ for the original
.github/              workflows (ci.yml, release.yml) and the issue forms
```

Everything here is public. Never commit, and never write into an issue, a pull
request, a commit message or a CI log:

* genotypes, per-variant statistics, LD matrices or anything else derived from
  restricted-access data (aggregate counts and timings of private runs are fine);
* paths, user names, project names or job logs of a cluster or a cloud environment;
* credentials, tokens, or the contents of environment variables;
* details of unpublished analyses the data came from.

Before the first push of a new repository, and before every later one, check every commit
of every branch, the release files, the container image and the texts of issues and pull
requests for these. Set the author address of git on every machine that commits to a
`noreply` address: an address made of a machine's user and host name says where the work
ran.

## 12. Before the tool is announced

- [ ] Scope written down as the user's analysis from start to end, with what is out and why
- [ ] What identity rests on listed in the proposal, with where each item comes from;
      every point of step 1 where guidance was needed asked and answered in the issue
- [ ] Licence of the original checked and stated in the README; `THIRD_PARTY.md` complete
- [ ] Original pinned (version, build, dependencies), with a container recipe in the
      repository
- [ ] Exact mode identical to the original on the whole answer key on Linux x86-64
- [ ] `cargo check --release --tests` passes for the Linux arm64, macOS arm64 and Windows
      x86-64 targets, and every platform-specific path has a portable one beside it that
      the tests run on Linux x86-64; the README says what is known about the other platforms
- [ ] Improved mode compared with the exact mode; every difference counted and explained
- [ ] Random methods: exact mode identical for the same seed; the README states what the
      default mode promises about its random numbers, and the statistical comparison is in
      `docs/VALIDATION.md`
- [ ] Bundled cases pass in CI without the original installed
- [ ] Public campaign reproducible from `validation/` with public data only
- [ ] Held-out review started by the porter and done by another agent on another model (the
      method of `review-port`); the
      first-run result, the fixes and the result after them are in `docs/VALIDATION.md`,
      with the model and harness that ported and that reviewed
- [ ] Benchmarks: totals, the known hard cases, and scaling, compared in CPU time with wall
      time and peak memory beside it; machine, storage and runs at once are stated; every
      bar of the headline is measured; no run of the original is longer than a day, and what
      is extrapolated is marked; the sizes are those the literature shows, with the papers
      named; the other rewrites on the organisation's list are measured
- [ ] Charts in the one style of step 8 ("The charts"): drawn by the tool's unedited copy of
      `references/plot_bench.py` from committed result tables; each says the unit, the
      threads, how many runs, and public or simulated; light and dark both looked at
- [ ] Where simulated data were used: the script, the cohort list and the hashes are
      committed and the data are not; every number from them is labelled as simulated; no
      claim of identity cites them
- [ ] README follows the template and the rules of "Plain words" (step 10), read once from
      the top as a user of the original; it has the folded section on the errors we
      identified and corrected, and "How to cite" with the original's papers, their DOIs and
      one sentence to copy; the sentence for each mode is in `docs/DETAILS.md`
- [ ] Every error of the original in the notes has its `**Upstream:**` mark (step 7), and
      those marked `report` are named to the maintainer
- [ ] `AGENTS.md` has both parts, begins its first with "What of the original is here, and
      what is not", and has the section "What must never be written here"
- [ ] The tool has its row in the README of `fast-genetics/skills` and in the profile
- [ ] A release exists with the Linux x86-64 binary and the Apptainer image; the binary and
      both images pass `selftest`
- [ ] The workflows are the templates of `references/`; the tool's CI minutes of the month
      are reported (`references/ci_minutes.sh`)
- [ ] Nothing restricted or private anywhere in the history, releases, image or texts
- [ ] The repository's settings are those of step 9 (public, head branches deleted on merge),
      and the image pulls without a login
- [ ] A row for the tool in the organisation's tables
