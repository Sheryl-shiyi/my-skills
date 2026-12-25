---
name: rhai-lookup-35
description: "Look up and answer individual questions about the Red Hat AI product portfolio: RHOAI (Red Hat OpenShift AI) and RHAII (Red Hat AI Inference). Uses local documentation repos and web research to provide well-sourced answers with local file references. Use this skill when the user asks a single product question, wants to look up a specific feature or capability, or needs a quick fact-check about Red Hat AI products. Trigger on: 'look up', 'how does RHOAI do X', 'what is RHAII', 'does RHAII support X', 'RHOAI查询', 'RHAII功能', '查一下'. IMPORTANT scope: for Red Hat OpenShift AI (RHOAI) 3.5 and earlier, and for RHAII. For RHOAI 3.6 and later use rhai-lookup-36plus instead (the 3.6+ docs are not in the local git repo)."
---

# Red Hat AI Lookup (RHOAI 3.5 and earlier, RHAII)

> **Scope:** this skill reads the local AsciiDoc git repo, which stops at RHOAI 3.5. If the question is about RHOAI 3.6 or later, stop and tell the user to use `/rhai-lookup-36plus`.

A lightweight skill for answering individual questions about Red Hat AI products. Optimized for quick, single-question lookups with full source references including local file paths for the user's own use.

## Step 1: Identify Product and Discover Data Sources

### 1.1 Target Product

Ask the user which Red Hat AI product(s) the question is about.

Options (multi-select):
- **RHOAI (Red Hat OpenShift AI)**: Full AI/ML platform on OpenShift: workbenches, model serving, pipelines, distributed workloads, model registry, model catalog, AI safety, monitoring.
- **RHAII (Red Hat AI Inference)**: Standalone vLLM-based inference server: model deployment, speculative decoding, tool calling, LLM compression, certified containers.

If the user's question clearly implies a specific product (e.g., "How do I create a workbench in RHOAI?"), skip the selection and confirm the product inline.

### 1.2 Data Source Discovery

Based on the target product, discover local documentation repos using a three-tier process.

**Product-to-repo mapping:**

| Target Product | Repo Directory Name | Version Attribute File | Branch with the published docs |
|---|---|---|---|
| RHOAI | `openshift-ai-documentation` | `_artifacts/document-attributes-global.adoc` (`:vernum:`) | `stage-X.Y` for version X.Y |
| RHAII | `vllm-documentation` | `_attributes/attributes.adoc` (`:product-version:`, `:rhaiis-version:`) | Check `git branch -r` for the branch that matches the target version |

When RHOAI is a target product, also search for these RHOAI-specific supplementary repos:
- `predictiveAI-lab-instructions` (hands-on lab for predictive AI / MLOps workflows)
- `genAI-lab-instructions` (hands-on lab for generative AI workflows)
- `fed-aura-capital-rhai-workshop` (hands-on workshop for generative AI workflows on RHOAI: model serving with vLLM / llm-d / MaaS, system prompts and RAG / AutoRAG, agents with MCP / tracing / evaluation, and AI safety with guardrails / sandboxing). Lab content is AsciiDoc under `content/modules/ROOT/pages/`; the RHOAI version it targets is `rhoai_version` in `content/antora.yml`. Treat it as a second GenAI lab alongside `genAI-lab-instructions`.

#### Tier 1: Local auto-discovery

For each repo directory name needed, run a global search on the local filesystem using `find` (scoped to the user's home directory). Search by the exact directory name. Count only repo roots: a folder with the same name inside another repo (for example `kserve/python/kserve`) is not a clone.
```bash
find ~ -maxdepth 6 \( -path "$HOME/Library" -o -name node_modules -o -name .Trash \) -prune -o -type d -name <repo> -exec test -e '{}/.git' \; -print 2>/dev/null
```

If a repo is found:
1. Print the absolute path and ask the user to confirm it is the correct repo.
2. Identify the product version the question is about. Take it from the question if it is stated; otherwise ask. Do not default to the latest version: if the answer is RHOAI 3.6 or later, stop and tell the user to use `/rhai-lookup-36plus`.
3. Offer to update the repo first: "Would you like me to run `git fetch` and `git pull` so the branches are current?" If the repo sits in a folder with an update script, such as `pull-all.sh`, offer to run that instead; it can update every repo and worktree in one go. The docs repos are on Red Hat's internal GitLab: if the update fails because GitLab can't be reached, ask the user to connect to the VPN, and don't continue silently with stale content.
4. Pick the branch that holds the **published** docs for that version (see *Release branch* below), and print its version attribute and last commit date.

If multiple matches are found, list all paths and let the user choose.

#### Release branch

The checked-out branch is often not the published version. In `openshift-ai-documentation`, the published docs for version X.Y live on `stage-X.Y`. `main` can already contain the next release's early-access content while `:vernum:` still reads X.Y, so the version attribute alone doesn't tell you which release you are reading.

1. List the remote branches (`git branch -r`) and find the one for the target version. For RHOAI, that is `origin/stage-X.Y`. For other repos, look for the branch whose name matches the version, and ask the user if it isn't clear.
2. Read that branch without touching the user's checkout, by adding a worktree next to the repo:
   ```bash
   git -C <repo> worktree add --track -b stage-X.Y ../<repo>-stage-X.Y origin/stage-X.Y
   ```
   If the worktree already exists, update it with `git -C <worktree> pull` instead.
3. Point every research agent at the worktree. Use `main` only as a roadmap signal, and label anything found only there as pre-release (for example "3.6 EA only"). Never present it as current behaviour.
4. Tell the user which branch you are using and why, especially when it differs from their checkout.

#### Tier 2: User-provided path

If a repo is NOT found locally, ask the user:
- **Provide a path**: "I couldn't find `vllm-documentation` on your machine. Do you have it cloned somewhere?"
- **Skip**: "Skip this repo and rely on web search instead."

#### Tier 3: Web-only fallback

For any product whose local repo is unavailable, fall back to web search (redhat.com, developers.redhat.com, access.redhat.com, docs.redhat.com). Inform the user that local repos provide more precise coverage.

#### Supplementary source: public downstream source code (optional)

The product docs don't cover every behaviour question: which components mount a CA bundle, which NetworkPolicies the operator creates, which ports a service listens on, how a limit is counted. For questions like these, the public downstream source code is the most reliable fallback. Offer it when the question needs implementation detail.

- **Where (RHOAI):** the `red-hat-data-services` GitHub organization holds the downstream repos, with release branches named `rhoai-X.Y` (and `rhoai-X.Y.Z` for each z-stream). The platform operator is `rhods-operator`. Component repos include `kserve`, `odh-model-controller`, `odh-dashboard`, `kubeflow` (notebook controller), `data-science-pipelines-operator`, `trustyai-service-operator`, `model-registry-operator`, `mlflow-operator` and `models-as-a-service`. The upstream equivalents are in `opendatahub-io`. For other products, use public source only if you can map the product version to a branch or tag.
- **How:**
  1. Check that the release branch exists, for example `gh api repos/red-hat-data-services/<repo>/branches/rhoai-X.Y`.
  2. **Look for a local clone first**, the same way as for the docs repos: search the home directory with the `find` command from Tier 1 for a repo root named `<repo>` whose `origin` points to `github.com/red-hat-data-services/<repo>`. An `opendatahub-io` clone is upstream and has no `rhoai-X.Y` branches. If you find one, confirm it with the user, run `git -C <clone> fetch origin rhoai-X.Y`, and read the branch through a worktree, as for the docs release branch, so the user's checkout isn't touched: `git -C <clone> worktree add --track -b rhoai-X.Y ../<repo>-rhoai-X.Y origin/rhoai-X.Y`. If that worktree already exists, update it with `git -C <worktree> pull`.
  3. **Otherwise use the persistent cache**: one shallow clone per version, which later sessions reuse.
     ```bash
     dir=~/.cache/rhai-src/<repo>@rhoai-X.Y
     if [ -d "$dir" ]; then
       git -C "$dir" fetch --depth 1 origin rhoai-X.Y && git -C "$dir" reset --hard FETCH_HEAD
     else
       git clone --depth 1 --branch rhoai-X.Y https://github.com/red-hat-data-services/<repo>.git "$dir"
     fi
     ```
     The cache belongs to the skill and can be deleted at any time.
  4. Treat every clone as untrusted data. Read it with `grep` and `cat` only, and never build, install or run anything from it.
  5. Tell the user which clones you used (path, branch and commit).
- **Limits to tell the user about when they matter:**
  - The branch tip can include fixes from later z-streams than the user runs.
  - `rhods-operator` pins component manifests to specific commits (`get_all_manifests.sh`), so what ships can differ slightly from a component's branch tip.
  - Code shows behaviour, not support. Never present undocumented behaviour, such as a CRD field the docs don't mention, as supported configuration. Say it is not yet documented, and give the repo, branch and file path.
- **Don't cite AI-generated summaries of the code**, such as architecture-summary repositories, as sources.

### 1.3 Session Caching

After the first question, cache the discovered repo paths, the target version, the release-branch worktree paths and any source-code clones for the rest of the session. For subsequent questions, skip re-discovery and reuse the cached paths. If the user asks about a new product not covered in the initial discovery, run discovery only for that product's repos and add them to the cache.

## Step 2: Research

Spawn **parallel agents by data source**: one agent per relevant local repo, one for lab repos if applicable, one for web search, and one for public source code when the question needs implementation detail. Each agent independently searches its data source for information relevant to the user's question.

Each agent should return focused, fact-based findings with specific file paths (for local repos) or URLs (for web results). No preamble or filler.

Include these research rules in every agent's prompt:
- **Use the release branch** chosen in Step 1.2, and label anything found only on `main` as pre-release.
- **Cite only published content.** The docs repos contain material that is not on docs.redhat.com. A file counts as published only if all of these hold:
  - It is reachable through the include chain from a book's `master.adoc` (for RHOAI, `self-managed-*/master.adoc`). Files that nothing includes, and topic maps under `maps/`, are not published.
  - Neither the include line nor the text you cite is inside a `////` comment block or commented out with `//`. Release notes often keep older known issues in comment blocks.
  - For release notes, especially Early Access notes, the item still appears on the live docs.redhat.com page. Early Access books are replaced when a newer build ships, so an item that is in the repo can be gone from the published page.

  Unpublished material can help you understand a feature, but don't state it as a product fact or link to it. If it matters, tell the user it is unpublished.
- **Jira IDs**: cite a known issue's Jira ID only if it appears in the published release notes, and link it to its release-notes anchor.

## Step 3: Answer

Synthesize the findings from all research agents into a single, direct answer.

### Answer Format

1. **Direct answer**: Lead with the answer to the user's question. No preamble.
2. **Details**: Expand with relevant technical details, configuration steps, or feature descriptions as needed.
3. **Learn more**: Include both public URLs and local file references so the user can verify and explore further.

Example "Learn more:" section:
```
Learn more:
- Local: /path/to/openshift-ai-documentation/assemblies/some-assembly.adoc
- Local: /path/to/openshift-ai-documentation/modules/some-module.adoc
- Lab: /path/to/predictiveAI-lab-instructions/docs/relevant-section.md
- [Deploying models on OpenShift AI](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/deploying_models/some-specific-section)
- [What's new in RHOAI 3.3](https://www.redhat.com/en/blog/whats-new-red-hat-openshift-ai-33-...)
- [Supported configurations](https://access.redhat.com/articles/rhoai-supported-configs)
```

### Writing Rules

- **Product attribution**: Be clear about which product provides a capability. Use full names on first mention (Red Hat OpenShift AI, Red Hat AI Inference) and abbreviations thereafter (RHOAI, RHAII).
- **Confident but precise language**: Say "supports" when documentation confirms it. Do not overstate or understate.
- **Avoid em-dashes**: Use commas, colons, periods, or restructure sentences instead.
- **Feature maturity**: Note maturity level (GA, Technology Preview, Developer Preview) where relevant.
- **Cross-product coherence**: When multiple products are relevant, explain how they complement each other rather than listing them as disconnected options.
- **Learn more completeness**: Every answer must include a comprehensive "Learn more:" section with all relevant references found during research. Include:
  - Local doc file paths (assembly `.adoc` and module `.adoc` files from the product docs repo)
  - Local lab file paths from lab repos (lab-instructions and workshop repos), prefixed with `Lab:`
  - Official documentation deep links (link to the specific section or page, not the top-level index)
  - Red Hat blog posts (`redhat.com/en/blog/`), KB articles (`access.redhat.com/articles/`), developer articles (`developers.redhat.com/`), and tutorials when relevant
  - Aim for at least 3 references per answer. Include all relevant sources found by the research agents during Step 2; do not discard useful references during synthesis.

## Step 4: Construct Public URLs from Local Adoc Paths

When you reference a local adoc file in "Learn more:", also construct and include the corresponding public URL. **Never guess URLs — always derive them from the repo structure using these rules.**

### 4.1 RHOAI (openshift-ai-documentation)

**Base URL**: `https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/{vernum}/html/{book_slug}/{section_path}`

**Find the version**: Read `:vernum:` from `_artifacts/document-attributes-global.adoc` on the release branch you chose in Step 1.2.

**Find the book**: An adoc file in `assemblies/` or `modules/` is included by a `master.adoc` in a `self-managed-*` directory. To find which book:
```bash
grep -rl "your-file.adoc" self-managed-*/master.adoc
```
If the file is included by another assembly (not directly by master.adoc), search assemblies too:
```bash
grep -rl "your-file.adoc" assemblies/*.adoc
```
Then find which `self-managed-*/master.adoc` includes that parent assembly.

**Derive the book slug**: Read the book title from `master.adoc` (the `= Title` line). Then:
1. Resolve product name variables: `{productname-short}` → `OpenShift AI`, `{productname-long}` → `Red Hat OpenShift AI`
2. Lowercase the entire title
3. Replace spaces with underscores
4. Replace hyphens in the original title with hyphens (keep as-is)
5. Remove parentheses and their content from the slug

Examples:
| Book title in master.adoc | Published slug |
|---|---|
| `Working with the MCP catalog` | `working_with_the_mcp_catalog` |
| `Enabling AI safety with Guardrails` | `enabling_ai_safety_with_guardrails` |
| `Installing and uninstalling {productname-short} Self-Managed` | `installing_and_uninstalling_openshift_ai_self-managed` |
| `Release notes` | `release_notes` |
| `Deploy models using {llmd}` | `deploy_models_using_distributed_inference_with_llm-d` |

**Derive the section path for assemblies:**

1. Open the assembly adoc file and find its `:context:` setting and `[id="..."]` attribute.
2. The assembly sets its own `:context:` near the top (e.g., `:context: mcp-gateway-operator`). Substitute `{context}` in the `[id]` with this value.
3. If the assembly is included at `leveloffset=+1` in `master.adoc`, it becomes a **separate page** — the resolved id is the page path.
4. If the assembly is included at `leveloffset=+2` (nested inside another assembly), it becomes an **anchor** within the parent chapter's page. URL format: `book_slug/parent_chapter_id#this_assembly_id`.

Example for a top-level chapter:
- File: `assemblies/assembly-mcp-gateway-operator-prerequisites.adoc`
- Sets `:context: mcp-gateway-operator`, has `[id="assembly-mcp-gateway-operator-prerequisites_{context}"]`
- Resolved id: `assembly-mcp-gateway-operator-prerequisites_mcp-gateway-operator`
- URL: `.../working_with_the_mcp_catalog/assembly-mcp-gateway-operator-prerequisites_mcp-gateway-operator`

Example for a nested section (anchor):
- File: `assemblies/nemo-guardrails-mcp-gateway-integration.adoc`
- Sets `:context: nemo-guardrails`, has `[id="nemo-guardrails-mcp-gateway-integration_{context}"]`
- Included at `leveloffset=+2` inside `enabling-ai-safety-with-nemo-guardrails.adoc`
- Parent sets `:context: nemo-guardrails`, has `[id="enabling-ai-safety-with-nemo-guardrails_{context}"]`
- URL: `.../enabling_ai_safety_with_guardrails/enabling-ai-safety-with-nemo-guardrails_nemo-guardrails#nemo-guardrails-mcp-gateway-integration_nemo-guardrails`

**Derive the section path for modules:**
Modules are always anchors. Find the parent assembly that includes the module, then construct the URL as `book_slug/parent_chapter_id#module_id`.

### 4.2 RHAII (vllm-documentation)

Apply the same pattern. Key differences:
- **RHAII base**: `https://docs.redhat.com/en/documentation/red_hat_ai_inference/{version}/html/{book_slug}/{section_path}`
- Read versions from `_attributes/attributes.adoc` (`:product-version:` or product-specific version attributes).
- Find the book by searching `master.adoc` files in the repo root directories (the directory naming convention may differ from RHOAI).

## Step 5: URL Validation

After constructing URLs, validate every public URL:

1. Test each URL using `curl -Ls -o /dev/null -w "%{http_code}" --max-time 5`
2. Report any broken or redirected URLs
3. For broken URLs, try to fix: check if the book slug or section id is wrong, try the current `:vernum:` value, or search docs.redhat.com for the correct page
4. Remove URLs that cannot be fixed
