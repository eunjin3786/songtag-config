"""jams-map DB(Supabase) 곡 목록을 catalog.json 사본으로 만든다.

앱은 jams-map 서버가 아니라 이 사본(GitHub raw)을 읽는다.
jams-map 이 다운되거나 전송량이 늘어도 앱과 jams-map 이 서로 영향을 주지 않게 하려는 것이다.
artists(아티스트 한글 별칭)는 jams-map 에 없어 이 파일에서 직접 고치고, 동기화는 songs 만 바꾼다.

환경변수: SUPABASE_URL, SUPABASE_ANON_KEY
"""
import json
import os
import sys
import urllib.request
from datetime import date

ARTIST = "Mrs. GREEN APPLE"
ARTIST_ID = 962221033
PATH = os.path.join(os.path.dirname(__file__), "..", "catalog.json")
# jams-map 과 같은 대표 발매판 순서: 정규 > 미니 > 싱글 > 미분류 > 베스트, 같으면 이른 발매
TYPE_RANK = {"original": 0, "mini": 1, "single": 2, "best": 4}


def fetch(table: str, query: str) -> list:
    url = f"{os.environ['SUPABASE_URL']}/rest/v1/{table}?{query}"
    key = os.environ["SUPABASE_ANON_KEY"]
    request = urllib.request.Request(url, headers={"apikey": key, "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> int:
    songs = fetch("songs", "select=id,slug,title_ja,title_en,title_ko,first_release_date&order=first_release_date.desc,title_ja.asc")
    releases = fetch("song_releases", "select=track_id,song_id,album_title,album_type,artwork_url,release_date")
    if not songs or not releases:
        print("빈 응답이라 기존 사본을 그대로 둔다", file=sys.stderr)
        return 1

    by_song: dict[str, list] = {}
    for r in releases:
        by_song.setdefault(r["song_id"], []).append(r)

    catalog_songs = []
    for s in songs:
        rows = sorted(
            by_song.get(s["id"], []),
            key=lambda r: (TYPE_RANK.get(r["album_type"], 3), r["release_date"] or "", r["track_id"]),
        )
        if not rows:
            continue
        catalog_songs.append({
            "slug": s["slug"],
            "title": s["title_ja"],
            "titleEn": s["title_en"],
            "titleKo": s["title_ko"],
            "firstReleaseDate": s["first_release_date"],
            "releases": [
                {
                    "trackId": r["track_id"],
                    "album": r["album_title"],
                    "albumType": r["album_type"],
                    "artworkURL": r["artwork_url"],
                    "releaseDate": r["release_date"],
                }
                for r in rows
            ],
        })

    with open(PATH, encoding="utf-8") as f:
        current = json.load(f)
    if current.get("songs") == catalog_songs:
        print("변경 없음")
        return 0

    current.update({
        "artist": ARTIST,
        "artistId": ARTIST_ID,
        "syncedAt": date.today().isoformat(),
        "songs": catalog_songs,
    })
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(current, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"곡 {len(catalog_songs)}개로 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main())
