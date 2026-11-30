# fast-genetics skills

Agent skills for the [fast-genetics](https://github.com/fast-genetics) tools: exact, faster
drop-in replacements of statistical-genetics software. Each skill costs the agent about 60
tokens of context until a task needs it.

**Using a tool.** These tell an AI coding agent when to use a fast-genetics tool instead of
the stock one, and how to install and run it.

| Skill | Use instead of |
|---|---|
| [`susie-fast`](plugins/fast-genetics/skills/susie-fast/SKILL.md) | `susieR::susie_rss()` and `plink2 --r-unphased` |
| [`cojo-fast`](plugins/fast-genetics/skills/cojo-fast/SKILL.md) | GCTA-COJO (`gcta64 --cojo-*`) |

**Making a tool.** This one is the method the tools above were made with, for anyone who
wants to port another tool.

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
