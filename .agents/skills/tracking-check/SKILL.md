---
name: tracking-check
description: Use when Meta shows no sales, more sales than the shop really had, or a sudden drop, when the weekly script says CHECK TRACKING, and once before the first launch. Finds out if the numbers can be trusted.
---

# Tracking check

## Why
If sales are counted wrong, every decision is wrong. Fix this before you pause or change any ad.

## Read first
- rules/meta-official.md, part Tracking
- my-business/business.json

## Steps
Go one by one. Ask the owner to look and answer ok, wrong or can't find. A screenshot helps.
1. Same days, same thing. Compare orders in the shop and purchases in Meta for the same 7 full days. Meta counts only orders it links to ads, so fewer than the shop is normal. More than the shop had in total is not.
2. Right event. In the ad set, the result it is optimized for is a purchase (or a lead), not a click, a page view or an add to cart.
3. One test order. The owner places one real test order or test lead and cancels it later. The agent never enters payment details. In Events Manager there should be one event, not zero and not two, with the right value and currency.
4. Double counting. If both the browser pixel and the server send events, both must carry the same event ID so Meta counts one sale once.
5. Quality. Event match quality: Meta says to aim for 6.0 or higher. Coverage of server events against pixel events: Meta says to aim for 75%. Links are in rules/meta-official.md.
6. Site. Open the ad's link on a phone: page loads, price is right, product is in stock, checkout works.
7. Recent changes: new theme, new checkout, new cookie banner, new domain, new app. Write down the date. Compare it with the day the numbers changed.
8. Attribution. Is the setting the same as last week? Reports with 7-day view or 28-day view come back empty since 12 Jan 2026. Empty is not zero sales.

With the official connector on, use these read tools instead of asking: ads_get_datasets, ads_get_dataset_quality, ads_get_errors, ads_account_get_activity_logs.

## Output
| Check | Result | What to do |
Then one sentence: "The numbers can be trusted", "The numbers can't be trusted until X is fixed" or "Not clear, we still need Y". Give the owner, or their developer, one short task for each problem.

## Limits
- You don't change pixels, events, site code or settings.
- Don't ask for shop or Facebook passwords, tokens or customer lists.
- Don't guess a cause. Say which check points to it.
