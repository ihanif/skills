# Outbound pipeline

One pipeline, one config per business (`brightmoor.toml`, `kitebrook.toml`). Python 3.12, standard library plus `requests`.

| Step | Script | What it does |
|---|---|---|
| 1. Signals | `signals.py` | Reads job boards (Adzuna API) for posts that show a need, plus the seed list `data/seed_<biz>.tsv`. Writes candidate rows. |
| 2. Leads | `leads.py` | Dedupes rows into `data/leads_<biz>.tsv`. Every lead needs `evidence_of_need` and a `source_url`, or it is dropped. |
| 3. Draft | `draft.py` | Runs `claude -p` once per lead with the business's offer and the banned-claims list. Writes `outbox/<biz>/<org>.md`. |
| 4. Push | `push_drafts.py` | Puts each approved draft into Gmail Drafts with an OAuth token that has the `gmail.compose` scope. |
| 5. Send | you | You read the draft in Gmail and send it yourself. Then set `status` to `sent` in the lead row. |

Follow-ups are manual today. I want them drafted on a schedule.

There is no CRM yet; the lead TSV is the record of every touch.
