---
name: port-tool
description: Use when asked to make a faster or lighter drop-in replacement of an existing statistical-genetics tool (an R or Python package, a slow command-line program, a closed binary) that must give the original's results, or to add a tool to the fast-genetics organisation. Covers choosing the target, the licence check, building the answer key from the original, porting, speeding up without changing results, validation on public data, benchmarks and the repository layout.
---

# Porting a tool to fast-genetics

A fast-genetics tool does what an existing tool does, gives the results the existing tool
gives, and costs much less to run. It does not change the method. The original's output on
the same input is the answer key, so the port can be checked by comparison and the only new
claims are time and memory.

Model repositories: [cojo_fast](https://github.com/fast-genetics/cojo_fast) (a command-line
program, output files byte for byte) and
[susie_fast](https://github.com/fast-genetics/susie_fast) (an R function, numbers bit for
bit). Read one of them before starting. The rules for contributions are in
[CONTRIBUTING.md](https://github.com/fast-genetics/.github/blob/main/CONTRIBUTING.md).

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
| Can the result be checked? | Deterministic, or random with a seed (see step 3) |
| May it be ported? | See step 2 |

Poor targets: tools already written for speed by specialists (PLINK, bcftools, REGENIE),
and tools whose pain is a web service or data access, not computation.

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

## 3. Pin the original and decide what "the same" means

Pin: the version (and commit), how it was built or installed, and everything its numbers
depend on (BLAS, the C maths library, compiler, R or Python version). Build a container of
the original so that anyone can run it.

Run the original against itself before comparing anything with it: twice on the same
input, with other thread counts, on another machine, with another BLAS. What the original
does not reproduce of itself cannot be asked of the port, and belongs in the README.

Then state the level the port is held to. Take the highest that the original allows:

| Level | Meaning | Example |
|---|---|---|
| Byte identical | Every output file is the original's file | cojo_fast |
| Bit identical | Every number of the result has the same bits | susie_fast |
| Same random stream | For a method with random numbers: identical for the same seed, because the original's generator and sampling routines are ported too | R's Mersenne Twister and `sample()` in susie_fast |
| Printed digits | Identical at the precision the original prints; the README says where the rest differs and why | |
| Statistical | Agreement within Monte Carlo error. Last resort: the README must explain why no higher level is possible | |

The level is a property of the port on a stated platform (for example "R with its
reference BLAS on the same machine"). Say which.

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
   such data is committed (see step 9).

Inputs to cover:

* every option of the code path, alone and in combination (a list of configurations);
* real data of several kinds and sizes, including the largest and the hardest cases;
* damaged and unusual input (missing values, duplicates, CRLF, extreme values, an empty
  result) and reference data that does not fit the study;
* failures: where the original stops with an error, the port stops with the same message
  and exit status.

Compare everything the original returns, not a summary. Write the comparison so that the
first difference of a run is reported with its position.

## 5. Port, operation for operation

* Follow the original's arithmetic in its order. Floating-point sums are not associative:
  keep the summation order, the precision (R sums in long double), and the library
  functions (`exp`, `log`, `pow` from the system's C library, as the original calls them).
* Port the libraries the result depends on where needed (a sparse solver, an optimiser, a
  random number generator), with their notices in `THIRD_PARTY.md`.
* Keep the interface: the original's option names, defaults, input and output formats, so
  that an existing command or call needs one word changed.
* An option that is not ported stops the program with a message. Nothing is ignored
  silently.
* When a run differs, find the first number that differs and compare the intermediate
  quantities with an instrumented build of the original. Do not loosen the comparison.

## 6. Make it fast without changing the result

Only after the faithful port passes the whole answer key.

* Measure first. The usual gains are in not rereading input, not recomputing what did not
  change, packed data with population counts, sharing work between calls of a batch, and
  bounds that avoid an exact computation whose result cannot matter.
* Rerun the answer key after every change. A change that alters one bit is reverted or
  fixed, not accepted.
* Keep the plain path as an option (no shortcuts, no SIMD) and include it in the
  validation, so that every shortcut is tested against it.
* Add a batch mode for the case the tool exists for: many regions, traits or genes in one
  call.

## 7. Errors of the original

Porting line by line finds them. For each one:

* write it up in `docs/<TOOL>_NOTES.md` with a small example on the bundled data and the
  responsible line of the original's source;
* decide with the maintainers whether the port corrects it by default. Either way there is
  a mode that reproduces the original exactly (`--gcta-compat`) and the validation runs in
  that mode;
* when a correction changed a result, say so in the log of that run;
* report it to the original's authors (an issue or an e-mail).

Behaviour of the original that is odd but intended is reproduced and documented.

## 8. Benchmark

* Same machine, same input, one thread unless stated; wall time, CPU time and peak memory.
* Report the total over the validation campaign and a few named cases (a typical one, a
  large one, the slowest one), not the best ratio.
* Say when the original is the better choice ("for a handful of loci, GCTA is fine").

## 9. What goes in the repository

Layout, as in the model repositories:

```
README.md             the template in references/README_TEMPLATE.md
AGENTS.md             compact usage guide for scripts and AI agents
THIRD_PARTY.md        notices of the code that was followed
LICENSE               GPL-3.0-or-later unless step 2 says otherwise
src/  tests/          the port; bundled cases against stored results of the original
examples/             a runnable example on public data, with expected output
validation/           scripts of the public campaign; validation/public for its job lists
docs/VALIDATION.md    what was compared, on what, the result, how to repeat it
docs/<TOOL>_NOTES.md  what was learned about the original
docs/img/             the charts of the README, light and dark
container/            Dockerfile and Apptainer definition
.github/workflows/    ci.yml (build, selftest, bundled cases), release.yml (binary, container)
```

Never commit: genotypes, per-variant statistics, LD matrices or anything else derived from
restricted-access data; paths, user names or job logs of a cluster; credentials. Aggregate
counts and timings of private runs are fine.

Then add a usage skill for the tool to this repository
(`plugins/fast-genetics/skills/<tool>/SKILL.md`, about 40 lines: when to use it, how to
get it, the two or three commands, the pitfalls) and a row to the tables in this
repository's README and the organisation profile.

## 10. Before opening the pull request

- [ ] Licence of the original checked and stated in the README; `THIRD_PARTY.md` complete
- [ ] Original pinned (version, build, dependencies) and available as a container
- [ ] Level of "the same" stated, with the platform it holds on
- [ ] Bundled cases pass in CI without the original installed
- [ ] Public campaign reproducible from `validation/` with public data only
- [ ] Every difference from the original explained in the README or the notes
- [ ] Benchmarks with totals, on one stated machine
- [ ] Nothing from restricted data, no cluster paths, no credentials in the history
- [ ] README follows the template; usage skill added
