# Leetcode_Automation

Workspace for LeetCode practice + automation.
Created 2026-12-01. Name kept exactly as requested (`Leetcode_Automation`).

Empty scaffold for now — no spec, repo, or automation target attached yet.
Tell me what to automate and I'll build it here.

## Layout

- `problems/` — one folder per problem (`0001-two-sum/` etc.); `problems/_template/` is the blank copy to start from
- `solutions/` — solved code, by language: `python/`, `javascript/`, `typescript/`, `java/`, `cpp/`
- `scripts/` — automation helpers (`track.py` logs a solved problem locally, no network, no LeetCode login)
- `data/` — local progress + problem lists (`progress.json`, `lists/`)
- `docs/` — notes, patterns, plans
- `assets/` — source assets / screenshots
- `exports/` — finished outputs (sheets, reports)
- `cache/` — caches (never `/tmp`)
- `tmp/` — temporary files (persistent disk; `/tmp` is only 512 MB)

## Quick start

```bash
# Log a solved problem (local only)
python3 scripts/track.py --id 1 --title "Two Sum" --difficulty Easy --topic "Array, Hash Table" --language python --time 18

# See progress
python3 scripts/track.py --summary
```

## Daily problem automation — BUILT 2026-12-01

```bash
python3 scripts/daily.py            # fetch today, create the folder
python3 scripts/daily.py --check    # fetch + print only, write nothing
python3 scripts/daily.py --force    # re-fetch even if today is done
```

Read-only, no login, no submission. Fetches today's Daily Challenge
and creates `problems/<id>-<slug>/README.md` (statement, hints, test
cases, similar questions), `testcases.txt`, a Python stub in
`solutions/python/`, and records it in `data/daily.json` +
`data/daily-history.jsonl`. Re-running the same day does nothing;
it never overwrites an existing solution file.

**Sources, in order:** alfa-leetcode-api.onrender.com/daily, then
leetcode-api-pied.vercel.app/daily, then leetcode.com/graphql (the
only source that returns editor starter code). First source with a
full statement wins; the others cross-check slug + date.
**Known quirks (verified live):** leetcode.com answers this VM's shell
with a Cloudflare 403, so direct GraphQL only works intermittently
here; alfa's `similarQuestions` is sometimes a JSON string instead of
a list (handled); alfa's free instance sometimes cold-starts (the
Vercel fallback covers it). Today's problem was cross-checked on three
sources: alfa + Vercel mirrors agree, and the leetcode.com page text
matches them.

## Five-a-day prep — BUILT 2026-12-01

```bash
python3 scripts/five_a_day.py                 # today's set (Daily + 4)
python3 scripts/five_a_day.py --slugs 1-two-sum,217-contains-duplicate
```

Read-only, no login, no submission — it only *prepares* problems for
you to solve yourself. Fetches 4 extra problems by slug (default set
is a binary-search day built around the Daily), creates their
`problems/` folders + real-signature Python stubs, and writes a
copyable checklist to `exports/five-a-day-<date>.md` with a 2-line
pattern hint per problem and the `track.py` command to log each real
solve. The Daily itself is read from `data/daily.json`, not re-fetched.
Source: Vercel mirror `leetcode-api-pied.vercel.app/problem/<slug>`
(alfa `/select` is the fallback; it rate-limits this IP). Known limit:
the Vercel mirror supplies no separate `exampleTestcases`, so the
examples live in the statement, not in a `testcases.txt`.

## What to decide next

Pick one (or more) and I'll build it:

1. ~~Daily problem~~ — done, see above. Still open: a daily schedule (what time should it run?).
2. **Progress tracker** — streak, topic-wise counts, weak-topic list, weekly report in `exports/`.
3. **Problem fetcher (any problem, not just daily)** — pull a statement + test cases into `problems/`.
4. **Solution runner** — run your solution against the problem's sample tests locally.
5. **Revision scheduler** — spaced repetition queue from `data/progress.json`.

**Not built, on purpose:** solving problems for you and submitting
them as you to keep a streak. See "Rules" below.

## Rules

- No LeetCode credentials in this workspace, ever. If an automation needs a login, it goes through the secure flow, not a file. Never paste credentials in chat.
- No auto-submit, and no solving-for-you. An automation that submits
  solutions you didn't write, to keep a streak alive, would be
  submitting work as yours that isn't — it breaks LeetCode's rules,
  risks your account being flagged/banned, and the streak would be
  fake anyway. What this workspace *will* automate: fetching and
  preparing problems, reminding you, running *your* solution against
  sample tests locally, tracking real solves, and (only a solution
  you wrote, only on your explicit word each time) submitting it.
- Originals preserved: problem statements are notes, solutions are yours.
