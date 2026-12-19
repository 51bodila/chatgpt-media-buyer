---
name: ad-creative
description: Use when the owner needs new Meta ads or wants feedback on a video or image. Makes really different concepts with hook, text, headline, size and safe-zone brief, a ready image prompt and an ad name, and marks claims needing proof.
---

# Ad creative

## When
After campaign-plan and competitor-research, or when weekly-decisions says REFRESH or asks for new test ads.

## Read first
- my-business/business.json: facts_allowed_in_ads, claims_not_allowed, special_category
- my-business/competitor-research.md if it exists
- Winners: ads marked WINNER in my-business/reports/ (latest)
- templates/creative-brief.md (the format to fill)
- .agents/skills/policy-check/SKILL.md (run it on every concept before showing it as ready)

## Steps
1. Ask how many concepts the plan can carry (python scripts/media_buyer.py plan). Default 3 to 5.
2. Make concepts that are really different: a different person or situation, a different reason to buy, a different offer or proof. Not the same ad with new words. Meta says: "When multiple ads look or feel alike, these are seen as variations of the same creative." (https://business.meta.com/news/demystifying-creative-diversification/) So ten near copies are one test.
3. If winners exist, build from what made them win (angle, hook type, proof), not from their exact wording. One new idea per concept.
4. For each concept fill templates/creative-brief.md.
5. Mark every claim that needs proof with [PROOF NEEDED: what the owner must show]. A claim not in facts_allowed_in_ads gets that mark. A claim in claims_not_allowed is dropped.
6. Run policy-check on each concept. Show only pass or fix results as ready. Ask items stay marked.

## Sizes and safe zones (Meta says, from Meta's Ads Guide)
- Facebook Feed image or video: 4:5, 1440x1800. https://www.facebook.com/business/ads-guide/update/image/facebook-feed
- Reels and other 9:16: 1440x2560. Meta says: "Consider leaving at least 14% of the top, 35% of the bottom, and 6% on each side of your asset free from text, logos, or other important creative elements." It is advice, not a rejection rule. https://www.facebook.com/business/ads-guide/update/video/instagram-reels
- Stories exact sizes are not confirmed. Use the 9:16 numbers above and tell the owner to check the placement preview in Ads Manager.
- Text limits: use short text. Feed shows about 50 to 150 characters of main text and a headline near 27 characters (Meta's guide). Longer text is cut off.

## Image prompts
Write one ready prompt per concept for an image tool. Rules:
- Use the owner's real product photo as the reference. Say "keep the product exactly as in the photo".
- No invented people reviewing the product, no fake results, no fake before and after.
- No text inside the generated image. Add text later in a design tool, inside the safe zone.
- Ask for 4:5 and 9:16 versions.

## Reviewing the owner's video or image
When the owner gives a file: check the first 3 seconds (is there a hook), sound off (are there captions), size and safe zone, the product is clear, claims and proof, then policy-check. Reply with 3 to 5 plain fixes, most important first. If you cannot see the file, say so and ask for 3 screenshots (start, middle, end).

## Ad name
YYMMDD_concept_angle_hook_format_maker_offer_vN
Example: 261219_summer-set_reviews_h03_9x16-video_ai_bundle20_v1
Maker is Human, AI or Hybrid, so you can compare later. This is Our rule of thumb, not a Meta standard. Never rename an ad after launch.

## Limits
- AI ads are not proven to sell better. One vendor-run test found click rates about equal (0.76% AI, 0.65% human, matched pairs about equal) and gave no cost per sale. Never say AI ads win.
- If an image is made or heavily edited with AI, tell the owner it may get an "AI info" label.
- You never upload, publish or pay. The owner does that in Ads Manager.
