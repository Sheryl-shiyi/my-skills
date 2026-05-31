# My Skills

Personal collection of AI skills for workflow automation.

## Skills

| Skill | Description |
|-------|-------------|
| [rfp](rfp/) | Structured 6-phase workflow for answering batch RFP questions about the Red Hat AI portfolio (RHOAI, RHEL AI, RHAII). Parallel multi-agent research, review, URL validation, and dual output (internal + customer-facing). |
| [rhai-lookup](rhai-lookup/) | Lightweight single-question lookup for Red Hat AI products (RHOAI, RHEL AI, RHAII). Parallel research across local doc repos and web, with local file references and URL validation. |
| [install-rhoai-34](install-rhoai-34/) | Step-by-step guide to install Red Hat OpenShift AI (RHOAI) 3.4 on a fresh OpenShift 4.20+ cluster using the ai-accelerator GitOps repo. |

## Usage

Invoke a skill by typing `/<skill-name>` (e.g., `/rfp`).

## Installing skills to Claude Code

Skills in this repo need to be symlinked to `~/.claude/skills/` to be globally available. Run:

```bash
./sync-skills.sh
```

This scans all subdirectories containing a `SKILL.md`, and creates symlinks in `~/.claude/skills/`. Already-linked skills are skipped. Run this once after adding a new skill.
