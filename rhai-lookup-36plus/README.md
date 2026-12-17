# RHAI Lookup Skill (RHOAI 3.6 and later)

A Claude Code skill for answering single questions about Red Hat OpenShift AI (RHOAI) 3.6 and later. Invoke it with `/rhai-lookup-36plus`. For RHOAI 3.5 and earlier, or RHAII, use `/rhai-lookup-35`.

## Why a separate skill

The 3.6+ docs are authored in Adobe AEM Guides (DITA) and are not in the local `openshift-ai-documentation` git repo (no `stage-3.6` branch). This skill reads the published docs through the `red-hat-documentation` MCP server instead, so every answer links to public docs.redhat.com pages.

## Setup

1. Add and sign in to the `red-hat-documentation` MCP server (endpoint `https://docs-mcp.api.redhat.com/mcp`, Red Hat SSO). In Claude Code, run `/mcp` to see its status and sign in.
2. If the sign-in expires, the skill says so. Run `/mcp`, sign in again, and ask again. The token lifetime is not documented.

## How it works

1. Takes the version from the question (asks if missing; routes 3.5 and earlier to `rhai-lookup-35`).
2. Loads the MCP tools and checks the sign-in.
3. Parallel research: Docs MCP (always), plus optional public source code (`red-hat-data-services`, `rhoai-X.Y`), local lab repos and web search.
4. Answers with a direct answer, details and a "Learn more" list of public links, each checked with `curl`.

Only pages for the requested version are cited: search results mix versions, and 3.5 pages can contradict 3.6.

## Limits

- Pages have few section anchors, so links go to the page.
- Facts that come from source code or a sandbox test are labelled as not documented.
- RHOAI only. RHAII is not covered yet.
