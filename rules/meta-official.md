# Rules confirmed at Meta

Only things Meta itself says. Each has a short quote, the page, and the date we checked: 19 Dec 2026. Several Meta pages do not load without a browser, so we read them through a text reader. We read them, we did not test them on a live ad account.

## Learning phase

1. Learning ends after about 50 results.
   "This usually occurs after about 50 results in the week after the ad set's last significant edit."
   https://www.facebook.com/business/help/112167992830700 (checked 19 Dec 2026)
   Plain: do not judge an ad set until it has had time and results to settle.

2. Some edits restart learning. Meta lists: any change to targeting, any change to ad creative, a change to the optimization event, a new ad added to the ad set, an ad set paused for 7 days or longer, a bid strategy change.
   https://www.facebook.com/business/help/316478108955072 (checked 19 Dec 2026)

3. Meta gives no percent for budget changes.
   "if you increase your budget from $100 to $101, that isn't likely to cause one or more ad sets to reenter the learning phase. However, if you change your budget from $100 to $1000, one or more ad sets may reenter the learning phase."
   Same page, checked 19 Dec 2026. So our 20% step is our own rule, not Meta's. See rules/rules-of-thumb.md.

## How many ad sets a budget can carry

"Total weekly budget / (cost per result x 50)" gives the most ad sets your budget can support. Meta, 21 Oct 2026.
https://business.meta.com/news/you-dont-beat-the-auction-you-brief-it/ (checked 19 Dec 2026)

## Similar ads count as one

"When multiple ads look or feel alike, these are seen as variations of the same creative." Meta, 16 Dec 2025.
https://business.meta.com/news/demystifying-creative-diversification/ (checked 19 Dec 2026)
Plain: ten near copies are one test, not ten.

## Tracking

- Event match quality: "aim for an Event Match Quality score of 6.0 or higher".
  https://developers.facebook.com/documentation/ads-commerce/conversions-api/verifying-setup (checked 19 Dec 2026)
- "Aim for a 75% event coverage ratio of Conversions API to Meta Pixel events".
  https://www.facebook.com/business/help/308855623839366 (checked 19 Dec 2026)

## Frequency

Meta defines frequency as impressions divided by reach and says "If performance begins to drop as your frequency numbers rise, your target audience may be experiencing ad fatigue." Meta gives no number for a limit.
https://www.facebook.com/business/help/1546570362238584 (checked 19 Dec 2026)

## Money units in the API

"The amount you set for bid and budget is at ad account currencies minimum denomination level, such as cents for USD."
https://developers.facebook.com/documentation/ads-commerce/marketing-api/bidding/overview/budgets (checked 19 Dec 2026)
Plain: 2000 is 20 dollars in USD, but 2,000 yen in JPY. Check the currency table, never assume cents.

## The connector and safety

- Draft by default: "All campaigns created by your AI agent are created in draft by default. Nothing goes live without your review and approval." Source: Meta's connector page, https://www.facebook.com/business/tools/ads-mcp-server (checked 19 Dec 2026). Changes to ads that already run, budgets included, apply directly, per second-hand reports.
- Warning: an agent "can directly call anything your granted permissions allow, without asking you first". https://developers.facebook.com/documentation/mcp (checked 19 Dec 2026)
- Bans: "It's safe to connect your ad account through Meta's ads MCP server, and it's unlikely that an account would be banned simply for using it." https://www.facebook.com/business/help/1456422242197840 (checked 19 Dec 2026). This depends on your ads following Meta's policies.
- Server rules: Meta describes rules that can deny actions such as budget increases above a set percent. Limited availability, some businesses are not enrolled. https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server (checked 19 Dec 2026)
- Meta's Ad Library has a tool for agents, ads_library_search, "Search the public Meta Ad Library for competitive research and creative inspiration." Same developer docs.

## Data and scraping

Automated collection outside Meta's APIs is not allowed.
https://developers.facebook.com/documentation/development/terms-and-policies/automated-data-collection (checked 19 Dec 2026)
Plain: no robot browsing of the Ad Library.

## Attribution windows

7-day-view and 28-day-view windows return no data since 12 Jan 2026. If a report uses one of them, empty is not zero sales.
https://developers.facebook.com/blog/post/2025/10/16/ads-insights-api-metric-availability-updates/ (checked 19 Dec 2026)

## AI label

Meta says it will detect ads made or edited with third-party AI tools "through industry-standard signals", and its own tools add a label for photorealistic AI people.
https://about.fb.com/news/2025/02/gen-ai-transparency-metas-ads-products/ (checked 19 Dec 2026)
