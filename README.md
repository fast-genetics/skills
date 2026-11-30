# fast-genetics skills

Agent skills for the [fast-genetics](https://github.com/fast-genetics) tools: exact, faster
drop-in replacements of statistical-genetics software. Each skill costs the agent about 100
tokens of context until a task needs it.

**Using a tool.** One skill is the index of the tools. It tells an AI coding agent that is
working anywhere when to use a fast-genetics tool instead of the stock one and how to get
it. How to run a tool is written once, in the `AGENTS.md` of the tool's repository, which the
index links to.

| Skill | Use when |
|---|---|
| [`fast-genetics`](plugins/fast-genetics/skills/fast-genetics/SKILL.md) | about to run one of the tools below many times |

| Tool | Use instead of | How to run it |
|---|---|---|
| `susie_fast` | `susieR::susie_rss()` and `plink2 --r-unphased` | [AGENTS.md](https://github.com/fast-genetics/susie_fast/blob/main/AGENTS.md) |
| `cojo_fast` | GCTA-COJO (`gcta64 --cojo-*`) | [AGENTS.md](https://github.com/fast-genetics/cojo_fast/blob/main/AGENTS.md) |

**Making a tool.** This one is the method the tools above were made with, for anyone who
wants to port another tool. A new tool adds one row to the index, not a new skill.

| Skill | Use when |
|---|---|
| [`port-tool`](plugins/fast-genetics/skills/port-tool/SKILL.md) | making a faster drop-in replacement of an existing tool that must give the original's results: choosing the target, the licence check, the answer key, the exact port and the improved mode, validation on public data, benchmarks, releases and the [README template](plugins/fast-genetics/skills/port-tool/references/README_TEMPLATE.md) |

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
