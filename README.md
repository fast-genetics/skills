# fast-genetics skills

Agent skills that tell an AI coding agent when to use the
[fast-genetics](https://github.com/fast-genetics) tools instead of the stock ones, and how to
install and run them. Each skill costs the agent about 60 tokens of context until a task needs
it.

| Skill | Use instead of |
|---|---|
| [`susie-fast`](plugins/fast-genetics/skills/susie-fast/SKILL.md) | `susieR::susie_rss()` and `plink2 --r-unphased` |
| [`cojo-fast`](plugins/fast-genetics/skills/cojo-fast/SKILL.md) | GCTA-COJO (`gcta64 --cojo-*`) |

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
