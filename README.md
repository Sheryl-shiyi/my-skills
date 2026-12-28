# My Skills

Personal collection of AI skills for workflow automation.

## Skills

| Skill | Description |
|-------|-------------|
| [rhai-rfx](rhai-rfx/) | **RHOAI and RHAII, any published version (latest by default).** Structured multi-phase workflow for answering batch RFP and RFI questions, reading the published docs through the red-hat-documentation MCP server. Parallel multi-agent research, review, URL validation, and dual output (internal + customer-facing). |
| [rhai-lookup](rhai-lookup/) | **RHOAI and RHAII, any published version (latest by default).** Single-question lookup through the red-hat-documentation MCP server, with public docs links. |
| [slack-lookup](slack-lookup/) | Answers a question from past Slack discussions through the Slack MCP server: reads each relevant thread in full and answers with thread links, dates and who answered. |
| [install-rhoai-34](install-rhoai-34/) | Step-by-step guide to install Red Hat OpenShift AI (RHOAI) 3.4 on a fresh OpenShift 4.20+ cluster using the ai-accelerator GitOps repo. |

## Usage

Invoke a skill by typing `/<skill-name>` (e.g., `/rhai-rfx`).

## Installing skills to Claude Code

Skills in this repo need to be symlinked to `~/.claude/skills/` to be globally available. Run:

```bash
./sync-skills.sh
```

This scans all subdirectories containing a `SKILL.md`, and creates symlinks in `~/.claude/skills/`. Already-linked skills are skipped. Run this once after adding a new skill.

## Archive

Retired skills, kept for reference in [archive/](archive/). They are not linked into `~/.claude/skills/`: `sync-skills.sh` only looks one level down, and `archive/` has no `SKILL.md` of its own.

| Skill | Replaced by |
|-------|-------------|
| [rhai-lookup-35](archive/rhai-lookup-35/) | [rhai-lookup](rhai-lookup/). It answered RHOAI 3.5 and earlier, and RHAII, from local doc repos with local file references. |
| [rhai-rfx-35](archive/rhai-rfx-35/) | [rhai-rfx](rhai-rfx/). It answered RFP and RFI questions about RHOAI 3.5 and earlier, and RHAII, from local doc repos. Its README has the detailed walkthrough with the `example/` screenshots. |
