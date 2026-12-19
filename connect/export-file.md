# Connect with a file (the default for everybody)

This works with Codex, ChatGPT and Claude, on every plan. You export a report from Ads Manager and give the file to the agent. The agent reads it and changes nothing. The file holds spend numbers only, no customer names.

If you are not sure which way to connect, use this one.

## What to export

Ad level, two files:
1. File one: the last 7 full days. Do not include today.
2. File two: the 7 days before that. The agent uses it to see what changed.

Format: csv or xlsx. Either is fine.

Check the account time zone and currency at the top of Ads Manager before you export. Tell the agent both.

## Columns to include

Include these if your Ads Manager has them. Names can differ a little, so use the closest match.

- Reporting starts, Reporting ends
- Campaign name, Ad set name, Ad name
- Delivery (status)
- Amount spent
- Ad set budget, Ad set budget type (needed to suggest an exact new budget)
- Attribution setting
- Impressions, Reach, Frequency
- Results, Result indicator, Cost per result
- Link clicks, CTR (link click-through rate), CPC (cost per link click), CPM
- For a shop: Purchases, Purchase conversion value, Purchase ROAS
- For leads: Leads, Cost per lead

Do not use a breakdown (age, gender, placement) in these two files. Keep one row per ad.

## Steps

Our steps come from third-party guides, not from Meta's own help page, so the menu names on your screen may differ. We did not check them on a live account.

1. Open Ads Manager and pick the right ad account.
2. Open the Ads tab (the ad level).
3. Set the date range to the last 7 full days.
4. Open Columns and choose the columns above.
5. Use Export, then choose csv or xlsx.
6. Repeat with the 7 days before, and save it as a second file.
7. Give both files to the agent and say which one is the newer week.

## If you get stuck

Menu labels change from account to account. Take a screenshot of what you see and show it to the agent. It will tell you which button to press next. If a column is missing, say so. The agent will work with what it has and say what it could not check.

## Limits

- A file is a snapshot. It does not update.
- Some columns, such as age and gender, do not export as columns. That is fine for this repo.
- An empty Purchases or Leads cell next to ads that do have numbers means none were recorded, and the script counts it as zero. If the cell is empty for every ad, check tracking first.
