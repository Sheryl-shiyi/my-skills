# My Skills

Personal collection of AI skills for workflow automation.

## Skills

| Skill | Description |
|-------|-------------|
| [rhai-rfx-35](rhai-rfx-35/) | **RHOAI 3.5 and earlier, and RHAII.** Structured multi-phase workflow for answering batch RFP and RFI questions about the Red Hat AI portfolio (RHOAI, RHAII). Parallel multi-agent research, review, URL validation, and dual output (internal + customer-facing). |
| [rhai-lookup-35](rhai-lookup-35/) | **RHOAI 3.5 and earlier, and RHAII.** Lightweight single-question lookup for Red Hat AI products (RHOAI, RHAII). Parallel research across local doc repos and web, with local file references and URL validation. |
| [install-rhoai-34](install-rhoai-34/) | Step-by-step guide to install Red Hat OpenShift AI (RHOAI) 3.4 on a fresh OpenShift 4.20+ cluster using the ai-accelerator GitOps repo. |

## Usage

Invoke a skill by typing `/<skill-name>` (e.g., `/rhai-rfx-35`).

## Installing skills to Claude Code

Skills in this repo need to be symlinked to `~/.claude/skills/` to be globally available. Run:

```bash
./sync-skills.sh
```

This scans all subdirectories containing a `SKILL.md`, and creates symlinks in `~/.claude/skills/`. Already-linked skills are skipped. Run this once after adding a new skill.
