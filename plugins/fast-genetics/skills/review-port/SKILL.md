---
name: review-port
description: >-
  Use for an independent review of a fast-genetics port or extension, including
  following findings through fixes, verification and a patch release. Make the
  held-out set before reading the port, preserve the first verdict, and keep
  the reviewer independent of the person or agent who fixes the tool.
---

# Reviewing a port

The agent that ports a tool builds the answer key and is then judged on that key. A port
can fit its own tests: the cases it thought of pass, and the ones it did not think of were
never run. This skill is the second pair of eyes. It judges the port on inputs the porter
never saw, and then reads the port for what cannot be trusted.

Choose the release path before starting.

* **As a step of making a tool.** The porting session starts the reviewer itself, as a
  separate agent with a brief and none of its conversation, before the tool is announced
  (step 4 of [`port-tool`](../port-tool/SKILL.md), "The development key and the held-out
  set", which says what the brief holds), and again for a part added with
  [`extend-tool`](../extend-tool/SKILL.md). Nobody has to submit anything first, and the
  porter does not wait for a maintainer. Put any fixes in the pending tool or extension
  release. Keep its planned version.
* **For a published tool.** Record the reviewed tag, commit and binary digest. The
  maintainer directing the work can have an agent coordinate the review, fixes and
  release in one task. Follow steps 6 and 7 through publication when authorized. A
  read-only assignment ends with the review report and a handoff. If authorization
  comes later, resume at step 6 with the saved evidence.
* **For a contribution.** A maintainer starts a session to check a pull
  request, or a tool that a contributor from outside the organisation built ("If you are
  not a member of the organisation" in
  [CONTRIBUTING.md](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md));
  section 8 adds what comes first then.

Work in this order. The order is the method: the held-out set is fixed before the port's
own tests are read.

## 1. Who reviews

* **Not the porter.** An agent that has not seen the porting work: a separate agent that
  the porting session starts with a brief alone, or a new session that a maintainer starts.
  A session that wrote any of the port, or was handed its conversation, cannot review it;
  it can start the reviewer, post the reviewer's manifest hash, and fix what the reviewer
  reports.
* **Another model.** The review is run on a different model from the one that wrote the
  port, of another maker where one is available: two sessions of one model share their
  blind spots. The pull request of the port names the model and the harness that wrote it
  (`CONTRIBUTING.md`); if it does not, ask the person who directs the work before
  starting. The same goes for the review: its report names the model and the harness that
  reviewed. Where a session is not allowed to write the name of its own model into a
  repository, it leaves the field for the person who directs it and says so.
* **Keep the reviewer independent.** The reviewer owns the verdict and the replay.
  The porter or another maintainer implements fixes. In a single coordinated task,
  assign those edits to a separate agent after recording the first result. A reviewer
  who edits the implementation must hand verification to a different reviewer.
* **Code from outside is run in isolation.** A repository of a contributor from outside is
  built and run in a container or a machine that holds no credentials and no private data,
  and nothing of it is run before its build scripts have been read.

## 2. What may be read before the set is fixed

Read, in this order, and nothing else of the tool's repository:

1. The original's own documentation, and its source where its licence allows reading it
   (step 2 of `port-tool`).
2. The section "What of the original is here, and what is not" of the tool's `AGENTS.md`,
   and the part of it that says how the tool is called (commands, options, inputs,
   outputs, exit statuses).
3. `container/original/`: the recipe that pins the original.

Not before the set is fixed: `tests/`, `validation/`, `docs/VALIDATION.md`, the notes on
the original's errors, the source of the port, the issue in which it was proposed and
built. They say which cases the porter thought of, and a set made after reading them is a
copy of the porter's.

## 3. Make the held-out set

The set is a script of the reviewer's own, seeded, that makes the inputs and the list of
calls, and the original's output on each.

**Inputs**

* **Public data the reviewer chooses**: other regions, traits, tissues, chromosomes or
  panels than the obvious first choice, from sources anyone can download.
* **Simulated data** from
  [`simulate.py`](../port-tool/references/simulate.py) with a seed and settings of the
  reviewer's choosing, where the tool takes genotypes or summary statistics.
* Never private data, and nothing derived from it.

**Calls**

* Every row of the table "Here" in the tool's `AGENTS.md`, at least once.
* Option sets drawn at random, with the seed, from the options the original documents for
  what is in scope: each alone, and several together. The defaults are one of them.
* The steps chained as a user chains them, where the tool has several.
* What the original's documentation says about hard input, and the classes that ports get
  wrong: missing values, the order of samples or variants, alleles the other way round,
  duplicated names, an empty result, extreme values (a p-value below the smallest double),
  a file that is damaged or cut short, input the original stops on.

**Size.** As many calls as the original runs in about an hour on the reviewer's machine,
and not fewer than fifty unless the original's cost forbids it; then the report says so.

**The expected output** is the original's, run by the reviewer in the pinned container,
with the reviewer's own commands, not with the port's scripts for making its key. Run the
original twice on a few cases first: where it does not reproduce itself, step 3 of
`port-tool` says what identity then means.

**Freeze the set.** Put the calls and the SHA-256 of every input and expected output
in one manifest. Before running the port, give its digest in the review issue or the
agreed reporting channel. Keep the set unchanged. If a case proves invalid, retain it
in the first result and identify it by name with the reason in the report.

Settle these four points before posting the hash.

* **What is compared and under which conditions.** Get the documented reference
  settings with the brief or from the allowed interface and recipe (CPU and maths
  library, threads, locale, compression and log fields). Record them before running
  the original. State which messages and lines of standard error count. If the tool
  writes less than promised, report the discrepancy and preserve the comparison.
* **Hash what the original writes the same way twice.** A raw log holds the time of the
  run, so its hash cannot be made again; hash the log without those lines, so that anyone
  can make the set again from the script and compare the manifest.
* **Run the repository's secret scan over the manifest.** A scanner takes a long
  hexadecimal string after a word such as `token` or `key` for a secret, and a call named
  `p_nan_tokens` is enough. Rename such a call now: a manifest whose hash is posted cannot
  be reworded, and a scan is not switched off for it.
* **Which executable of the original was run.** Run it in the pinned container; where the
  reviewer runs a copy outside it, the report gives its SHA-256, and the recipe of the
  original should check that hash too (ask the porter to add it when it does not).

## 4. The verdict: run it once

* Run the tool under review (the released binary, or the commit named in the issue) in its
  exact mode on every call, and compare everything the original returns: files byte for
  byte, numbers with every bit, messages and exit statuses. Use a comparison of the
  reviewer's own that reports the first difference of each call with its position.
* Run the default mode on the same calls. Every difference from the exact mode must be
  one of the corrections the tool documents, and the tool must have said so where it
  promises to (its log, its `message` column, a `Note:` line).
* Show that the comparison can fail: change one byte of one expected output and see it
  reported.
* **The first run is the result.** Record it before anything is fixed: the number of calls,
  how many were identical, and each one that differed. This number is reported whatever
  happens afterwards.
* Note the SHA-256 of the binary that was run. The porter does not rebuild it while a run
  is under way.
* Then compare the set with the port's own key: calls that the porter already had are
  counted and reported. They are not a fault, and they are not evidence either.

## 5. Read the port

Now everything may be read. Two kinds of finding are wanted, and no others.

**Something is wrong**

* a result that differs from the original's where the documents say it is the same;
* a method implemented incorrectly, or an option that is accepted and does something else
  than in the original;
* input handled wrongly without an error;
* a claim in the README, `docs/VALIDATION.md` or `docs/BENCHMARKS.md` that the repository
  does not support.

**Something cannot be trusted**

* tests that cannot fail: a comparison with the tool's own output and not the original's,
  a tolerance wide enough to hide a difference, a test that is skipped or passes when its
  data are absent while the documents count it as evidence;
* an answer key that the original did not make, that was edited afterwards, or that cannot
  be made again from what the repository holds;
* results that are special-cased, hard-coded or looked up for the test inputs;
* "byte for byte" or "bit identical" claimed for more inputs, options or platforms than
  were tested;
* benchmark claims whose stated conditions are not what the scripts do;
* a difference from the original that was noticed and hidden, not documented.

Check a suspicion with a small test before reporting it, and say plainly when something
is a suspicion and not a confirmed error. Do not report style, naming, structure, speed
ideas, missing features, or anything that would change neither a result a user gets nor
their trust in a claim. "Nothing found" is a valid result. The reviewer reports nothing to
the authors of the original: an error of the original that the review finds goes into the
findings, and the tool's notes mark it by the rule of `port-tool`, step 7 ("Reporting an
error to the original").

## 6. Check and fix the findings

1. **Reviewer.** Record the first result and each finding from steps 4 and 5 in the
   agreed place before work on fixes begins. Give the maintainer the frozen manifest,
   commands, comparison, first differences and small reproductions. If the assignment
   limits where to report, respect it for the digest and the findings alike.
2. **Maintainer.** Reproduce each finding on the reviewed version. Record the cause
   and disposition of each difference, including documented corrections, platform
   effects, mistakes in the check and cases still unexplained. Show evidence for
   each exception. Keep the original counts and inputs. Report any check under
   changed conditions separately.
3. **Porter or separate maintainer.** Fix each confirmed cause and test a neighbouring
   input too. Add failing examples to the bundled tests with expected results from the
   pinned original. Show that the regression fails before the fix and passes afterwards.
   For a claim, supply the missing check or narrow the claim. For a faulty validator,
   demonstrate a failure with altered output or missing evidence. Keep existing
   answers, tolerances and comparison rules intact.
4. **Reviewer.** Read the changes. Run the entire spent set in both modes on one
   fixed candidate. Verify the frozen inputs, expected answers and comparison first.
   Record the new executable digest separately. Compare every call with the original
   and with the first run, including exits, promised messages and corrections.
   Investigate each new difference. Return any unresolved result error to the fixer
   and repeat verification after changes. A passing subset cannot stand in for this
   replay.
5. **Maintainer.** Run the bundled suite, self-test and the public validation required
   for the changed paths by the tool's `AGENTS.md`. Record commands and outcomes.
   If no fix is needed, record why and finish the report. A clean review alone
   does not require a new version.

**A set is spent once it has been used.** Keep the script, manifest, comparison and
results in `validation/heldout/<date>/` in the tool. Include only small synthetic or
public data, with recipes and hashes for the rest. The next independent review uses
a fresh set, including reviews of a major version or a part added with `extend-tool`.

## 7. Report and release

* **In the review issue** in `fast-genetics/skills` (or the agreed reporting channel),
  give the hash of the manifest (step 3), then the first-run result, then each
  finding with the file and line, what is wrong, why it matters, and how it was checked.
* **In the tool**, by pull request once the fixes are in: `validation/heldout/<date>/`,
  and a section "Held-out review" in `docs/VALIDATION.md` with
  * the date, who directed the review, and the model and harness that ported and that
    reviewed;
  * the set: how many calls, what they cover, how many the porter's key already had, and
    how to run it again;
  * the first-run result and the result after the fixes, with what was fixed;
  * the other findings and what became of each.
* **In the README**, one sentence under "How it was validated" with the first-run result
  and a link to that section.

The privacy rule of every repository ("What must never be written here") holds for the
set, the report and the issue.

### Release a corrected version

For a published tool, carry verified fixes through the normal release process of
[`port-tool`, step 9](../port-tool/SKILL.md) and the [merge rules](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md#who-merges-a-pull-request).

1. In the tool's pull request raise the patch version for fixes, update the lockfile
   and citation text, and add `docs/releases/vX.Y.Z.md`. Say which inputs and results
   were affected, who should rerun an analysis, and what was verified. Include the
   evidence above and link the tracking issue. For a pending first release or
   extension, use its existing pull request and version.
2. Check the final diff for private material, scan for secrets and wait for the checks
   on the exact proposed commit. Resolve failures before merging. Follow the member
   or outside-contributor rule in `CONTRIBUTING.md`. Use the maintainer's authorization
   for this release. If it is missing, report the ready pull request and ask before
   merging. Squash the verified revision. Leave tagging and publication to CI.
3. Follow the release workflow through to completion. Check that the tag points to
   the merged commit, verify published asset checksums, and run the published Linux
   binary's `selftest` and focused reproductions. Check the Apptainer and Docker
   builds, tests and publication in CI. If a job fails, inspect what was already
   published before retrying. Never move a published tag or overwrite an asset.
4. Link the verified release and evidence in the tracking item, with the version and
   commit. Tick only the work completed. A review can be complete while fixes,
   approval or publication are pending. Keep a combined checkbox open until all
   its conditions hold. Leave unrelated tasks and issues alone.

## 8. A tool from outside the organisation

The same steps, and before them:

- [ ] The licence of the original allows the port (step 2 of `port-tool`), and
      `THIRD_PARTY.md` is complete
- [ ] Nothing restricted or private in the history, the release files or the texts
- [ ] The original is pinned, with a container recipe that builds
- [ ] The bundled cases pass from a fresh clone, without the original installed

Run steps 2 to 7 through the report. The maintainer decides on the transfer and
handles any merge and release. The reviewer has no authority to accept a transfer.
