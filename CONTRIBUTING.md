# Contributing to fast-genetics

fast-genetics holds faster drop-in replacements of statistical-genetics tools that give the
original's results. Contributions are welcome: a result that differs from the original, a
fix, a tool you would like to see, or a tool of your own.

The aim: established, trusted tools made cheap enough to run, and documented well enough,
that people and AI agents can do analyses that were too costly before. Identity with the
original is the means: it is what makes a faster tool trustworthy without anyone having to
validate the method again.

## Report a result that differs from the original

This is the most useful report there is. Open an "Output differs from the original" issue in
the tool's repository with the command, the versions of both programs, and the smallest
input that shows it. If the input cannot be shared, say what kind of data it is and which
number differs.

## An error of the original

A tool reproduces the errors of its original in its exact mode and corrects them in its
default mode; they are written down in the tool's `docs/<TOOL>_NOTES.md`. If you find one
that is not there, open an issue in [fast-genetics/skills](https://github.com/fast-genetics/skills/issues)
that names the tool, with the smallest input that shows it.

Few of them are reported to the original's maintainers: only an error that gives a wrong
result without a stop or a telling warning on ordinary input, or a documented feature that
cannot run at all. Each error in a tool's notes says which it is (`**Upstream:**`). A report
is an issue in the original's GitHub repository, drafted with the form of
[`UPSTREAM_REPORT.md`](plugins/fast-genetics/skills/port-tool/references/UPSTREAM_REPORT.md)
and filed, from the maintainer's own account, once a maintainer of the organisation has
approved it; never by an agent without that approval. The rule is in
the [`port-tool` skill](plugins/fast-genetics/skills/port-tool/SKILL.md), step 7.

## Propose a tool

First look whether the original is already here in part: a tool covers what one analysis
needs, not the whole original, and its `AGENTS.md` begins with what is here and what is
not. If a tool holds part of it, see "Add to a tool" below.

Open a "Propose a tool" issue. A good target is widely used, costs enough to hurt, has room
to be faster, is not already ported by someone else, and has a licence that allows it.

* **Scope is the user's goal, not one function.** Propose what someone who sets out to do
  the analysis needs from start to end, in one tool (for Mendelian randomisation: clumping,
  harmonisation, the estimators and the sensitivity tests), and list what is out of scope
  and why.
* **What identity rests on.** Not only whether the results can be reproduced exactly, but
  what they rest on (the language's runtime, random numbers, numerical libraries, the C
  library), and for each item whether the organisation's shared library `fast_core` already
  has it. What is missing and could serve other tools is built in `fast_core`, with its own
  answer key, not in the tool; the tool depends on `fast_core` by a pinned tag. No estimate
  of days or sessions is asked for.
* **A crate or a tool.** What results rest on is a crate of `fast_core`; what a person runs
  to reach a goal is a tool with its own repository. A part becomes a tool only when someone
  would run it by itself through the original's own interface, a benchmark can show that
  user a gain, and it covers their goal from start to end. When such a tool is accepted, the
  crates of its original move from `fast_core` into its repository, without a changed bit,
  and that repository tests them on all four platforms; everything else stays in `fast_core`
  under one tag (issue 32; the conditions are in the `port-tool` skill, step 1).
* **Ask for guidance.** When something is missing from `fast_core`, when the work needs
  something the proposal did not list, when an item proves much larger or cannot be
  reproduced, or when the scope would change, the person or agent doing the work asks in the
  issue, with the options and a recommendation, and waits for the answer.

## Add to a tool

A function, command, option, input format or version of the original that a tool does not
cover yet is added to that tool; it is not a new tool. Open an issue that names the
tool and says what is added, who needs it and what it costs in the original, why it was left
out, what its results rest on, and whether it can be reproduced exactly. The method is the
[`extend-tool` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/extend-tool/SKILL.md):
the answer key of the new part first, the exact mode identical to the original, nothing that
is released changed, the new part validated on public data and benchmarked, and a release
by a pull request that raises the minor version. The licence check, the pinning of the
original and the repository's set-up are not repeated, unless the part comes from another
original or another version.

## Add a tool

The method is written down in the
[`port-tool` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/SKILL.md),
for people and for AI coding agents alike. A tool is accepted when it meets this bar:

1. **Licence checked first.** The original's licence allows the port, and the README states
   the original, its version and licence, what was ported from source and what was written
   from the paper. Closed binaries are never decompiled.
2. **The original is pinned.** Version, build and dependencies, with a container recipe in
   the repository for whoever wants to run it. No image of the original is built or
   published; the container that is published is the tool's own.
3. **An exact mode that reproduces the original.** Identical output (files byte for byte,
   or returned numbers bit for bit) on Linux x86-64, the reference platform, errors of the
   original included (for random methods, for the same seed; see point 6). There is no
   tolerance there.
4. **It builds from source on macOS (Apple silicon), Windows and Linux arm64** (no binary
   is released for them; a release holds the Linux x86-64 binary and the containers), and
   its results there agree
   with the reference platform within the stated and tested tolerance of the skill (1e-9,
   and the same discrete results), or are identical; the README says which. This, with
   point 3, is the whole rule on identity: identical on the reference platform, a stated
   and tested tolerance elsewhere. A tool that takes the maths functions and the
   long-double arithmetic from `fast_core` is usually identical everywhere.
5. **An improved mode, the default,** with the original's errors corrected and any
   speed-ups that leave the original's path of operations. It is checked against the exact
   mode, and every difference is counted and explained. One rule holds in every tool: in
   the default mode no quantity is derived from a stored p-value when the effect and its
   standard error are in the table, because a large study stores its smallest p-values as 0
   (port-tool skill, step 7).
6. **Random methods.** The exact mode is identical for the same seed: that is the proof that
   the port is right, since no tolerance can check a random result. The default mode may
   draw differently (for example one stream per pair or region, so that results do not
   depend on threads or batch order); the README says what it promises (same generator and
   distributions, reproducible for the same seed, not the original's draws), and
   `docs/VALIDATION.md` compares its results with the exact mode over many seeds.
7. **Validated on public data.** The numbers in the README can be reproduced by anyone from
   the scripts in `validation/` and data that can be downloaded. As a guide: thousands of
   real regions or runs from at least two public sources, every function and option in
   scope, the known hard regions, and damaged or unusual input. Runs on private data may be
   reported in addition, marked as such. All of this is the key the porter built and saw.
   The verdict is a held-out set that the porter never saw, made and run once by another
   agent on another model
   ([`review-port`](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/review-port/SKILL.md));
   `docs/VALIDATION.md` reports its first-run result, what was fixed, and the result after.
8. **A small set runs in CI.** Bundled synthetic cases against stored results of the
   original, without the original installed.
9. **Honest benchmarks.** Same machine and thread count, time and peak memory; totals over
   the validation, the known hard cases, and how the gain grows with the size of the
   problem, including where the original is good enough. Where no public data are large
   enough to show the gain, simulated data from a committed, seeded script may be used for
   time and memory, labelled as simulated wherever a number from them is quoted; identity
   with the original still rests on points 7 and 8.
   The charts are in the organisation's one style and drawn from committed result tables
   by the reference script (`port-tool`, step 8, "The charts").
10. **Nothing restricted or private, anywhere.** No genotypes, per-variant statistics or LD
    from restricted-access data, no cluster or cloud paths, no credentials, no details of
    unpublished analyses: not in any commit, release file, container image, CI log, issue or
    pull request.
11. **The uniform README, `AGENTS.md` and repository layout**
    ([template](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/references/README_TEMPLATE.md)).
12. **Releases come from merged pull requests.** A pull request raises the version in
    `Cargo.toml` and adds `docs/releases/vX.Y.Z.md`; when it is merged and every test has
    passed, CI tags the commit and publishes the release with those notes, the Linux x86-64 binary and the Apptainer image,
    through the shared workflows of
    [fast-genetics/.github](https://github.com/fast-genetics/.github). Nobody makes a tag by
    hand, so whoever may merge may release, and every release is tested and reviewed.

Code written by an AI agent is welcome and is held to the same bar. Say in the README who
directed the work: that person answers for it. A pull request that adds a tool, or a part
of an original to a tool, also names the model and the harness that wrote it, so that the
review can be given to another model. An agent whose session does not allow it to write the
name of its own model into a repository says so, and the person who directs it adds the
name.

### If you are not a member of the organisation

You cannot create a repository here, and you do not need to:

1. Open a "Propose a tool" issue in this repository, so that nobody does the same work twice.
2. Build the tool in a repository of your own account, following the skill.
3. When it meets the bar above, say so on the issue, with the model and harness that
   wrote it. A maintainer has it reviewed with the
   [`review-port` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/review-port/SKILL.md):
   the licence and the privacy rule, the bundled cases from a fresh clone, and a held-out
   set made for the review, on which the tool is run once. What differs is reported to you
   to fix.
4. You transfer the repository to the organisation (Settings, Transfer ownership). The
   history, issues and stars move with it, your old address redirects, and you keep write
   access to it as its maintainer.

A tool that does not meet the bar yet, or whose author prefers to keep it, can stay where it
is; tell us and we will link to it.

## Changes to an existing tool

Open a pull request (from a fork, if you are not a member). CI runs the bundled cases; a
change to a code path that affects results must also come with the validation rerun: say in
the pull request what was rerun and what it gave. For findings from an independent
review, follow [`review-port`, steps 6 and 7](plugins/fast-genetics/skills/review-port/SKILL.md#6-check-and-fix-the-findings).
A separate maintainer fixes the cause. The reviewer replays the unchanged set. For a
published tool, verify the patch release before marking the release work complete.

Each repository's `AGENTS.md` says how to
build, test and find your way around. A new upstream
version is supported by adding it next to the existing ones (as `--susier-version` does),
not by replacing them.

## Raising a pin

A tool takes the shared crates (`fast_core`, `plink_fast`) by a tag in `Cargo.toml`, with
`Cargo.lock` committed, so that the source of a version of the tool decides its bits. A
dependency on "the latest" would not change that: Cargo records the commit in `Cargo.lock`
all the same, and without that file two builds of one version could differ. So a pin is
raised by a commit, and the question is only what that commit has to come with.

**The guarantee is the shared crate's, and it is kept there:**

* A released routine never changes a bit. A fix, or another version of the original, is a
  new routine beside the old one, under its own name, with its own key.
* A released routine may be rewritten (to be faster, to share code) only with a test, in the
  same pull request, that runs the old form and the new one on fresh random inputs and
  compares every bit. The old form stays in the tests as the reference. The stored key alone
  is not enough for a rewrite: it holds the inputs somebody thought of.
* A key file that a release holds may gain lines and never loses or changes one. CI of the
  shared crate checks this on every pull request.

**In the tool, raising a pin is then not a change to a result path.** It comes with the
tool's bundled key, which CI runs on the pull request, and with nothing more. The public
campaign is for changes to the tool's own code. One exception: when a routine the tool calls
was rewritten between the two tags and the shared crate's release notes do not name the
test that compared the two forms, run the campaign before the tool's next release, or get
the test added.

**Nobody has to remember it.** When a shared crate is released, the workflow
`bump-dependents` of [fast-genetics/.github](https://github.com/fast-genetics/.github) looks
at every repository of the organisation and opens a pull request in each that pins an older
tag: the tags and `Cargo.lock`, nothing else, and no version raised. The pull request lists,
for the crates that repository uses, what changed between the two tags, and says whether
lines were removed or changed. A person merges it, by the rules below. A new tool needs no
set-up for this. A tool whose results do change with the new tag (it moves to a routine
that was added beside an old one) does that in a pull request of its own, with a new
version and its notes.

## Where the work is tracked

* The organisation's board is https://github.com/orgs/fast-genetics/projects/1.
* Every issue of the organisation is filed in one repository,
  [fast-genetics/skills](https://github.com/fast-genetics/skills/issues), whatever tool it is
  about, and is added to the board automatically. Do not file issues in the tool
  repositories or in `.github`.
* Labels: the tool (`cojo_fast`, `susie_fast` and so on, `skills`, `org`), `new-tool`, and
  what an issue waits for (`decision`, `needs-owner`, `needs-cluster`).
* Before starting work, read the open issues; when work is done, tick its boxes or close the
  issue and name the commit. A project board cannot be read through a repository's API, so
  an agent without access to it reads the issue list instead, which holds the same items:
  `gh api "repos/fast-genetics/skills/issues?state=open&per_page=100"`.
* These rules are written here only. The `AGENTS.md` of every repository links to this
  file and does not repeat them.

## Who merges a pull request

Different rules hold for work from inside the organisation and from outside it.

* **From a member of the organisation, or an agent a member directs** (the pull request
  comes from a branch of the repository itself): no reviewer is asked for by default, and
  nothing waits for one. When the pull request has no conflict and its checks have passed
  (or the repository runs none on it), it is ready: the member merges it, or tells their
  agent to. An agent says that it is ready and asks its person whether to merge; it does not
  wait for a review that nobody was asked to give, and it does not merge without being
  told to. A member who wants a second pair of eyes requests a reviewer by name, and then
  that review is waited for.
* **From outside the organisation** (the pull request comes from a fork): a maintainer
  reviews it and merges it. The contributor, and an agent working for them, waits for that
  review, answers it, and does not merge.

Pull requests are merged by squashing, so that `main` has one commit per pull request.

## Licence

Contributions are under the licence of the repository they go into (GPL-3.0-or-later unless
its README says otherwise).
