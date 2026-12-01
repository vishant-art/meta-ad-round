# Meta Marketing API notes for the ad round

Read the token from an env var (for example `META_ACCESS_TOKEN`). Use a read-only token for pulls and a separate write token only in the apply step.

## Insights: use async report jobs

On the lowest API access tier, many small insights calls hit rate limits (error code 17). Ask for everything in one job per level:

```
POST /act_<ACCOUNT_ID>/insights
  level=adset            (repeat with level=ad)
  time_increment=1
  time_range={"since":"<8 days ago>","until":"<today>"}
  fields=adset_id,adset_name,campaign_id,spend,actions,action_values,purchase_roas
  action_attribution_windows=["7d_click","1d_view"]
  filtering=[{"field":"campaign.name","operator":"CONTAIN","value":"<scope prefix>"}]
-> returns report_run_id

GET /<report_run_id>            poll until async_status = "Job Completed"
GET /<report_run_id>/insights   page through results
```

Pick one purchase action type (for example `omni_purchase`) and use it every round.

## Live structure

```
GET /act_<ACCOUNT_ID>/adsets?filtering=[{"field":"effective_status","operator":"IN","value":["ACTIVE"]}]
  fields=id,name,campaign_id,daily_budget,lifetime_budget,bid_strategy,bid_amount,bid_constraints,updated_time
GET /act_<ACCOUNT_ID>/ads?...fields=id,name,adset_id,creative{body,title,object_story_spec,asset_feed_spec}
```

Budgets come back in the account currency's minor unit (cents or paise). For most currencies (USD, EUR, INR) divide by 100 before you compare; currencies with no minor unit (JPY, KRW) need no division. Check the account currency first.

## Activity log

```
GET /act_<ACCOUNT_ID>/activities?since=<unix time 3 days ago>
  fields=event_time,actor_name,application_name,object_id,object_name,event_type,extra_data
```

Filter to object ids in your scope. `extra_data` holds old and new values for budget and status changes.

## Apply with read-back

```
GET  /<adset_id>?fields=daily_budget          read live value
     compare with the expected value; stop if different
POST /<adset_id>  daily_budget=<new>          apply
GET  /<adset_id>?fields=daily_budget          read back and log
```

Always by id. Never look up an object by name before a write.
