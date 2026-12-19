# Connect Claude to Meta's official connector (look only)

This is optional. The file way in connect/export-file.md works too and needs no setup. Use the connector only if you want the agent to read the account directly.

## What Meta says

Meta runs a connector for Claude, ChatGPT and Perplexity. You do not need your own Meta app for it. Meta's help page: https://www.facebook.com/business/help/1456422242197840
Server address: https://mcp.facebook.com/ads
The connector was in open beta from 29 Apr 2026. Meta says some ad accounts are not available to it. If yours is one of them, reconnecting will not help. Use the file way.

## Steps (from Meta's help page, not tested by us on a live account)

1. In Claude, add a custom connector. Claude's own guide: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
2. Paste the server address above. Leave the advanced and sign-in settings blank.
3. Press Connect and log in with the Facebook profile that has access to the ad account.
4. Read the permissions on the screen. Save.
5. In a new chat, turn the connector on and ask: "What ad accounts do I have access to?"

On Team and Enterprise plans only an owner can add the connector. Then each person connects for themselves.

## Which tools to allow

Meta does not label tools as read or write. This split is ours, from Meta's tool list. Allow these (reading only):

- ads_get_ad_accounts, ads_get_ad_entities, ads_get_creatives, ads_get_creative_ads, ads_get_ad_preview
- ads_insights_performance_trend, ads_insights_anomaly_signal, ads_insights_industry_benchmark, ads_insights_auction_ranking_benchmarks, ads_insights_advertiser_context
- ads_get_opportunity_score, ads_get_dataset_quality, ads_get_datasets, ads_get_errors
- ads_account_get_activity_logs
- ads_library_search (public Ad Library, Meta's own way to look at competitors)

Keep these blocked, or on "needs approval" if blocking is not possible:

- ads_activate_entity (starts spending money)
- ads_update_entity (changes ads that already run, budgets included)
- ads_create_campaign, ads_create_ad_set, ads_create_ad, ads_create_creative
- ads_boost_ig_post
- anything that creates, changes or deletes audiences, catalogs, feeds, products or pixel events

In Claude's connector settings each tool can be set to always allow, needs approval, or blocked. The tool list is gradual, so some names may be missing for you. The agent should ask which tools it sees first.

## Extra locks outside the chat

- Meta's own rules for the server (Meta Business Suite, Settings, Integrations, Ads MCP server) can block campaign creation or budget changes. Meta says this may not be visible to every account yet.
- Set a spending limit on the ad account in Ads Manager yourself. We found no tool that changes it.

## Warning from Meta

Meta says an agent "can directly call anything your granted permissions allow, without asking you first". So the locks above matter more than a promise in the prompt. See rules/safety.md.

## Disconnect

Remove the connector in Claude, and remove "Ads MCP server" in the Facebook Business integrations list.
