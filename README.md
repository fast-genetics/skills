# fast-genetics skills

The agent skill, the rules for contributions and the issues of the
[fast-genetics](https://github.com/fast-genetics) organisation: exact, faster drop-in
replacements of statistical-genetics software.

**Using a tool.** There is no skill for this. How to use a tool is written once, in the
`AGENTS.md` of the tool's repository, for people, scripts and AI agents alike.

| Tool | Use instead of | How to run it |
|---|---|---|
| `susie_fast` | `susieR::susie_rss()` and `plink2 --r-unphased` | [AGENTS.md](https://github.com/fast-genetics/susie_fast/blob/main/AGENTS.md) |
| `cojo_fast` | GCTA-COJO (`gcta64 --cojo-*`) | [AGENTS.md](https://github.com/fast-genetics/cojo_fast/blob/main/AGENTS.md) |
| `coloc_fast` | `coloc::coloc.abf()` for many pairs, with a pipeline in R around them, and `coloc.susie()` (its SuSiE fits by `susie_fast`) | [AGENTS.md](https://github.com/fast-genetics/coloc_fast/blob/main/AGENTS.md) |
| `mr_fast` | TwoSampleMR (`harmonise_data()`, `mr()` and its sensitivity analyses, the multivariable functions), MR-PRESSO and clumping with `ieugwasr::ld_clump()`, for many exposure-outcome pairs | [AGENTS.md](https://github.com/fast-genetics/mr_fast/blob/main/AGENTS.md) |
| `ldsc_fast` | LDSC (CBIIT/ldsc, the Python 3 version of bulik/ldsc): LD scores (`--l2`), heritability (`--h2`), partitioned heritability and cell-type analysis (`--h2-cts`), genetic correlation (`--rg`), `munge_sumstats.py`, `make_annot.py` | [AGENTS.md](https://github.com/fast-genetics/ldsc_fast/blob/main/AGENTS.md) |
| `hyprcoloc_fast` | the R package hyprcoloc (`hyprcoloc()`, `cred.sets()`, the matrix of `sensitivity.plot()`): multi-trait colocalisation, one region with many traits or many regions in a table | [AGENTS.md](https://github.com/fast-genetics/hyprcoloc_fast/blob/main/AGENTS.md) |
| `popkin_fast` | the R package popkin (`popkin()`, `inbr()`, `fst()`, `pwfst()` and the other functions on a kinship matrix): kinship and FST for a population of any structure, from a PLINK fileset; the output files of popkin-suite | [AGENTS.md](https://github.com/fast-genetics/popkin_fast/blob/main/AGENTS.md) |
| `saige_fast` | SAIGE's sparse genetic relationship matrix (`createSparseGRM.R`, also written for GCTA fastGWA and GRAB and read into R for GMMAT and STAAR), its null model (`step1_fitNULLGLMM.R`, with the full or a sparse matrix) and its single-variant tests (`step2_SPAtests.R`) on PLINK 1, PLINK 2, BGEN, VCF and SAV files, with the full or a sparse matrix and the fast test, and the set tests of SAIGE-GENE+ (BURDEN and SKAT-O), for quantitative and binary traits, with SAIGE's approximate Firth estimate of the effect and conditioning; not yet survival traits | [AGENTS.md](https://github.com/fast-genetics/saige_fast/blob/main/AGENTS.md) |
| `plink_fast` | LD work on a reference panel with PLINK's numbers: PLINK 1.9's `--clump` with its options, the LD matrix, table and `--ld`, pruning (`--indep-pairwise`, `--indep-pairphase`), and plink2's `--r-unphased` matrix; PLINK's command line, or one clumping per trait of a table and one matrix per region of a table with the panel read once | [AGENTS.md](https://github.com/fast-genetics/plink_fast/blob/main/AGENTS.md) |
| `pwcoco_fast` | PWCoCo (`pwcoco`): pair-wise conditional analysis and colocalisation of two sets of summary statistics, for one region against many data sets or many regions in a job table | [AGENTS.md](https://github.com/fast-genetics/pwcoco_fast/blob/main/AGENTS.md) |
| `gemma_fast` | GEMMA 0.98.5: the relatedness matrix (`-gk`), its eigendecomposition (`-eigen`), the linear mixed model for one trait and for several traits (`-lmm 1` to `4`) and the linear model (`-lm`), from PLINK and BIMBAM files, and `batch` for many traits in one run; not BSLMM, variance components or `-loco` with a fileset | [AGENTS.md](https://github.com/fast-genetics/gemma_fast/blob/main/AGENTS.md) |

**A tool is rarely the whole original.** It covers what one analysis needs from start to
end. Each `AGENTS.md` begins with what of the original is here and what is not, and a
missing part is added to the tool that holds the rest (`extend-tool` below), not made as a
new tool.

**Making a tool, adding to one, and reviewing one.** The three skills here are the method the tools above
are made and checked with. Each costs the agent only its description, a few lines of context, until a task needs it.

| Skill | Use when |
|---|---|
| [`port-tool`](plugins/fast-genetics/skills/port-tool/SKILL.md) | making a faster drop-in replacement of an existing tool that must give the original's results: choosing the target, the licence check, the answer key, the exact port and the improved mode, validation on public data, benchmarks, releases and the [README template](plugins/fast-genetics/skills/port-tool/references/README_TEMPLATE.md) |
| [`extend-tool`](plugins/fast-genetics/skills/extend-tool/SKILL.md) | adding to a tool that exists a function, command, option, input format or version of its original that it does not cover yet, or asked for a new tool whose original is already ported in part: what is already there, the short proposal, the answer key and the port of the new part, its validation, benchmark, documents and release |
| [`review-port`](plugins/fast-genetics/skills/review-port/SKILL.md) | Reviewing a port independently on a held-out set, recording the first result, checking the fixes by replaying the same calls and verifying the published release |

## Install

Claude Code:

```
/plugin marketplace add fast-genetics/skills
/plugin install fast-genetics@fast-genetics
```

Other agents that read `SKILL.md` files (Codex, Cursor, Gemini CLI and others): copy the
folders in `plugins/fast-genetics/skills/` into the agent's skills directory, for example
`~/.agents/skills/` or `.claude/skills/` in a project.

```bash
git clone https://github.com/fast-genetics/skills
mkdir -p ~/.agents/skills && cp -r skills/plugins/fast-genetics/skills/* ~/.agents/skills/
```

## Licence

GPL-3.0-or-later, as the tools.

## Contributing

How to report a result that differs from the original, propose a tool or add your own: [CONTRIBUTING.md](CONTRIBUTING.md).
