# Codex with Meta's connector (advanced, not for beginners)

NOT TESTED BY US. If you use Codex, the file way in connect/export-file.md is the simple path and it works today.

## The problem

Meta's ads connector page lists ChatGPT, Claude and Perplexity. Codex is not on that list. There is an open report where sign-in from Codex CLI fails with "Dynamic registration is not available for this client." https://github.com/openai/codex/issues/24103 (reproduced 12 Dec 2026, Codex CLI 0.175.0). The same machine did connect through Claude Code.

## Two workarounds (described by a vendor, https://adsuploader.com/blog/meta-ads-mcp-codex)

1. Make your own Meta app and use its app ID as the client ID, with a fixed callback port. Meta's general command form (not tested by us on the ads server): codex mcp add meta_ads --url https://mcp.facebook.com/ads --oauth-client-id <META_APP_ID>, then codex mcp login meta_ads.
2. Use an access token from your own Meta app.

Both need a Meta developer app. Meta's docs say the token needs ads_mcp_management plus ads_read (look only). A system user token works only with the Employee role. Ask for ads_read only. Do not give ads_management.

## Token rules

- The owner types the token into an environment variable on their own computer, outside the chat.
- Never paste a token into the chat. The agent must refuse to take one.
- Never save a token in a file in this repo.

## config.toml example (not tested by us)

Codex can allow tools by name with enabled_tools. The key names are from OpenAI's page: https://learn.chatgpt.com/docs/extend/mcp The choice of tools is ours and holds read tools only.

```toml
[mcp_servers.meta_ads]
url = "https://mcp.facebook.com/ads"
bearer_token_env_var = "META_ADS_TOKEN"
enabled_tools = [
  "ads_get_ad_accounts",
  "ads_get_ad_entities",
  "ads_get_creatives",
  "ads_get_creative_ads",
  "ads_insights_performance_trend",
  "ads_insights_anomaly_signal",
  "ads_insights_industry_benchmark",
  "ads_insights_auction_ranking_benchmarks",
  "ads_get_opportunity_score",
  "ads_get_dataset_quality",
  "ads_get_errors",
  "ads_account_get_activity_logs",
  "ads_library_search"
]
```

With this list the write tools are not offered to the agent at all. That is stronger than a rule in a prompt.

## If it does not work

Stop and use the file way. Do not try to get around a sign-in error by asking the owner for passwords or tokens in chat.
