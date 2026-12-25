# RHAI RFx Skill (RFP and RFI)

A Claude Code skill for answering RFP (Request for Proposal) and RFI (Request for Information) questions about the Red Hat AI product portfolio. Invoke it with `/rhai-rfx-35`. It covers RHOAI 3.5 and earlier and RHAII; for RHOAI 3.6 and later use `/rhai-rfx-36plus`.

## Supported Products

This skill covers two Red Hat AI products:

| Product | Full Name | Description |
|---|---|---|
| **RHOAI** | Red Hat OpenShift AI | Full AI/ML platform on OpenShift: workbenches, model serving, pipelines, distributed workloads, model registry, model catalog, AI safety, monitoring |
| **RHAII** | Red Hat AI Inference | Standalone vLLM-based inference server: model deployment, speculative decoding, tool calling, LLM compression, certified containers |

## Prerequisites

For the best results, clone the official Red Hat documentation repos to your local machine before using this skill. The skill will auto-discover them by directory name.

### Required Local Repos

| Repo Directory Name | Product | Content |
|---|---|---|
| `openshift-ai-documentation` | RHOAI | Product documentation for Red Hat OpenShift AI |
| `vllm-documentation` | RHAII | Product documentation for Red Hat AI Inference |
| `predictiveAI-lab-instructions` | RHOAI | Hands-on lab for predictive AI / MLOps workflows |
| `genAI-lab-instructions` | RHOAI | Hands-on lab for generative AI workflows |
| `fed-aura-capital-rhai-workshop` | RHOAI | Hands-on workshop for generative AI workflows (inference / MaaS, RAG, agents / MCP / evals, guardrails) |

### Product-to-Repo Mapping

- **RHOAI** questions use: `openshift-ai-documentation`, `predictiveAI-lab-instructions`, `genAI-lab-instructions`, `fed-aura-capital-rhai-workshop`
- **RHAII** questions use: `vllm-documentation`

### Release Branches

The checked-out branch is often not the published version. For `openshift-ai-documentation`, the published docs for version X.Y live on `stage-X.Y`, while `main` may already hold the next release's early-access content. The skill finds the branch for the customer's target version and reads it through a `git worktree`, so your own checkout is not touched. It cites only content that is actually published on docs.redhat.com.

### Public Source Code (Optional)

For behaviour that the docs don't cover, such as which components mount a CA bundle or which NetworkPolicies the operator creates, the skill can read the public downstream source (`red-hat-data-services` on GitHub, release branches `rhoai-X.Y`). It needs the GitHub CLI (`gh`). It reuses your own clone of a repo if you have one, and otherwise keeps a shallow clone per version in `~/.cache/rhai-src/` that later sessions reuse. It only reads the code.

Tip: clone the repos you need once into a folder of your own, for example `git clone --filter=blob:none https://github.com/red-hat-data-services/<repo>.git`. The skill finds and reuses them. A blobless clone keeps every branch and downloads file contents only when they are needed.

### Without Local Repos

This skill still works without any local repos. If the documentation repos are not found on your machine, the skill falls back to web search (redhat.com, access.redhat.com, docs.redhat.com) as the data source. However, local repos provide more precise and comprehensive coverage than web search alone.

## Workflow Overview

The skill runs through 6 phases, with user checkpoints between each phase:

```
Phase 1: Scope Confirmation
  User provides the questions file
       │
       ▼
  Select target product(s): RHOAI / RHAII
       │
       ▼
  Confirm tech scope: Predictive AI / GenAI / Both
       │
       ▼
  Auto-discover local doc repos and pick the release branch
  for the target version (or fall back to web search)
       │
       ▼
  Confirm audience, section types, output config
       │
       ▼
Phase 2: Analysis & Grouping
  Group questions by theme → user confirms grouping
       │
       ▼
Phase 3: Research & Drafting
  Research all groups in parallel → findings saved to disk
       │
       ▼
  Draft group 1 (calibration) → user reviews style/depth
       │
       ▼
  Drafting agents write the remaining groups → main agent reviews
       │
       ▼
Phase 4: Review & Correction
  Reviewer agent checks accuracy, consistency, scope
       │
       ▼
Phase 5: URL Validation
  Test all public URLs → fix broken links
       │
       ▼
Phase 6: Final Output
  Generate the customer-facing version from the internal one
  (scripts/make_customer_version.py)
```

## Multi-Agent Architecture

During Phase 3 (Research & Drafting), the skill fans out research agents for all question groups at once, one per data source, and each agent writes its findings to disk. The main agent drafts the first group for calibration. After the user confirms the style, drafting agents write the remaining groups in parallel, using the calibrated answers as a template, and the main agent reviews each draft.

```
              ┌───────────────────────────────┐
              │          Main Agent           │
              │  (orchestrator & synthesizer) │
              └───────────────┬───────────────┘
                              │
              ┌───────────────┴───────────────┐
              │  Research fan-out (all groups)│
              └───────────────┬───────────────┘
                              │
     ┌─────────┬─────────┬────┴────┬─────────┬─────────┐
     │         │         │         │         │         │
     ▼         ▼         ▼         ▼         ▼         ▼
 ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
 │ RHOAI │ │ RHAII │ │Source │ │Pred AI│ │ GenAI │ │  Web  │
 │ Docs  │ │ Docs  │ │ Code  │ │  Lab  │ │ Labs  │ │Search │
 │ Agent │ │ Agent │ │ Agent │ │ Agent │ │ Agent │ │ Agent │
 └───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘
     │         │         │         │         │         │
     └─────────┴─────────┴────┬────┴─────────┴─────────┘
                              │
                              ▼
                  ┌───────────────────────┐
                  │  Findings saved to    │
                  │  disk (_research/)    │
                  └───────────┬───────────┘
                              │
                              ▼
                  ┌───────────────────────┐
                  │  Group 1 drafted;     │
                  │  user calibrates      │
                  └───────────┬───────────┘
                              │
                              ▼
                  ┌───────────────────────┐
                  │  Drafting agents for  │
                  │  remaining groups;    │
                  │  main agent reviews   │
                  └───────────┬───────────┘
                              │
                              ▼
                  ┌───────────────────────┐
                  │  Save to file         │
                  │  (incremental)        │
                  └───────────────────────┘


Phase 4 adds one more agent:

                  ┌───────────────────────┐
                  │    Reviewer Agent     │
                  │  Checks: accuracy,    │
                  │  consistency, scope,  │
                  │  terminology          │
                  └───────────────────────┘
```

**Notes:**
- Only agents for the user's selected target products are spawned. For example, if only RHAII is selected, no RHOAI or Lab research agents are created.
- The Lab agents (Predictive AI Lab, GenAI Labs) are RHOAI-specific. They are only spawned when RHOAI is a target product, and each one covers the whole question set rather than one group. The GenAI Labs agent covers both GenAI lab repos: `genAI-lab-instructions` and `fed-aura-capital-rhai-workshop`.
- The Source Code agent is only spawned when questions need implementation detail that the docs don't cover. It reads the public downstream source at the release branch for the target version.

## Learn More

For a deeper look at how this skill applies the Agentic Search pattern, see slides 12-14 of [From RAG to Agentic Search](https://sheryl-shiyi.github.io/Sheryl-Slides/from-rag-to-agentic-search/), which walks through the architecture and workflow using this skill as a case study.

## Demo

A walkthrough of answering a 19-question MLOps RFP targeting RHOAI (Predictive AI scope).

### Phase 1: Scope Confirmation

The skill reads the RFP file, summarizes the questions, and walks through scope parameters (product, tech scope, audience, language, output format) via interactive prompts.

![Reading the RFP file and selecting target product](example/phase1-01.png)

![Selecting technology scope](example/phase1-02.png)

The skill auto-discovers local documentation repos, shows their paths and versions, and offers to `git pull` before starting research.

![Auto-discovering local data source repos](example/phase1-03-data-source-discovery.png)

### Phase 2: Analysis & Grouping

Questions are grouped by theme to avoid redundant research. The user confirms the grouping before proceeding.

![19 questions grouped into 7 themes](example/phase2.png)

### Phase 3: Research & Drafting

Parallel research agents fan out across RHOAI docs, Predictive AI lab, and web sources. Group 1 is drafted first as a calibration round — the user reviews the style and depth before the remaining groups are processed.

![Parallel research agents running across data sources](example/phase3-01.png)

![Calibration checkpoint before proceeding with remaining groups](example/phase3-02-checking-before-proceeding.png)

### Phase 4: Review & Correction

A reviewer agent checks all 19 answers for technical accuracy, scope leakage, consistency, and completeness. Corrections are applied automatically.

![Selecting reviewer persona](example/phase4-01.png)

![Reviewer findings: 2 critical, 5 major, 8 minor issues](example/phase4-02.png)

### Phase 5: URL Validation

All URLs in the document are extracted and tested. Broken links are detected and fixed.

![Extracting and testing URLs](example/phase5-01.png)

![Detecting broken links (404s) and finding correct URLs](example/phase5-02.png)

![All 8 URLs validated, 2 broken links fixed](example/phase5-03.png)

### Phase 6: Final Output

The skill generates two output files: an internal version (with local file references and a Note on uncertain points for each answer) and a customer-facing version (clean, with no internal paths or Notes), generated by `scripts/make_customer_version.py`.

![Workflow complete — summary of what was done](example/phase6.png)
