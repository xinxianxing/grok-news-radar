"""grok-radar: AI news -> Grok-ranked Chinese action brief."""
from __future__ import annotations

import argparse
import os
import sys

from . import brief as b
from . import deliver, feeds


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="grok-radar", description=__doc__)
    p.add_argument("--feed", action="append", help="RSS/Atom URL (repeatable)")
    p.add_argument("--hours", type=int, default=24, help="look-back window")
    p.add_argument("--limit", type=int, default=40, help="max items sent to Grok")
    p.add_argument("--model", help="Grok model id (default env GROK_MODEL or grok-4)")
    p.add_argument("--out", help="write markdown to this file")
    p.add_argument("--feishu", default=os.environ.get("FEISHU_WEBHOOK"), help="Feishu bot webhook")
    p.add_argument("--dry-run", action="store_true", help="only list fetched items")
    a = p.parse_args(argv)

    items = feeds.fetch(a.feed or feeds.DEFAULT_FEEDS, a.hours, a.limit)
    if not items:
        print("no items in window", file=sys.stderr)
        return 1
    if a.dry_run:
        for i in items:
            print(f"- {i.title}  [{i.source}]  {i.link}")
        return 0

    md = b.to_markdown(b.make_brief(items, a.model))
    print(md)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(md)
    if a.feishu:
        deliver.feishu(a.feishu, md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
