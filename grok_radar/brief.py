"""Turn raw items into a ranked Chinese action brief with Grok."""
from __future__ import annotations

import json
import os

from openai import OpenAI

from .feeds import Item

SYSTEM = (
    "你是科技情报编辑。从给定新闻里挑出对独立开发者最有用的不超过8条，"
    "按重要性排序。每条输出: title(中文改写), why(为什么重要, 一句话), "
    "action(读者今天可以做什么, 一句话), score(1-10), link。"
    "只输出 JSON: {\"items\": [...]}"
)


def make_brief(items: list[Item], model: str | None = None) -> list[dict]:
    client = OpenAI(
        api_key=os.environ["XAI_API_KEY"],
        base_url=os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1"),
    )
    payload = [
        {"title": i.title, "source": i.source, "summary": i.summary, "link": i.link}
        for i in items
    ]
    resp = client.chat.completions.create(
        model=model or os.environ.get("GROK_MODEL", "grok-4"),
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    data = json.loads(resp.choices[0].message.content)
    return sorted(data.get("items", []), key=lambda x: -int(x.get("score", 0)))


def to_markdown(brief: list[dict]) -> str:
    lines = ["# 今日 AI 行动简报", ""]
    for n, b in enumerate(brief, 1):
        lines += [
            f"## {n}. {b.get('title')}  ({b.get('score')}/10)",
            f"- 为什么重要：{b.get('why')}",
            f"- 今天能做：{b.get('action')}",
            f"- 原文：{b.get('link')}",
            "",
        ]
    return "\n".join(lines)
