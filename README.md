# skills-testbed

An open test bench for third-party agent skills, kept by Futurascape AI. Each skill is copied at a pinned commit, reviewed file by file, and given a verdict. Skills that pass move to Futurascape's private AI-Skills library.

- **[REVIEW.md](REVIEW.md)**: method and per-skill verdicts
- **[SOURCES.md](SOURCES.md)**: upstream repos, commits and licences
- **[review/](review/)**: the scanner and its raw output

## Status (12 Dec 2026)

| Skill | Verdict |
|---|---|
| superpowers | ✅ |
| impeccable | ✅ with notes |
| ui-ux-pro-max (6 of 7 skills) | ✅ |
| ui-ux-pro-max `design` add-on | ⛔ hold: third-party image APIs |
| unslop | ✅ |
| mattpocock-skills | ✅ |
| ponytail | ✅ |
| cloudflare-security-audit | ✅ |
| find-skills | ✅ with note |
| hallmark (50 brand themes) | ✅ |

## Using a skill from here

**Codex:** copy the skill folder (the one holding `SKILL.md`) into `~/.codex/skills/` or `.agents/skills/` in a project.

**Antigravity:** copy it into `.agents/skills/` in a project, or `~/.agents/skills/` for all projects.

Hooks are not installed by copying. See each vendor's upstream README if you want them.

## Credit and licences

All skills belong to their authors and keep their own licences (see SOURCES.md and each folder's LICENSE). This repo adds only the review files. Report problems with a skill upstream.
