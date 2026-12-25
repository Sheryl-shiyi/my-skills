# RHAI RFx Skill (RFP and RFI)

A Claude Code skill for answering RFP and RFI questions about Red Hat OpenShift AI (RHOAI) and Red Hat AI Inference (RHAII), any published version. Invoke it with `/rhai-rfx`.

Phases: scope, grouping, research and drafting with a calibration group, review, URL validation, and internal and customer versions via `scripts/make_customer_version.py`. The docs are read through the `red-hat-documentation` MCP server, and the public URLs come straight from the MCP results.

The research and writing rules, including the answer template, are in `references/`, so agent briefs point to them instead of repeating them.

## Setup

Add and sign in to the `red-hat-documentation` MCP server (`https://docs-mcp.api.redhat.com/mcp`, Red Hat SSO) with `/mcp`. If the sign-in expires mid-session, the skill stops and asks you to sign in again.

## Notes

- Version: `scripts/latest_version.sh` finds the latest version with published docs. In the scope phase the skill offers it as the default, unless the questions name the customer's target version.
- Only pages for the requested product and version are cited. Search results mix versions, and older pages often rank first.
- Labs and public source code are optional supplementary sources, labelled as such in the answer Notes. Source code lookup covers RHOAI only.
- The `example/` screenshots show the same flow from an earlier version of the skill; the data source step differs.
