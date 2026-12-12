#!/usr/bin/env python3
"""Fetch LeetCode's Daily Challenge and set up today's problem folder.

Read-only, no login, no submission. Stdlib only.

Why mirrors? leetcode.com itself answers this VM's shell with a
Cloudflare 403 challenge, so the direct GraphQL endpoint is kept only
as a last-resort source (it works from networks that pass the check).
The script therefore tries, in order:

  1. alfa-leetcode-api.onrender.com/daily  (fullest: statement HTML,
     example test cases, hints, topics, likes, similar questions)
  2. leetcode-api-pied.vercel.app/daily    (statement + topics)
  3. leetcode.com/graphql, activeDailyCodingChallengeQuestion
     (also the only source that can return code snippets)

If two sources answer, the first one with a full statement wins; the
others are only a cross-check (slug + date must agree, else warn).

Usage:
  python3 scripts/daily.py            # fetch today, create the folder
  python3 scripts/daily.py --check    # fetch + print only, write nothing
  python3 scripts/daily.py --force    # re-fetch even if today is done

Writes:
  problems/<id>-<slug>/README.md     (statement, hints, test cases)
  problems/<id>-<slug>/testcases.txt (example test cases, if supplied)
  solutions/python/<id>-<slug>.py    (stub; only created if missing)
  data/daily.json                     (today's problem, overwritten daily)
  data/daily-history.jsonl            (one line per fetched day)

Idempotent: re-running on the same day does nothing unless --force,
and it never overwrites an existing solution file.
"""
import argparse
import html as html_lib
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (Leetcode_Automation; daily fetch, read-only)"}

ALFA = "https://alfa-leetcode-api.onrender.com/daily"
VERCEL = "https://leetcode-api-pied.vercel.app/daily"
GRAPHQL = "https://leetcode.com/graphql"
GRAPHQL_QUERY = """query questionOfToday {
  activeDailyCodingChallengeQuestion {
    date
    question {
      questionId questionFrontendId title titleSlug difficulty content
      topicTags { name slug }
      codeSnippets { lang langSlug code }
    }
  }
}"""


# ---------- HTML -> Markdown (stdlib only) ----------

class _MD(HTMLParser):
    """Small converter for LeetCode statement HTML: p/pre/code/strong/
    em/sup/sub/ul/ol/li/br/a. Everything else is dropped, text kept."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.in_pre = False
        self.in_code = False
        self.list_stack = []

    def _w(self, s):
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self._w("\n")
        elif tag == "br":
            self._w("\n")
        elif tag == "pre":
            self.in_pre = True
            self._w("\n```\n")
        elif tag == "code":
            self.in_code = True
            if not self.in_pre:
                self._w("`")
        elif tag in ("strong", "b"):
            self._w("**")
        elif tag in ("em", "i"):
            self._w("*")
        elif tag == "sup":
            self._w("^")
        elif tag == "ul":
            self.list_stack.append("ul")
        elif tag == "ol":
            self.list_stack.append("ol")
        elif tag == "li":
            self._w("\n- ")
        # <a>: tag dropped, link text kept as-is.

    def handle_endtag(self, tag):
        if tag == "p":
            self._w("\n")
        elif tag == "pre":
            self.in_pre = False
            self._w("\n```\n")
        elif tag == "code":
            self.in_code = False
            if not self.in_pre:
                self._w("`")
        elif tag in ("strong", "b"):
            self._w("**")
        elif tag in ("em", "i"):
            self._w("*")
        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self._w("\n")

    def handle_data(self, data):
        if self.in_pre:
            self._w(data)
        else:
            # Collapse runs of whitespace, keep single spaces.
            self._w(re.sub(r"\s+", " ", data))

    def text(self):
        s = "".join(self.out)
        s = s.replace("\u00a0", " ")
        # Tidy: no blank line right after an opening fence, max two
        # blank lines, no trailing spaces.
        s = s.replace("```\n\n", "```\n")
        s = s.replace("\n\n```", "\n```")
        s = re.sub(r"[ \t]+\n", "\n", s)
        s = re.sub(r"\n{3,}", "\n\n", s)
        return s.strip()


def html_to_md(html_text):
    p = _MD()
    p.feed(html_text or "")
    return p.text()


# ---------- fetching ----------

def _get_json(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        parsed = json.loads(r.read().decode("utf-8"))
    if not isinstance(parsed, dict):
        # alfa's free Render instance sometimes answers a cold start
        # with a bare JSON string instead of the object.
        raise ValueError(f"expected a JSON object, got {type(parsed).__name__}: "
                         f"{str(parsed)[:120]}")
    return parsed


def _parse_similar(raw):
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return []
    out = []
    for s in raw or []:
        if isinstance(s, str):
            try:
                s = json.loads(s)
            except ValueError:
                continue
        if isinstance(s, dict):
            out.append({"title": s.get("title", ""),
                        "titleSlug": s.get("titleSlug", ""),
                        "difficulty": s.get("difficulty", "")})
    return out


def _from_alfa(d):
    return {
        "date": d.get("date"),
        "questionId": str(d.get("questionId", "")),
        "questionFrontendId": str(d.get("questionFrontendId", "")),
        "title": d.get("questionTitle", ""),
        "titleSlug": d.get("titleSlug", ""),
        "difficulty": d.get("difficulty", ""),
        "content_html": d.get("question", ""),
        "topics": [t.get("name", "") for t in d.get("topicTags") or []],
        "exampleTestcases": d.get("exampleTestcases", ""),
        "hints": d.get("hints") or [],
        # alfa is inconsistent here: similarQuestions is sometimes a list
        # of objects and sometimes a JSON-encoded string of that list.
        "similar": _parse_similar(d.get("similarQuestions")),
        "likes": d.get("likes"),
        "link": d.get("questionLink")
        or f"https://leetcode.com/problems/{d.get('titleSlug', '')}/",
        "snippets": {},
        "source": "alfa-leetcode-api.onrender.com/daily",
    }


def _from_vercel(d):
    q = d.get("question") or {}
    return {
        "date": d.get("date"),
        "questionId": str(q.get("questionId", "")),
        "questionFrontendId": str(q.get("questionFrontendId", "")),
        "title": q.get("title", ""),
        "titleSlug": q.get("titleSlug", ""),
        "difficulty": q.get("difficulty", ""),
        "content_html": q.get("content", ""),
        "topics": [t.get("name", "") for t in q.get("topicTags") or []],
        "exampleTestcases": "",
        "hints": [],
        "similar": [],
        "likes": None,
        "link": "https://leetcode.com" + (d.get("link") or
              f"/problems/{q.get('titleSlug', '')}/"),
        "snippets": {},
        "source": "leetcode-api-pied.vercel.app/daily",
    }


def _from_graphql(d):
    node = (d.get("data") or {}).get("activeDailyCodingChallengeQuestion") or {}
    q = node.get("question") or {}
    return {
        "date": node.get("date"),
        "questionId": str(q.get("questionId", "")),
        "questionFrontendId": str(q.get("questionFrontendId", "")),
        "title": q.get("title", ""),
        "titleSlug": q.get("titleSlug", ""),
        "difficulty": q.get("difficulty", ""),
        "content_html": q.get("content", ""),
        "topics": [t.get("name", "") for t in q.get("topicTags") or []],
        "exampleTestcases": "",
        "hints": [],
        "similar": [],
        "likes": None,
        "link": f"https://leetcode.com/problems/{q.get('titleSlug', '')}/",
        "snippets": {s.get("langSlug", ""): s.get("code", "")
                     for s in q.get("codeSnippets") or []},
        "source": "leetcode.com/graphql",
    }


def fetch_daily():
    """Try each source; return (problem, warnings). Raises on total failure."""
    attempts, errors = [], []
    for name, fn in (
        ("alfa", lambda: _from_alfa(_get_json(ALFA))),
        ("vercel", lambda: _from_vercel(_get_json(VERCEL))),
        ("graphql", lambda: _from_graphql(_get_json(
            GRAPHQL,
            data=json.dumps({"query": GRAPHQL_QUERY}).encode(),
            headers={**UA, "Content-Type": "application/json",
                     "Referer": "https://leetcode.com/problemset/"}))),
    ):
        try:
            p = fn()
            if p["titleSlug"] and p["content_html"]:
                attempts.append(p)
            else:
                errors.append(f"{name}: empty response")
        except Exception as e:  # noqa: BLE001 - report all sources, then fail
            errors.append(f"{name}: {e}")
    if not attempts:
        raise RuntimeError("all daily sources failed: " + "; ".join(errors))
    best = attempts[0]
    warnings = []
    for other in attempts[1:]:
        if other["titleSlug"] != best["titleSlug"] or other["date"] != best["date"]:
            warnings.append(
                f"cross-check mismatch: {best['source']} says "
                f"{best['date']} {best['titleSlug']}, {other['source']} says "
                f"{other['date']} {other['titleSlug']} — using the first")
    if errors:
        warnings.append("failed sources (ignored): " + "; ".join(errors))
    # Snippets only come from GraphQL; merge them in when available.
    for other in attempts[1:]:
        if other.get("snippets"):
            best.setdefault("snippets", {}).update(other["snippets"])
    return best, warnings


# ---------- writing ----------

def slug_dir(p):
    fid = p["questionFrontendId"].zfill(4)
    return ROOT / "problems" / f"{fid}-{p['titleSlug']}"


def render_readme(p):
    lines = [
        f"# {p['questionFrontendId']}. {p['title']}",
        "",
        f"- **Difficulty:** {p['difficulty']}",
        f"- **Topics:** {', '.join(p['topics']) or '—'}",
        f"- **Link:** {p['link']}",
        f"- **Daily:** {p['date']} (source: {p['source']})",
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
        f"- File: `solutions/python/{p['questionFrontendId'].zfill(4)}-{p['titleSlug']}.py`",
        "- Notes / mistakes made:",
        "",
    ]
    return "\n".join(lines)


def render_stub(p):
    fid = p["questionFrontendId"].zfill(4)
    snippet = (p.get("snippets") or {}).get("python3") or (p.get("snippets") or {}).get("python")
    header = (f"# {fid}. {p['title']} ({p['difficulty']}) — Daily {p['date']}\n"
              f"# {p['link']}\n")
    if snippet:
        body = snippet.rstrip()
        # LeetCode starters end in a bare `def ...:` with no body, which
        # is not valid Python on its own — give it a placeholder body.
        if body.splitlines() and body.splitlines()[-1].rstrip().endswith(":"):
            body += "\n        pass  # TODO: solve"
        return header + "\n" + body + "\n"
    return (header +
            "# NOTE: the mirror APIs used for the daily fetch do not supply\n"
            "# LeetCode's editor starter code, so no signature is invented\n"
            "# here. Paste the function signature from the LeetCode editor\n"
            "# below, then solve.\n"
            "\n\nclass Solution:\n"
            "    pass  # TODO: paste the LeetCode signature, then solve\n")


def write_daily(p, force=False):
    d = slug_dir(p)
    readme = d / "README.md"
    already = (ROOT / "data" / "daily.json").exists() and \
        json.loads((ROOT / "data" / "daily.json").read_text()).get("date") == p["date"] \
        and readme.exists()
    if already and not force:
        return {"status": "already", "dir": str(d)}
    d.mkdir(parents=True, exist_ok=True)
    readme.write_text(render_readme(p))
    if p["exampleTestcases"]:
        (d / "testcases.txt").write_text(p["exampleTestcases"].strip() + "\n")
    sol = ROOT / "solutions" / "python" / \
        f"{p['questionFrontendId'].zfill(4)}-{p['titleSlug']}.py"
    sol.parent.mkdir(parents=True, exist_ok=True)
    if not sol.exists():
        sol.write_text(render_stub(p))
    record = {
        "date": p["date"],
        "questionId": p["questionId"],
        "questionFrontendId": p["questionFrontendId"],
        "title": p["title"],
        "titleSlug": p["titleSlug"],
        "difficulty": p["difficulty"],
        "topics": p["topics"],
        "link": p["link"],
        "source": p["source"],
        "problem_dir": str(d.relative_to(ROOT)),
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "daily.json").write_text(json.dumps(record, indent=2) + "\n")
    hist = ROOT / "data" / "daily-history.jsonl"
    lines = hist.read_text().splitlines() if hist.exists() else []
    if not any(json.loads(ln).get("date") == p["date"] for ln in lines if ln.strip()):
        with hist.open("a") as f:
            f.write(json.dumps(record) + "\n")
    return {"status": "created", "dir": str(d), "record": record}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fetch + print, write nothing")
    ap.add_argument("--force", action="store_true", help="re-fetch even if today is done")
    args = ap.parse_args()
    try:
        p, warnings = fetch_daily()
    except Exception as e:  # noqa: BLE001 - show the user the real failure
        print(f"daily fetch failed: {e}", file=sys.stderr)
        return 1
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(f"Today ({p['date']}): {p['questionFrontendId']}. {p['title']} "
          f"({p['difficulty']}) — {p['link']}  [via {p['source']}]")
    if p["topics"]:
        print(f"Topics: {', '.join(p['topics'])}")
    if args.check:
        print(html_to_md(p["content_html"])[:1200])
        return 0
    res = write_daily(p, force=args.force)
    if res["status"] == "already":
        print(f"Already fetched today — nothing changed: {res['dir']}")
    else:
        print(f"Created: {res['dir']}")
        print(f"Stub: solutions/python/{p['questionFrontendId'].zfill(4)}-{p['titleSlug']}.py")
        print("Record: data/daily.json (+ appended to data/daily-history.jsonl)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
