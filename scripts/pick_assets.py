"""Suggest Malayalam meme clips + SFX for a beat by emotion (planning-stage helper).

Usage: python3 pick_assets.py shock [--n 6] [--character mohanlal] [--seed 1]
"""

import argparse
import json
import os
import random

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMES = os.path.join(PLUGIN_DIR, "assets", "malayalam-memes", "catalog.json")
SFX = os.path.join(PLUGIN_DIR, "assets", "malayalam-sfx", "catalog.json")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("emotion")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--character", default="")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    memes = json.load(open(MEMES, encoding="utf-8"))["items"]
    sfx = json.load(open(SFX, encoding="utf-8"))["items"]
    pool = [m for m in memes if m["emotion"] == args.emotion]
    if args.character:
        pool = [m for m in pool if args.character in m.get("characters", [])] or pool
    random.Random(args.seed).shuffle(pool)

    print(f"## Memes for '{args.emotion}' ({len(pool)} available)")
    for m in pool[: args.n]:
        print(f"- {m['id']}  {m['file']}  | {m['feel']} | {','.join(m.get('characters', []))}")
    print(f"\n## SFX for '{args.emotion}'")
    for s in [x for x in sfx if x["emotion"] == args.emotion] or ["(none mapped - skip SFX)"]:
        if isinstance(s, str):
            print(s)
        else:
            print(f"- {s['id']}  {s['file']}  {s['duration_s']}s  gain {s['suggested_gain_db']}dB | {s['use_when']}")


if __name__ == "__main__":
    main()
