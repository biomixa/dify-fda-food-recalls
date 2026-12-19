# FDA Food & Supplement Recalls

Search the FDA's recall records for foods and dietary supplements from a Dify app, workflow or agent. The data comes from the public [openFDA food enforcement API](https://open.fda.gov/apis/food/enforcement/), the same records the FDA publishes in its weekly Enforcement Report.

Source code: https://github.com/biomixa/dify-fda-food-recalls

## Tools

**Search Recalls** (`search_recalls`)
- `query`: a word or phrase matched against the product description, the reason for recall and the company name, for example `protein powder`, `kratom`, `salmonella`, `undeclared milk`. Leave empty for the newest recalls.
- `firm`: only recalls by this company.
- `classification`: Class I, Class II or Class III. Class I is the most serious.
- `status`: Ongoing, Completed or Terminated.
- `limit`: 1 to 50 records, newest report first (default 10).

Returns JSON (total matches plus one object per record: recall number, class, status, report and start dates, firm, city and state, product, reason, lot codes, distribution, voluntary or mandated) and a short text summary for the model.

**Get Recall by Number** (`get_recall`)
- `recall_number`: for example `H-1194-2026`. Returns the full record.

## Setup

1. Install the plugin from the Dify Marketplace.
2. Authorize the provider. The API key field is optional: without a key openFDA allows 1,000 requests per day per IP address; a free key from https://open.fda.gov/apis/authentication/ raises this to 120,000 per day.
3. Add the tools to an agent or a workflow.

Connection requirements: outbound HTTPS to `api.fda.gov` only. No other service is contacted.

## Example prompts

- "Were there any Class I recalls of protein powder this year?"
- "List ongoing recalls that mention undeclared milk."
- "What was recall H-1194-2026 about, and which lots does it cover?"

## Good to know

- One recall event often has several records, one per size, flavor or lot. Compare the lot codes and best-by dates in `code_info` with the package in hand.
- openFDA updates the enforcement data weekly, so the newest recalls can take a few days to show up. The FDA recalls page and the company's own notice are the final word.
- The text search is a phrase match. Try a shorter phrase or a single ingredient if you get no results.
- Testing: both tools were run through the dify_plugin 0.11.1 SDK against the live openFDA API (search with filters, a search with no results, lookup by number, provider check), outside a full Dify server. The package was built with the official dify-plugin CLI 0.6.19. Please open an issue if something behaves differently in your Dify version.

This plugin is not made or endorsed by the FDA. It returns public records and is not medical advice.

## About

Made by BIOMIXA, a small dietary supplement brand in Irvine, California. We check these records for our own ingredient category and for the people who ask us about it; there is more on how we read supplement labels on our blog: https://biomixa.com/blogs/news/reading-a-colostrum-label

MIT License.
