#!/usr/bin/env python3
"""Log a solved LeetCode problem locally. No network, no LeetCode login.

Usage:
  python3 scripts/track.py --id 1 --title "Two Sum" --difficulty Easy \
      --topic "Array, Hash Table" --language python --time 18
  python3 scripts/track.py --summary
  python3 scripts/track.py --id 1 --title "Two Sum" --difficulty Easy --revisit
"""
import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "progress.json"


def load():
    if DATA.exists():
        return json.loads(DATA.read_text())
    return {"solved": [], "revisit": []}


def save(data):
    DATA.write_text(json.dumps(data, indent=2) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", type=int)
    p.add_argument("--title")
    p.add_argument("--difficulty", choices=["Easy", "Medium", "Hard"])
    p.add_argument("--topic", default="")
    p.add_argument("--language", default="")
    p.add_argument("--time", type=int, default=None, help="minutes taken")
    p.add_argument("--revisit", action="store_true")
    p.add_argument("--summary", action="store_true")
    args = p.parse_args()

    data = load()

    if args.summary:
        solved = data["solved"]
        print(f"Solved: {len(solved)}")
        print("By difficulty:", dict(Counter(s["difficulty"] for s in solved)))
        topics = Counter()
        for s in solved:
            topics.update(t.strip() for t in s.get("topics", []) if t.strip())
        print("Top topics:", dict(topics.most_common(10)))
        print(f"Revisit queue: {len(data['revisit'])}")
        for r in data["revisit"]:
            print(f"  - {r['id']}. {r['title']} ({r['difficulty']})")
        return 0

    if args.id is None or not args.title or not args.difficulty:
        p.error("--id, --title and --difficulty are required (or use --summary)")

    entry = {
        "id": args.id,
        "title": args.title,
        "difficulty": args.difficulty,
        "topics": [t.strip() for t in args.topic.split(",")] if args.topic else [],
        "language": args.language,
        "minutes": args.time,
        "date": date.today().isoformat(),
    }
    if any(s["id"] == args.id for s in data["solved"]):
        print(f"Already logged: {args.id}. {args.title}")
    else:
        data["solved"].append(entry)
        print(f"Logged: {args.id}. {args.title} ({args.difficulty})")
    if args.revisit and not any(r["id"] == args.id for r in data["revisit"]):
        data["revisit"].append(entry)
        print("Added to revisit queue.")
    save(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
