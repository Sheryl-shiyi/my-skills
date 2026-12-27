# Writing Rules

Rules for every answer in `rhai-rfx`, for the main agent and the drafting agents. These rules reflect lessons learned from real RFP and RFI feedback.

- **Scope discipline**: Only include features within the confirmed technology scope. When in doubt, leave it out.
- **Product attribution**: Be clear which product and component provides a capability. Use the full name on first mention (Red Hat OpenShift AI, Red Hat AI Inference) and RHOAI or RHAII afterwards; for RHAII 3.3 and earlier, use the name those docs use, Red Hat AI Inference Server. Do not blend capabilities from different components into a single vague statement.
- **Confident but precise language**: Say "supports" when the documentation confirms it. Do not overstate ("natively integrates" when docs only "list as supported option") or understate ("lists" sounds uncertain).
- **Conflicting docs**: when two pages for the requested version disagree (for example one says GA and another says Technology Preview), the body states the more conservative reading, or leaves the contested point out. Never tell the customer that the docs disagree. The Note flags the conflict as "must resolve before submission", with both pages, their dates and the quoted sentences. Overstating support costs more than understating it: the customer may hold you to it. In that answer's Learn more, leave out the sources that state the less conservative reading until the conflict is resolved, and say so in the Note. Other answers can still link those sources for other points.
- **No internal resource mentions**: Information from internal labs, private repos, or non-public tutorials can inform your answers, but never mention them in the text. Phrase the information naturally as product capability.
- **Customer-ready body**: Write the answer body as text the customer can read as is. Put provenance (which doc page or code path a fact comes from), version history (for example "GA since 3.4"), doc-versus-code discrepancies and reviewer guidance in the Note, not in the body. If an internal-only sentence has to stay inline, wrap it in `<!-- internal -->...<!-- /internal -->`. The Phase 7 script removes it from the customer version, and a markdown preview of the internal file still shows the text.
- **Avoid em-dashes**: Use commas, colons, periods, or restructure sentences instead. Em-dashes are a distinctive pattern of AI-generated text.
- **Use "Learn more:" not "References:"** for the link section heading. "References" sounds academic; "Learn more" is more natural in an RFP or RFI context.
- **Learn more completeness**: Every answer must include a comprehensive "Learn more:" section with all relevant references found during research. Include:
  - Official documentation links: the docs.redhat.com URLs returned by the Docs MCP (link to the specific page, not the top-level index). RHOAI 3.6 and later are topic pages with few section anchors: link the page. RHOAI 3.5 and earlier, and RHAII, are book chapters: link the chapter.
  - Local lab file paths from lab repos (lab-instructions and workshop repos), prefixed with `Lab:`
  - Red Hat blog posts (`redhat.com/en/blog/`), KB articles (`access.redhat.com/articles/`), developer articles (`developers.redhat.com/`), and tutorials when relevant. If a post was written for an earlier version, say so in its description (for example "written for RHOAI 3.4"), so the customer does not read old limits as current. Add a "when the feature was ..." clause only if the maturity has changed since that version (for example "written for RHOAI 3.4, when AutoML was a Technology Preview", now that it is GA). This is the one place where version history appears in the customer-facing text.
  - Aim for at least 3 references per answer. Include all relevant sources found by the research agents during Phase 3; do not discard useful references during synthesis.
- **Feature maturity**: When mentioning features, note maturity level (GA, Technology Preview, Developer Preview) where relevant. This sets honest expectations. If any answer mentions a Technology Preview feature, put the standard support statement once in the document intro (see the template). Do the same for Developer Preview: "Developer Preview features are not supported by Red Hat in any way and are not functionally complete or production-ready."
- **Note on uncertain points**: End every answer in the internal version with a blockquote that starts with `> **Note (uncertain points, internal only):**`. List everything a reviewer should double-check: behaviour the published docs don't cover, contradictions between doc pages, inferences, workarounds nobody has tested, findings that come only from pre-release content, and version-specific details. Write "None." if there is nothing to flag. The Note is for the user, and it is removed from the customer-facing version.

## Answer template

Start the internal file from this skeleton. The Phase 7 script removes the header blockquote, every Note, and the `Local:` and `Lab:` lines, and turns the links into plain text.

```markdown
> **Internal version.** <Product> <version>, drafted <date>. Resolve every Note before sending.

# <Questionnaire title>: response for <Red Hat OpenShift AI | Red Hat AI Inference> <version>

All answers describe <product full name> <version>. <If any answer mentions a Technology Preview feature:> Features marked Technology Preview are not supported with Red Hat production service level agreements (SLAs), might not be functionally complete, and are not recommended for production use.

## <Section title, as in the questions file>

### <Question ID>. <Question text, verbatim>

**<Verdict in a few words, for example "Yes, as a Technology Preview feature." or "No.">** <Direct answer in one to three sentences.>

<Details: how it works, steps, resource and field names, limits, the maturity of each component involved.>

**Learn more:**
- [<page title>](<URL from an MCP result>): <what the reader finds there>
- [<page title>](<URL>): <...>

> **Note (uncertain points, internal only):**
> - <Item to double-check, or "None.">
```
