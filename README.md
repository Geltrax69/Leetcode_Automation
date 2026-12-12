# Leetcode_Automation

Fetches LeetCode's Daily Challenge (and an optional five-a-day prep set)
into local problem folders with a stub to solve in, and tracks real
solves locally. Python standard library only — nothing to install.

> **Read-only, by design.** This tool only *fetches and prepares*
> problems. It never logs in to LeetCode, never solves a problem, and
> never submits anything. There are no credentials anywhere in this
> repo and none are needed. The solving — and the streak — stays yours.

## What it produces

One run of `python3 scripts/daily.py` creates a folder like the real
one committed in this repo at
[`problems/1201-ugly-number-iii/`](problems/1201-ugly-number-iii/README.md)
(excerpt, verbatim):

```markdown
# 1201. Ugly Number III

- **Difficulty:** Medium
- **Topics:** Math, Binary Search, Combinatorics, Number Theory, Least Common Multiple, Euclidean Algorithm, Greatest Common Divisor, Inclusion-Exclusion Principle
- **Link:** https://leetcode.com/problems/ugly-number-iii/
- **Daily:** 2026-12-01 (source: alfa-leetcode-api.onrender.com/daily)
- **Status:** Not started
- **Likes:** 1394

## Statement

An **ugly number** is a positive integer that is divisible by `a`, `b`, or `c`.

Given four integers `n`, `a`, `b`, and `c`, return the `n^th` **ugly number**.
```

…followed in that file by the examples, constraints, hints, raw example
test cases and similar questions, plus a `testcases.txt` next to it and
an empty stub to solve in
([`solutions/python/1201-ugly-number-iii.py`](solutions/python/1201-ugly-number-iii.py)):

```python
# 1201. Ugly Number III (Medium) — Daily 2026-12-01
# https://leetcode.com/problems/ugly-number-iii/

class Solution:
    def nthUglyNumber(self, n: int, a: int, b: int, c: int) -> int:
        pass  # TODO: solve
```

The five-a-day prep also writes a checklist to `exports/` — from the
real [`exports/daily-2026-12-07.md`](exports/daily-2026-12-07.md):

```markdown
# Daily — 2026-12-07

Solve it yourself on LeetCode, then log the real solve — nothing here is solved or submitted for you.

## 2086. Minimum Number of Food Buckets to Feed the Hamsters (Medium)
```

So far it has generated 14 problem folders (dailies for 2026-12-01 →
2026-12-07 plus five-a-day sets); every solution file is still an
unsolved stub, which is exactly the point.

## Usage

```bash
# Today's Daily Challenge → problems/<id>-<slug>/ + stub + data records
python3 scripts/daily.py
python3 scripts/daily.py --check    # fetch + print only, write nothing
python3 scripts/daily.py --force    # re-fetch even if today is done

# Five-a-day prep: today's Daily (read from data/daily.json) + 4 more
python3 scripts/five_a_day.py
python3 scripts/five_a_day.py --slugs sqrtx,first-bad-version,koko-eating-bananas,capacity-to-ship-packages-within-d-days
python3 scripts/five_a_day.py --date 2026-12-02

# Log a problem you actually solved (local only, no network)
python3 scripts/track.py --id 1201 --title "Ugly Number III" \
    --difficulty Medium --topic "Math, Binary Search" \
    --language python --time 25
python3 scripts/track.py --summary
```

Re-running `daily.py` on the same day does nothing unless `--force`,
and no script ever overwrites an existing solution file.

## How the fetch works

`scripts/daily.py` tries three read-only sources in order and takes the
first one that returns a full statement; any others that answer are
only a cross-check (slug + date must agree, else it warns):

1. `alfa-leetcode-api.onrender.com/daily` — fullest: statement HTML,
   example test cases, hints, topics, likes, similar questions.
2. `leetcode-api-pied.vercel.app/daily` — statement + topics.
3. `leetcode.com/graphql` (`activeDailyCodingChallengeQuestion`) — the
   only source that can return editor starter code, but leetcode.com
   answers some networks with a Cloudflare 403, so it is the last resort.

`scripts/five_a_day.py` fetches its extra problems by slug from the
Vercel mirror first (`/problem/<slug>`), with the alfa mirror's
`/select` as fallback. Known quirks, all handled: alfa's
`similarQuestions` is sometimes a JSON string instead of a list; alfa's
free instance sometimes cold-starts (the Vercel fallback covers it);
the Vercel mirror supplies no separate `exampleTestcases`, so for
five-a-day problems the examples live in the statement rather than a
`testcases.txt`. Statement HTML is converted to Markdown with a small
stdlib `HTMLParser` converter — no third-party packages anywhere.

Where a mirror does not supply LeetCode's editor starter code, the
stub says so honestly and asks you to paste the signature from the
editor instead of inventing one (see e.g.
`solutions/python/1203-sort-items-by-groups-respecting-dependencies.py`).

## Layout and data files

- `scripts/daily.py` — fetch today's Daily, create its folder + stub
- `scripts/five_a_day.py` — prep a Daily + 4 set with a checklist
- `scripts/track.py` — log real solves, print a progress summary
- `problems/<id>-<slug>/README.md` — statement, hints, similar
  questions, and space for your approach (`problems/_template/` is the
  blank copy for manual entries)
- `problems/<id>-<slug>/testcases.txt` — raw example inputs, when the
  source supplies them
- `solutions/python/<id>-<slug>.py` — your stub/solution, never
  overwritten by the scripts
- `data/daily.json` — today's problem (overwritten daily)
- `data/daily-history.jsonl` — one line per fetched day
- `data/five-a-day-<date>.json` — each five-a-day set record
- `data/progress.json` — solved + revisit lists, written by `track.py`
  (don't edit by hand)
- `exports/` — generated daily / five-a-day checklists
- `WORKFLOW.md` — the per-problem routine and naming rules

## Setup

Python 3 (developed on 3.12), standard library only:

```bash
git clone https://github.com/Geltrax69/Leetcode_Automation.git
cd Leetcode_Automation
python3 scripts/daily.py --check   # smoke test: fetch + print, write nothing
```

## Rules this repo keeps

- **No login, no solving, no submitting.** Automating submissions of
  solutions you didn't write would fake the streak and break
  LeetCode's rules; this tool deliberately stops at preparation.
  Pattern hints in the checklists are two lines of idea, never code.
- **No credentials, ever.** Nothing here needs an account.
- Problem statements in `problems/` are LeetCode's, fetched for
  personal study and linked back to the original problem page in each
  folder. The scripts and notes are MIT-licensed (see `LICENSE`).

## Not built yet

A scheduled daily run time, a progress/streak report, fetching an
arbitrary (non-daily) problem on demand, running your solution against
the sample tests locally, and a spaced-repetition revision queue.
