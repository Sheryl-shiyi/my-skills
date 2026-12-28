# Slack Lookup Skill

A Claude Code skill that answers a question from past discussions in Red Hat's Slack. Invoke it with `/slack-lookup`.

It searches Slack through the Slack MCP server, reads every relevant thread in full (a single reply can be an early guess that was corrected later), and answers with each thread's link, date and who answered. Slack is not official documentation: for product support questions, use the product docs (for RHOAI and RHAII, `/rhai-lookup`).

## Setup

1. A running Slack MCP server named `slack`, with tools such as `search_messages` and `get_thread`.
2. If the session expires (`invalid_auth`), renew the Slack tokens and reconnect with `/mcp`.

## How it works

1. Plans 2 to 4 searches from the question (exact phrases, synonyms, Slack search operators such as `in:#channel` and `after:YYYY-MM-DD`).
2. Reads the whole thread behind each relevant hit; if a hit is a reply, it follows it to the parent message.
3. Turns message timestamps into dates and links with `scripts/slack_ref.py`, so no link is built by hand.
4. Answers with the threads used, caveats (age, version, disagreement), who to ask, and a pointer to the docs for support claims.

## Limits

- Red Hat's Slack blocks listing channels and users, so the skill finds channels and people through search.
- It sees only what your Slack account can see. Direct messages are marked private in the answer.
