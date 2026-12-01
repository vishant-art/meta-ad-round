---
name: meta-ad-round
description: Run one daily optimisation round on a Meta ads account, judged on store sales (Shopify) divided by Meta spend over 7-day and 3-day trends. Scores the last round's moves first, reads the activity log, checks stock and live offers, then raises, trims, pauses and logs each change with its reason. Use for "run the ad round", "optimise the Meta account", "should we scale this ad set", "daily Meta check".
---

# Meta ad round

One round = check, decide, apply, log. It is built for D2C brands where the store (Shopify or similar) is the source of truth for sales and Meta is one of the channels that drives them.

## When to use

- A daily or twice-daily check on an account you are allowed to change.
- Someone asks "should we scale this?", "why did sales drop?", or "optimise the account".
- After a sale or festival ends, to clean up and return to normal settings.

Do not use it to plan a new campaign or test. Use [meta-campaign-proposal-check](https://github.com/vishant-art/meta-campaign-proposal-check) for that.

## Inputs you need

- Meta Marketing API read access (and write access if you will apply changes). Read tokens from an env var such as `META_ACCESS_TOKEN`, and keep them out of files in the repo.
- Store sales by day for the same date range and the same market (country) the ads target. For Shopify, ShopifyQL or the Admin API both work.
- The account's scope: which campaigns are yours to touch. Many accounts are shared with an in-house team or another agency.
- The target ratio (store sales / Meta spend) the business has agreed. Example: 5.0.
- Last round's change log (see "Log" below). If there is none, this is round one and step 1 is skipped.

## The judge

**Store sales for the same days / Meta spend.** Meta's own ROAS is a second view.

Why: Meta attribution over-claims on some days and lags on others. The store number is what the business banks. An ad set can show strong Meta ROAS while the account's store ratio falls, and the reverse. When the two disagree, trust the store total and use Meta to split it between ad sets.

Windows to read, in this order:
1. Last 7 full days
2. Last 3 full days
3. Yesterday
4. Today so far (read as a direction only; mornings read low because attribution lags)

## Method

### 1. Score the last round's moves first

For every change in the last change log, compare the object's spend, purchases and ratio before and after. Write one line per move: "worked", "did not work", or "too early to tell".

Undo the moves the data now says were wrong. Write the lesson down.

Why: without this step the same mistakes repeat every week. In our own scoring, +20% raises on small ad sets (1-3 purchases a day) worked only about half the time, which is where the 8-purchase rule below came from.

### 2. Pull the data in one go

- Ad set and ad daily insights for the last 8 days (`time_increment=1`), with the attribution window the business uses (for example 7-day click, 1-day view).
- Live structure: campaigns, active ad sets with budget, bid strategy, bid or ROAS floor, `updated_time`; active ads with creative body, title and link.
- Activity log: `/act_<id>/activities?since=<3 days ago>` with actor, application, object id and extra data.

Use async report jobs for insights (POST to `/insights`, poll the `report_run_id`). Many accounts sit on the lowest API access tier, where hundreds of small calls trip rate limits (error code 17). See `references/api-notes.md`.

### 3. Read who changed what

Filter the activity log to object ids inside your scope. Ignore Meta's own system rows.

- Do not change anything a human changed today.
- Do not stack a raise on a raise someone made yesterday.

Why: two people moving the same budget on the same day makes it impossible to tell which move worked, and it can double a change nobody meant to double. If you think a human change is wrong, say so to the owner; do not overwrite it.

### 4. Check offer, copy and stock

- **Live site offer.** Open the store in a real browser. Many store sites sit behind a bot check that blocks curl.
- **Live ad copy.** Scan active ads for festival or sale words (for example "Black Friday", "Diwali") and offer lines that no longer match the site ("FLAT 40% OFF" when the site now says 30%).
- **Stock of the exact product in each ad.** Take the product id from the ad link, query that product in the store, and read each variant's inventory. If the core sizes are all at zero, the ad goes off even if it is a winner. A variant set to keep selling when out of stock (made to order) is fine.

Turn off: ads for out-of-stock products, and festival or sale ads once the festival or sale has ended. Do not relaunch them later.

Why: an ad for a sold-out product spends money to send people to a page they cannot buy from. A festival ad after the festival tells the buyer the brand is not paying attention, and the offer it promises is often gone.

Note: generic "festive season" copy is not a festival ad. If old offer lines are wrong, tell the brand team. Editing a live ad resets its learning.

### 5. Decide each ad set on its own trend

Print each ad set's day-by-day numbers before deciding. `scripts/trend_reader.py` does this from a CSV (see below). Then read the shape:

| Shape | Usual move |
|---|---|
| Strong on 3d and 7d, spent its full budget yesterday, 8+ purchases in 3 days | Raise about +20% |
| Strong but did not spend its budget | Hold. Budget is not the limit, a raise does nothing |
| Strong but under 8 purchases in 3 days | Hold, judge on 7d |
| One bad day inside a good 3d and 7d | Hold |
| Down two days, recovering today | Hold or small trim |
| Zig-zag (up, down, up) | Trim to steady it; do not pause |
| Weak on 3d and 7d and still falling | Trim -20% or pause |
| Cost per purchase jumped and stays high | Cut |

These are a starting point. Decide each case on the whole picture: the shape, the volume, what the ads inside are doing, and what the account total did. Say the shape and the reason with every move.

The lessons behind the table:

- **Never cut on one bad day.** Before any pause or cut, check the 7-day and 14-day numbers. Example: a reel at 7d ratio about 4.5 with 20 purchases was paused on one weak day and had to be restored. Example: an ad set cut after a 2.4 day came back at 5.3 the next day.
- **Raise only with enough purchases.** Small ad sets with 1-3 purchases a day swing wildly (example: 1.5 one day, 20 the next). Require at least 8 purchases in the last 3 days before a raise.
- **Raise only when budget is the limit.** If the ad set did not spend its full budget yesterday, more budget changes nothing.
- **On capped campaigns the cap limits spend. The budget does not.** On a cost cap or minimum-ROAS campaign, raising the budget on an underspending set does nothing. To buy more there, loosen the cap; expect weaker buyers at the margin. Raising a ROAS floor helps sets that already convert and starves the rest.
- **Big CBOs back-load spend.** Large campaign-budget campaigns often spend under half their budget by late afternoon and finish the day near 100%. Judge pacing on full days. A 5 pm read misleads.
- **Check down before pausing up.** A weak campaign can hold one strong ad set, and a weak ad set can hold one strong ad. Pause only the weak parts.
- **Judge cheap-traffic ad sets by their effect on the account total.** Their own ratio can mislead. Example: pausing five low-ratio, high-click ad sets cut store sessions by about half and the account ratio fell from 3.0 to 2.2 the next day; they were feeding later direct purchases. Trim them gradually and compare account totals the next day.
- **Volume counts next to ratio.** A campaign that brings a third of all purchases can run a little under target. Show purchase share next to ratio.
- **Weakest call last.** Say plainly which decisions are rules (stock, festival) and which are trend calls, and which call is the weakest.

### 6. Apply

For each change:
1. Read the live value right before the change.
2. If it differs from what you expected, stop and check the activity log. Someone else may have changed it.
3. Target by id. Never look up by name. Two campaigns can share a name; a name lookup once hit an old paused copy and "restored" the live campaign to the wrong budget.
4. Dry run first, then apply.
5. Read back the new value and confirm it.

Apply a decision today if it only waits on time. If a move is planned for "tomorrow" and the data already supports it, do it now; waiting loses a day of delivery. Moves that need new data stay as written conditions ("if tonight's ratio is 5.0 or better, raise X").

Temporary changes (a looser cap for the evening, a sale-night push) get a timer or scheduled job to put them back. Do not rely on remembering.

### 7. Log

Write one change log per round (JSON or a sheet row per change):

```json
{"time": "2026-01-15T13:10", "object_id": "<ad set id>", "field": "daily_budget",
 "before": 10000, "after": 12000, "read_back": 12000,
 "reason": "3d 5.5 on 81 purchases, rising, spent 100% yesterday",
 "check": "score next round; undo if 3d falls under 4.5"}
```

Then update a short state file for the account: scope, target, what changed this round, what is held and why, what to check next round. The next round's step 1 reads this.

## Using the trend reader

```
python3 scripts/trend_reader.py daily.csv --target 4.5 --min-purchases 8 --exclude-today 2026-01-08
```

CSV columns: `date, adset_id, adset_name, spend, purchases, revenue`, plus optional `budget` and `store_sales`.

No API yet? Export from Ads Manager instead: Reports, ad set level, Breakdown > By time > Day, columns Amount spent, Purchases, Purchases conversion value and Ad set budget, then Export > CSV. The script maps those headers itself. Add a `store_sales` column by hand if you have store sales per ad set.

It prints the last 7 days per ad set, 7d and 3d ratio with purchase counts, a shape label, budget use, and a one-line read. With fewer than 3 days of data it says so and makes no call. Try it on `examples/sample_daily.csv`. Treat the read as a prompt for your own judgement. You still make the call.

## Common traps

- Judging on today's partial Meta number. It lags attribution and falls with store-wide demand in the morning.
- Pausing a whole campaign on its total without looking at the ad sets inside.
- Raising a capped campaign's budget and wondering why spend did not move.
- Raising an ad set that spent 60% of its budget.
- Missing a team member's change because the activity log filter was too narrow. Filter by the object ids in your scope.
- Leaving an evening loosening on overnight. The next morning it becomes the top spender at a poor ratio.
- Counting purchases with the wrong action type. Use one action type consistently (for example `omni_purchase`) across rounds.

## Worked example

All numbers are examples.

Account target: store ratio 5.0. Last 3 full days: store sales 15,00,000 on Meta spend 2,90,000 = 5.17. Yesterday 4.8.

Step 1, scoring: last round raised two small reels +20%. Reel A: 3d before 6.1 on 9 purchases, after 5.8 on 10: worked, keep. Reel B: before 9.0 on 4 purchases, after 1.6 on 2: did not work, undo to old budget. Lesson: B had too few purchases to judge.

Step 3: activity log shows a team member cut the retargeting campaign this morning. No changes to it today.

Step 4: two ads point to a product whose S and M sizes are at zero. Paused both. This is a stock rule, so no trend reading is needed.

Step 5:
- Catalogue ad set: 7d 5.27, 3d 5.53, 81 purchases, spent 100% yesterday, rising. Raise 10,000 to 12,000.
- Cost-cap campaign: 3d 5.9 but spent 40% of budget. Hold budget. Cap not loosened, since the account ratio is near target.
- Static ad set: 7d 3.18, 3d 1.50, falling every day. One of its three ads is at 4.9 on 6 purchases. Paused the two weak ads, kept the ad set.
- Small reel: zig-zag 3.0, 1.4, 7.0, 1.4, 5.4, 1.3, 6.7. Trimmed 3,000 to 2,500.

Weakest call: the reel trim. It may simply be noise at this volume.

## What good output looks like

A short report the account owner can read in two minutes:
- The account's store ratio for 7d, 3d and yesterday.
- Last round's moves scored, and which were undone.
- Each change: object, before, after, and the trend numbers behind it.
- Each hold, with one line of reason.
- What the brand team needs to do (stock, copy, offer).
- Which conditions are waiting on new data and when they will be checked.
