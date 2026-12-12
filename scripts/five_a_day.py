#!/usr/bin/env python3
"""Prep the honest 5-a-day set: today's Daily + 4 extra problems.

Read-only, no login, no submission. Stdlib only. This prepares
problems for the user to solve himself — it never solves or submits
anything. That is the whole point: the streak stays real.

Default set for 2026-12-01 (binary-search day, built around the Daily
1201. Ugly Number III, which is itself binary search + math):
  69   sqrtx                              (Easy)
  278  first-bad-version                  (Easy)
  875  koko-eating-bananas                (Medium)
  1011 capacity-to-ship-packages-within-d-days (Medium)

Usage:
  python3 scripts/five_a_day.py                  # today's default set
  python3 scripts/five_a_day.py --slugs 1-two-sum,217-contains-duplicate
  python3 scripts/five_a_day.py --date 2026-12-02

Sources: leetcode-api-pied.vercel.app/problem/<slug> first
(alfa-leetcode-api.onrender.com/select is the fallback; it rate-limits
this IP, so a failure there is reported, not retried in a loop).

Writes (never overwrites an existing solution file):
  problems/<id>-<slug>/README.md     (statement, hints, similar)
  solutions/python/<id>-<slug>.py    (real editor signature when the
                                       mirror supplies one, else an
                                       honest TODO stub)
  data/five-a-day-<date>.json         (the 5-problem set record)
  exports/five-a-day-<date>.md        (copyable checklist for the day)

The Daily itself is NOT re-fetched here; it is read from
data/daily.json, which scripts/daily.py already wrote.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from daily import html_to_md  # noqa: E402  (reuse the statement converter)

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (Leetcode_Automation; five-a-day prep, read-only)"}

DEFAULT_SLUGS = [
    "sqrtx",
    "first-bad-version",
    "koko-eating-bananas",
    "capacity-to-ship-packages-within-d-days",
]

# Pattern-level hints only — the idea in 2 lines, never the code.
HINTS = {
    "sqrtx": ("Binary search on the answer. The predicate x*x <= n is "
              "monotonic, so find the largest x with x*x <= n."),
    "first-bad-version": ("Binary search on the version range. isBadVersion "
                          "is the predicate — find the first True. Classic "
                          "'first true' shape."),
    "koko-eating-bananas": ("Binary search on the eating speed k. 'Can finish "
                            "in h hours at speed k' is monotonic in k. Hours "
                            "for one pile = ceil(pile / k)."),
    "capacity-to-ship-packages-within-d-days": ("Binary search on the ship "
                            "capacity. 'Can ship within D days at capacity C' "
                            "is monotonic. Count days by greedily filling each "
                            "day up to C."),
    "ugly-number-iii": ("Binary search on the answer n. Count numbers <= n "
                        "divisible by a, b or c with inclusion-exclusion "
                        "using LCMs: count(a)+count(b)+count(c)-count(lcm "
                        "pairs)+count(lcm of all three)."),
    "number-of-provinces": ("Union-Find (or DFS) on the adjacency matrix. "
                            "Union i and j whenever isConnected[i][j] is 1; "
                            "the answer is the number of disjoint sets left."),
    "redundant-connection": ("Union-Find over the edges in order. The first "
                             "edge whose endpoints are already in the same "
                             "set is the redundant one — return it."),
    "smallest-string-with-swaps": ("Union-Find over the swappable index "
                                   "pairs. Each connected component's indices "
                                   "can be freely rearranged, so sort each "
                                   "component's characters and place them "
                                   "back at its sorted indices."),
    "course-schedule": ("Build the graph from the prerequisites and count "
                        "indegrees. Kahn's BFS: process zero-indegree "
                        "courses and count them — if the count is less than "
                        "numCourses, a cycle exists."),
    "course-schedule-ii": ("Same Kahn's topological sort as Course Schedule, "
                           "but record the order courses are processed — "
                           "that order is the answer, or empty if a cycle "
                           "leaves courses unprocessed."),
    "sort-items-by-groups-respecting-dependencies": ("Two topological sorts: "
                        "one over items (respecting beforeItems), one over "
                        "groups. Give every -1 item its own fresh group "
                        "first, then order groups and lay out each group's "
                        "items in topo order."),
}


def _get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def _parse_similar(raw):
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return []
    out = []
    for s in raw or []:
        if isinstance(s, dict):
            out.append({"title": s.get("title", ""),
                        "titleSlug": s.get("titleSlug", ""),
                        "difficulty": s.get("difficulty", "")})
    return out


def fetch_problem(slug):
    """Fetch one problem by slug. Returns a daily.py-shaped dict."""
    errors = []
    try:
        d = _get_json(f"https://leetcode-api-pied.vercel.app/problem/{slug}")
        if d.get("title") and d.get("content"):
            return {
                "questionId": str(d.get("questionId", "")),
                "questionFrontendId": str(d.get("questionFrontendId", "")),
                "title": d.get("title", ""),
                "titleSlug": slug,
                "difficulty": d.get("difficulty", ""),
                "content_html": d.get("content", ""),
                "topics": [t.get("name", "") for t in d.get("topicTags") or []],
                "exampleTestcases": d.get("exampleTestcases") or "",
                "hints": d.get("hints") or [],
                "similar": _parse_similar(d.get("similarQuestions")),
                "likes": d.get("likes"),
                "link": d.get("url")
                or f"https://leetcode.com/problems/{slug}/",
                "snippets": {s.get("langSlug", ""): s.get("code", "")
                             for s in d.get("codeSnippets") or []},
                "source": "leetcode-api-pied.vercel.app/problem",
            }
        errors.append("vercel: empty response")
    except Exception as e:  # noqa: BLE001 - report, then try the fallback
        errors.append(f"vercel: {e}")
    try:
        d = _get_json(f"https://alfa-leetcode-api.onrender.com/select?titleSlug={slug}")
        if d.get("title") and d.get("content"):
            return {
                "questionId": str(d.get("questionId", "")),
                "questionFrontendId": str(d.get("questionFrontendId", "")),
                "title": d.get("title", ""),
                "titleSlug": slug,
                "difficulty": d.get("difficulty", ""),
                "content_html": d.get("content", ""),
                "topics": [t.get("name", "") for t in d.get("topicTags") or []],
                "exampleTestcases": d.get("exampleTestcases") or "",
                "hints": d.get("hints") or [],
                "similar": _parse_similar(d.get("similarQuestions")),
                "likes": d.get("likes"),
                "link": f"https://leetcode.com/problems/{slug}/",
                "snippets": {s.get("langSlug", ""): s.get("code", "")
                             for s in d.get("codeSnippets") or []},
                "source": "alfa-leetcode-api.onrender.com/select",
            }
        errors.append("alfa: empty response")
    except Exception as e:  # noqa: BLE001 - report, then fail for this slug
        errors.append(f"alfa: {e}")
    raise RuntimeError(f"{slug}: all sources failed: " + "; ".join(errors))


def render_readme(p, day):
    fid = p["questionFrontendId"].zfill(4)
    lines = [
        f"# {fid}. {p['title']}",
        "",
        f"- **Difficulty:** {p['difficulty']}",
        f"- **Topics:** {', '.join(p['topics']) or '—'}",
        f"- **Link:** {p['link']}",
        f"- **Five-a-day:** {day} (source: {p['source']})",
        "- **Status:** Not started",
    ]
    if p.get("likes") is not None:
        lines.append(f"- **Likes:** {p['likes']}")
    lines += ["", "## Statement", "", html_to_md(p["content_html"]), ""]
    if p["hints"]:
        lines += ["## Hints", ""]
        for i, h in enumerate(p["hints"], 1):
            lines.append(f"{i}. {html_to_md(h)}")
        lines.append("")
    if p["exampleTestcases"]:
        lines += ["## Example test cases (raw input lines)", "",
                  "```", p["exampleTestcases"].strip(), "```", ""]
    else:
        lines += ["## Example test cases",
                  "",
                  "Not supplied by this mirror — see the examples in the "
                  "statement above.",
                  ""]
    if p["similar"]:
        lines += ["## Similar questions", ""]
        for s in p["similar"]:
            lines.append(f"- {s['title']} ({s['difficulty']}) — "
                         f"https://leetcode.com/problems/{s['titleSlug']}/")
        lines.append("")
    lines += [
        "## Approach",
        "",
        "- Pattern:",
        "- Time:",
        "- Space:",
        "",
        "## Solution",
        "",
        f"- File: `solutions/python/{fid}-{p['titleSlug']}.py`",
        "- Notes / mistakes made:",
        "",
    ]
    return "\n".join(lines)


def render_stub(p, day):
    fid = p["questionFrontendId"].zfill(4)
    snippet = (p.get("snippets") or {}).get("python3") or (p.get("snippets") or {}).get("python")
    header = (f"# {fid}. {p['title']} ({p['difficulty']}) — Five-a-day {day}\n"
              f"# {p['link']}\n")
    if snippet:
        body = snippet.rstrip()
        if body.splitlines() and body.splitlines()[-1].rstrip().endswith(":"):
            body += "\n        pass  # TODO: solve"
        return header + "\n" + body + "\n"
    return (header +
            "# NOTE: the mirror used for this fetch does not supply\n"
            "# LeetCode's editor starter code, so no signature is invented\n"
            "# here. Paste the function signature from the LeetCode editor\n"
            "# below, then solve.\n"
            "\n\nclass Solution:\n"
            "    pass  # TODO: paste the LeetCode signature, then solve\n")


def write_problem(p, day):
    fid = p["questionFrontendId"].zfill(4)
    d = ROOT / "problems" / f"{fid}-{p['titleSlug']}"
    d.mkdir(parents=True, exist_ok=True)
    readme = d / "README.md"
    if not readme.exists():
        readme.write_text(render_readme(p, day))
    sol = ROOT / "solutions" / "python" / f"{fid}-{p['titleSlug']}.py"
    sol.parent.mkdir(parents=True, exist_ok=True)
    if not sol.exists():
        sol.write_text(render_stub(p, day))
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", default=",".join(DEFAULT_SLUGS),
                    help="comma-separated problem slugs (default: today's set)")
    ap.add_argument("--date", default=date.today().isoformat(),
                    help="five-a-day date, YYYY-MM-DD (default: today)")
    ap.add_argument("--theme", default="Binary Search",
                    help="theme label for the set record and checklist")
    args = ap.parse_args()
    day = args.date

    daily_path = ROOT / "data" / "daily.json"
    if not daily_path.exists():
        print("error: data/daily.json missing — run scripts/daily.py first",
              file=sys.stderr)
        return 1
    daily_rec = json.loads(daily_path.read_text())
    if daily_rec.get("date") != day:
        print(f"warning: data/daily.json is for {daily_rec.get('date')}, "
              f"not {day} — using it anyway as problem 5", file=sys.stderr)

    problems, failures = [], []
    for slug in [s.strip() for s in args.slugs.split(",") if s.strip()]:
        try:
            p = fetch_problem(slug)
            write_problem(p, day)
            problems.append(p)
            print(f"Ready: {p['questionFrontendId']}. {p['title']} "
                  f"({p['difficulty']}) — {p['link']}  [via {p['source']}]")
        except Exception as e:  # noqa: BLE001 - one bad slug must not kill the set
            failures.append(str(e))
            print(f"FAILED: {e}", file=sys.stderr)

    # The day's set: the 4 prepped problems in solve order, Daily last
    # (hardest). The Daily folder/stub already exist from daily.py.
    order = sorted(problems, key=lambda p: (p["difficulty"] != "Easy",
                                            int(p["questionFrontendId"])))
    daily_entry = {
        "questionFrontendId": daily_rec["questionFrontendId"],
        "title": daily_rec["title"],
        "titleSlug": daily_rec["titleSlug"],
        "difficulty": daily_rec["difficulty"],
        "topics": daily_rec["topics"],
        "link": daily_rec["link"],
        "problem_dir": daily_rec["problem_dir"],
    }
    five = [{
        "questionFrontendId": p["questionFrontendId"],
        "title": p["title"],
        "titleSlug": p["titleSlug"],
        "difficulty": p["difficulty"],
        "topics": p["topics"],
        "link": p["link"],
        "problem_dir": f"problems/{p['questionFrontendId'].zfill(4)}-{p['titleSlug']}",
        "hint": HINTS.get(p["titleSlug"], ""),
    } for p in order] + [{
        **daily_entry,
        "hint": HINTS.get(daily_entry["titleSlug"], ""),
    }]

    record = {"date": day, "theme": args.theme,
              "problems": five, "failed": failures}
    (ROOT / "data" / f"five-a-day-{day}.json").write_text(
        json.dumps(record, indent=2) + "\n")

    lines = [f"# Five-a-day — {day} ({args.theme})", "",
             "Solve them yourself, in order. Tick each one off and log it "
             "when it's really solved on LeetCode — the streak only counts "
             "real solves.",
             ""]
    for i, p in enumerate(five, 1):
        lines += [
            f"## {i}. {p['questionFrontendId']}. {p['title']} ({p['difficulty']})",
            "",
            f"- Link: {p['link']}",
            f"- Folder: `{p['problem_dir']}` — stub in "
            f"`solutions/python/{p['questionFrontendId'].zfill(4)}-{p['titleSlug']}.py`",
            f"- Topics: {', '.join(p['topics']) or '—'}",
            f"- Idea (2 lines, not the answer): {p['hint'] or '—'}",
            "",
            "Log a real solve with:",
            "",
            "```",
            f"python3 scripts/track.py --id {int(p['questionFrontendId'])} "
            f"--title \"{p['title']}\" --difficulty {p['difficulty']} "
            f"--topic \"{', '.join(p['topics'])}\" --language python",
            "```",
            "",
        ]
    if failures:
        lines += ["## Failed to fetch", "",
                  "\n".join(f"- {f}" for f in failures), ""]
    lines += ["---", "",
              "No auto-solve, no auto-submit, no login — by design.",
              ""]
    (ROOT / "exports").mkdir(exist_ok=True)
    (ROOT / "exports" / f"five-a-day-{day}.md").write_text("\n".join(lines))
    print(f"Set record: data/five-a-day-{day}.json")
    print(f"Checklist: exports/five-a-day-{day}.md")
    if failures:
        print(f"{len(failures)} fetch(es) failed — the set is short; "
              "re-run later for the missing slug(s).", file=sys.stderr)
    return 0 if not failures else 2


if __name__ == "__main__":
    sys.exit(main())
