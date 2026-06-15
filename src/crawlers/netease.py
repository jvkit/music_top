import time
from datetime import datetime, timezone
from typing import Any

import requests

from src.crawlers.netease_crypto import encrypt

BASE_URL = "https://music.163.com"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": "https://music.163.com/",
    "Accept": "application/json, text/plain, */*",
}
REQUEST_TIMEOUT = 30
SLEEP_BETWEEN_REQUESTS = 0.5
MAX_RETRIES = 3


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat()


def _get(url: str, params: dict | None = None, retries: int = MAX_RETRIES) -> dict[str, Any]:
    last_error = None
    for attempt in range(retries):
        try:
            resp = requests.get(
                url,
                params=params,
                headers=DEFAULT_HEADERS,
                timeout=REQUEST_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
            code = data.get("code")
            if code is not None and code != 200:
                raise RuntimeError(f"netease api error code {code}")
            return data
        except Exception as e:
            last_error = e
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
    raise last_error


def _post_weapi(path: str, payload: dict, retries: int = MAX_RETRIES) -> dict[str, Any]:
    url = f"{BASE_URL}{path}"
    encrypted = encrypt({**payload, "csrf_token": ""})
    headers = {
        **DEFAULT_HEADERS,
        "Content-Type": "application/x-www-form-urlencoded",
    }
    last_error = None
    for attempt in range(retries):
        try:
            resp = requests.post(url, data=encrypted, headers=headers, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            code = data.get("code")
            if code is not None and code != 200:
                raise RuntimeError(f"netease weapi error code {code}")
            return data
        except Exception as e:
            last_error = e
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
    raise last_error


def _format_artists(artists: list[dict]) -> dict[str, Any]:
    names = [a.get("name", "") for a in artists if a.get("name")]
    ids = [a.get("id") for a in artists if a.get("id") is not None]
    return {"artists": names, "artist_ids": ids}


def _normalize_playlist_track(track: dict, rank: int) -> dict[str, Any]:
    album = track.get("album", {}) or {}
    cover = album.get("picUrl") or track.get("album", {}).get("blurPicUrl")
    if not cover:
        cover = (track.get("artists") or [{}])[0].get("picUrl")
    return {
        "rank": rank,
        "song_id": track.get("id"),
        "song_name": track.get("name"),
        **_format_artists(track.get("artists", [])),
        "album": album.get("name"),
        "album_id": album.get("id"),
        "duration_ms": track.get("duration"),
        "cover_url": cover,
        "popularity": track.get("popularity"),
    }


def _normalize_artist(artist: dict, rank: int) -> dict[str, Any]:
    return {
        "rank": rank,
        "artist_id": artist.get("id"),
        "artist_name": artist.get("name"),
        "cover_url": artist.get("picUrl"),
        "score": artist.get("score"),
        "last_rank": artist.get("lastRank"),
    }


def _extract_playlist_result(data: dict) -> dict:
    if "result" in data:
        return data["result"]
    if "playlist" in data:
        return data["playlist"]
    return data


def fetch_playlist_chart(chart_id: int, limit: int | None = None, expected_name: str = "") -> dict[str, Any]:
    url = f"{BASE_URL}/api/playlist/detail"
    try:
        data = _get(url, {"id": chart_id})
    except RuntimeError as e:
        if "-447" not in str(e):
            raise
        data = _post_weapi("/weapi/v6/playlist/detail", {"id": chart_id, "n": 100000, "s": 8})
    result = _extract_playlist_result(data)
    chart_name = result.get("name") or expected_name
    raw_tracks = result.get("tracks", []) or []
    if limit is not None and limit > 0:
        raw_tracks = raw_tracks[:limit]
    tracks = [_normalize_playlist_track(t, i + 1) for i, t in enumerate(raw_tracks)]
    return {
        "chart_id": chart_id,
        "chart_name": chart_name,
        "description": result.get("description", ""),
        "update_frequency": result.get("updateFrequency", ""),
        "track_count": result.get("trackCount", len(tracks)),
        "play_count": result.get("playCount"),
        "cover_url": result.get("coverImgUrl"),
        "fetched_at": _now_iso(),
        "song_count": len(tracks),
        "songs": tracks,
    }


def fetch_artist_chart(artist_type: int = 1) -> dict[str, Any]:
    url = f"{BASE_URL}/api/toplist/artist"
    data = _get(url, {"type": artist_type})
    artist_list = data.get("list", {}).get("artists", []) or []
    artists = [_normalize_artist(a, i + 1) for i, a in enumerate(artist_list)]
    region_map = {1: "华语", 2: "欧美", 3: "韩国", 4: "日本"}
    region = region_map.get(artist_type, "未知")
    return {
        "chart_id": artist_type,
        "chart_name": f"歌手榜-{region}",
        "description": f"{region}歌手排行榜",
        "update_frequency": "每天更新",
        "fetched_at": _now_iso(),
        "song_count": len(artists),
        "songs": artists,
    }


def fetch_chart(
    chart_id: int,
    chart_type: str = "playlist",
    limit: int | None = None,
    expected_name: str = "",
) -> dict[str, Any]:
    if chart_type == "artist":
        return fetch_artist_chart(artist_type=chart_id)
    return fetch_playlist_chart(chart_id=chart_id, limit=limit, expected_name=expected_name)


def fetch_all_charts(charts_cfg: list[dict], limit: int | None = None) -> list[dict[str, Any]]:
    results = []
    for chart in charts_cfg:
        chart_id = chart["id"]
        chart_type = chart.get("type", "playlist")
        print(f"[netease] fetching {chart.get('name', chart_id)} ...")
        try:
            result = fetch_chart(
                chart_id,
                chart_type=chart_type,
                limit=limit,
                expected_name=chart.get("name", ""),
            )
            results.append(result)
        except Exception as e:
            print(f"[netease] failed to fetch {chart.get('name', chart_id)}: {e}")
            results.append({
                "chart_id": chart_id,
                "chart_name": chart.get("name", ""),
                "error": str(e),
                "fetched_at": _now_iso(),
                "song_count": 0,
                "songs": [],
            })
        time.sleep(SLEEP_BETWEEN_REQUESTS)
    return results
