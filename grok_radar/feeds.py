"""Fetch and normalize items from RSS/Atom feeds."""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass

import feedparser

DEFAULT_FEEDS = [
    "https://hnrss.org/newest?q=AI+OR+LLM&points=50",
    "https://www.reddit.com/r/LocalLLaMA/top/.rss?t=day",
    "https://github.blog/feed/",
    "https://huggingface.co/blog/feed.xml",
]


@dataclass
class Item:
    title: str
    link: str
    source: str
    published: float
    summary: str

    @property
    def uid(self) -> str:
        return hashlib.sha1(self.link.encode()).hexdigest()[:12]


def fetch(feeds: list[str], max_age_hours: int = 24, limit: int = 40) -> list[Item]:
    cutoff = time.time() - max_age_hours * 3600
    seen: set[str] = set()
    items: list[Item] = []
    for url in feeds:
        parsed = feedparser.parse(url)
        source = parsed.feed.get("title", url)
        for e in parsed.entries:
            ts = e.get("published_parsed") or e.get("updated_parsed")
            published = time.mktime(ts) if ts else time.time()
            if published < cutoff:
                continue
            link = e.get("link", "")
            if not link or link in seen:
                continue
            seen.add(link)
            items.append(
                Item(
                    title=e.get("title", "").strip(),
                    link=link,
                    source=source,
                    published=published,
                    summary=(e.get("summary", "") or "")[:500],
                )
            )
    items.sort(key=lambda i: i.published, reverse=True)
    return items[:limit]
