# README template of a fast-genetics tool

Copy the block below to `README.md` and replace everything in `{braces}`. Keep the order of
the sections. The top of the page (header, three numbers, one chart, install, quick start,
the validation table) is all most readers need; the rest is folded or linked.

Rules:

* The tagline says what the tool replaces, how exact the match is, and the gain, in two lines.
* Three numbers: the gain, the result of the validation, what is needed to run it.
* One chart above the fold, as `docs/img/<name>-light.svg` and `-dark.svg` (GitHub shows
  the one for the reader's theme through `<picture>`). A sentence below it explains every
  bar.
* Every number in the README comes from `docs/VALIDATION.md` and can be reproduced from
  `validation/`.
* The "Upstream and licence" section is required (see the licence step of the skill).
* No section is added above "Install". Long explanations go to `docs/`.

````markdown
<h1 align="center">{tool}_fast</h1>

<p align="center"><b>{What it does, in the words of the original's users}.<br>{The original}'s {numbers / output files}, {bit for bit / byte for byte}, at {N}× less {CPU time}.</b></p>

<p align="center">
  <a href="https://github.com/fast-genetics/{tool}_fast/releases/latest"><img alt="release" src="https://img.shields.io/github/v/release/fast-genetics/{tool}_fast?color=2a78d6"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-GPL--3.0-2a78d6"></a>
  <a href="#install"><img alt="platform" src="https://img.shields.io/badge/platform-Linux%20x86--64-59636e"></a>
  <a href="docs/VALIDATION.md"><img alt="validated" src="https://img.shields.io/badge/validated-{count}%20{runs}%20identical-1baf7a"></a>
</p>

| {N}× | 0 of {count} | 1 file |
|:---:|:---:|:---:|
| less {CPU time} {for what} | {runs} differ from {the original and its version} | no dependencies, Linux x86-64 |

{Two to four sentences: what was rewritten, that the method is unchanged, why the output is
the same, and when the original is the better choice.}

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

One file, nothing else to install. Linux on Intel or AMD, glibc 2.17 or newer. On other
systems use the container: `apptainer pull docker://ghcr.io/fast-genetics/{tool}_fast:latest`
(or `docker run ghcr.io/fast-genetics/{tool}_fast:latest`). From source: `./build.sh`.

## Quick start

```bash
{The one command most users need}
```

{What goes in and what comes out, in three lines. Point to `examples/` and to the batch mode.}

## Is it really the same?

| What was compared with {the original and its version} | How much | Different |
|---|---:|---:|
| {outputs, settings, data} | {count} | **0** |
| ... | ... | **0** |

{What "the same" means exactly and on which platform. Which rows can be reproduced from
public data alone. Link to `docs/VALIDATION.md`.}

<details>
<summary><b>Commands and options</b></summary>

{A table of the commands, the options that are available and those that are not.}

</details>

<details>
<summary><b>How it was validated</b></summary>

{Data, configurations and result in one paragraph, and how to repeat it.}

</details>

<details>
<summary><b>Where it differs from {the original}</b></summary>

{Errors of the original that are corrected by default, the flag that reproduces the
original, and behaviour that is reproduced on purpose. Link to `docs/{TOOL}_NOTES.md`.}

</details>

<details>
<summary><b>How it is fast without changing the result</b></summary>

{The main reasons, one bullet each.}

</details>

<details>
<summary><b>Limitations</b></summary>

{Platform, input formats, what of the original is not covered, memory.}

</details>

## Upstream and licence

| | |
|---|---|
| Original | [{name}]({link}) {version}, by {authors} |
| Licence of the original | {licence} |
| What was ported | {which source files follow which code of the original; what was written from the paper} |
| Other code followed | {library, licence; ...} (notices in [THIRD_PARTY.md](THIRD_PARTY.md)) |
| Licence of {tool}_fast | GPL-3.0-or-later |

The method is {method} by {authors}; please cite their papers, not this repository:

* {reference}

## More

- [AGENTS.md](AGENTS.md): every command and option, compact, for people, scripts and AI agents
- [docs/VALIDATION.md](docs/VALIDATION.md): how it was tested, and how to repeat it
- [docs/DETAILS.md](docs/DETAILS.md): {what is in it}
- Agent skill: [fast-genetics/skills](https://github.com/fast-genetics/skills)
- [Contributing](https://github.com/fast-genetics/.github/blob/main/CONTRIBUTING.md), and how to report a result that differs from the original

Written by {who} under the direction of {whom}.
````
