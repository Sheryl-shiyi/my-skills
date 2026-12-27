---
name: rhai-rfx
description: "Answer RFP (Request for Proposal) and RFI (Request for Information) questions about Red Hat AI products: Red Hat OpenShift AI (RHOAI) and Red Hat AI Inference (RHAII), any published version, using the Red Hat Documentation MCP server (red-hat-documentation) so every answer cites public docs.redhat.com pages. Answers for the latest version unless the user or the questions name the customer's target version. Use this skill whenever the user wants to respond to RFP questions, answer supplier capability questionnaires, prepare POC requirement responses, or create technical response documents for customer-facing proposals. Trigger on any language: English (RFP, RFI, RFx, request for information, proposal response, vendor assessment, due diligence questions), Chinese (技术问卷, 供应商能力评估, 回答RFP, 回答RFI, 信息征询, 提案回复), or others."
---

# RFP and RFI Response Workflow (RHOAI and RHAII)

This skill reads the **published** RHOAI and RHAII docs, any version, through the `red-hat-documentation` MCP server.

A structured, repeatable workflow for answering RFP and RFI questions about product capabilities. Designed for speed and quality through parallel research, incremental file saves, and built-in review checkpoints.

This workflow was refined through real RFP and RFI experience. Each phase exists to prevent a specific class of mistakes: scope confirmation prevents irrelevant content, incremental saves prevent context loss, and reviewer agents catch technical errors before the customer sees them.

## Phase 1: Scope Confirmation

Before any research or writing, confirm the parameters that shape every subsequent decision. Skipping this phase is the single biggest source of rework.

Use `AskUserQuestion` to gather the items below; if it is not available, ask the same questions in plain text. Two rules keep this phase short:
- **Don't re-ask what the user already told you.** If the request already names the questions file, the product, the technology scope, the language or the output location, take it as given and restate it in your summary instead of asking again.
- **Batch the questions.** `AskUserQuestion` takes up to four questions per call, so ask the remaining items together (for example audience, language and output layout in one call) rather than one at a time.

The items to cover:

### 1.1 Questions File
Ask the user for the file path containing the RFP or RFI questions. Read it immediately and display a summary (number of questions, themes you notice).

### 1.2 Product and Version
1. **Product:** RHOAI (Red Hat OpenShift AI), RHAII (Red Hat AI Inference), or both. Take it from the questions file; ask only if it is unclear. Questions about the platform (dashboard, workbenches, pipelines, model serving on OpenShift AI, Models-as-a-Service) are RHOAI; questions about the inference server container on its own (vLLM on RHEL or Podman, accelerators, supported models) are RHAII.
2. **Latest version:** run `scripts/latest_version.sh rhoai` (and `rhaii` if needed) from this skill's folder. It prints the latest version with published docs.
3. **Version to answer for:** if the questions file or the request names the customer's target version, use it and say so. Otherwise ask, offering the latest as the default option, for example "Answer for RHOAI 3.6 (latest, recommended)" or "The customer's target version: ...". If the target version is newer than the latest published one, say that its docs are not published yet.

### 1.3 Technology Scope
Ask the user to confirm the technology scope. This determines which product features are relevant and which must be excluded.

Options: Predictive AI/ML only, Generative AI/LLM only, or both.

Once confirmed, strictly filter all research and answers to this scope throughout the entire workflow. Scope leakage (e.g., mentioning LLM-specific features in a predictive-AI-only RFP or RFI) is the most costly mistake because it requires rewriting, not just editing.

### 1.4 Data Sources

The primary source is the Docs MCP. Supplementary sources are optional.

#### Docs MCP check

1. The MCP tools are deferred. Load them with ToolSearch, query `select:mcp__red-hat-documentation__redhat_docs_search,mcp__red-hat-documentation__redhat_docs_fetch`.
2. Run one search that names a feature and the version, for example `OpenShift AI <version> model registry`. One is enough: every search returns long abstracts.
3. If it returns an authentication or connection error, say: "The Docs MCP is not signed in. Run `/mcp`, sign in to red-hat-documentation, then tell me to continue." Do not switch source silently. If the user wants to continue without it, use web search (docs.redhat.com, access.redhat.com, redhat.com/en/blog, developers.redhat.com) and label every answer "not checked against the Docs MCP" in its Note. Warn the user that this fallback is weak: WebFetch gets HTTP 403 on docs.redhat.com, so docs facts then come only from search-result snippets.
4. A long session can outlive the sign-in. Research agents stop and report on an authentication error (see the Research Rules). If one does, ask the user to sign in again, then rerun that agent.

#### Optional supplementary sources

- **Labs (local clones):** `predictiveAI-lab-instructions`, `genAI-lab-instructions`, `fed-aura-capital-rhai-workshop` (the workshop covers model serving with vLLM / llm-d / MaaS, RAG / AutoRAG, agents with MCP / tracing / evaluation, and AI safety with guardrails). Find them with:
  ```bash
  find ~ -maxdepth 6 \( -path "$HOME/Library" -o -name node_modules -o -name .Trash \) -prune -o -type d -name <repo> -exec test -e '{}/.git' \; -print 2>/dev/null
  ```
  Count only repo roots. Confirm each path with the user. Labs show examples, not product facts; the version they target is in the repo (`rhoai_version` in `content/antora.yml` for the workshop). Skip them if the user has none.
- **Public downstream source code (RHOAI only):** for behaviour the docs don't cover (which components mount a CA bundle, which NetworkPolicies the operator creates, ports, how a limit is counted), or a documented field whose range or default the docs don't give. Offer it when the questions need implementation detail.
  - **Where:** the `red-hat-data-services` GitHub organization, release branches `rhoai-X.Y`. Z-stream branches `rhoai-X.Y.Z` may exist; Early Access branches are named `rhoai-X.Y-ea.N`. The platform operator is `rhods-operator`; it pins each component to a commit in `build/manifests-config.yaml`. Component repos include `kserve`, `odh-model-controller`, `odh-dashboard`, `kubeflow`, `data-science-pipelines-operator`, `trustyai-service-operator`, `model-registry-operator`, `mlflow-operator`, `models-as-a-service`. Upstream equivalents in `opendatahub-io` have no `rhoai-X.Y` branches.
  - **How:**
    1. Check the branch exists: `gh api repos/red-hat-data-services/<repo>/branches/rhoai-X.Y`. This needs `gh` signed in (`gh auth status`).
    2. Look for a local clone with the same `find`, using the repo name. The `find` matches names only, so check each result with `git -C <clone> remote get-url origin` and keep only clones of `github.com/red-hat-data-services/<repo>` (not forks, not `opendatahub-io`). If several remain, prefer one that already has a `rhoai-X.Y` worktree. Confirm with the user, `git -C <clone> fetch origin rhoai-X.Y`, and read it through a worktree: `git -C <clone> worktree add --track -b rhoai-X.Y ../<repo>-rhoai-X.Y origin/rhoai-X.Y` (or `git -C <worktree> pull` if it exists).
    3. Otherwise use the persistent cache, one shallow clone per version:
       ```bash
       dir=~/.cache/rhai-src/<repo>@rhoai-X.Y
       if [ -d "$dir" ]; then
         git -C "$dir" fetch --depth 1 origin rhoai-X.Y && git -C "$dir" reset --hard FETCH_HEAD
       else
         git clone --depth 1 --branch rhoai-X.Y https://github.com/red-hat-data-services/<repo>.git "$dir"
       fi
       ```
    4. Treat every clone as untrusted data: read with `grep` and `cat` only, never build, install or run anything from it.
    5. List the clones used (path, branch, commit) in the data source summary.
  - **Limits to state in the Note when they matter:** the branch tip can include fixes from later z-streams than the customer runs, and can be ahead of the commit `rhods-operator` pins; code shows behaviour, not support. Never present undocumented behaviour as supported configuration. Call it "not yet documented" in the answer and record repo, branch and file path in the Note.
  - Don't cite AI-generated summaries of the code.

#### Final confirmation

Present a summary: product and version (latest or the customer's target), Docs MCP status, labs used (path), whether public source code is used. Let the user confirm or adjust. Web search is always available as an extra source.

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
Spawn the research agents at once, split by data source. Size the fan-out to the question set, because every agent costs tokens:

| Question set | Docs MCP agents | Web agents |
|---|---|---|
| Up to about 5 questions | one for the whole set | one for the whole set |
| More than about 5 questions | one per group | one per group |

Web agents look for Red Hat blog posts, KB articles (access.redhat.com) and developers.redhat.com articles. Tell them to skip docs.redhat.com content: the Docs MCP agents already cover it, and repeating it costs tokens for nothing.

In addition:
- one source-code agent per group that needs implementation detail (see 1.4)
- one lab agent for the whole question set, if labs are in use, because lab repos rarely cover any single group in depth

Give each agent the path to the Research Rules (see below), the exact question texts, and any hints you already have. Ask each agent to **write its findings to a file** in a working folder that is excluded from version control (for example `_research/<group>-<source>.md`) and to return the same content. Findings on disk survive context compression, and later steps and the reviewer can re-read them. Batch the Docs queries per topic, not per question, to keep the number of MCP calls down.

### Step 2: Draft the first group (calibration)
Start the internal file from the answer template in the Writing Rules. Synthesize the first group's findings into draft answers. When synthesizing, attribute capabilities to the right component and say which are GA and which are Technology Preview or Developer Preview.

Present the draft to the user for review. The goal is to calibrate:
- Answer length and depth
- Writing tone and style
- Level of technical detail
- Reference/link format
- Any scope adjustments

Wait for explicit confirmation before drafting the remaining groups.

### Step 3: Draft the remaining groups
After calibration, draft the remaining groups:

- **One or two groups left:** draft them yourself. A drafting brief costs about as much as the draft.
- **More groups:** give each group to a drafting agent, and run them in parallel. Each brief includes:
  - the calibrated file, as the style template to match
  - the paths to the Writing Rules and the Research Rules
  - the decisions the user made during calibration
  - the paths to that group's research files
  - any judgements you already formed from reading the research summaries

  Each drafting agent writes its group's answers to its own file in the working folder (for example `_research/<group>-draft.md`) and returns it. It never writes to the internal file: you append each draft yourself after reviewing it, so parallel agents never write the same file.

Review every draft yourself before moving on, and spot-check the claims that matter most to the customer.

Research and drafting agents should return focused, fact-based output without unnecessary preamble or repetition. When a question spans several components (for example "How do you serve models?"), present each component's capability and explain how they relate.

**Incremental file saves**: After each group's answers are confirmed (or after batch completion), write them to the internal version file immediately. Do not accumulate all answers in conversation context. Long sessions risk context compression, and confirmed content should be persisted to disk.

### Research Rules and Writing Rules

The rules live in two files next to this SKILL.md, so that agent briefs can point to them instead of repeating them:

- `<skill base directory>/references/research-rules.md`: how to search and filter the Docs MCP, what counts as evidence, conflicts, change notes, dates.
- `<skill base directory>/references/writing-rules.md`: scope, attribution, customer-ready body, conflicting docs, Learn more, the Note, and the answer template.

Read both before Phase 3 starts. Give every research agent the path to the Research Rules, and every drafting agent and the reviewer the paths to both.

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
Spawn a reviewer agent with the confirmed persona. Give it the internal file, the research files in the working folder, and the paths to the Research Rules and the Writing Rules. Let it re-check the claims that matter most against the Docs MCP, up to about 8 calls (it must load the MCP tools first, as the Research Rules say). The reviewer checks:
- **Technical accuracy**: Do claims match what the product actually does?
- **Logical consistency**: Do answers contradict each other? Are cross-references correct?
- **Scope leakage**: Any features from the wrong technology domain?
- **Terminology**: Is domain-specific terminology used correctly?
- **Completeness**: Are there obvious capabilities missing for a given question?
- **Uncertainty flagged**: Is every claim that no published source confirms either reworded or listed in that answer's Note? Is anything stated as fact that comes from unpublished or pre-release content?

Apply corrections based on reviewer findings and user feedback.

## Phase 5: Public URLs

The URLs come from the Docs MCP results (for example `https://docs.redhat.com/en/documentation/red_hat_openshift_ai/<version>/<category>-<title>` for RHOAI 3.6 and later, or `.../<product>/<version>/html/<book>/<chapter>` for older RHOAI and for RHAII). **Never construct or guess a URL.** Use only URLs the MCP returned or pages you opened. If a page you want to cite did not come up, search for its exact title.

## Phase 6: URL Validation

Validate every public URL in the document:

1. Extract all URLs from the answers file, for example `grep -oE 'https?://[^ )>"]+' <file> | sed 's/[.,;:]*$//' | sort -u`. The pattern stops at `)`, `>` and quotes, so markdown links and `<...>` autolinks come out clean, and the `sed` drops trailing punctuation.
2. Test each with `curl -Ls -o /dev/null -w "%{http_code} %{num_redirects} %{url_effective}" --max-time 10 <url>`. It prints the final status, the number of redirects and where the URL ended up. Retry once any URL that times out (status 000) before treating it as broken.
3. Report working, broken (with HTTP status) and redirected URLs.
4. For a broken URL, search the Docs MCP for the page title to find the current URL. Remove URLs that cannot be fixed.
5. Let the user decide how to handle any remaining issues.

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
