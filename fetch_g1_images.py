#!/usr/bin/env python3
"""
自動為 G1 全部 277 個單字下載高解析度實景／插畫圖片到 g1/img/<word>.jpg。
資料來源：Wikimedia Commons 免費公開圖庫（無需 API Key）。
使用方式：
  1. 在此資料夾執行： python fetch_g1_images.py
  2. 建議可選安裝 Pillow 以自動壓縮為適合手機顯示的尺寸： pip install pillow
  3. 下載完成後直接重新開啟網頁（或重新部署到 GitHub Pages），即可在半個螢幕大圖卡中顯示。
  4. 若某張圖不夠精準，直接用你喜歡的圖片覆蓋 g1/img/<單字>.jpg（或 .png / .webp）即可。
"""
import json, os, time, urllib.parse, urllib.request
from pathlib import Path

WORDS = [
  "apple",
  "ax",
  "bag",
  "fan",
  "ham",
  "hat",
  "man",
  "mat",
  "sat",
  "bib",
  "fill",
  "fish",
  "fit",
  "hid",
  "hit",
  "ill",
  "lid",
  "six",
  "at",
  "go",
  "grass",
  "look",
  "near",
  "see",
  "something",
  "walk",
  "box",
  "cot",
  "dots",
  "fox",
  "hog",
  "hot",
  "log",
  "mop",
  "top",
  "cannot",
  "get",
  "here",
  "want",
  "pretty",
  "them",
  "three",
  "two",
  "one",
  "back",
  "everywhere",
  "like",
  "play",
  "say",
  "stop",
  "sun",
  "with",
  "bed",
  "egg",
  "fed",
  "hen",
  "jet",
  "met",
  "net",
  "pen",
  "pet",
  "ten",
  "down",
  "find_out",
  "look_down",
  "look_out",
  "what",
  "big",
  "has",
  "sleep",
  "this",
  "bus",
  "cup",
  "cut",
  "duck",
  "hug",
  "jug",
  "mud",
  "nuts",
  "rug",
  "tub",
  "could",
  "had",
  "his",
  "saw",
  "was",
  "bird",
  "go_away",
  "home",
  "mother",
  "nest",
  "be",
  "do",
  "friend",
  "think",
  "went",
  "cane",
  "cape",
  "cave",
  "gate",
  "lake",
  "mane",
  "rake",
  "safe",
  "tape",
  "vase",
  "bike",
  "dive",
  "fire",
  "five",
  "hive",
  "kite",
  "line",
  "nine",
  "pine",
  "tire",
  "frog",
  "funny",
  "water",
  "but",
  "can_t",
  "come_out",
  "into",
  "now",
  "some",
  "rope",
  "poke",
  "cone",
  "note",
  "robe",
  "hole",
  "hose",
  "pole",
  "nose",
  "again",
  "cold",
  "went_away",
  "where",
  "cube",
  "cute",
  "flute",
  "mule",
  "ruler",
  "tube",
  "tune",
  "next",
  "ran_out",
  "ran_up",
  "too",
  "get_out",
  "her",
  "live",
  "squirrel",
  "that",
  "wave",
  "bone",
  "meow",
  "running",
  "string",
  "tent",
  "late",
  "rule",
  "bake",
  "save",
  "rose",
  "bat",
  "around",
  "ball",
  "faster",
  "way",
  "coming",
  "look_up",
  "bee",
  "skate",
  "skip",
  "sled",
  "slide",
  "smell",
  "smile",
  "smoke",
  "stem",
  "step",
  "stone",
  "come_down",
  "tree",
  "turtle",
  "flowers",
  "very_fast",
  "scale",
  "scare",
  "snake",
  "snap",
  "snip",
  "spell",
  "spill",
  "spin",
  "spoke",
  "swim",
  "flag",
  "flame",
  "flat",
  "flip",
  "plane",
  "plate",
  "plug",
  "plum",
  "go_back",
  "go_up",
  "tag",
  "then",
  "blade",
  "clam",
  "clap",
  "class",
  "clip",
  "club",
  "glad",
  "glass",
  "globe",
  "eat",
  "new",
  "try",
  "day",
  "roll_over",
  "other",
  "went_down",
  "went_up",
  "bride",
  "frame",
  "grab",
  "grade",
  "grape",
  "graze",
  "grill",
  "grin",
  "all_at_once",
  "find",
  "stay",
  "game",
  "go_out",
  "jump_onto",
  "made",
  "trip",
  "trap",
  "prize",
  "crib",
  "drip",
  "crab",
  "dress",
  "drill",
  "drum",
  "both",
  "a_pretty_day",
  "fast",
  "found",
  "give_it_back",
  "must",
  "thing",
  "toy",
  "mask",
  "desk",
  "tusk",
  "list",
  "cost",
  "fist",
  "cast",
  "crust",
  "vest",
  "chest",
  "lost",
  "ask",
  "behind",
  "drink",
  "elf",
  "house",
  "knew",
  "milk"
]

OUT_DIR = Path(__file__).parent / "g1" / "img"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST = Path(__file__).parent / "g1" / "img" / "manifest.js"

UA = "EagleWordListImageFetcher/1.0 (https://kuanzung.github.io/eagle-world-list/)"

try:
    from PIL import Image
    import io
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

def search_commons_image(query):
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File:
        "gsrlimit": "8",
        "gsrsearch": f"{query} filetype:bitmap",
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "800",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    pages = list((data.get("query") or {}).get("pages", {}).values())
    # 優先挑選寬高適中、非 SVG/PDF 的 JPG/PNG
    best = None
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w, h = info.get("width", 0), info.get("height", 0)
        if w < 300 or h < 200:
            continue
        title = p.get("title", "").lower()
        if any(bad in title for bad in ("logo", "icon", "flag_of", "coat_of_arms", "map", "chart", "diagram", "stamp")):
            continue
        thumb = info.get("thumburl") or info.get("url")
        if thumb:
            best = thumb
            break
    return best

def save_image(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = resp.read()
    if HAS_PIL:
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        img.thumbnail((800, 800))
        img.save(dest, "JPEG", quality=82, optimize=True)
    else:
        dest.write_bytes(raw)

def write_manifest():
    items = {}
    for p in sorted(OUT_DIR.iterdir()):
        if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
            items[p.stem] = p.name
    MANIFEST.write_text(
        "window.LOCAL_IMAGES = " + json.dumps(items, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"已更新圖片清單：{len(items)} 張 → {MANIFEST}")

def main():
    done = 0
    miss = []
    for i, slug_word in enumerate(WORDS, 1):
        dest = OUT_DIR / f"{slug_word}.jpg"
        if dest.exists() or (OUT_DIR / f"{slug_word}.png").exists() or (OUT_DIR / f"{slug_word}.webp").exists():
            done += 1
            continue
        q = slug_word.replace("_", " ")
        try:
            img_url = search_commons_image(q)
            if not img_url:
                img_url = search_commons_image(f"{q} illustration")
            if img_url:
                save_image(img_url, dest)
                done += 1
                print(f"[{i}/{len(WORDS)}] OK: {slug_word}")
            else:
                miss.append(slug_word)
                print(f"[{i}/{len(WORDS)}] MISS: {slug_word}")
        except Exception as e:
            miss.append(slug_word)
            print(f"[{i}/{len(WORDS)}] ERR: {slug_word} -> {e}")
        time.sleep(0.35)
    write_manifest()
    print(f"完成：成功 {done}/{len(WORDS)}，未找到 {len(miss)} 個。")
    if miss:
        print("未找到清單（可手動補圖）：", ", ".join(miss))

if __name__ == "__main__":
    main()
