# RHAI Lookup Skill (RHOAI 3.5 and earlier, RHAII)

Invoke it with `/rhai-lookup-35`. For RHOAI 3.6 and later, use `/rhai-lookup-36plus`: the 3.6+ docs are authored in AEM and are not in the local git repo this skill reads.

A lightweight Claude Code skill for answering individual questions about Red Hat AI products. Quick single-question lookups with full local file references.

## Supported Products

| Product | Full Name | Description |
|---|---|---|
| **RHOAI** | Red Hat OpenShift AI | Full AI/ML platform on OpenShift: workbenches, model serving, pipelines, distributed workloads, model registry, model catalog, AI safety, monitoring |
| **RHAII** | Red Hat AI Inference | Standalone vLLM-based inference server: model deployment, speculative decoding, tool calling, LLM compression, certified containers |

## Prerequisites

For the best results, clone the official Red Hat documentation repos to your local machine. The skill will auto-discover them by directory name.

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

The checked-out branch is often not the published version. For `openshift-ai-documentation`, the published docs for version X.Y live on `stage-X.Y`, while `main` may already hold the next release's early-access content. The skill finds the branch for the version you ask about and reads it through a `git worktree`, so your own checkout is not touched. It cites only content that is actually published on docs.redhat.com.

### Public Source Code (Optional)

For behaviour that the docs don't cover, such as which components mount a CA bundle or which NetworkPolicies the operator creates, the skill can read the public downstream source (`red-hat-data-services` on GitHub, release branches `rhoai-X.Y`). It needs the GitHub CLI (`gh`). It reuses your own clone of a repo if you have one, and otherwise keeps a shallow clone per version in `~/.cache/rhai-src/` that later sessions reuse. It only reads the code.

Tip: clone the repos you need once into a folder of your own, for example `git clone --filter=blob:none https://github.com/red-hat-data-services/<repo>.git`. The skill finds and reuses them. A blobless clone keeps every branch and downloads file contents only when they are needed.

### Without Local Repos

This skill still works without any local repos, falling back to web search (redhat.com, access.redhat.com, docs.redhat.com). However, local repos provide more precise coverage and enable local file references in answers.

## RHAI Lookup vs RHAI RFx Skill

For batch RFP, RFI or questionnaire responses, see the [RHAI RFx skill](https://github.com/Sheryl-shiyi/my-skills/tree/main/rhai-rfx-35).

| | RHAI Lookup | RHAI RFx |
|---|---|---|
| **Use case** | Single question, quick lookup | Batch RFP, RFI or questionnaire response |
| **Input** | A question in conversation | An RFP or RFI questions file |
| **Output** | Direct answer with local refs | Internal + customer-facing documents |
| **Flow** | Ask → Research → Answer | 6-phase workflow with review |
| **References** | Public URLs + local file paths | Public URLs only (customer-safe) |
| **Session caching** | Remembers repo paths across questions | Per-session setup |
