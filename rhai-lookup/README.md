# RHAI Lookup Skill

A Claude Code skill for answering single questions about Red Hat OpenShift AI (RHOAI) and Red Hat AI Inference (RHAII), any published version. Invoke it with `/rhai-lookup`.

It reads the published docs through the `red-hat-documentation` MCP server, so every answer links to public docs.redhat.com pages.

## Setup

1. Add and sign in to the `red-hat-documentation` MCP server (endpoint `https://docs-mcp.api.redhat.com/mcp`, Red Hat SSO). In Claude Code, run `/mcp` to see its status and sign in.
2. If the sign-in expires, the skill says so. Run `/mcp`, sign in again, and ask again. The token lifetime is not documented.

## How it works

1. Works out the product (RHOAI or RHAII) and the version. `scripts/latest_version.sh` finds the latest version with published docs. The skill answers for that version unless the question names another one, and says which version it is answering for before it starts.
2. Researches the Docs MCP itself. It can add local lab repos or web search through parallel agents. When the docs leave a gap, it offers to check public source code (`red-hat-data-services`, `rhoai-X.Y`) and does so only if you agree.
3. Answers with a direct answer, details and a "Learn more" list of public links, each checked with `curl`.

Search results mix versions, and older pages often rank first, so the skill puts the version in every query and cites only pages for the requested version.

## Limits

- Facts that come from source code or a sandbox test are labelled as not documented.
- Source code lookup covers RHOAI only.
