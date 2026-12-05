"""Optional delivery targets."""
from __future__ import annotations

import requests


def feishu(webhook: str, text: str) -> None:
    r = requests.post(webhook, json={"msg_type": "text", "content": {"text": text}}, timeout=15)
    r.raise_for_status()
