# grok-news-radar

Pull AI/dev news from RSS, let **Grok** rank it, and get a short Chinese *action brief*: what happened, why it matters, and one thing you can do today. Optional delivery to a Feishu bot; runs daily on GitHub Actions.

Extracted from my larger private project CredibleSignal (信先行).

## Quick start

```bash
pip install git+https://github.com/xinxianxing/grok-news-radar
export XAI_API_KEY=...            # https://console.x.ai
grok-radar --dry-run              # just list fetched items
grok-radar --out brief.md         # Grok-ranked brief
grok-radar --feishu "$FEISHU_WEBHOOK"
```

Custom feeds: `grok-radar --feed https://example.com/rss --feed ...`

## How it works

1. `feeds.py` fetches and de-duplicates the last N hours of items.
2. `brief.py` sends them to the Grok API (OpenAI-compatible, `api.x.ai/v1`) with a JSON-mode prompt and gets back up to 8 items, each with a score, a reason and an action.
3. `deliver.py` posts the markdown to Feishu.

## Daily run

Add `XAI_API_KEY` (and optionally `FEISHU_WEBHOOK`) as repo secrets; `.github/workflows/daily.yml` runs at 09:00 Asia/Shanghai and uploads `brief.md` as an artifact.

## Roadmap

- X / WeChat delivery (already in CredibleSignal)
- Grok Live Search as a source
- Dedup across days

MIT
