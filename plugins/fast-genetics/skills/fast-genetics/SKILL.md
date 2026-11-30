---
name: fast-genetics
description: Use before running a slow statistical-genetics tool many times, to swap in the fast-genetics drop-in replacement that gives the same results. Covers SuSiE fine-mapping from summary statistics (susieR::susie_rss(), and plink2 --r-unphased for the LD matrix) over many regions, genes or tissues, replaced by susie_fast; and GCTA-COJO conditional and joint analysis (gcta64 --cojo-slct, --cojo-cond, --cojo-joint, --cojo-top-SNPs) over many loci, traits or genes, replaced by cojo_fast.
---

# fast-genetics tools

Each tool is one Linux binary (x86-64, glibc 2.17 or newer, nothing else needed) that
reproduces the results of the tool it replaces, at a fraction of the cost. This skill is only
the index: it says which tool replaces what and how to get it. **How to run a tool is in that
tool's `AGENTS.md`; read it before the first command**, it is one short file.

| Tool | Replaces | Pays off when | Speed-up | Usage |
|---|---|---|---|---|
| `susie_fast` | `susieR::susie_rss()`, and `plink2 --r-unphased` for the LD matrix | many regions, genes or tissues are fine-mapped; for a handful, susieR is fine | about 13x less CPU, susieR's numbers bit for bit | [AGENTS.md](https://github.com/fast-genetics/susie_fast/blob/main/AGENTS.md) |
| `cojo_fast` | GCTA-COJO (`gcta64 --cojo-slct`, `--cojo-cond`, `--cojo-joint`, `--cojo-top-SNPs`) | many loci, traits or genes are analysed; for a handful, GCTA is fine | about 100x, GCTA 1.95.4's files byte for byte with `--gcta-compat` | [AGENTS.md](https://github.com/fast-genetics/cojo_fast/blob/main/AGENTS.md) |

## Get a tool and its guide

The same three lines for every tool, with its name in place of `TOOL`:

```bash
curl -L -o TOOL https://github.com/fast-genetics/TOOL/releases/latest/download/TOOL-x86_64-linux
chmod +x TOOL && ./TOOL selftest
curl -L https://raw.githubusercontent.com/fast-genetics/TOOL/main/AGENTS.md    # read this before running it
```

Container: `apptainer pull docker://ghcr.io/fast-genetics/TOOL:latest` (or `docker run
ghcr.io/fast-genetics/TOOL:latest`).

## What a tool does not cover

* `susie_fast`: summary statistics only (not `susie()` on individual-level data), autosomes
  only, PLINK1 panels only.
* `cojo_fast`: the COJO module only (not `--cojo-sblup`, `--cojo-backward`, `--mbfile` or the
  other analyses of GCTA), PLINK1 panels only.

If the task is outside these, use the original tool. If a result differs from the original's,
that is a bug worth reporting: https://github.com/fast-genetics/skills/issues.
