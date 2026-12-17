# RHAI RFx Skill (RFP and RFI), RHOAI 3.6 and later

A Claude Code skill for answering RFP and RFI questions about Red Hat OpenShift AI (RHOAI) 3.6 and later. Invoke it with `/rhai-rfx-36plus`. For RHOAI 3.5 and earlier, or RHAII, use `/rhai-rfx-35`.

It has the same phases as `rhai-rfx-35` (scope, grouping, research and drafting with a calibration group, review, URL validation, internal and customer versions via `scripts/make_customer_version.py`). The difference is the data source: the published 3.6+ docs are read through the `red-hat-documentation` MCP server instead of the local AsciiDoc git repo, and the public URLs come straight from the MCP results.

## Setup

Add and sign in to the `red-hat-documentation` MCP server (`https://docs-mcp.api.redhat.com/mcp`, Red Hat SSO) with `/mcp`. If the sign-in expires mid-session, the skill stops and asks you to sign in again.

## Notes

- Only pages for the requested version are cited; 3.5 pages in search results are ignored.
- Labs and public source code are optional supplementary sources, labelled as such in the answer Notes.
- The `example/` screenshots come from the 3.5 skill and show the same flow; the data source step differs.
- RHOAI only.
