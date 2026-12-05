"""Flask web server connecting the Octopalm 2 SQLite anime database to HTML."""

from flask import Flask, jsonify, render_template, request

import db
from fetch_anime import fetch_top_100

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


def ensure_data_loaded() -> None:
    """Populate SQLite via requests if the database is currently empty."""
    db.init_db()
    if db.get_anime_count() == 0:
        fetch_top_100()


@app.route("/")
def index():
    """Render the Octopalm 2 showcase page with SQLite-backed Top 100 anime."""
    ensure_data_loaded()
    top_anime = db.get_top_anime(100)
    popular_anime = db.get_popular_anime(10)
    news_highlights = db.get_news_highlights(6)
    bookmarked = db.get_bookmarked_anime()
    meta = db.get_sync_meta()
    return render_template(
        "index.html",
        top_anime=top_anime,
        popular_anime=popular_anime,
        news_highlights=news_highlights,
        bookmarked_anime=bookmarked,
        last_synced=meta.get("last_synced"),
        data_source=meta.get("data_source", "Jikan v4"),
        total_count=len(top_anime),
    )


@app.get("/api/anime")
def api_anime_list():
    """Return top anime or search results from SQLite."""
    ensure_data_loaded()
    query = request.args.get("q", "").strip()
    limit = min(int(request.args.get("limit", 100)), 100)
    items = db.search_anime(query, limit) if query else db.get_top_anime(limit)
    return jsonify({"count": len(items), "items": items})


@app.get("/api/anime/<int:mal_id>")
def api_anime_detail(mal_id: int):
    """Return full details for one anime by ID."""
    ensure_data_loaded()
    item = db.get_anime_by_id(mal_id)
    if not item:
        return jsonify({"error": "Anime not found."}), 404
    return jsonify(item)


@app.get("/api/bookmarks")
def api_bookmarks_list():
    """Return all saved bookmarks."""
    ensure_data_loaded()
    items = db.get_bookmarked_anime()
    return jsonify({"count": len(items), "items": items})


@app.post("/api/bookmarks/<int:mal_id>/toggle")
def api_bookmark_toggle(mal_id: int):
    """Toggle bookmark persistence for an anime in SQLite."""
    ensure_data_loaded()
    try:
        bookmarked = db.toggle_bookmark(mal_id)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 404
    items = db.get_bookmarked_anime()
    return jsonify({"mal_id": mal_id, "bookmarked": bookmarked, "count": len(items), "items": items})


@app.post("/api/sync")
def api_sync():
    """Refresh Top 100 anime data via requests."""
    items, source_name = fetch_top_100()
    return jsonify(
        {
            "synced": len(items),
            "source": source_name,
            "last_synced": db.get_last_synced(),
        }
    )


if __name__ == "__main__":
    ensure_data_loaded()
    app.run(host="127.0.0.1", port=5000, debug=True)
