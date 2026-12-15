---
name: review-port
description: Use when you are the independent reviewer of a fast-genetics tool or a part of one that another agent or person ported: started by the porting session as a separate agent for the held-out review that every tool gets, or asked to review, check or judge one that someone else ported (an agent on another model, a member's agent, or a contributor from outside the organisation), or to make its held-out test set. Covers who may review, making an independent data set before reading the port's own tests, running the original and the port on it as the verdict, looking for tests that cannot fail and claims wider than what was tested, what happens after a failure, and how the result is reported. Not for porting (port-tool) or adding a part (extend-tool).
---

# Reviewing a port

The agent that ports a tool builds the answer key and is then judged on that key. A port
can fit its own tests: the cases it thought of pass, and the ones it did not think of were
never run. This skill is the second pair of eyes. It judges the port on inputs the porter
never saw, and then reads the port for what cannot be trusted.

It is used in two situations, with the same steps:

* **As a step of making a tool.** The porting session starts the reviewer itself, as a
  separate agent with a brief and none of its conversation, before the tool is announced
  (step 4 of [`port-tool`](../port-tool/SKILL.md), "The development key and the held-out
  set", which says what the brief holds), and again for a part added with
  [`extend-tool`](../extend-tool/SKILL.md). Nobody has to submit anything first, and the
  porter does not wait for a maintainer.
* **As a review of someone else's work.** A maintainer starts a session to check a pull
  request, or a tool that a contributor from outside the organisation built ("If you are
  not a member of the organisation" in
  [CONTRIBUTING.md](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md));
  section 8 adds what comes first then.

If you are the reviewer, you are in one of the two, and the steps below are yours.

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
* **The reviewer does not fix the port.** It reports. The porter, or another session,
  fixes; the reviewer then runs the set again. A reviewer that repairs what it judges is
  no longer independent of it.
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

**Fix it.** Before going on, write the list of calls with the SHA-256 of every input and
every expected output into one manifest, and post the SHA-256 of that manifest in the
issue of the review. From here on the set does not change. A case that turns out to be
wrong (the reviewer's mistake, an input the original itself does not handle the same way
twice) is taken out by name in the report, with its reason, not silently.

Four things to settle before the hash is posted, because nothing can be changed after it:

* **What of the log and of standard error is compared**, written down from the wording of
  the tool's documents as they stand. If the tool then writes less than the documents
  say, that is a finding about the claim; the rule is not bent to the tool afterwards.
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

## 6. After a failure

A held-out call that differs is a bug a user would have met. It is looked at and fixed,
not only counted:

1. The reviewer reports each differing call in the issue: the call, the first difference,
   and what it can say about the cause without fixing it.
2. The porter finds the cause and fixes the cause, not the case: a fix that makes one
   input pass and leaves its neighbours wrong is the fitting this skill exists to catch.
   If the difference is the reviewer's mistake or the original's own run-to-run
   difference, the porter shows that, and the call is taken out by name.
3. The failing calls are added to the tool's bundled key, so they stay fixed.
4. The reviewer runs the whole set again. The report gives both numbers: the first run,
   and the run after the fixes.

**A set is spent once it has been used.** It is committed to the tool
(`validation/heldout/<date>/`: the script, the manifest, the comparison; the data only
where they are small and synthetic or public) and from then on it is part of the public
key that the porter sees. The next review makes a new one: for a new major version, for a
part added with `extend-tool` (a set for that part), or when the maintainer asks.

## 7. Report

* **In the issue of the review**, in `fast-genetics/skills`: the hash of the manifest
  (step 3), then the first-run result, then each finding with the file and line, what is
  wrong, why it matters, and how it was checked.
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

## 8. A tool from outside the organisation

The same steps, and before them:

- [ ] The licence of the original allows the port (step 2 of `port-tool`), and
      `THIRD_PARTY.md` is complete
- [ ] Nothing restricted or private in the history, the release files or the texts
- [ ] The original is pinned, with a container recipe that builds
- [ ] The bundled cases pass from a fresh clone, without the original installed

Then steps 2 to 7. The verdict goes to the maintainer, who decides on the transfer; the
reviewer does not merge and does not accept a transfer.
