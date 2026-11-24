---
name: susie-fast
description: Use instead of susieR::susie_rss() (and plink2 --r-unphased for the LD matrix) when fine-mapping GWAS or QTL summary statistics with SuSiE, especially over many regions, genes or tissues. susie_fast gives susieR's numbers bit for bit at about 13x less CPU time, and computes the LD from a PLINK panel itself.
---

# susie_fast

A single Linux binary that reproduces `susieR::susie_rss()` (susieR 0.14.2 by default, or
`--susier-version 0.12.35`) bit for bit, plus plink2's LD matrix byte for byte. Validated on
1,878,306 fits in 39,768 regions. Full reference:
https://github.com/fast-genetics/susie_fast/blob/main/AGENTS.md

## Get it

```bash
curl -L -o susie_fast https://github.com/fast-genetics/susie_fast/releases/latest/download/susie_fast-x86_64-linux
chmod +x susie_fast && ./susie_fast selftest
```

Linux x86-64 only (glibc 2.17+). Container: `apptainer pull docker://ghcr.io/fast-genetics/susie_fast:latest`.

## Pick the command

- Many regions, a bgzip+tabix summary-statistics table, a PLINK1 panel → `finemap`:
  ```bash
  susie_fast finemap --regions regions.tsv --sumstats gwas.tsv.gz --bfile 'panel/chr{chr}' \
    --chr-col chromosome --pos-col base_pair_location --alt-col effect_allele --ref-col other_allele \
    --beta-col beta --se-col standard_error --n-col n --out results/run --threads 8
  ```
  `regions.tsv`: `region_id chr start end` (+ optional `sumstats`, `phenotype` for QTL tables
  with `--phenotype-col`). Writes `run.regions.tsv` (status per region), `run.cs.tsv`,
  `run.variants.tsv.gz`.
- One region with z (or beta, se) and an LD matrix in the same variant order → `fit --sumstats t.tsv --ld m.f32 --n N --out p`.
- Only the LD matrix → `ld --bfile panel --region 1:1000000-2000000 --out p`.

Model options keep susie_rss() names and defaults: `--L`, `--coverage`, `--min-abs-corr`,
`--estimate-residual-variance`, `--estimate-prior-method`, `--null-weight`, `--refine`,
`--max-iter`, ... (`susie_fast fit --help`).

## Pitfalls

- beta must be the effect of the `--alt-col` allele. In `fit`, z and LD signs are your job.
- Give the sample size (`--n-col` or `--n`); without it susieR assumes infinite n.
- Tables must be bgzip-compressed and tabix-indexed; plain gzip is refused.
- To reproduce an existing R pipeline exactly add `--allele-match first --number-parsing fread`.
- susieR ≤0.14.2 can report another set's `coverage`; susie_fast copies this, `--own-coverage` fixes it.
- After a run check the `status` counts and `converged == FALSE` rows in `*.regions.tsv`.
- Memory ≈ 4 bytes × variants² per region in flight; `--max-memory GB` sets the budget.
- Not supported: chromosome X, VCF/PGEN panels (convert with `plink2 --make-bed`), individual-level `susie()`.
