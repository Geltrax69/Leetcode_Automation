# Leetcode_Automation — Workflow

## One problem

1. Copy `problems/_template/` to `problems/<id>-<slug>/` (e.g. `0001-two-sum/`).
2. Fill in `README.md` in that folder: statement, constraints, examples, your approach.
3. Write the solution in `solutions/<language>/<id>-<slug>.<ext>`.
4. Log it:
   ```bash
   python3 scripts/track.py --id 1 --title "Two Sum" --difficulty Easy --topic "Array, Hash Table" --language python
   ```
5. If it was hard / worth revisiting, add `--revisit` — it goes on the revision queue.

## Daily problem

```bash
python3 scripts/daily.py            # fetch today, create the folder
python3 scripts/daily.py --check    # fetch + print only, write nothing
python3 scripts/daily.py --force    # re-fetch even if today is done
```

Today (2026-12-01) is already fetched: **1201. Ugly Number III
(Medium)** — `problems/1201-ugly-number-iii/`, stub in
`solutions/python/1201-ugly-number-iii.py`. Solve it there, then log
it with `scripts/track.py` (see README). A daily schedule for the
fetch (what time?) is still to be picked.

## Naming

- Problem folders: `<4-digit-id>-<slug>`, e.g. `0001-two-sum`, `0217-contains-duplicate`
- Solution files: same slug, e.g. `solutions/python/0001-two-sum.py`
- Difficulty: `Easy` / `Medium` / `Hard` (exact case, so the summary counts work)

## Data

- `data/progress.json` is the single source of truth for what's solved. Don't edit it by hand — use `scripts/track.py`.
- `data/lists/` holds curated lists (NeetCode 150, Blind 75, topic lists, company lists) as plain `.md` / `.json` — add one when you pick a list to follow.

## What this workspace does NOT do (yet)

- No fetching from leetcode.com, no login, no submission. Those need your explicit choice of method + scope first (see README "What to decide next").
