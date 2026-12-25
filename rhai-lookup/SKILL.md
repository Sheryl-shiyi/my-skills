---
name: rhai-lookup
description: "Look up and answer individual questions about Red Hat AI products: Red Hat OpenShift AI (RHOAI) and Red Hat AI Inference (RHAII), any published version, using the Red Hat Documentation MCP server (red-hat-documentation) so every answer cites public docs.redhat.com pages. Answers for the latest version unless the user names an older one. Use this skill when the user asks a single product question, wants to look up a specific feature or capability, asks whether something is GA or Technology Preview, or needs a quick fact-check. Trigger on: 'look up', 'how does RHOAI do X', 'does OpenShift AI support X', 'what is RHAII', 'does RHAII support X', 'RHOAI查询', 'RHAII功能', '查一下'."
---

# Red Hat AI Lookup

Answers single questions about Red Hat OpenShift AI (RHOAI) and Red Hat AI Inference (RHAII) from the **published** docs, read through the `red-hat-documentation` MCP server. Answers are for the latest version unless the user names another one. Every answer ends with public links.

## Step 1: Product and version

1. **Product.** RHOAI or RHAII. Take it from the question. Questions about the platform (dashboard, workbenches, pipelines, model serving on OpenShift AI, Models-as-a-Service) are RHOAI. Questions about the inference server container on its own (vLLM on RHEL or Podman, accelerators, supported models, LLM Compressor) are RHAII. If it is still unclear, ask.
2. **Latest version.** Run `scripts/latest_version.sh rhoai` (or `rhaii`) from the folder that holds this SKILL.md. It prints the latest version with published docs. Run it once per product per session and reuse the result. If it fails, use the highest version you see in search results, and say so.
3. **Which version to answer for:**
   - The question names a version: use it.
   - Earlier in this conversation the user named a version, and this question continues that topic: reuse it.
   - Otherwise: the latest version.
4. **Tell the user in one line before you research, then continue without waiting.** Use the product abbreviation and the version:
   - Latest: "Answering for <product> <version>, the latest version. To ask about an older version, tell me which one." For example: "Answering for RHOAI 3.6, the latest version. ..."
   - Named: "Answering for <product> <version>." For example: "Answering for RHAII 3.3."
   - Reused: "Answering for <product> <version>, as in your previous question."
5. If the requested version is newer than the latest published one, say that its docs are not published yet. Early Access release notes can be filed under the previous version's path; cite them only labelled "Early Access", never as GA content.

## Step 2: Make sure the Docs MCP works

1. The tools are deferred. Load them first with ToolSearch, query `select:mcp__red-hat-documentation__redhat_docs_search,mcp__red-hat-documentation__redhat_docs_fetch`.
2. Your first research search (Step 3) doubles as the check. If any call returns an authentication or connection error, say: "The Docs MCP is not signed in. Run `/mcp`, sign in to red-hat-documentation, then ask again." Do not switch source silently. If the user wants to continue anyway, use web search (docs.redhat.com, access.redhat.com, redhat.com/en/blog) and label the answer "not checked against the Docs MCP".

## Step 3: Research

Do the Docs research yourself, following the rules below. Other sources:

- **Source code (RHOAI only).** Do not start it on your own: it needs a clone and the user's confirmation. When the docs leave a gap that code could answer (behaviour the docs don't describe, or a documented field with no documented range or default), say what is missing and offer to check the source code. If the user agrees, follow *Source code* below.
- **Labs (optional).** Local clones of `genAI-lab-instructions`, `fed-aura-capital-rhai-workshop`, `predictiveAI-lab-instructions`, if the user has them. Find them with `find ~ -maxdepth 6 \( -path "$HOME/Library" -o -name node_modules -o -name .Trash \) -prune -o -type d -name <repo> -exec test -e '{}/.git' \; -print 2>/dev/null`. Confirm the path with the user. Labs show examples, not product facts.
- **Web (optional).** Blog posts, KB articles, developers.redhat.com, for extra "Learn more" links.

If you use labs or web, spawn one agent per source, in parallel, while you research the docs. Give each agent the rules for its source, plus *Published only* below, and ask for focused findings with URLs or file paths, no preamble.

### Docs MCP rules

- **Search.** `redhat_docs_search(query)`: query in English, returns up to 5 results with title, abstract, URL and `lastModifiedDate`. **Put the product and version in every query** (for example `OpenShift AI 3.6 ...` or `Red Hat AI Inference 3.6 ...`). Without a version, results mix versions ranked by relevance, and older pages often rank first. Usually run 2 to 4 queries: the feature name, the CRD or field names, the task wording. Run more if a needed fact is still missing. A search can return zero hits (error 1001): rephrase it rather than concluding the topic is not documented.
- **Version filter.** Keep only results whose URL contains the product and the requested version:

  | Product | URL contains |
  |---|---|
  | RHOAI | `/red_hat_openshift_ai/<version>/` or `/red_hat_openshift_ai_self-managed/<version>/` |
  | RHAII | `/red_hat_ai_inference/<version>/` or `/red_hat_ai_inference_server/<version>/` |

  Also drop pages of other products, and pages whose title names another version, such as "3.6 Early Access" release notes filed under a 3.5 path. Never cite a page from another version as evidence for the requested version.
  - The same page often appears under both URL forms of a product, with different dates. Cite one copy: the one with the newer `lastModifiedDate`.
  - Portfolio pages such as the supported product and hardware configurations live under `/red_hat_ai/<major>/`. Keep one only if the page itself says it covers the requested version.
- **Other versions as change notes.** If the question asks what changed, also search the previous version on purpose. If a page from another version, earlier or later, changes the picture (for example a 3.4 page saying API keys "can be permanent", or a later release that made a feature GA), keep it as a change note labelled with its version, not as evidence.
- **Read.** The abstract is often the whole page. Read it first. If it is cut off or the fact is in a procedure, call `redhat_docs_fetch(url)`.
- **Long pages.** Release notes and book chapters can be too long to read in one result. First try a narrower search that names the feature, because the abstracts often hold the key sentence.
  - Release notes: a fetch with a `query` rarely returns the right section. If the narrower search does not surface the sentence, fetch the full page and search the saved output.
  - Other long pages: fetch with a `query`, and check that the fact is in the result.
  - When a result is saved to a file (one line of JSON), search it in place instead of reading it all. Saved fetch: `jq -r '.result.content' <file> | grep -n -i '<term>'`. Saved search: `jq -r '.result.results[] | .url, .abstract' <file> | grep -n -i '<term>'`. Do not write copies of it.
- **Fetch with `query`.** It can return a different section than the one you need, and miss the key sentence. Use it only to shorten output, and check that the fact you cite is in what came back.
- **Maturity.** Report it exactly as the page states it (GA, Technology Preview, Developer Preview).
- **Conflicts.** If two pages for the same version disagree on any fact (maturity, a field or resource name, where something is configured), report both with links and say that the docs disagree. Do not pick one.
- **Dates.** Take each page's `lastModifiedDate` from its search result: `redhat_docs_fetch` does not return it. For a page that never appeared in a search result, write "date not shown".
- **Gaps.** If something is not in what you read, say "not checked" or "not documented".
- **Published only.** A fact counts as product behaviour only if it is on a docs.redhat.com page for the requested product and version. Anything from source code or labs must be labelled as such.
- **Jira IDs.** Cite a known issue's Jira ID only if it appears on the published release notes page, and link that page.
- **Link targets.** RHOAI 3.6 and later are topic pages with few section anchors: link the page. RHOAI 3.5 and earlier, and RHAII, are book chapters (`.../html/<book>/<chapter>`): link the chapter.

### Source code (RHOAI only, when the user agrees)

For behaviour the docs don't cover (which components mount a CA bundle, which NetworkPolicies the operator creates, ports, how a limit is counted), or a documented field whose range or default the docs don't give:

- **Where:** the `red-hat-data-services` GitHub organization, release branches `rhoai-X.Y`. Z-stream branches `rhoai-X.Y.Z` may exist; Early Access branches are named `rhoai-X.Y-ea.N`. The platform operator is `rhods-operator`; it pins each component to a commit in `build/manifests-config.yaml`. Component repos include `kserve`, `odh-model-controller`, `odh-dashboard`, `kubeflow`, `data-science-pipelines-operator`, `trustyai-service-operator`, `model-registry-operator`, `mlflow-operator`, `models-as-a-service`. Upstream equivalents are in `opendatahub-io` (no `rhoai-X.Y` branches).
- **How:**
  1. Check the branch exists: `gh api repos/red-hat-data-services/<repo>/branches/rhoai-X.Y`. This needs `gh` signed in (`gh auth status`).
  2. Look for a local clone with the same `find` as for the labs, using the repo name. The `find` matches names only, so check each result with `git -C <clone> remote get-url origin` and keep only clones of `github.com/red-hat-data-services/<repo>` (not forks, not `opendatahub-io`). If several remain, prefer one that already has a `rhoai-X.Y` worktree. Confirm with the user, run `git -C <clone> fetch origin rhoai-X.Y`, and read it through a worktree: `git -C <clone> worktree add --track -b rhoai-X.Y ../<repo>-rhoai-X.Y origin/rhoai-X.Y` (or `git -C <worktree> pull` if it exists).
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
- **Limits:** the branch tip can include fixes from later z-streams, and can be ahead of the commit `rhods-operator` pins; code shows behaviour, not support. Never present undocumented behaviour as supported configuration. Say it is not yet documented, and give repo, branch and file path.
- Don't cite AI-generated summaries of the code.

## Step 4: Draft the answer

Synthesize one direct answer.

1. **Direct answer** first, no preamble. Name the product and version it applies to.
2. **Details**: configuration steps, field names, limits, feature maturity (GA, Technology Preview, Developer Preview). Add a "Last updated" line with the `lastModifiedDate` of each key page. Add what the docs do not say, if the reader is likely to assume it.
3. **Learn more**: public links.

```
(Format only: take the real titles and links from this question's MCP results.)
Learn more:
- [<page title>](<URL from an MCP result>)
- [<page title>](<URL from an MCP result>)
- [<page title>](<URL from an MCP result>)
```

### Writing rules

- **Product attribution:** full names on first mention (Red Hat OpenShift AI, Red Hat AI Inference), then RHOAI or RHAII. For RHAII 3.3 and earlier, use the name those docs use: Red Hat AI Inference Server.
- **Confident but precise:** say "supports" only when a docs page confirms it; don't overstate or understate.
- **No em-dashes:** use commas, colons, periods.
- **Feature maturity:** always note GA, Technology Preview or Developer Preview when it matters.
- **Version conflicts:** the answer follows the requested version. Mention a change in an earlier or later version only if it helps the reader. You may link that version's page to show the change, labelled with its version (for example "(3.5)"), but never as evidence for the requested version.
- **Not in the docs:** if a detail comes from a sandbox test or source code and not from a page, say so; don't present it as documented.
- **Links:** at least 3 references when they exist. Use the URLs the MCP returned. Add blog posts, KB articles and developers.redhat.com when relevant. If the answer is about plans or roadmap, say that product docs don't cover it and point to public sources such as `https://www.redhat.com/en/whats-new-red-hat-ai`.

## Step 5: Check the links, then answer

Check every public URL in the draft before giving the answer:

```bash
curl -Ls -o /dev/null -w "%{http_code}" --max-time 10 <url>
```

Retry once any URL that times out (status 000). Report or drop any URL that still does not return 200. Never invent a URL: take it from an MCP result or from a page you opened.
