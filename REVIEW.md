# Security review: results

Reviewed on 12 Dec 2026, against the upstream commits listed in [SOURCES.md](SOURCES.md).

**Pass test:** a security review of every file in the vendored skill folders. Installation and real-task testing were out of scope for this round.

## Method

1. **Automated scan of all 652 files** with [review/scan.py](review/scan.py). The scan flags:
   - network calls and code execution
   - piping a download into a shell
   - obfuscation, secrets access and destructive file operations
   - telemetry and persistence (shell rc files, agent settings, hooks)
   - prompt-injection phrasing, hidden Unicode, and very long lines
   - binaries

   Raw output is in [review/scan-results.json](review/scan-results.json).
2. **Manual reading** of every script that touches the network or runs other programs, every hook definition, and every flagged file.
3. **Instruction scan** of every SKILL.md and reference file for directives that tell an agent to skip approval, install software, push code or change settings.

## Verdicts

| Skill | Verdict | What it does on your machine |
|---|---|---|
| superpowers | ✅ Pass | A SessionStart hook injects the bootstrap skill. The optional brainstorm server binds to 127.0.0.1 with a random token. The brainstorm page loads a logo from primeradiant.com, which reports the version in use; turn this off with `SUPERPOWERS_DISABLE_TELEMETRY=1`. The finishing-a-branch skill offers `git push`, but only when you choose that option. |
| impeccable | ✅ Pass, with notes | The launcher downloads an engine binary from GitHub releases into `~/.impeccable/bin/`, checks it against SHA-256 values that ship with the skill, and refuses anything unverified. Its design hook runs outside the model's approval prompts once installed. `doctor` in `auto` mode runs `--fix` without asking. `modern-screenshot.umd.js` is a minified third-party library (modern-screenshot). |
| ui-ux-pro-max: ui-ux-pro-max, ui-styling, brand, slides, banner-design, design-system | ✅ Pass | Local Python search over bundled CSV data. Fonts are OFL-licensed. `design-system/scripts/fetch-background.py` scrapes Pexels pages for images, but only when it is run. |
| ui-ux-pro-max: **design** add-on | ⛔ Hold | `scripts/logo/generate.py` can send prompts and your API key to three third-party image resellers (api.atlascloud.ai, api.muapi.ai, api.uberllm.dev). They are opt-in, but the script also loads keys from `~/.claude/.env` and `~/.claude/skills/.env`. Kept in the testbed and left out of AI-Skills. |
| unslop | ✅ Pass | Local Playwright snapshots and ffmpeg story videos. Fetches only the page you point it at. CC-BY-4.0: credit Damir (heydamir) when reusing it. |
| mattpocock-skills (engineering, productivity, misc) | ✅ Pass | Instructions only, plus small shell templates. `git-guardrails-claude-code` adds a hook that blocks risky git commands. The `in-progress/` folder upstream was left out as unstable. |
| ponytail | ✅ Pass | Hooks read your agent settings and run `git`. They keep a local CSV of task cost. A webhook is sent only if you configure a URL yourself. No other network calls. |
| cloudflare-security-audit | ✅ Pass | `deps/scan-deps.cjs` sends package names and versions to osv.dev and public package registries to check for known vulnerabilities. `delegate/run-agents.cjs` starts audit sub-agents in a read-only sandbox, asks for approval first (`--yes`), and runs a probe to confirm the sandbox holds. The hidden Unicode found is in test fixtures that check that output strips bidirectional characters. |
| find-skills | ✅ Pass, with note | Instructions only. It installs a skill only after you say yes, with `npx skills add … -g -y`. It judges skills by star and install counts, not by reading the SKILL.md, so read any skill it suggests before installing it. |

## Round 2: alternate brand styles (12 Dec 2026)

Added to give Futurascape alternate visual styles for brands other than its own.

| Skill | Verdict | What it does on your machine |
|---|---|---|
| hallmark | ✅ Pass | Local Node scripts. `theme.mjs photos --save` downloads only from upload.wikimedia.org (enforced in code). `imagegen.mjs` calls Together AI only if you set `TOGETHER_API_KEY`. The edit-time lint hook is installed only if you run `install-hook.mjs`. Screenshots use a local Chrome. 187 files scanned ([review/scan-results-hallmark.json](review/scan-results-hallmark.json)). The hidden Unicode found is an emoji-detection pattern in `sloplint.mjs`. |

### Working tests

Run in an isolated copy, with nothing installed globally.

- **hallmark:**
  - `theme.mjs validate` passed all 50 themes.
  - `theme.mjs deal --genre editorial` on a sample brief ("luxury chauffeur service in Montreal, bilingual, corporate clients") returned 3 fitting themes: Atelier, Hedgerow and Solstice.
  - `sloplint.mjs` flagged 3 failures on its own "before" fixture (no focus styling, no overflow clip, no stamp) and passed its editorial exemplar.
  - Upstream `theme.test.mjs`: 2 passed, 0 failed.
- **ui-ux-pro-max:**
  - `search.py --design-system` on the same brief returned a complete system: pattern, style, 16 colour tokens, type pairing and a pre-delivery checklist.
  - Contrast spot-check of the output: accent on white 4.92:1, foreground on background 18.92:1, muted text 6.38:1. All pass WCAG AA.
  - Its bundled pytest suite expects the full upstream repo layout and does not run from the vendored folder. This is not a defect in the skill.
- **Quality note:** UI UX Pro Max proposed a feature-card grid and "Liquid Glass" for a chauffeur brand. That is generic, and Futurascape's anti-patterns reject the card grid. Hallmark's themes are more distinct. Use Hallmark for brand direction and UI UX Pro Max for tokens and stack guidance.

## Not reviewed

- The installers (`npx impeccable install`, `uipro`, `npx skills`, plugin marketplaces). This repo vendors only the skill folders those installers copy.
- Upstream changes after the commits in SOURCES.md.
