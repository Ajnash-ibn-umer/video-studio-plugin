"""Download 12 Malayalam pop-culture SFX clips (MyInstants) and write an emotion-mapped catalog.json."""

import json
import os
import subprocess
import urllib.request

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PLUGIN_DIR, "assets", "malayalam-sfx")
BASE_URL = "https://www.myinstants.com/media/sounds/"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

# id, source slug, title, emotion, feel, use_when, gain_db
SFX = [
    ("ayyoo-mammootty", "ayyyooo-by-mamooty", "Ayyoo (Mammootty)", "shock", "sudden dismay / oh no", "hook shock, a bad number or failure reveal", -3),
    ("ayyoo-jagathy", "ayyyooo-by-jagatii", "Ayyoo (Jagathy)", "panic", "comic panic wail", "RAM/crash/cost panic beats", -3),
    ("mohanlal-entry", "thakida-thakida-mohanlal-entry", "Thakida Thakida (Mohanlal entry)", "flex", "heroic mass entrance", "hero reveal, winner tool/framework entry", -4),
    ("mohanlal-mass", "mohanlal-mass-dialogue", "Mohanlal mass dialogue", "flex", "confident swagger", "final verdict / strong claim", -4),
    ("kerala-bus-horn", "kerala-bus-horn", "Kerala bus horn", "alert", "loud attention horn", "scene transition, warning, 'move aside' beat", -5),
    ("enthu-seyyum-mallayya", "enthu-seyyum-mallayya", "Enthu seyyum mallayya", "helpless", "resigned helplessness", "unavoidable problem, legacy-code despair", -3),
    ("eda-chetta", "eda-chetteee", "Eda Chetta", "call-out", "calling someone out", "addressing the viewer / a bad practice", -3),
    ("suresh-gopi-hype", "sureshgopi-hyping", "Suresh Gopi hyping", "excited", "over-the-top hype", "hype build before reveal", -4),
    ("salim-kumar-english", "salim-kumar-english", "Salim Kumar English", "laugh", "deadpan comic absurdity", "roast beat, absurd claim", -3),
    ("dhamu-entho-engane", "dhamu-entho-engane", "Dhamu: Entho engane", "confused", "bewildered 'how?'", "confusing architecture / unexplained behavior", -3),
    ("yashodaa-jagathy", "yashodaa-jagathy", "Yashodaa (Jagathy)", "shock", "dramatic overreaction", "comic overreaction to a big surprise", -3),
    ("nigesh", "nigeshhh", "Nigeshhh", "laugh", "meme punchline", "quick punchline tag after a joke", -4),
]


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    items = []
    for sid, slug, title, emotion, feel, use_when, gain in SFX:
        rel = f"{sid}.mp3"
        dst = os.path.join(OUT_DIR, rel)
        if not os.path.exists(dst) or os.path.getsize(dst) < 1024:
            req = urllib.request.Request(BASE_URL + slug + ".mp3", headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            with open(dst, "wb") as f:
                f.write(data)
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], text=True
        ).strip())
        items.append({
            "id": sid, "file": rel, "title": title, "emotion": emotion, "feel": feel,
            "use_when": use_when, "duration_s": round(dur, 2), "suggested_gain_db": gain,
            "source": BASE_URL + slug + ".mp3",
        })
        print(f"[sfx] {sid:<22} {dur:5.2f}s  {emotion}")

    catalog = {
        "name": "Malayalam Pop-Culture SFX",
        "total": len(items),
        "usage": "Use sparingly: only on emotionally required beats (max 1 SFX per beat, ~25-40% of beats). Duck under VO.",
        "items": items,
    }
    with open(os.path.join(OUT_DIR, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    print(f"[done] {len(items)} SFX -> {OUT_DIR}/catalog.json")


if __name__ == "__main__":
    main()
