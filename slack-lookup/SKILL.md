---
name: slack-lookup
description: "Answer a question from past discussions in Red Hat's Slack, through the Slack MCP server: find the relevant threads, read each one in full, and answer with thread links, dates and who answered. Use this skill when the user asks whether something was discussed or answered in Slack, how others solved a problem, what people ran into in the field, what was announced, or who knows about a topic. Slack is not official documentation: for what a product supports, use the product docs (for RHOAI and RHAII, rhai-lookup). Trigger on: 'search Slack', 'was this discussed', 'has anyone seen', 'who knows about', 'any news about', 'Slack上有没有', '有人讨论过吗', '谁知道'."
---

# Slack Lookup

Answers from past Slack discussions. Slack shows how people solved things, what they ran into and what was announced; it does not prove what a product supports. Every answer says so, and gives each thread's link, date and who answered.

## Step 1: Plan the search

1. Pull out the search terms: product and feature names, exact error messages, resource or field names. Add likely synonyms and abbreviations (for example MaaS and Models-as-a-Service, RHOAI and OpenShift AI).
2. Note any scope the user gives: a channel, a person, a time range, a product version.
3. Decide what kind of question it is, because it changes what you look for:
   - **Problem or how-to:** find the question and its final, confirmed answer.
   - **News or announcement:** find what was announced, when, and the official link in the post.
   - **Broad ("tell me everything about X"):** cover the main threads in full, and list the other mentions you saw.
4. If the question is really about what a product officially supports, say that the product docs on docs.redhat.com are the authority (for RHOAI and RHAII, suggest `/rhai-lookup`). Still search Slack if the user wants field experience.

## Step 2: Make sure the Slack MCP works

1. The tools are deferred. Load them first with ToolSearch, query `select:mcp__slack__search_messages,mcp__slack__get_thread,mcp__slack__search_channel_messages,mcp__slack__whoami`.
2. Call `whoami` once, so you can mark the user's own posts later. It also checks that the Slack MCP works. On an error, stop and say what to do; never answer from memory:
   - `invalid_auth` or `not_authed`: "The Slack session has expired. Renew the Slack tokens, then reconnect `slack` with `/mcp`."
   - Connection error, or the tools are missing: "The Slack MCP server is not running. Run `podman machine start`, then reconnect `slack` with `/mcp`."
3. Red Hat's Slack blocks listing calls. `list_joined_channels`, `refresh_channel_cache`, `get_channel_id_by_name` and `resolve_user_id` always come back empty: do not use them. Search instead:
   - A channel ID: search for a keyword; every result carries `[channel:<ID>|<name>]`.
   - A person: search for their name as plain text. `from:@<handle>` also works if you know the handle, for example from a `<@U...>` mention in a result.

## Step 3: Search

- `search_messages(query, sort, limit)`. Results are whole messages and can be long: use `limit` 10 for broad topics, up to 20 for narrow ones. The same message often comes back in several queries.
- Run 2 to 4 queries: an exact phrase in quotes, the feature name with a synonym, the error text. Use `sort: "score"` for relevance.
- When recency matters (product behaviour, news, announcements, launches), also run one query with `sort: "timestamp"`. A timestamp sort has no relevance ranking, so use your most specific phrase, or add `after:YYYY-MM-DD`.
- Slack search operators work inside the query: `in:#channel-name`, `from:@handle`, `after:YYYY-MM-DD`, `before:YYYY-MM-DD`, `"exact phrase"`. If you know the channel ID, `search_channel_messages(channel_id, query)` searches only that channel; use `sort: "score"` there, because its default is by time and returns unrelated chatter.
- Each result looks like `[<ts>] @<author>: <text> [channel:<channel_id>|<channel_name>]`. A channel ID starting with `D` is a direct message; a name starting with `mpdm-` is a group direct message.
- Pick the 3 to 6 most relevant hits, from different threads. Prefer hits that started a discussion, recent ones, and the channel where the topic belongs. When the same post was cross-posted or reposted ("ICYMI") to several channels, use the original.

## Step 4: Read whole threads

A single reply can be an early guess that someone corrected later. Never answer from a search hit alone.

1. For each picked hit, call `get_thread(channel_id, ts)`. Do them one at a time, and skip a hit whose `ts` already appeared inside a thread you have read.
2. If that returns only the hit, ending in `[thread:<parent_ts>]` with a different value than `ts`, the hit was a reply. Call `get_thread(channel_id, <parent_ts>)` to get the whole thread.
3. If a question has no replies, the answer may be a separate message in the same channel, posted soon after. Search that channel for it, for example `search_channel_messages(channel_id, "<key terms>", sort: "score")`, or `in:#channel-name after:<question date>`.
4. Read to the end, and note:
   - for a problem or how-to: the question and the final answer, not the first reply;
   - for an announcement: what was announced, the date, and any official link in the post;
   - corrections: later replies that change or contradict earlier ones;
   - who answered, and whether someone confirmed it worked;
   - product versions, docs, Jira issues or pull requests mentioned in the thread.
5. A message can come back incomplete: cut off, or with its content in an attachment that the tools do not show. If so, say that the content is not visible and give the link.
6. Get dates and links with the script next to this SKILL.md, one line per message. Give the parent of every thread you use; add a reply when the key answer is in that reply:

   ```bash
   printf '%s\n' "<channel_id> <parent_ts>" "<channel_id> <reply_ts> <parent_ts>" | python3 -I <skill base directory>/scripts/slack_ref.py
   ```

   It prints `<YYYY-MM-DD> <link>` for each line. Never build a link or a date by hand.

## Step 5: Answer

1. **Direct answer** first, labelled as coming from Slack, for example: "From Slack discussions (not official documentation): ..."
2. **Threads used:** for each one, the channel, the date of the parent message, a one-line conclusion, who answered, and the link (plus the reply link when the answer is in a reply). Mark:
   - direct messages and group direct messages "(private)", so the user does not paste them into shared documents;
   - the user's own posts "(your own post)", so they are not read as independent confirmation.
3. **Caveats:**
   - Age: for anything about product behaviour, flag threads older than about 6 months. Things change between releases.
   - Versions: say which product version a thread was about, if it says.
   - Disagreement or no conclusion: say so. Do not merge differing threads into one confident answer.
   - Sources that say they are AI-generated, or that relay a press release: point to the original.
4. **Who to ask:** people whose answers were confirmed or not contradicted, with the thread as the reason. How often someone posts is not a sign of expertise.
5. For broad questions, add **Other mentions (not read in full):** a short list of relevant links you saw but did not read.
6. If the answer amounts to a product support claim, suggest checking it in the product docs on docs.redhat.com (for RHOAI and RHAII, with `/rhai-lookup`).
7. If nothing relevant turned up, say so and list the queries you ran, so the user can refine them. Never fill the gap from memory.

### Writing rules

- No em-dashes in your own sentences: use commas, colons, periods. Exact quotes keep the original punctuation.
- Quote the key sentence of an answer exactly; summarize the rest.
- Do not copy long messages, or personal details beyond what the question needs.
