# Codex with Meta's connector (advanced, not for beginners)

NOT TESTED BY US. The file way (connect/export-file.md) is the simple path and works today.

## What the vendors say (read 20 Dec 2026)

- Meta's help page lists Claude, ChatGPT and Perplexity. Codex is not listed. For an app not listed, Meta points to the developer docs and your own Meta app ID.
- An open report says sign-in from Codex CLI fails with "Dynamic registration is not available for this client." https://github.com/openai/codex/issues/24103 (reproduced 12 Dec 2026, Codex CLI 0.175.0).
- OpenAI's Codex page (https://learn.chatgpt.com/docs/extend/mcp) shows `enabled_tools` (allow list), `disabled_tools` (deny list, applied after), `bearer_token_env_var` and `--oauth-client-id`. It states no price and names no plan for MCP.
- Meta: no additional cost from Meta. Developer docs say you need a Meta developer app, with ads_mcp_management plus ads_read for look only. A system user token works only with the Employee role.

## Two workarounds (described by a vendor, https://adsuploader.com/blog/meta-ads-mcp-codex)

1. Your own Meta app and its app ID as client ID: `codex mcp add meta_ads --url https://mcp.facebook.com/ads --oauth-client-id <META_APP_ID>`, then `codex mcp login meta_ads`.
2. A token from your own Meta app.

Ask for ads_read only. Do not grant ads_management.

## Token rules

- The owner puts the token into an environment variable on their own computer, outside the chat.
- Never paste a token into the chat. The agent must refuse to take one.
- Never save a token in a file in this repo.

## Look only config

Copy connect/codex-config.example.toml into your Codex config. Its enabled_tools is the allow list from connect/look-only-tools.json, so write tools are not offered to the agent at all. That is stronger than a rule in a prompt. Not tested by us.

The agent lists the tools it sees first. If it sees any name from the block list, it stops and tells you. Add Meta's own rule (Business Suite, Settings, Integrations, Ads MCP server) as a second lock if you can.

## If it does not work

Stop and use the file way. Do not work around a sign-in error by asking for passwords or tokens in chat.
