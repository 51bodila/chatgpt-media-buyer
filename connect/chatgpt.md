# Connect ChatGPT (only if your plan allows it)

## Who can add the connector

OpenAI's help page says: "Custom MCP server connections and full MCP support are available for ChatGPT Business and Enterprise/Edu customers on ChatGPT web." https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt (read 19 Dec 2026)
On Business, only admins or owners can create it.

That page does not name Plus or Pro. We did not test them. If you are on Plus or Pro, do not count on the connector. Use the file way: connect/export-file.md. It works on every plan.

## Steps for Business and Enterprise/Edu

From Meta's help page https://www.facebook.com/business/help/1456422242197840 and OpenAI's page above. Not tested by us on a live account.

1. In ChatGPT on the web, open Plugins, then add a custom MCP server. Accept the risk warning.
2. Server address: https://mcp.facebook.com/ads
3. Leave the advanced and sign-in settings blank.
4. Press Connect and log in with the Facebook profile that has the ad account.
5. Read the permissions. Save.
6. Ask: "What ad accounts do I have access to?"

Menu names may differ. If you get stuck, show the agent a screenshot.

## Keep it look only

ChatGPT lets you review each call. Say no to anything that is not a read. The blocked and allowed tool lists in connect/claude.md apply here too. See rules/safety.md.

## Limits

- Some ad accounts are not available for the connector. Reconnecting will not change that.
- We found no scheduled-task support proven for Meta tools in ChatGPT. Do not promise that.
