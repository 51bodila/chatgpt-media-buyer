# Connect Claude to Meta's official connector (look only)

This is the second way in. The exported file (connect/export-file.md) stays the default and needs no setup. Use the connector only if you want the agent to read the account directly. Nothing here is tested by us on a live account.

## What the vendors say (read 20 Dec 2026)

- Server address: https://mcp.facebook.com/ads
- Meta's help page (https://www.facebook.com/business/help/1456422242197840): works with Claude, ChatGPT and Perplexity without your own Meta app. You need access to one ad account and an AI app plan that includes custom connectors. Some AI apps offer custom connectors only on certain plans or need an admin to turn them on.
- Price: Meta's page says "There's no additional cost from Meta to connect. Your AI tool's own subscription terms still apply." (https://www.facebook.com/business/tools/ads-mcp-server). The connector is in open beta, and Meta says not all ad accounts have access yet.
- Claude plans: Claude's help page (https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) says custom connectors are available on Free, Pro, Max, Ultra, Team and Enterprise plans. Free users are limited to one custom connector. Team: only Owners and Primary Owners can add one. Enterprise: Owners, Primary Owners and custom roles with Manage access to Libraries.
- Claude's page names no price for connectors. What your plan costs is on Anthropic's own plan page, which we did not read.

## Steps

1. Claude Pro or Max: open Connectors, click "+ Add", then "Add custom connector". Team and Enterprise: an owner adds it first in Organization settings, Connectors, then each person connects.
2. Paste the server address. Leave the advanced and sign-in settings blank.
3. Press Connect and log in with the Facebook profile that has the ad account.
4. Choose the Pages and accounts if asked. Read the permissions and save.
5. In a new chat turn the connector on (the "+" button, then Connectors).
6. Ask: "What ad accounts do I have access to?"

## Make it look only (all three steps)

Meta does not label tools as read or write. The split is ours: connect/look-only-tools.json, one allow list and one block list.

1. Meta's own rule (works in any app): in Meta Business Suite, Settings, Integrations, Ads MCP server, block actions such as creating campaigns and editing budgets. You need full control of the business portfolio, and Meta says you may not see this page yet.
2. Tool settings in Claude: Claude's page only mentions approval requests and "Allow always". It does not describe a per-tool block for this connector. Never click "Allow always" on a tool from the block list.
3. The agent lists the tools it sees first. It uses only names from the allow list. If it sees any name from the block list, it asks you to confirm the Meta rule from step 1 is on. If it cannot confirm that write tools are blocked, it stops and you use the file way.

## Warning from Meta

Meta says an agent can directly call anything your granted permissions allow, without asking you first. That is why the locks above matter more than a promise in the prompt. See rules/safety.md.

## Disconnect

Remove the connector in Claude. Then remove "Ads MCP server" in Facebook Business integrations.
