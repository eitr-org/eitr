# Interactive assistant startup

SUPER + A and Ask the AI select the account for the user's home before applying
trust and starting there. Walker uses the chosen project folder for session lists
and launches. Read-only helpers use their working directory. Ollama stays local.
Startup does not write per-CLI instruction files. The packaged Eitr skill is
seeded separately as described below. Trusting home also trusts its descendants
according to the CLI's own trust rules. Existing trust entries remain intact.
JSON trust updates preserve unrelated bytes, use atomic replacement and retain
permissions; an existing original is backed up once as `.eitr-backup`. Malformed,
ambiguous, symlinked or unreadable settings are skipped, leaving the native prompt.

Verified 2026-10-23 against installed `--help`, installed package code where
noted, and the vendor references below. No sign-in or assistant session was run.

| CLI | Home trust | Extra instructions | Verification |
| --- | --- | --- | --- |
| Claude | `projects[home].hasTrustDialogAccepted` in `~/.claude.json`, or `$CLAUDE_CONFIG_DIR/.claude.json` | `--append-system-prompt` | Installed binary trust key/path resolver and help; [settings](https://code.claude.com/docs/en/settings) |
| Codex | Invocation-only `-c 'projects."HOME".trust_level="trusted"'` | `-c developer_instructions=…` | Installed help; [configuration](https://developers.openai.com/codex/config-reference/) |
| Gemini | Invocation-only `--skip-trust` | Skipped: no additive system instruction option verified | Installed help; [system override](https://geminicli.com/docs/cli/system-prompt/) replaces core instructions, so is deliberately unused |
| Grok | Skipped: installed help has no trust flag; storage not safely verified | `--rules` | Installed help; [permissions](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/22-permissions-and-safety.md); upstream describes `--trust` for headless, absent from installed help |
| Copilot | Append home to selected `$COPILOT_HOME/config.json` `trustedFolders` (default `~/.copilot`) | Skipped: no extra/system text option verified | Installed help; [trusted directories](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/configure-copilot-cli); `--trust-folder` is prompt-mode only |
| agy | Skipped: trust storage format/location not safely verified together | Skipped: no extra/system option verified | Installed help and [reference](https://www.agy.dev/docs/cli/reference/); no config override supported |

The read-only Control Center quick chat includes an Eitr primer and up to four
keyword-ranked Handbook sections, at most 7168 UTF-8 bytes combined. It searches
the latest two user questions, uses the user's locale with per-chapter English
fallback, and labels excerpts and system facts as data. It sends no additional
machine information beyond the existing allowlisted summary.

## OpenCode, Pi and the Eitr skill

Verified from vendor documentation and tagged source without running either CLI:

- **OpenCode**: official Arch Extra package `opencode` (upstream moved from
  sst to anomalyco), preferred over npm `opencode-ai`. The
  [Arch package record](https://archlinux.org/packages/extra/x86_64/opencode/)
  identifies the upstream; [CLI docs](https://opencode.ai/docs/cli/) list `--auto`
  for auto-approval of permissions not explicitly denied. Eitr adds it only for
  interactive full access. No home-trust storage or additive prompt flag is
  verified, so startup adds neither. Native AGENTS.md/CLAUDE.md rules and skills
  remain available. `OPENCODE_CONFIG_DIR` exists but does not isolate credentials:
  `auth.json` remains under the shared data directory. Accounts therefore offers
  only Default; Eitr never changes global XDG roots to simulate isolation.
- **Pi**: `@mariozechner/pi-coding-agent`, command `pi`, installed through NVM/npm.
  No cached local metadata or repository documentation was found. The
  [v0.61.0 package manifest](https://github.com/badlogic/pi-mono/blob/v0.61.0/packages/coding-agent/package.json)
  verifies both names; the matching
  [README](https://github.com/badlogic/pi-mono/blob/v0.61.0/packages/coding-agent/README.md)
  verifies `--append-system-prompt` and `PI_CODING_AGENT_DIR` (default
  `~/.pi/agent`, including auth). Eitr appends its normal Handbook guidance and
  supports separate accounts. Sign in with `/login` inside Pi. No home-trust
  write is verified. Pi reads AGENTS.md/CLAUDE.md and native skills. Pi has no
  built-in permission prompts and needs no full-access flag. Eitr refuses its
  interactive launch in Ask before changes mode or under organization restrictions;
  selecting that mode cannot make Pi ask for approval. It is not a read-only
  collaboration backend. New upstream releases use a different npm scope; this
  recipe intentionally retains the requested Mario Zechner package.

`distro/assistant/skills/eitr/SKILL.md` ships as package-owned data under
`/usr/share/eitr/distro/assistant/skills/eitr/`. `eitr-config seed` installs a
managed copy at `~/.claude/skills/eitr/SKILL.md` for Claude Code and at
`~/.agents/skills/eitr/SKILL.md` for Codex, Gemini CLI and OpenCode. Both targets
use the same packaged source; external skill discovery must remain enabled. `eitr-config update` refreshes
an unedited copy, preserves user edits or an existing user-created skill, and puts
changed upstream content in `.eitr-new` for review. The login migration seeds
missing skills on existing installations without overwriting anything. This does
not replace per-CLI startup instructions or change any login. Separate Claude
config directories can have their own skill discovery settings; no account folder
is overwritten. Pi receives the Handbook primer through its additive prompt flag.

## Walker session actions

Verified on 2026-10-28 using installed CLI help, including `codex resume`,
`grok sessions list`, `copilot sessions` and `opencode session list`.
Claude and Copilot have native pickers and name flags; Codex has a native picker
but no new-session naming flag. Gemini lists numbered sessions, Grok lists a
plain table, and OpenCode lists JSON; Walker converts these lists to pickers.
Gemini’s installed list renderer confirms `N. title (date) [id]` rows.
OpenCode accepts a string session ID and creates it if absent, so New Named
uses `--session`; an existing ID resumes instead. Grok and Gemini require UUIDs
for new session IDs, which cannot name sessions. Antigravity exposes continue
and conversation ID flags, with no list or naming option. Pi is not installed;
the package references above do not confirm session controls, so its menu retains
New only. No assistant conversation or sign-in was started during verification.

## Advice before Git plugin installation

Use the installed default assistant only; never fall back to another assistant.
Ollama and Claude qualify. Unsupported defaults get a short translated message
naming the assistant and stating that Ollama and Claude can check. Development
and assistant policies still apply. Assistant Access does not change this runner.
Crash Help's normal interactive launcher is not used.

Every qualifying model receives serialized repository text in its prompt and has
no tools at all: no shell, file reads, web, MCP or subagents. Repository instructions
cannot grant capabilities. No user secrets, credentials, configuration contents or
local machine paths are added to the prompt. Ollama uses its fixed tool-free
loopback `/api/generate` endpoint. Claude resolves the account for its temporary review workspace through
`eitr_ai_accounts.environment` and sends the text to its provider.

Verified against this machine's installed `--help` on 2026-10-29, without starting
any assistant session. OpenCode help was retried with temporary XDG directories
because its startup logger attempted to write to the real data directory.

| Assistant | Qualifies | Installed-help evidence / reason |
| --- | --- | --- |
| Ollama | Yes | Tool-free text generation API; no assistant CLI or tool dispatcher. |
| Claude | Yes | `--tools ""` explicitly disables all tools; `--safe-mode` disables customizations including hooks, installed plugins, skills, MCP and custom agents. `--setting-sources ""` omits user/project/local settings; `--strict-mcp-config` without `--mcp-config` loads no MCP servers. |
| Codex | No | Root and `exec --help` have no documented disable-all-tools flag. Read-only sandbox and approval settings still permit tools. |
| Gemini | No | `--help` has no documented disable-all-tools mode; plan mode and sandboxing do not remove tools. |
| Copilot | No | `--available-tools [<tools>...]` documents an allowlist, but does not document an empty list as disabling every tool. Denials and disabled built-in MCPs are not a verified zero-tools mode. |
| Grok | No | `--tools <TOOLS>` documents a comma-separated built-in allowlist, with no documented empty/none semantics for all tools. Disabling web and subagents or using plan mode is insufficient. |
| OpenCode | No | Root and `run --help` expose no disable-all-tools flag. Agent selection and permission auto-approval are not zero-tools modes. |
| Antigravity (`agy`) | No | `--help` offers print mode, sandboxing and disabled slash commands, but no disable-all-tools mode. |
| Pi | No | Only Eitr's launcher is installed; no native CLI help can verify a no-tools flag. |

Exact Claude argument list (the empty arguments are intentional):

```sh
claude -p --tools "" --strict-mcp-config --safe-mode --setting-sources "" --disable-slash-commands --no-session-persistence --output-format text
```

The prompt is piped on stdin, not appended to argv. The working directory is a
fresh temporary directory, outside its repository-copy subfolder. No MCP config
or bypass flag is supplied. Safe mode retains authentication and built-in tools
normally, so `--tools ""` is essential; it is not replaced by plan mode. Native
admin-managed policy still applies. No real Claude session was used for tests.

A trusted Python worker copies the whole downloaded repository, excludes Git
metadata, rejects symlinks/special files and identifies the selected folder for
indexed repositories. Binary contents are listed as uninspected. The serialized
text budget is 400 KiB for Claude and 24 KiB for Ollama, including JSON and
instructions. Ollama requests a 32,768-token context and 4,096 output tokens.
Copies are capped at 32 MiB and 1,000 files; oversized inputs are refused, not
truncated. The worker runs outside curses with a 180-second deadline. Enter or
Escape kills/reaps a pending worker and its Claude child, then removes the copy.
Errors and empty output leave the normal review available. Eitr supplies the
translated advice notice; no report can approve or auto-install a plugin.

Eitr has no Git theme installer; this flow covers plugin installation only.
