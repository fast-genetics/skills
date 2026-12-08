# fast-genetics/skills (notes for AI agents)

This repository holds the agent skill of the [fast-genetics](https://github.com/fast-genetics)
organisation (`plugins/fast-genetics/skills/`), the organisation's rules for contributions
(`CONTRIBUTING.md`), and all of its issues.

* `plugins/fast-genetics/skills/port-tool/`: how a tool is made. Change the method here, and
  keep `CONTRIBUTING.md` and `references/README_TEMPLATE.md` in step with it.
* `plugins/fast-genetics/skills/extend-tool/`: how a part of an original is added to the tool
  that already holds the rest. It names steps of `port-tool` by number: keep the two in step.
* `plugins/fast-genetics/skills/review-port/`: how a port is judged by an agent that did not
  write it, on a held-out set. `port-tool` (step 4 and step 12), `extend-tool` (step 3) and
  `CONTRIBUTING.md` refer to it: keep them in step.
* There is no skill for using a tool, and none is to be added. How to use a tool is written
  in one place, the `AGENTS.md` of the tool's repository. A new tool adds a row to the table
  of `README.md` here, nothing else.
* After a change to a skill, raise the version in `plugins/fast-genetics/.claude-plugin/plugin.json`.
* The tools themselves are in their own repositories (`cojo_fast`, `susie_fast`); each has an
  `AGENTS.md`.

## What must never be written here

This repository is public, with its whole history: every
commit of every branch, commit messages, branch names, release files, container images, CI
logs, and the text of issues, pull requests and their comments. A session that has worked on
a cluster or with private data knows things that must not arrive here. Before every commit,
push, issue, pull request and comment, read what you are about to write and look for:

* **Restricted data and what is derived from it:** genotypes, per-variant statistics, LD
  matrices, per-locus or per-sample results. Aggregate counts and timings of a private run
  may be reported, marked as private, if its data access agreement allows it; if you do not
  know that it does, ask.
* **What identifies an unpublished analysis:** the names of its cohorts, datasets, traits or
  studies, its dates, its design, the names of its pipeline stages, its file layout. Write
  "a private production run", not what it was.
* **Where the work ran:** the names of clusters, partitions, queues, accounts and projects,
  host names, user names, home and scratch paths, job logs and job ids.
* **Credentials:** tokens, keys, passwords, and the contents of environment variables.
* **Links into private places:** private documents, internal chats, private repositories.

Test data and examples are synthetic or public and downloadable, never a piece of private
data cut small. Validation scripts that are committed run on public data only; a script
written for a private run stays out of the repository.

If you are not sure whether something may be said, do not write it: describe it in general
terms and ask the person who directs the work. If you find that something of this kind is
already in the repository, in an issue or in a pull request, say so to that person at once,
without repeating it in a new public text, and do not rewrite history on your own.

## Contributing, and where the work is tracked

The organisation's rules are written in one place and hold here:
[CONTRIBUTING.md of fast-genetics/skills](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md).
Read it before starting work: where issues are filed and how work is tracked, who merges a
pull request (the rule differs for members of the organisation and for contributors from
outside), and the bar a tool must meet. The method for making a tool is the
[`port-tool` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/SKILL.md).
