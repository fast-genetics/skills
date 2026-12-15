# Reporting an error to the original: the form of a report

For an error of the original that carries the mark `report` in the tool's notes (the rule is
in `SKILL.md`, step 7, "Reporting an error to the original"). A report is one issue in the
original's GitHub repository, about one error, in the usual form of a bug report. An agent
drafts it and runs its example; a maintainer of the organisation reads it and approves it;
then the agent files it, from the maintainer's own GitHub account. No agent files a report
that a maintainer has not approved. An agent whose GitHub access does not reach the
original's repository (a cloud session limited to the organisation's repositories) files it
through the maintainer's computer (`gh issue create` there), or the maintainer files it.

The reader is a maintainer of the original who did not ask for this, has little time, and
has seen reports written by language models that were long and wrong. The report says at
once who wrote it and why, and is checkable in a few minutes.

## Before drafting

- [ ] The error is reproduced on the pinned version, and it is still in the current source
      of the original's default branch (read the lines; where it can be installed, run it).
      If it is fixed there, the mark is `fixed upstream in <version>` and nothing is filed.
- [ ] The original's open and closed issues and pull requests were searched for it. If it is
      reported already, nothing is filed; the notes link the existing issue.
- [ ] The trigger is realistic (`SKILL.md`, step 7): the error occurred on public data, or
      its input is what the original's own readers and documented workflow produce, or what
      users plainly write. Check the route: run the original's own readers on an input that
      has the trigger and see whether it survives them. "How often" in the report names the
      count, or the route by which a user reaches the input.
- [ ] The original's own guidance on reporting was read: its README, `CONTRIBUTING`, issue
      templates and the support page of its documentation. Where it sends bug reports to
      another place than the GitHub issues (a forum, a mailing list), the mark is `not
      reported: the original asks for reports elsewhere (<link>)`, unless its issues page
      takes reports that come with the cause in the source and a fix, and this one does; the
      notes say which, with the link. Where it asks for a form (a template, a label, a
      version line), the report follows it.
- [ ] The version the tool follows still receives fixes (a release or a fix on the default
      branch in the last two years, or a statement of the maintainers). Where it was
      replaced and is no longer fixed, the mark is `not reported: <version> is no longer
      maintained (<link>)`. Where a successor exists beside it (PLINK 2 beside PLINK 1.9),
      the report says whether the successor has the same error, or that it was not checked.
- [ ] The example needs the original only: no fast-genetics tool, no file from our
      repositories that the reader would have to fetch. It is as small as it can be made
      (a few lines of data written out in the example, or a script that writes them with a
      fixed seed), and the agent ran it as written, from an empty directory or session, on
      the pinned version. "Actual" holds what that run printed.
- [ ] The data of the example are synthetic or public. Read the whole text against "What
      must never be written here" of the tool's `AGENTS.md`.
- [ ] The expected result is established by a route that does not rest on our tool: the
      definition in the original's paper or documentation, the original's own code on another
      path, or a calculation by hand that the report shows.
- [ ] The suggested fix was applied to the original and the example run again, where the
      original can be built or patched. If it was not, the report says "not tested".

## The template

Braces are to be filled in and removed. A section that does not apply is left out, not
filled with "none". The first GCTA reports of cojo_fast (fast-genetics/skills, issue 53) are
worked examples of it.

````markdown
Title: {`function()` or `--option`}: {what is wrong, as the user sees it, in one line}

> **About this report.** It was written by an AI model (Claude).
>
> We are [fast-genetics](https://github.com/fast-genetics). We rewrite widely used
> statistical-genetics tools in Rust, in the hope of speeding them up. While porting
> {the original}, we compared its output with ours file by file and noticed the problem
> described below. We are reporting it in case it is useful to you and to other users.

**Summary**

{Three or four sentences: what goes wrong, as the user sees it; the condition under which it
happens; that nothing warns of it; what is not affected, if that is short.}

**Environment**

{Name and version, and where it came from (the authors' executable, a package version). The
code is unchanged at commit `{hash}`, the head of the default branch on {date}. Other
versions checked, if any.}

**Steps to reproduce**

```{bash, r or python}
{the commands, each with a comment that says what it shows}
```

<details>
<summary>{the data script, and what it needs and writes}</summary>

```{language}
{the script that writes the synthetic data, complete}
```

</details>

**Expected**

{What should be printed, and why, in one or two sentences. The reason does not rest on our
tool: another call of the original, its documentation or paper, or a calculation shown.}

**Actual**

{What was printed, in a small table when there are several values. One or two sentences on
what in it is wrong.}

**How often**

{When the error depends on the data: the condition, then how often it changed a result on
public data, with the denominator and what the runs were, then where the affected runs fall
(for example "nearly all GWAS loci with several signals"). A share of all runs alone makes an
error look rarer than it is where it matters. When it happens on every run with an option:
that rule alone, and "It does not depend on the data."}

<details>
<summary>Suggested fix ({n} lines, {tested or not tested})</summary>

{One or two sentences: what the change does.}

```diff
{the changed lines of the original, with file name and line numbers at the commit above}
```

{"With this change the example prints {the expected values}. Tested in {how}." or "Not
tested." Other reports of ours that the same change fixes, with links.}

</details>

<details>
<summary>Details for whoever fixes this: the cause, and what is not affected</summary>

**Cause.** {File, function and line numbers at the commit above. The lines quoted. What they
do, step by step, with the names of the variables.}

**What is not affected.** {The calls, options, files and columns that are right, so that the
reader knows the size of the problem.}

**About the example.** {How the data were made to show the error, if that is not plain, so
that nobody mistakes them for a real trait.}

**More.** {A link to the long form in the tool's notes, with the point number.}

</details>
````

## Writing rules

The text must read as a careful person wrote it, because a maintainer of the organisation
is answerable for it. Go through the draft once for each rule.

**Say only what is true.**

* Every number, version, file name and line number in the report was looked up or run for
  this report, not remembered.
* No sentence says that a person read, checked or ran anything they did not. The "About"
  block says who wrote the report and nothing about who checked it; the agent's own run of
  the example is shown by the output in "Actual".
* One claim: this call returns this value and should return that one. No guesses about the
  history of the code, the intent of its authors, or who may be affected.
* What is not known is left out or marked ("not tested"). No "likely", "may", "could
  potentially", "we believe".

**Short, and in order of use.**

* After the "About" block, the first sentence of "Summary" says what is wrong. No greeting,
  no "while working on".
* The visible part is what a person needs to decide whether to act: about 400 words outside
  the code and the table. The fix and the cause are folded; their summaries say what is in
  them, and nothing else tells the reader what to skip.
* One fact per sentence. Cut every sentence whose removal loses nothing.
* The severity is shown by the example and by "How often", not by adjectives. No
  "critical", "serious", "significant", "unfortunately", "simply", "just".
* One error per issue. A second error is a second issue, filed after the first.

**Plain words.**

* The original's own names for its functions, arguments and columns, in backticks. No terms
  of ours (`--exact`, "the improved mode", "the answer key").
* No praise, no thanks, no apology. No offer of further help and no question at the end; the
  maintainer will ask if they want something.
* No lists of three for rhythm, no headings beyond those of the template, no bold inside
  sentences, no emoji, no dash used as a pause, no summary at the end that repeats the top.
* Sentences a person would say aloud to a colleague. Read it aloud; rewrite what sounds
  like a brochure or a press release.

**Nothing of ours to sell.**

* The organisation is named once, in the "About" block, and the tool is not named in the
  visible part. The link under "More" goes to the tool's notes, for whoever fixes it.
* No timings, no claim that our tool gets it right, no link to a release.
* The fix is offered, not demanded. Whether and how it is fixed is the maintainer's call:
  no pull request is opened unless they ask for one.

**The disclosure stays at the top.** The "About" block is not shortened, moved down, folded
or reworded so that the part a model had in the text is less plain.

## After filing

* The mark in the tool's notes becomes `reported: <link>`, with the date.
* All the reports of a tool are filed at the same time, one issue per error, once the
  maintainer of the tool has read each of them. They are not held back to space them: an
  error that is known and not reported keeps giving wrong results to the original's users.
  Each report stands alone; none refers to another as "see also" unless the two share a
  cause.
* Answers are the maintainer's to give. An agent may draft a reply; the same rules hold
  for it.
* When the original releases a version with the fix, the mark becomes `fixed upstream in
  <version>`. Reproducing that version is a new pinned version beside the old one (step 5),
  not a change of the exact mode.
* If the maintainers of the original answer that the behaviour is intended, the mark becomes
  `not reported: intended (<link>)`, and the notes move the entry to what is odd but
  intended. Whether the default mode keeps its change is then a choice of method, decided by
  the maintainer of the tool.
