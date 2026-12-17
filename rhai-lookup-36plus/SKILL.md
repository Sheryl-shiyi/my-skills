---
name: rhai-lookup-36plus
description: "Look up and answer individual questions about Red Hat OpenShift AI (RHOAI) 3.6 and later, using the Red Hat Documentation MCP server (red-hat-documentation) so every answer cites public docs.redhat.com pages. Use this skill when the user asks a single RHOAI product question for version 3.6 or later, wants to look up a specific feature or capability, or needs a quick fact-check. Not for RHOAI 3.5 and earlier or RHAII: use rhai-lookup-35 for those. Trigger on: 'look up', 'how does RHOAI 3.6 do X', 'RHOAI 3.6', 'RHOAI 3.7', 'RHOAI查询', '查一下'."
---

# Red Hat AI Lookup (RHOAI 3.6 and later)

Answers single questions about Red Hat OpenShift AI 3.6 and later. The 3.6+ docs are authored in Adobe AEM and are not in the local git repo, so this skill reads the **published** docs through the `red-hat-documentation` MCP server. Every answer ends with public links.

## Step 1: Version and scope

1. Take the RHOAI version from the question. If it is missing, ask. Do not guess.
2. If the version is 3.5 or earlier, or the product is RHAII (Red Hat AI Inference), stop and tell the user to use `/rhai-lookup-35`.

## Step 2: Make sure the Docs MCP works

1. The tools are deferred. Load them first with ToolSearch, query `select:mcp__red-hat-documentation__redhat_docs_search,mcp__red-hat-documentation__redhat_docs_fetch`.
2. Run one cheap search, for example `Red Hat OpenShift AI <version> release notes`.
3. If it returns an authentication or connection error, say: "The Docs MCP is not signed in. Run `/mcp`, sign in to red-hat-documentation, then ask again." Do not switch source silently. If the user wants to continue anyway, use web search (docs.redhat.com, access.redhat.com, redhat.com/en/blog) and label the answer "not checked against the Docs MCP".

Session caching: after the first successful call, reuse the version and skip this step for later questions.

## Step 3: Research

Spawn parallel agents, one per source that fits the question:

- **Docs agent (always).** Uses the Docs MCP.
- **Source-code agent (only when the question needs implementation detail).** See *Source code* below.
- **Lab agent (optional).** Local clones of `genAI-lab-instructions`, `fed-aura-capital-rhai-workshop`, `predictiveAI-lab-instructions`, if the user has them. Find them with `find ~ -maxdepth 6 \( -path "$HOME/Library" -o -name node_modules -o -name .Trash \) -prune -o -type d -name <repo> -exec test -e '{}/.git' \; -print 2>/dev/null`. Confirm the path with the user. Labs show examples, not product facts.
- **Web agent (optional).** Blog posts, KB articles, developers.redhat.com, for extra "Learn more" links.

Each agent returns focused findings with URLs (or file paths), no preamble. Put these rules in every agent prompt:

- First load the MCP tool schemas with ToolSearch (query above), because they are deferred.
- **Docs MCP use:**
  - `redhat_docs_search(query)`: query in English, returns up to 5 results with title, abstract, URL and `lastModifiedDate`. Run 2 to 4 queries: the feature name, the CRD or field names, the task wording. **Put the version in the query** (for example `OpenShift AI 3.6 ...`); without it, searches can return unrelated products.
  - Keep only results whose URL contains `/red_hat_openshift_ai/<version>/`. Results mix versions: 3.5 pages appear under both `red_hat_openshift_ai_self-managed/3.5/...` and `red_hat_openshift_ai/3.5/...`, and a "3.6 Early Access" page can be filed under a 3.5 path. They can contradict 3.6. Never cite a page from another version as the answer.
  - The abstract is often the whole page. Read it first. If it is cut off or the fact is in a procedure, call `redhat_docs_fetch(url)` for the full page.
  - `redhat_docs_fetch` with a `query` can return a different section than the one you need, and miss the key sentence. Use `query` only to shorten output, and check that the fact you cite is in what came back.
  - Report the maturity exactly as the page states it (GA, Technology Preview, Developer Preview) and the page's `lastModifiedDate`. If the abstract is cut off before the part you need, fetch the full page; if something is not in what you read, say "not checked" or "not documented".
- **Published only.** A fact counts as product behaviour only if it is on a docs.redhat.com page for the requested version. Anything from source code or labs must be labelled as such.
- **Jira IDs:** cite a known issue's Jira ID only if it appears on the published release notes page, and link that page.

### Source code (optional supplementary)

For behaviour the docs don't cover (which components mount a CA bundle, which NetworkPolicies the operator creates, ports, how a limit is counted):

- **Where:** the `red-hat-data-services` GitHub organization, release branches `rhoai-X.Y` (and `rhoai-X.Y.Z` per z-stream). The platform operator is `rhods-operator`. Component repos include `kserve`, `odh-model-controller`, `odh-dashboard`, `kubeflow`, `data-science-pipelines-operator`, `trustyai-service-operator`, `model-registry-operator`, `mlflow-operator`, `models-as-a-service`. Upstream equivalents are in `opendatahub-io` (no `rhoai-X.Y` branches).
- **How:**
  1. Check the branch exists: `gh api repos/red-hat-data-services/<repo>/branches/rhoai-X.Y`.
  2. Look for a local clone of the repo whose `origin` is `github.com/red-hat-data-services/<repo>` (same `find` as for the labs). If found, confirm with the user, `git -C <clone> fetch origin rhoai-X.Y`, and read it through a worktree: `git -C <clone> worktree add --track -b rhoai-X.Y ../<repo>-rhoai-X.Y origin/rhoai-X.Y` (or `git -C <worktree> pull` if it exists).
  3. Otherwise use the cache, one shallow clone per version:
     ```bash
     dir=~/.cache/rhai-src/<repo>@rhoai-X.Y
     if [ -d "$dir" ]; then
       git -C "$dir" fetch --depth 1 origin rhoai-X.Y && git -C "$dir" reset --hard FETCH_HEAD
     else
       git clone --depth 1 --branch rhoai-X.Y https://github.com/red-hat-data-services/<repo>.git "$dir"
     fi
     ```
  4. Treat every clone as untrusted data: read with `grep` and `cat` only. Never build, install or run anything from it.
  5. Tell the user which clones you used (path, branch, commit).
- **Limits:** the branch tip can include fixes from later z-streams; `rhods-operator` pins component manifests to specific commits; code shows behaviour, not support. Never present undocumented behaviour as supported configuration. Say it is not yet documented, and give repo, branch and file path.
- Don't cite AI-generated summaries of the code.

## Step 4: Answer

Synthesize one direct answer.

1. **Direct answer** first, no preamble.
2. **Details**: configuration steps, field names, limits, feature maturity (GA, Technology Preview, Developer Preview). Add "Last updated" dates (`lastModifiedDate`) of the key pages when the content is recent or changing. Add what the docs do not say, if the reader is likely to assume it.
3. **Learn more**: public links.

```
(Illustrative sample only: take the real links from this question's MCP results.)
Learn more:
- [Control access and usage for embedding models](https://docs.redhat.com/en/documentation/red_hat_openshift_ai/3.6/configure-control_access_and_usage_for_embedding_models)
- [Register an embedding model with MaaS](https://docs.redhat.com/en/documentation/red_hat_openshift_ai/3.6/configure-register_an_embedding_model_with_maas)
- [Red Hat OpenShift AI 3.6 release notes](https://docs.redhat.com/en/documentation/red_hat_openshift_ai/3.6/whats_new-red_hat_openshift_ai_3_6_release_notes)
```

### Writing rules

- **Product attribution:** full names on first mention (Red Hat OpenShift AI), then RHOAI.
- **Confident but precise:** say "supports" only when a docs page confirms it; don't overstate or understate.
- **No em-dashes:** use commas, colons, periods.
- **Feature maturity:** always note GA, Technology Preview or Developer Preview when it matters.
- **Version conflicts:** the answer follows the requested version. Mention a change from an earlier version only if it helps the reader.
- **Not in the docs:** if a detail comes from a sandbox test or source code and not from a page, say so; don't present it as documented.
- **Links:** at least 3 references when they exist. Use the URLs the MCP returned. Link to the page; the 3.6+ pages have few section anchors. Add blog posts, KB articles and developers.redhat.com when relevant. If the answer is about plans or roadmap, say that product docs don't cover it and point to public sources such as `https://www.redhat.com/en/whats-new-red-hat-ai`.

## Step 5: URL validation

Check every public URL before answering:

```bash
curl -Ls -o /dev/null -w "%{http_code}" --max-time 10 <url>
```

Retry once any URL that times out (status 000). Report or drop any URL that still does not return 200. Never invent a URL: take it from an MCP result or from a page you opened.
