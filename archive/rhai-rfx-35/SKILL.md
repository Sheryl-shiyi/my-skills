---
name: rhai-rfx-35
description: "Answer RFP (Request for Proposal) and RFI (Request for Information) questions using local documentation repos and web research for the Red Hat AI product portfolio: RHOAI (Red Hat OpenShift AI) and RHAII (Red Hat AI Inference). Use this skill whenever the user wants to respond to RFP questions, answer supplier capability questionnaires, prepare POC requirement responses, or create technical response documents for customer-facing proposals. Trigger on any language: English (RFP, RFI, RFx, request for information, proposal response, vendor assessment, due diligence questions), Chinese (技术问卷, 供应商能力评估, 回答RFP, 回答RFI, 信息征询, 提案回复), or others. Also trigger when the user asks to answer a set of product capability questions from a file, or mentions preparing answers for a customer evaluation. IMPORTANT scope: for Red Hat OpenShift AI (RHOAI) 3.5 and earlier, and for RHAII. For RHOAI 3.6 and later use rhai-rfx-36plus instead (the 3.6+ docs are not in the local git repo)."
---

# RFP and RFI Response Workflow

A structured, repeatable workflow for answering RFP and RFI questions about product capabilities. Designed for speed and quality through parallel research, incremental file saves, and built-in review checkpoints.

This workflow was refined through real RFP and RFI experience. Each phase exists to prevent a specific class of mistakes: scope confirmation prevents irrelevant content, incremental saves prevent context loss, and reviewer agents catch technical errors before the customer sees them.

## Phase 1: Scope Confirmation

Before any research or writing, confirm the parameters that shape every subsequent decision. Skipping this phase is the single biggest source of rework.

Use `AskUserQuestion` to gather the items below. Two rules keep this phase short:
- **Don't re-ask what the user already told you.** If the request already names the questions file, the product, the technology scope, the language or the output location, take it as given and restate it in your summary instead of asking again.
- **Batch the questions.** `AskUserQuestion` takes up to four questions per call, so ask the remaining items together (for example audience, language and output layout in one call) rather than one at a time.

The items to cover:

### 1.1 Questions File
Ask the user for the file path containing the RFP or RFI questions. Read it immediately and display a summary (number of questions, themes you notice).

### 1.2 Target Product
Ask the user which Red Hat AI product(s) the questions target. This is the most important scoping decision because it determines which documentation repos and data sources are relevant.

Options (multi-select):
- **RHOAI (Red Hat OpenShift AI)**: The full AI/ML platform on OpenShift, covering workbenches, model serving, pipelines, distributed workloads, model registry, model catalog, AI safety, monitoring, and more.
- **RHAII (Red Hat AI Inference)**: Standalone vLLM-based inference server for model deployment, speculative decoding, tool calling, LLM compression, certified containers, and disconnected install.

The user may select one or both. This selection drives everything downstream: data source inclusion, research agent allocation, and answer scoping.

### 1.3 Technology Scope
Ask the user to confirm the technology scope. This determines which product features are relevant and which must be excluded.

Options: Predictive AI/ML only, Generative AI/LLM only, or both.

Once confirmed, strictly filter all research and answers to this scope throughout the entire workflow. Scope leakage (e.g., mentioning LLM-specific features in a predictive-AI-only RFP or RFI) is the most costly mistake because it requires rewriting, not just editing.

### 1.4 Data Sources
Based on the target product selection from 1.2, discover and configure data sources through a three-tier process:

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

For each repo directory name needed (determined by 1.2), run a global search on the local filesystem using `find` (scoped to the user's home directory to avoid scanning system paths). Search by the exact directory name. Count only repo roots: a folder with the same name inside another repo (for example `kserve/python/kserve`) is not a clone.
```bash
find ~ -maxdepth 6 \( -path "$HOME/Library" -o -name node_modules -o -name .Trash \) -prune -o -type d -name <repo> -exec test -e '{}/.git' \; -print 2>/dev/null
```

If a repo is found:
1. Print the absolute path and ask the user to confirm it is the correct repo (there may be multiple copies; let the user pick).
2. Confirm which product version the customer targets. Ask, or take it from the questions file. If the version is RHOAI 3.6 or later, stop and tell the user to use `/rhai-rfx-36plus` (this skill cannot read the 3.6+ docs).
3. Offer to update the repo first: "Would you like me to run `git fetch` and `git pull` so the branches are current?" If the repo sits in a folder with an update script, such as `pull-all.sh`, offer to run that instead; it can update every repo and worktree in one go. The docs repos are on Red Hat's internal GitLab: if the update fails because GitLab can't be reached, ask the user to connect to the VPN, and don't continue silently with stale content.
4. Pick the branch that holds the **published** docs for that version (see *Release branch* below), and print its version attribute and last commit date.

If multiple matches are found for the same repo name, list all paths and let the user choose which one to use.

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

If a required repo is NOT found locally, ask the user:
- **Provide a path**: "I couldn't find `vllm-documentation` on your machine. Do you have it cloned somewhere? If so, please provide the path."
- **Skip**: "Skip this repo and rely on web search instead."

#### Tier 3: Web-only fallback

For any product whose local repo the user chose to skip, fall back to web search (redhat.com, developers.redhat.com, access.redhat.com, docs.redhat.com) as the sole data source. Inform the user: "Local documentation repos provide more precise and comprehensive information. Web search may miss some details or cover a different product version."

#### Supplementary source: public downstream source code (optional)

The product docs don't cover everything a platform or security team asks about: which components mount a CA bundle, which NetworkPolicies the operator creates, which ports a service listens on, how a limit is counted. For behaviour questions like these, the public downstream source code is the most reliable fallback. Offer it in the data source summary when the questions need implementation detail.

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
  5. List the clones you used (path, branch and commit) in the data source summary.
- **Limits to state in the Note when they matter:**
  - The branch tip can include fixes from later z-streams than the customer runs.
  - `rhods-operator` pins component manifests to specific commits (`get_all_manifests.sh`), so what ships can differ slightly from a component's branch tip.
  - Code shows behaviour, not support. Never present undocumented behaviour, such as a CRD field the docs don't mention, as supported configuration. Call it "not yet documented" in the answer, and record the repo, branch and file path in the Note.
- **Don't cite AI-generated summaries of the code**, such as architecture-summary repositories, as sources.

#### Final confirmation

After all repos are resolved, present a summary table of all confirmed data sources:
- Source name, absolute path (or "web search"), product, version, branch
- Whether to use public source code as a supplementary source
- Let the user confirm or adjust before proceeding.

Web search is always available as a supplementary source in addition to local repos, regardless of product selection.

### 1.5 Audience
Ask who will read the response. This affects technical depth, terminology, and what details to include or omit.

Options: Technical evaluator, procurement, ML engineer, GenAI engineer, data scientist, or custom.

### 1.6 Section Types
After reading the questions file, identify if different sections have different purposes. Common patterns:
- **Capability description sections**: Detailed answers explaining what the product supports, with feature maturity levels
- **POC/implementation requirement sections**: Brief answers referencing capability sections, focused on concrete steps to implement in a POC

Ask the user to confirm the purpose of each section or group of sections.

### 1.7 Output Configuration
Ask the user to confirm:
- Output language (English, Chinese, or other)
- File save location (directory path)
- Internal filename and customer-facing filename. Name internal files `<name>-internal.md`, so the Phase 7 script can derive the customer file `<name>.md`.
- Where the internal versions go. If the output folder is in a shared or public repository, keep the internal versions in a separate folder named `internal/` that is excluded from version control, because they contain local paths and unpublished notes.

## Phase 2: Analysis and Grouping

Read the questions file and organize the work:

1. Group questions by theme (e.g., training, model serving, monitoring, data access, pipelines). Questions that share underlying product features should be in the same group to avoid redundant research.

2. Present the grouping as a table: group name, included question IDs, and the research focus for each group.

3. Wait for user confirmation before proceeding. The user may want to adjust grouping or priority order.

## Phase 3: Research and Drafting

Research findings don't depend on writing style, but drafting does. So run all the research up front, and calibrate only the drafting before scaling it up.

### Step 1: Research all groups in parallel
Spawn the research agents for every group at once, split by data source:
- one product-docs agent per group and product (RHOAI docs, RHAII docs)
- one web agent per group
- one source-code agent per group when the group needs implementation detail (see 1.4)
- one lab agent for the whole question set, because lab repos rarely cover any single group in depth

Give each agent the Research Rules below, the exact question texts, and any hints you already have. Ask each agent to **write its findings to a file** in a working folder that is excluded from version control (for example `_research/<group>-<source>.md`) and to return the same content. Findings on disk survive context compression, and later steps and the reviewer can re-read them.

Running many agents at once costs tokens, so size the fan-out to the question set. A handful of questions doesn't need per-group agents.

### Step 2: Draft the first group (calibration)
Synthesize the first group's findings into draft answers. When synthesizing, clearly attribute capabilities to the correct product (RHOAI vs RHAII) rather than conflating them.

Present the draft to the user for review. The goal is to calibrate:
- Answer length and depth
- Writing tone and style
- Level of technical detail
- Reference/link format
- Any scope adjustments

Wait for explicit confirmation before drafting the remaining groups.

### Step 3: Draft the remaining groups
After calibration, give each remaining group to a drafting agent, and run them in parallel. Each brief includes:
- the calibrated file, as the style template to match
- the Writing Rules and Research Rules
- the decisions the user made during calibration
- the paths to that group's research files
- any judgements you already formed from reading the research summaries

Review every draft yourself before moving on, and spot-check the claims that matter most to the customer.

Research and drafting agents should return focused, fact-based output without unnecessary preamble or repetition. When a question spans multiple products (e.g., "How do you serve models?"), present capabilities from each relevant product and explain how they relate (e.g., RHOAI provides model serving on OpenShift, and RHAII provides standalone inference serving via vLLM).

**Incremental file saves**: After each group's answers are confirmed (or after batch completion), write them to the internal version file immediately. Do not accumulate all answers in conversation context. Long sessions risk context compression, and confirmed content should be persisted to disk.

### Research Rules (include these in every research agent's prompt)

- **Use the release branch** chosen in Phase 1.4, and label anything found only on `main` as pre-release.
- **Cite only published content.** The docs repos contain material that is not on docs.redhat.com. A file counts as published only if all of these hold:
  - It is reachable through the include chain from a book's `master.adoc` (for RHOAI, `self-managed-*/master.adoc`). Files that nothing includes, and topic maps under `maps/`, are not published.
  - Neither the include line nor the text you cite is inside a `////` comment block or commented out with `//`. Release notes often keep older known issues in comment blocks.
  - For release notes, especially Early Access notes, the item still appears on the live docs.redhat.com page. Early Access books are replaced when a newer build ships, so an item that is in the repo can be gone from the published page.

  Unpublished material can help you understand a feature, but don't state it as a product fact or link to it. Record it in the answer's Note instead.
- **Jira IDs**: cite a known issue's Jira ID only if it appears in the published release notes, and link it to its release-notes anchor.

### Writing Rules (apply to all answers)

These rules reflect lessons learned from real RFP and RFI feedback:

- **Scope discipline**: Only include features within the confirmed technology scope. When in doubt, leave it out.
- **Product attribution**: Always be clear about which product provides a capability. Use full product names on first mention (Red Hat OpenShift AI, Red Hat AI Inference) and abbreviations thereafter (RHOAI, RHAII). Do not blend capabilities from different products into a single vague statement.
- **Confident but precise language**: Say "supports" when the documentation confirms it. Do not overstate ("natively integrates" when docs only "list as supported option") or understate ("lists" sounds uncertain).
- **No internal resource mentions**: Information from internal labs, private repos, or non-public tutorials can inform your answers, but never mention them in the text. Phrase the information naturally as product capability.
- **Customer-ready body**: Write the answer body as text the customer can read as is. Put provenance (which doc page or code path a fact comes from), version history (for example "GA since 3.4"), doc-versus-code discrepancies and reviewer guidance in the Note, not in the body. If an internal-only sentence has to stay inline, wrap it in `<!-- internal -->...<!-- /internal -->`. The Phase 7 script removes it from the customer version, and a markdown preview of the internal file still shows the text.
- **Avoid em-dashes**: Use commas, colons, periods, or restructure sentences instead. Em-dashes are a distinctive pattern of AI-generated text.
- **Use "Learn more:" not "References:"** for the link section heading. "References" sounds academic; "Learn more" is more natural in an RFP or RFI context.
- **Learn more completeness**: Every answer must include a comprehensive "Learn more:" section with all relevant references found during research. Include:
  - Local doc file paths (e.g., assembly `.adoc` files from the product docs repo)
  - Local lab file paths from lab repos (lab-instructions and workshop repos), prefixed with `Lab:`
  - Official documentation deep links (link to the specific section or page, not the top-level index)
  - Red Hat blog posts (`redhat.com/en/blog/`), KB articles (`access.redhat.com/articles/`), developer articles (`developers.redhat.com/`), and tutorials when relevant
  - Aim for at least 3 references per answer. Include all relevant sources found by the research agents during Phase 3; do not discard useful references during synthesis.
- **Feature maturity**: When mentioning features, note maturity level (GA, Technology Preview, Developer Preview) where relevant. This sets honest expectations.
- **Note on uncertain points**: End every answer in the internal version with a blockquote that starts with `> **Note (uncertain points, internal only):**`. List everything a reviewer should double-check: behaviour the published docs don't cover, contradictions between doc pages, inferences, workarounds nobody has tested, findings that come only from pre-release content, and version-specific details. Write "None." if there is nothing to flag. The Note is for the user, and it is removed from the customer-facing version.
- **Cross-product coherence**: When multiple products are relevant to a question, explain how they complement each other in the Red Hat AI portfolio rather than listing them as disconnected options. For example: "RHOAI provides the platform for building, deploying and managing models on OpenShift, and RHAII offers standalone high-performance inference serving with vLLM."

## Phase 4: Review and Correction

After all groups are drafted, run a technical review.

### Reviewer Persona Selection
Recommend a reviewer persona based on the confirmed scope and audience:
- Predictive AI scope: ML engineer / data scientist
- GenAI scope: GenAI engineer / LLM specialist
- Both: combined ML + GenAI reviewer
- If the audience is procurement: add a "clarity for non-technical readers" check

Present the recommendation and let the user confirm or adjust.

### Reviewer Agent
Spawn a reviewer agent with the confirmed persona. The reviewer reads the complete answers file and checks:
- **Technical accuracy**: Do claims match what the product actually does?
- **Logical consistency**: Do answers contradict each other? Are cross-references correct?
- **Scope leakage**: Any features from the wrong technology domain?
- **Terminology**: Is domain-specific terminology used correctly?
- **Completeness**: Are there obvious capabilities missing for a given question?
- **Uncertainty flagged**: Is every claim that no published source confirms either reworded or listed in that answer's Note? Is anything stated as fact that comes from unpublished or pre-release content?

Apply corrections based on reviewer findings and user feedback.

## Phase 5: Construct Public URLs from Local Adoc Paths

When "Learn more:" sections reference local adoc files, also construct and include the corresponding public URL. **Never guess URLs — always derive them from the repo structure using these rules.**

### 5.1 RHOAI (openshift-ai-documentation)

**Base URL**: `https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/{vernum}/html/{book_slug}/{section_path}`

**Find the version**: Read `:vernum:` from `_artifacts/document-attributes-global.adoc` on the release branch you chose in Phase 1.4.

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

### 5.2 RHAII (vllm-documentation)

Apply the same pattern. Key differences:
- **RHAII base**: `https://docs.redhat.com/en/documentation/red_hat_ai_inference/{version}/html/{book_slug}/{section_path}`
- Read versions from `_attributes/attributes.adoc` (`:product-version:` or product-specific version attributes).
- Find the book by searching `master.adoc` files in the repo root directories (the directory naming convention may differ from RHOAI).

## Phase 6: URL Validation

After constructing URLs, validate every public URL in the document:

1. Extract all URLs from the answers file
2. Test each URL using `curl -Ls -o /dev/null -w "%{http_code}" --max-time 5` or equivalent
3. Report results: working URLs, broken URLs (with HTTP status), and redirected URLs
4. For broken URLs, try to fix: check if the book slug or section id is wrong, try the current `:vernum:` value, or search docs.redhat.com for the correct page
5. Remove URLs that cannot be fixed
6. Let the user decide how to handle any remaining issues

## Phase 7: Final Output

Generate two versions of the deliverable:

### Internal Version
This is the working file that has been incrementally built throughout the process. It contains:
- Full answers with all references
- Local file paths for the user's verification
- Lab/tutorial references for internal context
- The Note on uncertain points at the end of each answer

### Customer-Facing Version
Generate a clean copy with the script that ships with this skill. Don't edit the customer files by hand; change the internal version and regenerate.

```bash
python3 -I <skill base directory>/scripts/make_customer_version.py [--rewrites rules.json] <path>/*-internal.md
```

The script:
- removes internal-only spans wrapped in `<!-- internal -->...<!-- /internal -->`, on one line or across several lines
- removes every Note block (the `> **Note (uncertain points, internal only):**` line and the blockquote lines that follow it), an optional header blockquote that starts with `> **Internal version.**`, and all `Local:` and `Lab:` lines
- converts markdown links to plain text so they survive copy-paste into enterprise procurement systems: `Title: url (description)` for Learn more items, `text (url)` inline, and plain text for links to anchors in the same file
- writes `<name>.md` next to `<name>-internal.md`, or, when the internal file sits under a folder named `internal/`, to the same path outside it
- checks each output for leftovers (local paths, Notes, markdown links, unbalanced internal markers, em-dashes) and warns about each one

Prefer a customer-ready body and internal markers. Use `--rewrites` only as a fallback, for customer-only wording that markers can't express. The file is a JSON list of `["old text", "new text"]` pairs or `{"regex": "...", "replace": "..."}` objects. The script reports any rule that matched nothing, so stale rules surface when the internal text changes. Keep the rules file next to the internal versions.

Keep the internal version untouched for the user's reference.

Confirm both file paths with the user when done.
