# Our rules of thumb

These are OURS. They are not Meta's rules. They are common buyer habits turned into arithmetic, so the agent does not guess. They can be wrong for your shop. The script scripts/media_buyer.py applies them, and the agent can do the same sums by hand from this file.

Two numbers come from your profile (my-business/business.json):
- Break-even cost per result = order value x profit before ads percent / 100. For leads, also x lead-to-customer percent / 100.
- Target cost per result. It must not be above break-even.

Worked example used below: order value 60, profit before ads 40 percent, so break-even is 24. Target is 18.

## 1. No verdict too early

No verdict on an ad under 7 full days, or while its ad set is in learning. The verdict is "WAIT".
Why: results jump around day to day, and Meta itself says learning ad sets are less stable.
Example: an ad has run 4 days with 2 sales. Say WAIT, not "winner".

## 2. Pause when it is very unlikely to be bad luck

Ask: if this ad really only broke even, how likely is a result this bad by pure luck? We use a Poisson probability for that. If the chance is 5 percent or less, the verdict is PAUSE.
For zero results this works out to about 3 times the break-even cost spent with nothing to show.
Example: break-even 24. The ad spent 75 and got 0 results. At break-even it would expect 3.1 results. The chance of 0 is about 4 percent. That is 5 percent or less, so PAUSE.
Counter example: spent 80 with 1 result. Chance is about 16 percent, so not PAUSE, but WATCH.

## 3. Winner

An ad is a WINNER when it has at least 10 results and there is a 10 percent chance or less that this many results came by luck if the ad really cost your target.
Example: target 18. The ad spent 90, so at target it would expect 5 results. It got 10. The chance of 10 or more by luck is about 3 percent. WINNER.
With 9 results it is not a winner, however cheap.

## 4. Keep and watch

KEEP: the cost per result is at or under break-even, but it is not a proven winner. It earns, so leave it on.
WATCH: the cost is above break-even or there are no results yet, but it could still be bad luck. Do nothing, check again next week.

## 5. Refresh

Suggest REFRESH (new ideas, not a copy) when all three happen against the week before: frequency is up 20 percent or more, link click-through rate is down 20 percent or more, and cost per result is up.
Why all three: Meta gives no frequency limit, and high frequency alone is not fatigue.
Example: frequency 2.0 to 2.5 (up 25 percent), link CTR 1.5 to 1.1 (down 27 percent), cost per result 20 to 26. REFRESH. Frequency alone going up: no action.
Before blaming fatigue, check tracking, a budget jump, stock, price and season. An agency test found a "fatigue" call that was really a campaign that had ended.

## 6. Budget steps

Raise an ad set's budget by at most 20 percent a week, and only when the whole ad set passes the winner rule, nothing in it is learning or worn out, and your weekly budget has room.
Meta gives no percent. This is a buyer habit.
Example: ad set at 50 a day. Largest step is 10, so 60 a day. Show money in normal units before the owner says yes.

## 7. When the count itself is wrong

CHECK TRACKING comes before everything else. The script says it when the whole account spent about 3 times break-even with no result at all, when Meta counts more sales than your shop had in total, or when an ad is optimized for something else than your goal.

## What these rules do not do

- They don't prove anything. With 20 ads, about one can get a wrong pause by chance, so the owner decides.

- They do not know why a result happened.
- They do not see stock, price changes or a broken site. The owner must say.
- With too few results the right answer is "not enough data".
