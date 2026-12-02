# RHAI Lookup Skill

A lightweight Claude Code skill for answering individual questions about Red Hat AI products. Quick single-question lookups with full local file references.

## Supported Products

| Product | Full Name | Description |
|---|---|---|
| **RHOAI** | Red Hat OpenShift AI | Full AI/ML platform on OpenShift: workbenches, model serving, pipelines, distributed workloads, model registry, model catalog, AI safety, monitoring |
| **RHEL AI** | Red Hat Enterprise Linux AI | InstructLab-based model customization (synthetic data generation, training, fine-tuning) on bare-metal RHEL |
| **RHAII** | Red Hat AI Inference | Standalone vLLM-based inference server: model deployment, speculative decoding, tool calling, LLM compression, certified containers |

## Prerequisites

For the best results, clone the official Red Hat documentation repos to your local machine. The skill will auto-discover them by directory name.

### Required Local Repos

| Repo Directory Name | Product | Content |
|---|---|---|
| `openshift-ai-documentation` | RHOAI | Product documentation for Red Hat OpenShift AI |
| `rhel-ai` | RHEL AI | Product documentation for Red Hat Enterprise Linux AI |
| `vllm-documentation` | RHAII | Product documentation for Red Hat AI Inference |
| `predictiveAI-lab-instructions` | RHOAI | Hands-on lab for predictive AI / MLOps workflows |
| `genAI-lab-instructions` | RHOAI | Hands-on lab for generative AI workflows |
| `fed-aura-capital-rhai-workshop` | RHOAI | Hands-on workshop for generative AI workflows (inference / MaaS, RAG, agents / MCP / evals, guardrails) |

### Product-to-Repo Mapping

- **RHOAI** questions use: `openshift-ai-documentation`, `predictiveAI-lab-instructions`, `genAI-lab-instructions`, `fed-aura-capital-rhai-workshop`
- **RHEL AI** questions use: `rhel-ai`
- **RHAII** questions use: `vllm-documentation`

### Release Branches

The checked-out branch is often not the published version. For `openshift-ai-documentation`, the published docs for version X.Y live on `stage-X.Y`, while `main` may already hold the next release's early-access content. The skill finds the branch for the version you ask about and reads it through a `git worktree`, so your own checkout is not touched. It cites only content that is actually published on docs.redhat.com.

### Without Local Repos

This skill still works without any local repos, falling back to web search (redhat.com, access.redhat.com, docs.redhat.com). However, local repos provide more precise coverage and enable local file references in answers.

## RHAI Lookup vs RFP Skill

For batch RFP / questionnaire responses, see the [RFP skill](https://github.com/Sheryl-shiyi/my-skills/tree/main/rfp).

| | RHAI Lookup | RFP |
|---|---|---|
| **Use case** | Single question, quick lookup | Batch RFP / questionnaire response |
| **Input** | A question in conversation | An RFP questions file |
| **Output** | Direct answer with local refs | Internal + customer-facing documents |
| **Flow** | Ask → Research → Answer | 6-phase workflow with review |
| **References** | Public URLs + local file paths | Public URLs only (customer-safe) |
| **Session caching** | Remembers repo paths across questions | Per-session setup |
