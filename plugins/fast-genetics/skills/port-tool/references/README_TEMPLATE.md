# README template of a fast-genetics tool

Copy the block below to `README.md` and replace everything in `{braces}`. Keep the order of
the sections and their headings. The top of the page (title, two paragraphs, the charts, the
two ways to run it, install, quick start, the table of tests) is all most readers need; the
rest is folded or linked.

The page is written for a geneticist who uses the original and has never seen the code. The
rules for its words are in step 10 of the skill ("Plain words"); read them before writing.

Rules:

* **The top of the page.** Title, a tagline of one line, the badges, then a horizontal rule.
  The tagline is "{The original}, about {N} times faster." and nothing more. N is the number
  of the headline chart, rounded. No table of numbers and no "validated" badge.
* **Two short paragraphs.** The first says what the tool does, in the words of someone who
  runs the analysis: the question it answers, with an example. The second says what you can
  do with it (the original's options and files, many runs in one call, a call from R). A
  third, of one sentence, only when the tool is not the whole original: "It covers {the
  part}, not the rest of {the original}: what is here and what is not", linked to the folded
  section of that name.
* **The charts.** One headline chart, then two line charts side by side, then one caption.
  All are drawn by the tool's copy of [plot_bench.py](plot_bench.py) from committed result
  tables (step 8 of the skill, "The charts"); none is drawn by hand.
  * *The headline* is one comparison that a user recognises ("One GWAS, the whole genome"),
    with bars in this order: the original, another fast rewrite if one is on the
    organisation's list, the tool with `--exact`, the tool. Every label carries the
    program's version. Beside the bars stands "{N}× faster", the ratio of the original's bar
    to the tool's. Every bar of the headline is measured; none is an estimate.
  * *The two line charts* each show how the time grows with one thing a user can have more
    of (people in the LD reference, regions, traits, variants in a region). The tool with
    `--exact` and the other rewrite are lines in them too. Where memory decides what can be
    run at all, the second chart is the memory of the same runs.
  * *The caption* is this sentence and no other: "Computing time on one processor core, all
    programs on the same machine with the same input. More benchmarks and information can be
    found here.", with "here" linked to the folded section "More benchmarks". What every bar
    and line is stands in the chart itself (labels and legend), not in a sentence below it.
  * The title of a chart names the run; the grey line below it says the data (which GWAS,
    how many people in the LD reference, simulated or not) in one line.
* **"Two ways to run it"** is a table with the columns Command and What you get, one row for
  the default and one for `--exact`. No third column, no advice on which to use, and no
  sentence after the table. A tool with one mode has no such section.
* **"Is it really the same?"** has one sentence and a table of two or three rows (what was
  run, runs, different). The rest is in the folded section "How it was tested".
* **"Details"** holds the folded sections, in this order and under these names: the errors
  we identified in the original and corrected (or "What {tool}_fast does differently from
  {the original}, unless you ask for `--exact`" when the default also uses another method);
  More benchmarks; How it was tested; Which systems were tested; Commands and options; How
  it is fast; What is here and what is not.
* **"The original and the licence"** is a table of three rows. It is required (the licence
  step of the skill); the long form is in `THIRD_PARTY.md`.
* **"How to cite"** names the original's papers, each with a link to its DOI, and gives one
  sentence to copy. The exact wording for each of the two ways to run the tool is in
  `docs/DETAILS.md`, linked from here. The rewrite is named in that sentence, not cited
  ([#52](https://github.com/fast-genetics/skills/issues/52)).
* **"More"** closes the page: the documents of the repository, one line each.
* Every number in the README comes from `docs/VALIDATION.md` or `docs/BENCHMARKS.md` and can
  be reproduced from `validation/`.
* No section is added above "Install" other than "Two ways to run it" and, where the tool
  has one, a short section on a part that other programs can use (a table of formats, as in
  saige_fast). Long explanations go to `docs/`.

````markdown
<h1 align="center">{tool}_fast</h1>

<p align="center">{The original}, about {N} times faster.</p>

<p align="center">
  <a href="https://github.com/fast-genetics/{tool}_fast/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/fast-genetics/{tool}_fast?color=2a78d6"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-GPL--3.0-2a78d6"></a>
  <a href="#which-systems-were-tested"><img alt="platform" src="https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-59636e"></a>
</p>

---

{tool}_fast is a rewrite of [{the original}]({link}). {What it does, as the question a user
asks, with an example: "It finds the independent signals in a GWAS", "It asks whether two
traits share a cause in a region of the genome".}

{What you can do with it: that it takes the original's options and files, and what it adds
(many regions or traits in one call, a call from R).}

{Only when the tool is not the whole original: "It covers {the part}, not the rest of {the
original}: [what is here and what is not](#what-is-here-and-what-is-not)."}

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/headline-dark.svg">
  <img alt="{The headline in one sentence, with its numbers: the run, the time of each program, N times faster}" src="docs/img/headline-light.svg" width="760">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/growth-dark.svg">
  <img alt="{The two line charts in one sentence each, with the last value of every line}" src="docs/img/growth-light.svg" width="760">
</picture>

<sub>Computing time on one processor core, all programs on the same machine with the same input. More benchmarks and information can be found <a href="#more-benchmarks">here</a>.</sub>

## Two ways to run it

| Command | What you get |
|---|---|
| `{tool}_fast` | {The original}'s method, with the {n} errors corrected that we identified in {the original} |
| `{tool}_fast --exact` | exactly the files {the original and its version} writes, its errors included |

## Install

```bash
curl -L -o {tool}_fast https://github.com/fast-genetics/{tool}_fast/releases/latest/download/{tool}_fast-x86_64-linux
chmod +x {tool}_fast && ./{tool}_fast selftest
```

One file, nothing else to install. This is the program for Linux on Intel or AMD processors.
On other systems, build it from the source code, which takes about a minute:

```bash
git clone https://github.com/fast-genetics/{tool}_fast && cd {tool}_fast
cargo build --release && target/release/{tool}_fast selftest
```

`selftest` checks that the program works on your machine. It is also available as a
container: `docker run ghcr.io/fast-genetics/{tool}_fast:latest`.
[Which systems were tested](#which-systems-were-tested).

## Quick start

```bash
{The one command most users need}
```

{What goes in and what comes out, in two or three lines. Then the call for many runs at once
and, where there is one, the call from R, each with one line of explanation. Point to
`examples/`.}

## Is it really the same?

We ran {the original and its version} and `{tool}_fast --exact` on the same inputs and
compared every output file.

| What was run | Runs | Different |
|---|---:|---:|
| {Real data: which, in a user's words} | {count} | **0** |
| {Constructed test cases: what they cover} | {count} | **0** |

All of it uses public data and can be repeated with the scripts in [`validation/`](validation).
[How it was tested, in detail](#how-it-was-tested).

## Details

<a name="errors"></a>
<details>
<summary><b>The {n} errors we identified in {the original}, and corrected</b></summary>

{One short paragraph per error, with a bold name in plain words: what the original does,
what {tool}_fast does, and in how many of our runs it changed a result. Each correction can
be switched off on its own; `--exact` switches off all of them. Where an error is reported
to the original's maintainers (step 7), link the issue in its paragraph. Long form with the
source lines in `docs/{TOOL}_NOTES.md`. If no error was found, say so in one line and keep
the section.}

</details>

<a name="more-benchmarks"></a>
<details>
<summary><b>More benchmarks</b></summary>

{Every timing, with the time on several cores and the memory, is in `docs/BENCHMARKS.md`.
Here, a short list of what is there: the other things that can grow, the difficult regions
by name, African-ancestry data, memory. Then one honest sentence on when the original is
fine ("For a handful of small regions GCTA is fine") and one on where the tool is the slower
or the heavier one, if there is such a place.}

</details>

<a name="how-it-was-tested"></a>
<details>
<summary><b>How it was tested</b></summary>

{The data, the options and the result in one or two paragraphs, in a user's words. What
happens where the original stops with an error. The independent review, in one sentence. How
to repeat it: `docs/VALIDATION.md`.}

{Only for a method that draws random numbers: `--exact` gives the original's result for the
same seed; what the default promises about its random numbers, and how the two were
compared.}

</details>

<a name="which-systems-were-tested"></a>
<details>
<summary><b>Which systems were tested</b></summary>

{On which system the comparison with the original was made, and what is known for Linux on
ARM, macOS and Windows: identical, within the stated tolerance, built but not run. A table
only if the systems differ.}

</details>

<details>
<summary><b>Commands and options</b></summary>

{A table of the commands. The options that are available, in one sentence, and where the
full list is (`{tool}_fast --help`).}

</details>

<details>
<summary><b>How it is fast</b></summary>

{The main reasons, one bullet each, as "the original does X; {tool}_fast does Y". No
function names, no library names.}

</details>

<a name="what-is-here-and-what-is-not"></a>
<details>
<summary><b>What is here and what is not</b></summary>

{Here: the parts of the original that are covered. Not here: the parts that are not, and
that the tool stops with a message when asked for one. The input formats. The memory of a
typical run.}

</details>

## The original and the licence

| | |
|---|---|
| Original | [{name}]({link}) {version}, by {authors} |
| How it was made | {Rewritten from the original's source code / what was written from the paper / which other fast-genetics tools it uses} |
| Licence | GPL-3.0-or-later, as {the original / compatible with the original's licence}. Other code that was followed: [THIRD_PARTY.md](THIRD_PARTY.md) |

Written by {who} under the direction of {whom}.

## How to cite

{Method} is the work of {authors}. Please cite their papers:

* {Authors} ({year}). [{Title}](https://doi.org/{doi}). *{Journal}* {volume}:{pages}.

A sentence to copy if you have used {tool}_fast:

> {Analysis} was performed with {Method} ([{First author} et al., {year}](https://doi.org/{doi})) using {tool}_fast v{X.Y.Z}, a reimplementation of {original} {version}.

The exact wording for each of the two ways to run it: [docs/DETAILS.md](docs/DETAILS.md#how-to-cite).

## More

- [docs/BENCHMARKS.md](docs/BENCHMARKS.md): every timing
- [docs/VALIDATION.md](docs/VALIDATION.md): how it was tested, and how to repeat it
- [docs/{TOOL}_NOTES.md](docs/{TOOL}_NOTES.md): what was learned about {the original} while rewriting it
- [AGENTS.md](AGENTS.md): every command and option in compact form, for scripts and AI agents
- [CONTRIBUTING.md](CONTRIBUTING.md): if `{tool}_fast --exact` ever gives you a different result than {the original}, that is a mistake in {tool}_fast; this says how to report it to us
````

In `docs/DETAILS.md`, the section "How to cite" holds the two sentences in full:

````markdown
**With `--exact`:**

> {Analysis} was performed with {Method} ([{First author} et al., {year}](https://doi.org/{doi})) using {tool}_fast v{X.Y.Z}, a reimplementation of {original} {version} that, run with `--exact` as here, reproduces its results exactly.

**Without `--exact`:**

> {Analysis} was performed with {Method} ([{First author} et al., {year}](https://doi.org/{doi})) using {tool}_fast v{X.Y.Z}, a reimplementation of {original} {version} that, as run here, gives the results of {original} apart from {n} documented corrections: {what each changes, in a few words}.
````
