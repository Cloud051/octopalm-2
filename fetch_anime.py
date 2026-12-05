"""Fetch Top 100 anime via Python requests (Jikan v4 primary, AniList fallback) and save to JSON + SQLite."""

from datetime import datetime, timezone
import html
import json
import os
import re
import time
from typing import Any

import requests

from db import BASE_DIR, save_anime_batch

JIKAN_TOP_URL = os.environ.get("JIKAN_TOP_URL", "https://api.jikan.moe/v4/top/anime")
ANILIST_GQL_URL = "https://graphql.anilist.co"
DATA_DIR = BASE_DIR / "data"
RAW_JSON_PATH = DATA_DIR / "top_anime.json"

ANILIST_QUERY = """
query ($page: Int, $perPage: Int) {
  Page(page: $page, perPage: $perPage) {
    media(type: ANIME, sort: SCORE_DESC, isAdult: false) {
      id
      idMal
      title {
        romaji
        english
        native
      }
      coverImage {
        extraLarge
        large
      }
      averageScore
      popularity
      favourites
      episodes
      status
      season
      seasonYear
      format
      description(asHtml: false)
      genres
      siteUrl
      startDate {
        year
        month
        day
      }
      studios(isMain: true) {
        nodes {
          name
        }
      }
    }
  }
}
"""


def _clean_text(text: str | None) -> str:
    """Strip basic HTML breaks/tags from API descriptions."""
    if not text:
        return "No synopsis available."
    cleaned = re.sub(r"<br\s*/?>", " ", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"<[^>]+>", "", cleaned)
    return html.unescape(re.sub(r"\s+", " ", cleaned)).strip()


def _normalize_jikan(raw: dict[str, Any], fallback_rank: int) -> dict[str, Any]:
    """Normalize a Jikan v4 anime record."""
    images = raw.get("images") or {}
    webp = images.get("webp") or {}
    jpg = images.get("jpg") or {}
    image_url = (
        webp.get("large_image_url")
        or jpg.get("large_image_url")
        or webp.get("image_url")
        or jpg.get("image_url")
        or ""
    )
    aired = raw.get("aired") or {}
    trailer = raw.get("trailer") or {}
    genres = [g["name"] for g in (raw.get("genres") or []) if g.get("name")]
    studios = [s["name"] for s in (raw.get("studios") or []) if s.get("name")]

    return {
        "mal_id": int(raw["mal_id"]),
        "rank": int(raw.get("rank") or fallback_rank),
        "title": raw.get("title") or "Untitled",
        "title_english": raw.get("title_english"),
        "title_japanese": raw.get("title_japanese"),
        "image_url": image_url,
        "score": float(raw["score"]) if raw.get("score") is not None else None,
        "scored_by": int(raw["scored_by"]) if raw.get("scored_by") is not None else None,
        "popularity": int(raw["popularity"]) if raw.get("popularity") is not None else None,
        "members": int(raw["members"]) if raw.get("members") is not None else None,
        "episodes": int(raw["episodes"]) if raw.get("episodes") is not None else None,
        "status": raw.get("status"),
        "aired_string": aired.get("string"),
        "season": raw.get("season"),
        "year": int(raw["year"]) if raw.get("year") is not None else None,
        "anime_type": raw.get("type"),
        "rating": raw.get("rating"),
        "synopsis": _clean_text(raw.get("synopsis")),
        "genres": json.dumps(genres, ensure_ascii=False),
        "studios": json.dumps(studios, ensure_ascii=False),
        "mal_url": raw.get("url"),
        "trailer_url": trailer.get("embed_url") or trailer.get("url"),
    }


def _normalize_anilist(raw: dict[str, Any], rank: int) -> dict[str, Any]:
    """Normalize an AniList GraphQL anime record into the shared Octopalm schema."""
    title_obj = raw.get("title") or {}
    display_title = title_obj.get("english") or title_obj.get("romaji") or "Untitled"
    cover = raw.get("coverImage") or {}
    studios = [s["name"] for s in ((raw.get("studios") or {}).get("nodes") or []) if s.get("name")]
    genres = [g for g in (raw.get("genres") or []) if g]

    status_map = {
        "FINISHED": "Finished Airing",
        "RELEASING": "Currently Airing",
        "NOT_YET_RELEASED": "Not yet aired",
        "CANCELLED": "Cancelled",
        "HIATUS": "On Hiatus",
    }
    raw_status = raw.get("status") or ""
    status = status_map.get(raw_status, raw_status.title() if raw_status else None)

    season = (raw.get("season") or "").lower() or None
    year = raw.get("seasonYear") or ((raw.get("startDate") or {}).get("year"))
    avg_score = raw.get("averageScore")
    score_ten = round(float(avg_score) / 10.0, 2) if avg_score is not None else None

    mal_id = raw.get("idMal")
    external_url = (
        f"https://myanimelist.net/anime/{mal_id}"
        if mal_id
        else (raw.get("siteUrl") or "https://anilist.co")
    )

    aired_parts = [p for p in [season.capitalize() if season else None, str(year) if year else None] if p]

    return {
        "mal_id": int(mal_id or raw["id"]),
        "rank": rank,
        "title": display_title,
        "title_english": title_obj.get("romaji") if title_obj.get("english") else None,
        "title_japanese": title_obj.get("native"),
        "image_url": cover.get("extraLarge") or cover.get("large") or "",
        "score": score_ten,
        "scored_by": int(raw["favourites"]) if raw.get("favourites") is not None else None,
        "popularity": rank,
        "members": int(raw["popularity"]) if raw.get("popularity") is not None else None,
        "episodes": int(raw["episodes"]) if raw.get("episodes") is not None else None,
        "status": status,
        "aired_string": " ".join(aired_parts) if aired_parts else None,
        "season": season,
        "year": int(year) if year is not None else None,
        "anime_type": raw.get("format"),
        "rating": None,
        "synopsis": _clean_text(raw.get("description")),
        "genres": json.dumps(genres, ensure_ascii=False),
        "studios": json.dumps(studios, ensure_ascii=False),
        "mal_url": external_url,
        "trailer_url": None,
    }


def _fetch_from_jikan(session: requests.Session, pages: int = 4) -> list[dict[str, Any]]:
    """Fetch Top 100 anime from Jikan v4 REST API."""
    raw_items: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    for page in range(1, pages + 1):
        for attempt in range(2):
            response = session.get(
                JIKAN_TOP_URL,
                params={"page": page, "limit": 25},
                timeout=(4, 12),
            )
            if response.status_code == 429:
                time.sleep(1.1 * (attempt + 1))
                continue
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("data", []):
                mal_id = item.get("mal_id")
                if mal_id is not None and mal_id not in seen_ids:
                    seen_ids.add(mal_id)
                    raw_items.append(item)
            break
        if page < pages:
            time.sleep(0.4)
    return raw_items


def _fetch_from_anilist(session: requests.Session) -> list[dict[str, Any]]:
    """Fetch Top 100 anime from AniList GraphQL API as fallback when public Jikan is offline."""
    raw_items: list[dict[str, Any]] = []
    seen_keys: set[int] = set()
    page = 1
    while len(raw_items) < 100 and page <= 4:
        response = session.post(
            ANILIST_GQL_URL,
            json={"query": ANILIST_QUERY, "variables": {"page": page, "perPage": 50}},
            timeout=(6, 15),
        )
        response.raise_for_status()
        media_list = (((response.json().get("data") or {}).get("Page") or {}).get("media")) or []
        if not media_list:
            break
        for item in media_list:
            unique_key = int(item.get("idMal") or item["id"])
            if unique_key not in seen_keys:
                seen_keys.add(unique_key)
                raw_items.append(item)
                if len(raw_items) >= 100:
                    break
        page += 1
    return raw_items


def fetch_top_100() -> tuple[list[dict[str, Any]], str]:
    """Fetch Top 100 anime using requests (Jikan v4 first, AniList fallback) and persist locally."""
    session = requests.Session()
    session.headers.update({"User-Agent": "Octopalm2/1.0 (Local Anime Archive)"})

    raw_items: list[dict[str, Any]] = []
    source_name = "Jikan v4"
    normalized: list[dict[str, Any]] = []

    try:
        raw_items = _fetch_from_jikan(session, pages=4)
        normalized = [
            _normalize_jikan(item, idx + 1)
            for idx, item in enumerate(raw_items[:100])
        ]
        normalized.sort(key=lambda row: row["rank"])
    except requests.RequestException as exc:
        print(f"Jikan API unreachable ({exc.__class__.__name__}); falling back to AniList GraphQL via requests...")
        source_name = "AniList GraphQL (Jikan offline fallback)"
        raw_items = _fetch_from_anilist(session)
        normalized = [
            _normalize_anilist(item, idx + 1)
            for idx, item in enumerate(raw_items[:100])
        ]

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    synced_at = datetime.now(timezone.utc).isoformat()
    RAW_JSON_PATH.write_text(
        json.dumps(
            {
                "source": source_name,
                "synced_at": synced_at,
                "count": len(raw_items[:100]),
                "data": raw_items[:100],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    save_anime_batch(normalized, synced_at, source_name=source_name)
    return normalized, source_name


if __name__ == "__main__":
    saved, source = fetch_top_100()
    print(f"Fetched {len(saved)} anime records from {source} -> octopalm.db & {RAW_JSON_PATH}")
