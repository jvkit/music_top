import json

from src.crawlers import netease_crypto
from src.crawlers.netease import fetch_chart


def test_crypto_produces_valid_payload():
    payload = netease_crypto.encrypt({"id": "19723756", "csrf_token": ""})
    assert "params" in payload
    assert "encSecKey" in payload
    assert len(payload["encSecKey"]) == 256


def test_fetch_playlist_chart_has_expected_fields():
    result = fetch_chart(19723756, chart_type="playlist", limit=3, expected_name="飙升榜")
    assert result["chart_name"]
    assert result["song_count"] == 3
    assert "songs" in result
    song = result["songs"][0]
    assert "rank" in song
    assert "song_id" in song
    assert "song_name" in song
    assert "artists" in song
    assert "album" in song


def test_fetch_artist_chart_has_expected_fields():
    result = fetch_chart(1, chart_type="artist")
    assert result["chart_name"] == "歌手榜-华语"
    assert result["song_count"] > 0
    artist = result["songs"][0]
    assert "artist_id" in artist
    assert "artist_name" in artist


def test_weapi_fallback_for_restricted_chart():
    result = fetch_chart(991319590, chart_type="playlist", expected_name="中文说唱榜")
    assert result["song_count"] > 0
    assert result["chart_name"]
