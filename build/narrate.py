#!/usr/bin/env python3
"""Record one narration clip per vCO slide, in the deck's established voice.

Voice identified by pitch from the original clips: en-US-AvaNeural at -3%,
median fundamental frequency about 203 Hz.
"""
import asyncio
import json
import os
import subprocess
import sys

import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
AUDIO = os.path.join(SITE, "audio")
FFPROBE = "/Users/mohamadammarayass/.local/bin/ffprobe"
VOICE, RATE = "en-US-AvaNeural", "-3%"


def dur(p):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", p],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


async def say(text, path):
    c = edge_tts.Communicate(text, VOICE, rate=RATE)
    got = 0
    with open(path, "wb") as fh:
        async for ch in c.stream():
            if ch["type"] == "audio":
                fh.write(ch["data"])
                got += len(ch["data"])
    assert got > 2000, (path, got)


def main():
    os.makedirs(AUDIO, exist_ok=True)
    slides = json.load(open(os.path.join(SITE, "slides.json")))
    only = sys.argv[1:]
    total = 0.0
    for s in slides:
        path = os.path.join(AUDIO, f"slide-{s['id']}.mp3")
        if only and s["id"] not in only:
            if os.path.exists(path):
                total += dur(path)
            continue
        asyncio.run(say(s["narration"], path))
        d = dur(path)
        total += d
        words = len(s["narration"].split())
        print(f"  slide-{s['id']}  {d:6.2f}s  {words:4d} words  {words / d * 60:5.1f} wpm")
    print(f"\n{len(slides)} clips, {total / 60:.1f} minutes of narration")
    return 0


if __name__ == "__main__":
    sys.exit(main())
