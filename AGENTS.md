# fast-genetics/skills (notes for AI agents)

This repository holds the agent skills of the [fast-genetics](https://github.com/fast-genetics)
organisation (`plugins/fast-genetics/skills/`), the organisation's rules for contributions
(`CONTRIBUTING.md`), and all of its issues.

* `plugins/fast-genetics/skills/port-tool/`: how a tool is made. Change the method here, and
  keep `CONTRIBUTING.md` and `references/README_TEMPLATE.md` in step with it.
* `plugins/fast-genetics/skills/fast-genetics/`: the index of the tools, one row per tool
  (what it replaces, when it pays off, where its `AGENTS.md` is). It is what tells an agent
  working outside the tool's repository that the tool exists. A new tool adds a row here
  and to the table of `README.md`, and its triggers to the skill's `description`; there is
  no skill per tool.
* How to run a tool is written in one place, the `AGENTS.md` of the tool's repository. Do
  not repeat it here.
* After a change to a skill, raise the version in `plugins/fast-genetics/.claude-plugin/plugin.json`.
* The tools themselves are in their own repositories (`cojo_fast`, `susie_fast`); each has an
  `AGENTS.md`.

## Where the work is tracked

* The organisation's board is https://github.com/orgs/fast-genetics/projects/1.
* Every issue of the organisation is filed in one repository,
  [fast-genetics/skills](https://github.com/fast-genetics/skills/issues), whatever tool it is
  about, and is added to the board automatically. Do not file issues in the tool
  repositories or in `.github`.
* Labels: the tool (`cojo_fast`, `susie_fast`, `skills`, `org`), `new-tool`, and what an issue
  waits for (`decision`, `needs-owner`, `needs-cluster`).
* Before starting work, read the open issues; when work is done, tick its boxes or close the
  issue and name the commit. A project board cannot be read through a repository's API, so
  an agent without access to it reads the issue list instead, which holds the same items:
  `gh api "repos/fast-genetics/skills/issues?state=open&per_page=100"`.
* The rules for contributions are in
  [CONTRIBUTING.md](https://github.com/fast-genetics/skills/blob/main/CONTRIBUTING.md), the
  method for making a tool in the
  [`port-tool` skill](https://github.com/fast-genetics/skills/blob/main/plugins/fast-genetics/skills/port-tool/SKILL.md).
