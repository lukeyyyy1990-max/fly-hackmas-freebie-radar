#!/usr/bin/env python3
"""Freebie Radar Agent — runs on a Fly.io Sprite, speaks via Deepgram connector.

Public data only. No API key ever enters the Sprite: the Deepgram call goes
through the Sprites connector gateway (key held by Fly.io, attached outbound).
Locally / without the gateway it runs in mock mode and writes the voice script.
"""
import html, json, os, sys, urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent

def score(o, today):
    s = o["value_usd"] * 2
    s += 30 if o["no_card"] else -40          # truly free beats "free trial"
    s += 10 if o["no_wallet"] else -20
    if o.get("deadline"):
        days = (date.fromisoformat(o["deadline"]) - today).days
        if days < 0: return -999              # expired: never recommend
        s += max(0, 30 - days * 3)            # urgency
    return s

def pick(offers, today, n=5):
    ranked = sorted(offers, key=lambda o: score(o, today), reverse=True)
    chosen, cats = [], set()
    for o in ranked:                          # one per category first (diversity)
        if score(o, today) < 0: continue
        if o["category"] not in cats and len(chosen) < n:
            chosen.append(o); cats.add(o["category"])
    for o in ranked:
        if len(chosen) >= n: break
        if o not in chosen and score(o, today) >= 0: chosen.append(o)
    return chosen

def voice_script(picks, today):
    lines = [f"Freebie Radar for {today.isoformat()}. Today's top {len(picks)} truly-free picks, no card required."]
    for i, o in enumerate(picks, 1):
        lines.append(f"Number {i}: {o['name']}. {o['offer']}. Deadline: {o.get('deadline') or 'ongoing'}.")
    lines.append("Full links are in the written digest. Claim before the deadline, and never add a card you did not plan to.")
    return " ".join(lines)

def speak_via_connector(text, out_mp3):
    """POST /v1/speak through the Sprites gateway. No Authorization header:
    the gateway identifies the Sprite and attaches the stored Deepgram key."""
    base = os.environ.get("DEEPGRAM_GATEWAY_URL", "").rstrip("/")
    if not base:
        return None  # mock mode
    req = urllib.request.Request(
        f"{base}/v1/speak?model=aura-2-thalia-en&encoding=mp3",
        data=json.dumps({"text": text[:2000]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        out_mp3.write_bytes(r.read())
    return out_mp3

def main():
    today = date.today()
    offers = json.loads((ROOT / "data/offers.json").read_text())
    picks = pick(offers, today)
    script = voice_script(picks, today)
    out = ROOT / "out"; out.mkdir(exist_ok=True)

    md = [f"# 🎁 Freebie Radar — {today.isoformat()}", "",
          "Top truly-free picks (no card, no wallet). Public data only.", ""]
    for i, o in enumerate(picks, 1):
        md += [f"## {i}. {o['name']} — {o['offer']}",
               f"- Category: {o['category']} · No card: {'yes' if o['no_card'] else 'NO'} · Deadline: {o.get('deadline') or 'ongoing'}",
               f"- Why: {o['why']}", f"- Source: {o['source']}", ""]
    (out / "digest.md").write_text("\n".join(md))
    (out / "voice-script.txt").write_text(script + "\n")
    (out / "picks.json").write_text(json.dumps(
        {"date": today.isoformat(), "generated_at": datetime.now().isoformat(timespec="seconds"),
         "picks": picks}, indent=2))

    cards = "".join(
        f"<article><h2>{i}. {html.escape(o['name'])}</h2><p class='offer'>{html.escape(o['offer'])}</p>"
        f"<p>{html.escape(o['why'])}</p><p class='meta'>{html.escape(o['category'])} · "
        f"{'✅ no card' if o['no_card'] else '⚠️ card'} · deadline {o.get('deadline') or 'ongoing'}</p>"
        f"<a href='{html.escape(o['source'])}'>Official source</a></article>"
        for i, o in enumerate(picks, 1))
    (out / "demo.html").write_text(
        "<!doctype html><meta charset=utf-8><title>Freebie Radar Agent</title>"
        "<style>body{font-family:system-ui;max-width:720px;margin:2rem auto;padding:0 1rem;background:#0b1020;color:#eef}"
        "article{background:#171e38;border-radius:16px;padding:1rem 1.25rem;margin:1rem 0}"
        ".offer{font-size:1.25rem;font-weight:700}.meta{opacity:.75}a{color:#7dd3fc}</style>"
        f"<h1>🎁 Freebie Radar Agent</h1><p>{today.isoformat()} · runs on a Fly.io Sprite · "
        "voice via Deepgram Sprites connector (key never on the Sprite)</p>"
        f"{cards}<h2>🔊 Voice script</h2><p>{html.escape(script)}</p>")

    audio = speak_via_connector(script, out / "digest.mp3")
    print(f"picks={len(picks)} audio={'digest.mp3' if audio else 'mock (no DEEPGRAM_GATEWAY_URL)'}")
    for o in picks: print("-", o["name"], "|", o["offer"], "| deadline", o.get("deadline") or "ongoing")
    return 0

if __name__ == "__main__":
    sys.exit(main())
