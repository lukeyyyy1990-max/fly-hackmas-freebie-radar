# 🎁 Freebie Radar Agent — Fly.io Hack-mas 2026

A personal agent that lives on a **Fly.io Sprite** and finds truly-free
developer offers (no card, no wallet, deadline-checked), ranks the top 5,
writes a digest, and **reads it aloud through the Deepgram Sprites connector**.

## Why this fits Hack-mas
- ✅ Runs on a Sprite (hardware-isolated Linux computer)
- ✅ Uses at least one Sprites connector: **Deepgram** (`POST /v1/speak` TTS).
  The API key is stored by Fly.io and attached by the gateway outbound —
  it never enters the Sprite, the code, or this repo.
- ✅ Built during Hack-mas (Dec 26, 2026 – Jan 1, 2027)

## Guardrails (the point of the agent)
- Public data only; no personal data, no accounts, no secrets in code.
- Expired offers are dropped even if valuable. Card-required "free trials"
  are heavily penalized. Every pick links its official source.
- Runs inside Fly's no-card welcome credit ($1 / 7 days). No card is ever
  added, so there is no overage path: when credit ends, resources stop.

## Run it
Locally (mock voice, writes script + digest + demo page):
```sh
python3 agent.py
open out/demo.html
```

On a Sprite (real voice):
```sh
# 1. In the Fly.io dashboard: organization → Connectors → Add connector → Deepgram,
#    paste your Deepgram project key there (never into the Sprite), grant this Sprite access.
# 2. Inside the Sprite, find the gateway URL:
sprite-env connectors find deepgram   # use connector.gateway_base_url
# 3. Run:
DEEPGRAM_GATEWAY_URL="<gateway_base_url>" python3 agent.py   # writes out/digest.mp3
```
Gateway form: `http://sprite.internal/v1/gateway/<provider>/<connection_id>` (Sprites 2)
or `https://api.sprites.dev/v1/gateway/<provider>/<connection_id>` (Sprites 1).
No `Authorization` header — the gateway identifies the Sprite and adds the key.

## Output
- `out/digest.md` — written top-5 with sources
- `out/demo.html` — demo page
- `out/voice-script.txt` — what the agent says
- `out/digest.mp3` — Deepgram voice (Sprite + connector only)
- `out/picks.json` — machine-readable picks

## Demo script (30s)
1. "Every day I hunt free developer offers — but only truly free: no card."
2. Show `python3 agent.py` → top 5, expired $999 offer filtered out.
3. Play `digest.mp3`: the Sprite speaks via Deepgram, key never on the box.
4. Show demo page with official source links and deadlines.
