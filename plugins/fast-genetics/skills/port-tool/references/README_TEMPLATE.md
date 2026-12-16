# README template of a fast-genetics tool

Copy the block below to `README.md` and replace everything in `{braces}`. Keep the order of
the sections. The top of the page (header, three numbers, one chart, install, quick start,
the validation table) is all most readers need; the rest is folded or linked.

Rules:

* The page answers three questions in this order: what is this, how is it better, and is
  it really the same. Then, folded, which errors of the original it fixes.
* The tagline says what the tool replaces, that it reproduces it, and the gain, in two lines.
* Three numbers: the gain, the result of the validation, what is needed to run it.
* One chart above the fold, as `docs/img/<name>-light.svg` and `-dark.svg` (GitHub shows
  the one for the reader's theme through `<picture>`). A sentence below it explains every
  bar.
* **The charts** are in the organisation's one style, and none is drawn by hand: the tool's
  copy of [plot_bench.py](plot_bench.py) draws them from committed result tables (step 8 of
  the skill, "The charts").
  * The chart above the fold is the headline chart: groups of horizontal bars, one group
    per comparison, the original in grey, the tool with `--exact` in light blue, the tool's
    default mode in the blue of the badges (`#2a78d6`); a tool with one mode has two bars.
    Each bar is a share of the original's CPU time, and at its end stand the program, the
    value and "N times less" or "N times more"; the default mode's label is bold.
  * The folded section "Time and memory as the problem grows" has the scaling charts: lines
    on two logarithmic axes, in the same colours, an estimate of the original lighter and
    dashed, a simulated cohort as an open circle.
  * A short bold title, and below it a grey line that says the unit, the threads, how many
    times each command was run, and whether the data are public or simulated. No frame and
    no legend box.
  * The sentence below a chart says what each colour is, in words, and which script drew
    it from which table.
* Every number in the README comes from `docs/VALIDATION.md` and can be reproduced from
  `validation/`.
* The "Upstream and licence" section is required (see the licence step of the skill).
* The page ends with "How to cite". The original's papers come first, each with a link to
  its DOI, and with a word on which analysis needs which paper when there are several. Then
  a sentence to copy into the methods of a paper for each mode: it names the method with its
  papers, the tool with its version, and the original with its version, and for the default
  mode it says what that mode changes, in a few words, as the folded section on errors
  states it. A tool with one mode has one sentence. The port is named, not cited: how to
  cite the port itself (a `CITATION.cff`, a DOI) is still to be decided
  ([#52](https://github.com/fast-genetics/skills/issues/52)).
* No section is added above "Install". Long explanations go to `docs/`.

````markdown
<h1 align="center">{tool}_fast</h1>

<p align="center"><b>{What it does, in the words of the original's users}.<br>{The original}'s {numbers / output files}, {bit for bit / byte for byte}, at {N}× less CPU time.</b></p>

<p align="center">
  <a href="https://github.com/fast-genetics/{tool}_fast/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/fast-genetics/{tool}_fast?color=2a78d6"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-GPL--3.0-2a78d6"></a>
  <a href="#install"><img alt="platform" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-59636e"></a>
  <a href="docs/VALIDATION.md"><img alt="validated" src="https://img.shields.io/badge/validated-{count}%20{runs}%20identical-1baf7a"></a>
</p>

| {N}× | 0 of {count} | 1 file |
|:---:|:---:|:---:|
| less CPU time {for what} | {runs} differ from {the original and its version} | no dependencies, Linux, macOS, Windows |

{What this is, in two to four sentences: what was rewritten, that the method is unchanged,
why the output is the same, and when the original is the better choice.}

{One sentence, when the tool is not the whole original: "It covers {the part}, not all of
{the original}: [what is here and what is not](AGENTS.md#what-of-the-original-is-here-and-what-is-not)."}

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/{chart}-dark.svg">
  <img alt="{The chart in one sentence, with its numbers}" src="docs/img/{chart}-light.svg" width="760">
</picture>

<sub>{What every bar or point of the chart is.}</sub>

## Install

```bash
curl -L -o {tool}_fast https://github.com/fast-genetics/{tool}_fast/releases/latest/download/{tool}_fast-x86_64-linux
chmod +x {tool}_fast && ./{tool}_fast selftest
```

One file, nothing else to install: Linux on Intel or AMD, glibc 2.17 or newer, the reference
platform, where results are identical to {the original}. On other systems build it from
source, which needs a Rust toolchain and a minute:

```bash
git clone https://github.com/fast-genetics/{tool}_fast && cd {tool}_fast
cargo build --release && target/release/{tool}_fast selftest
```

| System | Results |
|---|---|
| Linux, arm64 | {identical / within 1e-9 of the reference, same {discrete results}} |
| macOS on Apple silicon | {identical / within 1e-9 of the reference, same {discrete results}} |
| Windows, x86-64 | {identical / within 1e-9 of the reference, same {discrete results}} |

`selftest` checks the build on your machine and says which of the two it checked. Containers:
`docker run ghcr.io/fast-genetics/{tool}_fast:latest` (or
`apptainer pull docker://ghcr.io/fast-genetics/{tool}_fast:latest`), or the Apptainer image
of the release, `{tool}_fast-X.Y.Z-x86_64.sif`.

## Quick start

```bash
{The one command most users need}
```

{What goes in and what comes out, in three lines. Point to `examples/` and to the batch mode.}

By default {tool}_fast runs with the corrections listed under
[Errors of {the original} that are fixed here](#errors-that-are-fixed). `--exact` gives
{the original}'s results exactly, errors included, for reproducing an existing analysis.

## Is it really the same?

| What was compared with {the original and its version} | How much | Different |
|---|---:|---:|
| {outputs, settings, data} | {count} | **0** |
| ... | ... | **0** |

{That the comparison is of the exact mode on Linux x86-64, the reference platform, and how
the other platforms compare with it (identical, or within the tolerance). Which rows can be
reproduced from public data alone. Link to `docs/VALIDATION.md`.}

{Only for a method that draws random numbers: the exact mode is identical for the same seed;
what the default mode promises about its random numbers (same generator and distributions,
reproducible whatever the threads or the batch, not the original's draws) and how it was
compared with the exact mode.}

<a name="errors-that-are-fixed"></a>
<details>
<summary><b>Errors of {the original} that are fixed here</b></summary>

{One short paragraph per error: what the original does, what {tool}_fast does by default,
and in how many runs of the validation it changed the result. Then the speed-ups of the
default mode that leave the original's path of operations, with the largest difference they
cause. Where an error is reported to the original's maintainers (step 7, "Reporting an error
to the original"), link the issue in its paragraph; where it is not, say nothing here: the
mark and its reason are in `docs/{TOOL}_NOTES.md`. Close with: "`--exact` turns all of this
off." Long form in `docs/{TOOL}_NOTES.md`.
If no error was found, say so in one line and keep the section.}

</details>

<details>
<summary><b>Commands and options</b></summary>

{A table of the commands, the options that are available and those that are not.}

</details>

<details>
<summary><b>How it was validated</b></summary>

{Data, configurations and result in one paragraph, and how to repeat it. Behaviour of the
original that is odd but intended, and reproduced.}

{The held-out review, in one sentence: how many calls an independent reviewer made and ran,
how many were identical on the first run, and a link to "Held-out review" in
`docs/VALIDATION.md`.}

</details>

<details>
<summary><b>Time and memory as the problem grows</b></summary>

{The scaling charts and the known hard cases (the MHC, a locus with hundreds of signals,
the largest panel), and the size from which the gain is worth having. Numbers from
simulated cohorts are labelled "simulated" in the text and in the charts, with the command
that makes the cohort.}

</details>

<details>
<summary><b>How it is fast without changing the result</b></summary>

{The main reasons, one bullet each.}

</details>

<details>
<summary><b>Limitations</b></summary>

{Platform, input formats, memory. What of the original is out of scope, and why.}

</details>

## Upstream and licence

| | |
|---|---|
| Original | [{name}]({link}) {version}, by {authors} |
| Licence of the original | {licence} |
| What was ported | {which source files follow which code of the original; what was written from the paper} |
| Other code followed | {library, licence; ...} (notices in [THIRD_PARTY.md](THIRD_PARTY.md)) |
| Licence of {tool}_fast | GPL-3.0-or-later |

## More

- [AGENTS.md](AGENTS.md): every command and option, compact, for people, scripts and AI agents, and how to work on this repository
- [docs/VALIDATION.md](docs/VALIDATION.md): how it was tested, and how to repeat it
- [docs/DETAILS.md](docs/DETAILS.md): {what is in it}
- [CONTRIBUTING.md](CONTRIBUTING.md): how to report a result that differs from the original, and how to contribute

Written by {who} under the direction of {whom}.

## How to cite

{Method} is the work of {authors}. Please cite their papers:

* {Authors} ({year}). [{Title}](https://doi.org/{doi}). *{Journal}* {volume}:{pages}.

A sentence to copy if you have used {tool}_fast:

**With `--exact`:**

> {Analysis} was performed with {Method} ([{First author} et al., {year}](https://doi.org/{doi})) using {tool}_fast v{X.Y.Z}, a reimplementation of {original} {version} that, run with `--exact` as here, reproduces its results exactly.

**Without `--exact` (the default mode):**

> {Analysis} was performed with {Method} ([{First author} et al., {year}](https://doi.org/{doi})) using {tool}_fast v{X.Y.Z}, a reimplementation of {original} {version} that, in the default mode used here, gives the results of {original} apart from {n} documented corrections: {what each changes, in a few words}.
````
