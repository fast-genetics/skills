---
name: cojo-fast
description: Use instead of GCTA-COJO (gcta64 --cojo-slct, --cojo-cond, --cojo-joint, --cojo-top-SNPs) for conditional and joint analysis of GWAS or QTL summary statistics, especially over many loci, traits or genes. cojo_fast takes GCTA's command line unchanged, writes GCTA's output files, and is about 100x cheaper.
---

# cojo_fast

A single Linux binary that reproduces the COJO module of GCTA 1.95.4. Validated on 187,314
runs. By default it corrects two GCTA errors; `--gcta-compat` gives GCTA's files byte for
byte. Full reference: https://github.com/fast-genetics/cojo_fast/blob/main/AGENTS.md

## Get it

```bash
curl -L -o cojo_fast https://github.com/fast-genetics/cojo_fast/releases/latest/download/cojo_fast-x86_64-linux
chmod +x cojo_fast && ./cojo_fast selftest
```

Linux x86-64 only (glibc 2.17+). Container: `apptainer pull docker://ghcr.io/fast-genetics/cojo_fast:latest`.

## Use

- An existing GCTA command: replace `gcta64` with `cojo_fast`, nothing else.
  ```bash
  cojo_fast --bfile panel --chr 6 --cojo-file trait.ma --cojo-slct --cojo-p 5e-8 --out out/trait_chr6
  ```
  `.ma` columns in order `SNP A1 A2 freq b se p N`; A1 is the effect allele, `freq` its
  frequency; `SNP` must equal the panel's variant names.
- Many runs on one panel → `batch` (reads the panel once):
  ```bash
  cojo_fast batch --jobs jobs.tsv --bfile panel --out results/run --threads 8 --cojo-slct
  ```
  `jobs.tsv`: `job_id` plus either `ma` (a COJO file) or `chr start end` windows of a
  tabix-indexed table (`--sumstats`, `--format gwas-ssf|eqtl-catalogue`, or name columns with
  `--chr-col --pos-col --a1-col --a2-col --beta-col --se-col --p-col --freq-col --n-col`);
  optional `options`, `phenotype`, `bfile`. Writes `run.jobs.tsv` (status per job) and
  `run.jma.tsv`; `--cma`, `--ldr`, `--stock-files DIR` for more; `--resume` continues.

## Pitfalls

- `freq` must refer to A1. In eQTL Catalogue tables use `ac/an` (the `eqtl-catalogue` format does), not `maf`.
- Exit 1 = an error GCTA also stops with (message is GCTA's); exit 2 = unsupported option or GCTA-undefined case.
- `.cma.cojo` after `--cojo-top-SNPs` or `--cojo-p` > 1e-3 is garbage in GCTA itself; cojo_fast writes real values.
- PLINK1 filesets with integer chromosome codes only. Not supported: `--cojo-sblup`, `--cojo-backward`, `--mbfile`.
