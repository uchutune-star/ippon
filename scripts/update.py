"""マガジンのRSSを読んで、notes.json に新しい記事を足す。

- すでにある記事は消さない（足すだけ）
- 同じURLの記事がRSSにあれば、タイトルだけ新しいものに更新する
- 取得に失敗したマガジンは飛ばして、前回のリストをそのまま残す
- マガジンに入っている記事は、マガジンの振り分けを優先する
  （手作業で別のボタンに入れていた分は外す。src: "mag" がマガジン由来の印）
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes.json"
FEEDS = ROOT / "feeds.json"


def clean(url: str) -> str:
    return url.strip().split("?")[0].split("#")[0].rstrip("/")


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "kyou-no-ippon/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = clean(it.findtext("link") or "")
        if title and link:
            items.append({"title": title, "url": link})
    return items


def main() -> int:
    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    feeds = json.loads(FEEDS.read_text(encoding="utf-8"))
    added, renamed, failed = 0, 0, 0

    for genre, urls in feeds.items():
        lst = notes.setdefault(genre, [])
        index = {clean(n["url"]): n for n in lst}
        for feed in urls:
            try:
                items = fetch(feed)
            except Exception as e:  # 失敗しても止めない
                print(f"[skip] {genre} {feed}: {e}")
                failed += 1
                continue
            print(f"[ok] {genre} {feed}: {len(items)}件")
            # RSSは新しい順なので、古いほうから足して並びをそろえる
            for item in reversed(items):
                old = index.get(item["url"])
                if old is None:
                    item["src"] = "mag"
                    lst.append(item)
                    index[item["url"]] = item
                    added += 1
                else:
                    old["src"] = "mag"
                    if old["title"] != item["title"]:
                        old["title"] = item["title"]
                        renamed += 1

    # マガジンに入っている記事は、手作業で入れた別ボタンの分を外す
    mag_urls = {clean(n["url"]) for l in notes.values() for n in l if n.get("src") == "mag"}
    removed = 0
    for genre in notes:
        keep = [n for n in notes[genre] if n.get("src") == "mag" or clean(n["url"]) not in mag_urls]
        removed += len(notes[genre]) - len(keep)
        notes[genre] = keep

    NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"追加 {added} / タイトル更新 {renamed} / 手作業分を外した {removed} / 取得失敗 {failed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
