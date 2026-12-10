# Reporting an error to the original: the form of a report

For an error of the original that carries the mark `report` in the tool's notes (the rule is
in `SKILL.md`, step 7, "Reporting an error to the original"). A report is one issue in the
original's GitHub repository, about one error. An agent drafts it; a maintainer of the
organisation reads it, runs its example and files it. No agent files a report on its own.

The reader is a maintainer of the original who did not ask for this, has little time, and
has seen reports written by language models that were long and wrong. The report has to be
checkable in a minute and right.

## Before drafting

- [ ] The error is reproduced on the pinned version, and it is still in the current source
      of the original's default branch (read the lines; where it can be installed, run it).
      If it is fixed there, the mark is `fixed upstream in <version>` and nothing is filed.
- [ ] The original's open and closed issues and pull requests were searched for it. If it is
      reported already, nothing is filed; the notes link the existing issue.
- [ ] The example needs the original only: no fast-genetics tool, no file from our
      repositories that the reader would have to fetch. It is as small as it can be made
      (a few lines of data written out in the example, or a call that simulates them with a
      fixed seed), and it was run as written, from an empty directory or session.
- [ ] The data of the example are synthetic or public. Read the whole text against "What
      must never be written here" of the tool's `AGENTS.md`.
- [ ] The expected result is established by a route that does not rest on our tool: the
      definition in the original's paper or documentation, the original's own code on another
      path, or a calculation by hand that the report shows.
- [ ] The suggested fix was applied to the original and the example run again, where the
      original can be built or patched. If it was not, the report says "not tested".

## The template

Braces are to be filled in and removed. Everything above `<details>` is what the reader must
see without clicking; keep it to about 150 words outside the code blocks.

````markdown
Title: {`function()` or `--option`}: {what is wrong, as the user sees it, in one line}

{What happens, in one sentence: the call, and the wrong number or selection it returns
without a warning. What should happen, in one sentence. The condition under which it
happens, in one sentence.}

Version: {name and version}, commit `{hash}`; still present at `{hash of the default branch
on the day of the report}`.

**To reproduce**

```{r, python or bash}
{the smallest example, complete, with the output it prints as comments}
```

Returned: `{value}`. Expected: `{value}`, because {the reason in one clause}.

**Suggested fix**

```diff
{the changed lines of the original, with file name}
```

{One sentence: "With this change the example returns the expected value." or "Not tested."}

<details>
<summary>Details: the cause, and how often it matters (skip unless you are fixing this; an
AI agent working on the fix should read all of it)</summary>

**Cause.** {File, function and line numbers at the commit above. The lines quoted. What they
do, step by step, with the names of the variables.}

**Why the expected value is right.** {The route that does not rest on our tool.}

**How often.** {In how many of how many runs on which public data the result changed, and
what changed (a number in which digit, a selected variant, a set). The command or script
that counts it, with a link.}

**What is not affected.** {The calls, options or inputs on which the result is right, so
that the reader knows the size of the problem.}

**Related.** {A link to the long form in the tool's notes. Other reports to this repository
from us, if any.}

</details>

---
This report was drafted with an AI model (Claude) and checked by me before filing: I ran the
example above on {version}. We are reimplementing a number of statistical-genetics tools
([fast-genetics](https://github.com/fast-genetics)) and compare each with its original output
for output. We report only the most severe errors we find, and this is one of them. Thank
you for {the original}.
````

## Writing rules

The text must read as a careful person wrote it, because a careful person is answerable for
it. Go through the draft once for each rule.

**Say only what was checked.**

* Every number, version, file name and line number in the report was looked up or run for
  this report, not remembered.
* One claim: this call returns this value and should return that one. No guesses about the
  history of the code, the intent of its authors, or who may be affected.
* What is not known is left out or marked ("not tested"). No "likely", "may", "could
  potentially".

**Short, and in order of use.**

* The first sentence says what is wrong. No greeting, no introduction of us, no "while
  working on".
* One fact per sentence. Cut every sentence whose removal loses nothing.
* The severity is shown by the example and the count, not by adjectives. No "critical",
  "serious", "significant", "unfortunately", "simply", "just".
* One error per issue. A second error is a second issue, on another day.

**Plain words.**

* The original's own names for its functions, arguments and columns, in backticks. No terms
  of ours (`--exact`, "the improved mode", "the answer key").
* No praise beyond the one line of thanks at the end. No apology. No offer of further help
  and no question at the end; the maintainer will ask if they want something.
* No lists of three for rhythm, no headings beyond those of the template, no bold inside
  sentences, no emoji, no dash used as a pause, no summary at the end that repeats the top.
* Sentences a person would say aloud to a colleague. Read it aloud; rewrite what sounds
  like a brochure or a press release.

**Nothing of ours to sell.**

* The tool is not named in the body. The organisation is named once, in the closing lines.
* No timings, no claim that our tool gets it right, no link to a release.
* The fix is offered, not demanded. Whether and how it is fixed is the maintainer's call:
  no pull request is opened unless they ask for one.

**The disclosure stays.** The closing lines are not shortened, moved into the folded part or
reworded so that the part a model had in the text is less plain. "I" is the maintainer who
files the report.

## After filing

* The mark in the tool's notes becomes `reported: <link>`, with the date.
* Reports to one repository are spaced: the most severe first, the next when the first has
  had an answer or two weeks have passed.
* Answers are the maintainer's to give. An agent may draft a reply; the same rules hold
  for it.
* When the original releases a version with the fix, the mark becomes `fixed upstream in
  <version>`. Reproducing that version is a new pinned version beside the old one (step 5),
  not a change of the exact mode.
* If the maintainers of the original answer that the behaviour is intended, the mark becomes
  `not reported: intended (<link>)`, and the notes move the entry to what is odd but
  intended. Whether the default mode keeps its change is then a choice of method, decided by
  the maintainer of the tool.
