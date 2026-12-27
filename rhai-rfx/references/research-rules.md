# Research Rules

Rules for every research agent in `rhai-rfx` (Docs MCP, web, source code, labs). The main agent follows them too.

- **Load the MCP tools first.** They are deferred: use ToolSearch with `select:mcp__red-hat-documentation__redhat_docs_search,mcp__red-hat-documentation__redhat_docs_fetch`.
- **What to record for every page you rely on:** its title (exactly as shown), URL, date (see *Dates*), the maturity it states, and the sentence you rely on, quoted. The answers link each page as `[<title>](<URL>)`, so a missing title means an extra lookup later.
- **Docs MCP use.**
  - **Search.** `redhat_docs_search(query)`: English query, up to 5 results with title, abstract, URL and `lastModifiedDate`. **Put the product and version in every query** (for example `OpenShift AI 3.6 ...` or `Red Hat AI Inference 3.6 ...`). Without a version, results mix versions ranked by relevance, and older pages often rank first. Usually run 2 to 4 queries per topic: the feature name, the CRD or field names, the task wording. Run more if a needed fact is still missing. A search can return zero hits (error 1001): rephrase it rather than concluding the topic is not documented.
  - **Version filter.** Keep only results whose URL contains the product and the requested version:

    | Product | URL contains |
    |---|---|
    | RHOAI | `/red_hat_openshift_ai/<version>/` or `/red_hat_openshift_ai_self-managed/<version>/` |
    | RHAII | `/red_hat_ai_inference/<version>/` or `/red_hat_ai_inference_server/<version>/` |

    Also drop pages of other products, and pages whose title names another version, such as "3.6 Early Access" release notes filed under a 3.5 path. Never cite another version's page as the answer for the requested version.
    - The same page often appears under both URL forms of a product, with different dates. Cite one copy: the one with the newer `lastModifiedDate`.
    - Portfolio pages such as the supported product and hardware configurations live under `/red_hat_ai/<major>/`. Keep one only if the page itself says it covers the requested version.
  - **Other versions as change notes.** If a page from another version, earlier or later, changes the picture (for example an older page saying API keys "can be permanent", or a later release that made a feature GA), report it as a change note labelled with its version, for the answer's Note. It is never evidence for the requested version.
  - **Read.** The abstract is often the whole page. Read it first. If it is cut off or the fact is in a procedure, call `redhat_docs_fetch(url)`.
  - **Long pages.** Release notes and book chapters can be too long to read in one result. First try a narrower search that names the feature, because the abstracts often hold the key sentence. For release notes, a fetch with a `query` rarely returns the right section: if the narrower search does not surface the sentence, fetch the full page and search the saved output. When a result is saved to a file (one line of JSON), search it in place instead of reading it all: saved fetch `jq -r '.result.content' <file> | grep -n -i '<term>'`, saved search `jq -r '.result.results[] | .url, .abstract' <file> | grep -n -i '<term>'`. Do not write copies of it.
  - **Fetch with `query`.** It can return a different section and miss the key sentence. Use it only to shorten output, and check that the fact you cite is in what came back.
  - **Maturity.** Report it exactly as the page states it (GA, Technology Preview, Developer Preview).
  - **Conflicts.** If two pages for the same version disagree on any fact (maturity, a field or resource name, where something is configured), report both with links. Do not pick one. The answer's Note must flag it.
  - **Dates.** Take each page's `lastModifiedDate` from its search result: `redhat_docs_fetch` does not return it. For a page that never appeared in a search result, write "date not shown".
- **Cite only published content.** A fact is product behaviour only if it is on a docs.redhat.com page for the requested product and version. Labs and source code can help you understand a feature, but label what comes only from them, don't state it as a product fact, and don't link to it. Record it in the answer's Note instead.
- **Jira IDs**: cite a known issue's Jira ID only if it appears on the published release notes page, and link that page.
- **On an MCP authentication error:** stop and report it; don't invent facts from memory.
