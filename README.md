# Octopalm 2

A simple website that displays data

## Preview

https://github.com/user-attachments/assets/768c53d5-3040-40fc-a7b1-534cbfd1811e

## Features

- **Minimalist Nocturnal UI** — Pure black (#000000) layout with white typography, muted grey header links (News, Popular, About) that brighten to white on hover, and a blue Octopalm mascot logo that transitions to white on hover.
- **Fixed First-Sight Hero** — Full-viewport nocturnal harbor background pinned via background-attachment: fixed on the first sight, dissolving cleanly into the black showcase below.
- **Top 100 Anime Carousel** — Centered 5-poster showcase (Select an Anime) with < / > controls and keyboard arrow support that slide smoothly by 2 entries at a time across all 100 titles while keeping the layout centered.
- **In-Place Hover Overlays & Detail Modal** — Hovering any poster reveals its title, score, season/year, synopsis preview, and quick bookmark button; clicking any anime or news card opens a scroll-locked detail modal with full metadata, genres, studios, and MyAnimeList link.
- **Live SQLite Search & Persistent Bookmarks** — Header search drawer queries the local SQLite database in real time (/api/anime?q=), and bookmarks persist across sessions in SQLite via a slide-out watchlist drawer (/api/bookmarks).
- **Python requests Ingestion + Flask Backend** — fetch_anime.py fetches Top 100 anime data via requests (attempting Jikan v4 first, with automatic fallback to AniList GraphQL), saves a JSON snapshot (data/top_anime.json) and populates octopalm.db (db.py), served directly to HTML templates by Flask (app.py).
