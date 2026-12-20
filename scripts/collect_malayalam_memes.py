"""Collect 500+ unique Malayalam pop-culture meme GIFs/MP4s and SVG stickers with emotion/feel metadata."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(PLUGIN_DIR, "assets", "malayalam-memes")
MP4_DIR = os.path.join(OUT_DIR, "mp4")
SVG_DIR = os.path.join(OUT_DIR, "svg")
CATALOG_PATH = os.path.join(OUT_DIR, "catalog.json")
LOCAL_SVG_SRC = os.environ.get("LOCAL_SVG_SRC", SVG_DIR)

TARGET_MIN = 550
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}

# (tenor_search_slug, default_emotion, default_feel)
QUERIES: list[tuple[str, str, str]] = [
    # Broad Malayalam pop culture
    ("malayalam-meme", "laugh", "classic Malayalam viral reaction"),
    ("malayalam-comedy", "laugh", "lighthearted funny Malayalam comedy"),
    ("malayalam-reaction", "shock", "expressive Malayalam reaction"),
    ("malayalam-sticker", "laugh", "punchy Malayalam sticker energy"),
    ("malayalam-dialogue", "roast", "iconic Malayalam movie dialogue"),
    ("malayalam-troll", "roast", "sarcastic troll reaction"),
    # Emotions
    ("malayalam-laugh", "laugh", "cracking up / uncontrollable laughter"),
    ("malayalam-funny", "laugh", "hilarious everyday humor"),
    ("malayalam-shocked", "shock", "dramatic stunned disbelief"),
    ("malayalam-confused", "confused", "lost / zero clue what just happened"),
    ("malayalam-angry", "anger", "heated frustration / rage"),
    ("malayalam-sad", "sad", "heartbroken / disappointed vibe"),
    ("malayalam-crying", "sad", "dramatic crying / pain"),
    ("malayalam-fear", "panic", "scared / panic alarm reaction"),
    ("malayalam-dance", "celebrate", "joyful celebration dance"),
    ("malayalam-mass", "flex", "heroic mass swag entry"),
    ("malayalam-thug", "flex", "savage thug-life comeback"),
    ("malayalam-sarcasm", "roast", "dry deadpan sarcasm"),
    ("malayalam-respect", "respect", "salute / genuine appreciation"),
    ("malayalam-waiting", "waiting", "awkwardly waiting / loading"),
    ("malayalam-excited", "excited", "hyped / super excited"),
    ("malayalam-super", "celebrate", "awesome / poli approval"),
    ("malayalam-bye", "chill", "casual exit / walking away"),
    ("malayalam-tea", "chill", "relaxed chaya break / gossip"),
    ("malayalam-ok", "smirk", "cool confident nod / okay"),
    ("malayalam-no", "skeptic", "firm nope / rejecting nonsense"),
    ("malayalam-clap", "celebrate", "slow clap / impressed applause"),
    # Iconic Malayalam cinema & comedy legends
    ("mohanlal-comedy", "laugh", "Mohanlal classic comedic timing"),
    ("mohanlal-mass", "flex", "Mohanlal iconic mass swag"),
    ("mohanlal-shock", "shock", "Mohanlal stunned reaction"),
    ("mammootty-comedy", "laugh", "Mammootty playful comedic moment"),
    ("mammootty-mass", "flex", "Mammootty royal mass aura"),
    ("salim-kumar-comedy", "laugh", "Salim Kumar legendary meme expression"),
    ("salim-kumar-sad", "sad", "Salim Kumar dramatic heartbreak"),
    ("jagathy-comedy", "confused", "Jagathy Sreekumar expressive comedy"),
    ("sreenivasan-comedy", "roast", "Sreenivasan sharp satirical roast"),
    ("suraj-venjaramoodu", "laugh", "Suraj Venjaramoodu deadpan humor"),
    ("harishree-ashokan", "laugh", "Harishree Ashokan slapstick comedy"),
    ("innocent-comedy", "confused", "Innocent classic bewildered humor"),
    ("mukesh-comedy", "smirk", "Mukesh witty sarcastic banter"),
    ("dileep-comedy", "laugh", "Dileep energetic comedic reaction"),
    ("fahadh-faasil", "smirk", "Fahadh Faasil intense subtle reaction"),
    ("basil-joseph", "laugh", "Basil Joseph wholesome chaos"),
    ("karikku-comedy", "laugh", "Karikku relatable modern Malayalam humor"),
    ("kumbalangi-nights", "chill", "Kumbalangi Nights nostalgic meme"),
    ("premam-malayalam", "celebrate", "Premam mass youth energy"),
    ("prithviraj-meme", "smirk", "Prithviraj confident reaction"),
    ("nivin-pauly", "laugh", "Nivin Pauly charming boy-next-door humor"),
    ("dulquer-salmaan", "flex", "Dulquer Salmaan stylish reaction"),
    ("tovino-thomas", "excited", "Tovino Thomas energetic hype"),
]

EMOTION_RULES: list[tuple[str, str, list[str]]] = [
    ("panic", "panic / alarm / scared reaction", ["panic", "fear", "scared", "run", "help", "horror", "ghost", "safe-alla", "danger", "shock-run"]),
    ("shock", "dramatic shock / disbelief", ["shock", "omg", "what", "why", "huh", "wow", "surprise", "unbelievable", "jaw", "stunned"]),
    ("confused", "confused / zero clue / brain freeze", ["confus", "manasil", "understand", "think", "doubt", "question", "loading", "math", "lost", "blank"]),
    ("roast", "deadpan roast / sarcastic burn", ["roast", "sarcasm", "sarcastic", "troll", "burn", "udaayippu", "fake", "lies", "shariyakki", "clown", "dialogue", "died"]),
    ("anger", "angry / frustrated / fed up", ["angry", "anger", "mad", "rage", "irritat", "annoy", "fight", "slap", "kill", "frustrat", "adi"]),
    ("sad", "sad / crying / disappointed", ["sad", "cry", "crying", "pain", "alone", "depress", "sorry", "tear", "heart", "broken", "dead", "rip"]),
    ("facepalm", "facepalm / cringe / disappointment", ["facepalm", "cringe", "disappoint", "sigh", "done", "seriously", "bruh", "oh-no", "fail"]),
    ("skeptic", "skeptical / suspicious / nope", ["nope", "no-", "-no", "illusion", "doubt", "suspicious", "side-eye", "nah", "stop", "false"]),
    ("celebrate", "celebration / hyped approval", ["dance", "party", "celebrat", "clap", "applause", "poli", "super", "win", "happy", "joy", "yay", "cheer"]),
    ("flex", "mass swag / confident flex", ["mass", "swag", "thug", "boss", "hero", "entry", "gang", "cool", "fire", "king", "savage", "sigma"]),
    ("respect", "salute / admiration / respect", ["respect", "salute", "namaskaram", "bow", "legend", "great", "proud", "thank", "thanks"]),
    ("excited", "excited / hyped energy", ["excit", "hype", "lit", "energy", "jump", "lets-go", "ready", "power"]),
    ("waiting", "waiting / impatient / loading", ["wait", "loading", "time", "sleep", "bore", "slow", "hours", "later", "clock"]),
    ("chill", "chill / relaxed / casual vibe", ["chaya", "tea", "coffee", "chill", "relax", "bye", "walk", "peace", "vibe", "morning", "night"]),
    ("smirk", "smirk / knowing smile / witty nod", ["smirk", "wink", "smile", "okay", "ok-", "nod", "nice", "yes", "agree", "done", "easy"]),
    ("laugh", "laughing / hilarious reaction", ["laugh", "lol", "haha", "funny", "comedy", "joke", "grin", "chiri", "meme"]),
]

CHARACTER_TOKENS: dict[str, list[str]] = {
    "mohanlal": ["mohanlal", "lalettan", "lal"],
    "mammootty": ["mammootty", "mammukka", "ikku"],
    "salim-kumar": ["salim-kumar", "salimkumar", "manavalan", "kannan-srank"],
    "jagathy": ["jagathy", "sreekumar"],
    "sreenivasan": ["sreenivasan", "dasan", "vijayan"],
    "suraj": ["suraj", "venjaramoodu", "dashamoolam", "damu"],
    "harishree-ashokan": ["harishree", "ashokan", "ramanan"],
    "innocent": ["innocent", "kittunni"],
    "mukesh": ["mukesh"],
    "dileep": ["dileep", "cid-moosa"],
    "fahadh": ["fahadh", "fafa", "shammi"],
    "basil": ["basil"],
    "karikku": ["karikku", "lollan", "george"],
    "kumbalangi": ["kumbalangi", "saji", "bobby"],
    "premam": ["premam", "george"],
    "prithviraj": ["prithviraj", "raju"],
    "nivin": ["nivin", "pauly"],
    "dulquer": ["dulquer", "dq"],
    "tovino": ["tovino"],
}

LOCAL_SVG_META: dict[str, tuple[str, str]] = {
    "eppo-shariyakki": ("smirk", "overconfident AI/dev smirk — I'll fix it right now (probably)"),
    "onnum-manasilayilla": ("confused", "total confusion — legacy codebase brain freeze"),
    "illusion-anu": ("skeptic", "skeptical reality check — it's all an illusion"),
    "safe-alla-mone": ("panic", "high-alert warning — not safe, run!"),
    "udaayippu": ("roast", "savage hype detector — top-tier marketing BS"),
    "poli-real-work": ("celebrate", "approved hype — clean, real work starts now"),
    "chaya-break": ("chill", "casual chaya break while compiling"),
    "js-died-again": ("roast", "deadpan breaking news — JavaScript died again"),
}


def _classify(slug: str, default_emotion: str, default_feel: str) -> tuple[str, str, list[str]]:
    """Infer emotion, feel description, and actor/character tags from a Tenor slug."""
    low = slug.lower()
    emotion, feel = default_emotion, default_feel
    for emo, emo_feel, keywords in EMOTION_RULES:
        if any(k in low for k in keywords):
            emotion = emo
            feel = f"{emo_feel} ({slug.replace('-', ' ')})"
            break
    chars = [name for name, toks in CHARACTER_TOKENS.items() if any(t in low for t in toks)]
    return emotion, feel, chars


def _fetch_tenor_candidates(query_slug: str) -> list[tuple[str, str, str]]:
    """Fetch unique Tenor MP4 candidates from public search HTML: (hash_id, mp4_url, slug)."""
    url = f"https://tenor.com/search/{urllib.parse.quote(query_slug)}-gifs"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as exc:
        print(f"[warn] search failed for {query_slug}: {exc}")
        return []

    matches = re.findall(
        r"https://media\.tenor\.com/([A-Za-z0-9_-]{8,})/([A-Za-z0-9_.-]+\.mp4)",
        html,
    )
    by_hash: dict[str, tuple[str, str, str]] = {}
    for media_key, filename in matches:
        # First 11 chars uniquely identify the Tenor GIF across quality variants (AAAPo vs AAAP1).
        clip_hash = media_key[:11]
        full_url = f"https://media.tenor.com/{media_key}/{filename}"
        slug = filename[:-4]
        prev = by_hash.get(clip_hash)
        # Prefer AAAPo (compact crisp H.264 MP4) over larger/alternate encodings.
        if prev is None or ("AAAPo" in media_key and "AAAPo" not in prev[1]):
            by_hash[clip_hash] = (clip_hash, full_url, slug)
    return list(by_hash.values())


def _download_mp4(item: dict) -> dict | None:
    """Download one MP4 reaction clip to assets/malayalam-memes/mp4/<emotion>/<hash>.mp4."""
    emo_dir = os.path.join(MP4_DIR, item["emotion"])
    os.makedirs(emo_dir, exist_ok=True)
    rel_path = os.path.join("mp4", item["emotion"], f"{item['id']}.mp4")
    abs_path = os.path.join(OUT_DIR, rel_path)
    if os.path.exists(abs_path) and os.path.getsize(abs_path) > 1024:
        item["file"] = rel_path
        item["bytes"] = os.path.getsize(abs_path)
        return item

    try:
        req = urllib.request.Request(item["url"], headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        if len(data) < 1024:
            return None
        with open(abs_path, "wb") as f:
            f.write(data)
        item["file"] = rel_path
        item["bytes"] = len(data)
        return item
    except Exception:
        return None


def _copy_local_svgs() -> list[dict]:
    """Copy local Malayalam SVG meme stickers into the plugin catalog."""
    os.makedirs(SVG_DIR, exist_ok=True)
    entries: list[dict] = []
    if not os.path.isdir(LOCAL_SVG_SRC):
        return entries
    for fname in sorted(os.listdir(LOCAL_SVG_SRC)):
        if not fname.endswith(".svg"):
            continue
        stem = fname[:-4]
        src = os.path.join(LOCAL_SVG_SRC, fname)
        rel = os.path.join("svg", fname)
        dst = os.path.join(OUT_DIR, rel)
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copy2(src, dst)
        emo, feel = LOCAL_SVG_META.get(stem, ("roast", f"Malayalam meme sticker: {stem}"))
        entries.append({
            "id": f"svg-{stem}",
            "file": rel,
            "type": "svg",
            "source": "local-svg",
            "emotion": emo,
            "feel": feel,
            "characters": [],
            "query": "local-svg",
            "slug": stem,
            "url": "",
            "bytes": os.path.getsize(dst),
        })
    return entries


def main() -> None:
    os.makedirs(MP4_DIR, exist_ok=True)
    svg_entries = _copy_local_svgs()
    print(f"[svg] Copied {len(svg_entries)} local Malayalam SVG stickers")

    seen_hashes: set[str] = set()
    candidates: list[dict] = []

    for query_slug, def_emo, def_feel in QUERIES:
        found = _fetch_tenor_candidates(query_slug)
        added = 0
        for clip_hash, mp4_url, slug in found:
            if clip_hash in seen_hashes:
                continue
            seen_hashes.add(clip_hash)
            emo, feel, chars = _classify(slug, def_emo, def_feel)
            candidates.append({
                "id": clip_hash,
                "type": "mp4",
                "source": "tenor",
                "emotion": emo,
                "feel": feel,
                "characters": chars,
                "query": query_slug,
                "slug": slug,
                "url": mp4_url,
            })
            added += 1
        print(f"[search] {query_slug:<24} -> +{added} unique (total candidates={len(candidates)})")
        if len(candidates) >= TARGET_MIN + 120:
            break

    print(f"[dl] Downloading up to {TARGET_MIN} MP4 clips with 12 threads...")
    downloaded: list[dict] = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(_download_mp4, c) for c in candidates[: TARGET_MIN + 80]]
        for fut in as_completed(futures):
            res = fut.result()
            if res is not None:
                downloaded.append(res)
                if len(downloaded) % 50 == 0:
                    print(f"[dl]   {len(downloaded)} downloaded...")
                if len(downloaded) >= TARGET_MIN:
                    break

    all_items = svg_entries + sorted(downloaded, key=lambda x: (x["emotion"], x["id"]))
    emo_counts = dict(Counter(x["emotion"] for x in all_items).most_common())
    char_counts = dict(Counter(c for x in all_items for c in x.get("characters", [])).most_common())
    total_mb = round(sum(x.get("bytes", 0) for x in all_items) / (1024 * 1024), 2)

    catalog = {
        "name": "Malayalam Pop-Culture Memes & Stickers",
        "total": len(all_items),
        "total_size_mb": total_mb,
        "by_type": dict(Counter(x["type"] for x in all_items)),
        "by_emotion": emo_counts,
        "by_character": char_counts,
        "items": all_items,
    }
    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

    print(f"[done] Saved {len(all_items)} items ({total_mb} MB) -> {CATALOG_PATH}")
    print(f"[stats] Emotions: {emo_counts}")
    if len(all_items) < 500:
        sys.exit(2)


if __name__ == "__main__":
    main()
