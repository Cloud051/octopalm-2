"""SQLite database helpers for Octopalm 2."""

import json
import sqlite3
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "octopalm.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with row dictionary access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create database tables if they do not yet exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS anime (
                mal_id INTEGER PRIMARY KEY,
                rank INTEGER NOT NULL,
                title TEXT NOT NULL,
                title_english TEXT,
                title_japanese TEXT,
                image_url TEXT NOT NULL,
                score REAL,
                scored_by INTEGER,
                popularity INTEGER,
                members INTEGER,
                episodes INTEGER,
                status TEXT,
                aired_string TEXT,
                season TEXT,
                year INTEGER,
                anime_type TEXT,
                rating TEXT,
                synopsis TEXT,
                genres TEXT,
                studios TEXT,
                mal_url TEXT,
                trailer_url TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS bookmarks (
                mal_id INTEGER PRIMARY KEY,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (mal_id) REFERENCES anime(mal_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS sync_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite anime row into a JSON-serializable dictionary."""
    item = dict(row)
    item["genres"] = json.loads(item["genres"]) if item.get("genres") else []
    item["studios"] = json.loads(item["studios"]) if item.get("studios") else []
    item["bookmarked"] = bool(item.get("bookmarked", 0))
    return item


def save_anime_batch(
    records: list[dict[str, Any]],
    synced_at: str,
    source_name: str = "Jikan v4",
) -> int:
    """Replace anime catalog records in SQLite and record sync metadata."""
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM anime")
        conn.executemany(
            """
            INSERT INTO anime (
                mal_id, rank, title, title_english, title_japanese,
                image_url, score, scored_by, popularity, members,
                episodes, status, aired_string, season, year,
                anime_type, rating, synopsis, genres, studios,
                mal_url, trailer_url
            ) VALUES (
                :mal_id, :rank, :title, :title_english, :title_japanese,
                :image_url, :score, :scored_by, :popularity, :members,
                :episodes, :status, :aired_string, :season, :year,
                :anime_type, :rating, :synopsis, :genres, :studios,
                :mal_url, :trailer_url
            )
            """,
            records,
        )
        conn.executemany(
            """
            INSERT INTO sync_meta (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            [("last_synced", synced_at), ("data_source", source_name)],
        )
    return len(records)


def get_anime_count() -> int:
    """Return total stored anime count."""
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM anime").fetchone()
        return int(row["cnt"]) if row else 0


def get_sync_meta() -> dict[str, str]:
    """Return stored sync metadata such as last_synced and data_source."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT key, value FROM sync_meta").fetchall()
    return {str(row["key"]): str(row["value"]) for row in rows}


def get_last_synced() -> str | None:
    """Return ISO timestamp of the latest successful sync."""
    return get_sync_meta().get("last_synced")


def get_top_anime(limit: int = 100) -> list[dict[str, Any]]:
    """Return top anime ordered by rank with bookmark flag."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, CASE WHEN b.mal_id IS NOT NULL THEN 1 ELSE 0 END AS bookmarked
            FROM anime a
            LEFT JOIN bookmarks b ON a.mal_id = b.mal_id
            ORDER BY a.rank ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def search_anime(query: str, limit: int = 100) -> list[dict[str, Any]]:
    """Search stored anime by title, genres, studios, or synopsis."""
    init_db()
    pattern = f"%{query.strip()}%"
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, CASE WHEN b.mal_id IS NOT NULL THEN 1 ELSE 0 END AS bookmarked
            FROM anime a
            LEFT JOIN bookmarks b ON a.mal_id = b.mal_id
            WHERE a.title LIKE ?
               OR COALESCE(a.title_english, '') LIKE ?
               OR COALESCE(a.genres, '') LIKE ?
               OR COALESCE(a.studios, '') LIKE ?
               OR COALESCE(a.synopsis, '') LIKE ?
            ORDER BY a.rank ASC
            LIMIT ?
            """,
            (pattern, pattern, pattern, pattern, pattern, limit),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_popular_anime(limit: int = 10) -> list[dict[str, Any]]:
    """Return top anime ordered by member/popularity count."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, CASE WHEN b.mal_id IS NOT NULL THEN 1 ELSE 0 END AS bookmarked
            FROM anime a
            LEFT JOIN bookmarks b ON a.mal_id = b.mal_id
            ORDER BY COALESCE(a.members, 0) DESC, a.rank ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_news_highlights(limit: int = 6) -> list[dict[str, Any]]:
    """Return currently airing or recent-year standout titles from the Top 100."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, CASE WHEN b.mal_id IS NOT NULL THEN 1 ELSE 0 END AS bookmarked
            FROM anime a
            LEFT JOIN bookmarks b ON a.mal_id = b.mal_id
            ORDER BY
                CASE WHEN LOWER(COALESCE(a.status, '')) LIKE '%airing%'
                       OR LOWER(COALESCE(a.status, '')) LIKE '%releasing%' THEN 0 ELSE 1 END,
                COALESCE(a.year, 0) DESC,
                a.rank ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_anime_by_id(mal_id: int) -> dict[str, Any] | None:
    """Fetch a single anime entry by ID."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT a.*, CASE WHEN b.mal_id IS NOT NULL THEN 1 ELSE 0 END AS bookmarked
            FROM anime a
            LEFT JOIN bookmarks b ON a.mal_id = b.mal_id
            WHERE a.mal_id = ?
            """,
            (mal_id,),
        ).fetchone()
    return _row_to_dict(row) if row else None


def get_bookmarked_anime() -> list[dict[str, Any]]:
    """Return all bookmarked anime ordered by most recently saved."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT a.*, 1 AS bookmarked, b.created_at AS bookmarked_at
            FROM anime a
            INNER JOIN bookmarks b ON a.mal_id = b.mal_id
            ORDER BY b.created_at DESC, a.rank ASC
            """
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def toggle_bookmark(mal_id: int) -> bool:
    """Toggle bookmark state for an anime; returns True if now bookmarked."""
    init_db()
    with get_connection() as conn:
        exists = conn.execute(
            "SELECT 1 FROM anime WHERE mal_id = ?", (mal_id,)
        ).fetchone()
        if not exists:
            raise ValueError(f"Anime {mal_id} not found in database.")
        existing = conn.execute(
            "SELECT 1 FROM bookmarks WHERE mal_id = ?", (mal_id,)
        ).fetchone()
        if existing:
            conn.execute("DELETE FROM bookmarks WHERE mal_id = ?", (mal_id,))
            return False
        conn.execute("INSERT INTO bookmarks (mal_id) VALUES (?)", (mal_id,))
        return True
