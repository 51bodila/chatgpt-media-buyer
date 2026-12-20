# Connect ChatGPT to Meta's official connector (look only, only some plans)

The exported file (connect/export-file.md) is the default and works on every plan. Nothing here is tested by us on a live account.

## What the vendors say (read 20 Dec 2026)

- OpenAI (https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt): custom MCP server connections and full MCP support are available for ChatGPT Business and Enterprise/Edu customers on ChatGPT web.
- Business: only admins and owners can create and publish. Enterprise/Edu: admins and owners, and admins can give selected members permission with RBAC.
- That page does not name Free, Plus or Pro, and it states no price. If you are on one of those, do not count on the connector. Use the file way.
- Meta's help page lists ChatGPT as supported. Meta says there is no additional cost from Meta, and your AI tool's own subscription terms still apply. Open beta, not all ad accounts have access.

## Steps (Business, Enterprise/Edu)

1. In ChatGPT on the web open Plugins, press the plus button, choose Add custom MCP server.
2. Name: "Meta ads". Connection: https://mcp.facebook.com/ads
3. Leave the advanced and sign-in settings blank. Tick the risk warning box.
4. Press Connect and log in with the Facebook profile that has the ad account.
5. Read the permissions and save.
6. Ask: "What ad accounts do I have access to?"

Menu names may differ. If you get stuck, show the agent a screenshot.

## Make it look only

OpenAI says Enterprise/Edu admins can turn actions off (Admin Console, Plugins, Manage Legacy Apps, Tool control). For Business we could not confirm a per-tool switch on that page. ChatGPT may ask before write actions, but it says some are decided by context, so do not rely on that.

1. Best lock for every plan: Meta's own rule. Meta Business Suite, Settings, Integrations, Ads MCP server, block creating campaigns and editing budgets. This needs full control of the business portfolio and may not be shown to you yet.
2. The agent lists the tools it sees first, uses only names from connect/look-only-tools.json (allow list), and never calls a name from the block list.
3. If it cannot confirm that write tools are blocked (Tool control or Meta rule), it stops and you use the file way.

## Limits

- Some ad accounts are not available to the connector. Reconnecting does not change that.
- OpenAI says deep research can use custom apps for read actions only. We found no proof that scheduled tasks work with Meta tools.
