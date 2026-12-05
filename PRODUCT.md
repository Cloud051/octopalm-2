# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Flask (Python 3.12) + SQLite (`sqlite3`) populated via `requests` from the Jikan v4 Top Anime API (`https://api.jikan.moe/v4/top/anime`), serving Jinja HTML templates with vanilla CSS/JS and Motion/CSS transitions (per `/pick-ui-library`: plain CSS transitions and Motion for spring/slide choreography, without forcing a React stack onto a Flask template architecture).

## Users

Anime fans and discovery-minded viewers looking up top-rated anime series, browsing rankings, reading synopses and metadata, and saving favorites to a personal watchlist in a calm, distraction-free dark interface.

## Product Purpose

Octopalm 2 is an interactive top-anime showcase and discovery archive. It fetches and persists the Top 100 anime from Jikan (MyAnimeList data) into a local Python SQLite database and presents them in a curated, minimalist black interface anchored by an atmospheric coastal night hero and a centered 5-card carousel.

## Positioning

Unlike cluttered anime databases packed with ads and dense tables, Octopalm 2 leads with atmosphere and restraint: a single fixed nocturnal hero viewport transitioning cleanly into a centered 5-poster showcase with gradual 2-item sliding across the Top 100, paired with fast search, bookmarking, detail inspection, and curated News, Popular, and About views.

## Operating Context

- Local Flask server serving HTML templates backed by a local SQLite database (`octopalm.db`).
- Data sourced from `https://api.jikan.moe/v4/top/anime` (pages 1–4, 25 items per page = Top 100 anime) using Python `requests`, saved locally so browsing, searching, filtering, and detail inspection are instantaneous and resilient offline once synced.

## Capabilities and Constraints

- **Header:** Inspired by the reference header — blue Octopalm logo (turns white on hover), navigation links `News`, `Popular`, `About` in muted grey turning white on hover, plus functional Search and Bookmark controls on the right.
- **First Viewport (Hero):** Uses the provided nocturnal pier artwork as a fixed background (`background-attachment: fixed` / fixed hero layer) visible only in the first sight, paired with the `Octopalm 2` title and a short editorial description.
- **Top 100 Carousel:** Mirrors the "Select an Anime" layout — pure black canvas, 5 visible anime posters centered in the viewport, left/right navigation arrows that keep the track centered within the layout and advance/slide gradually by 2 anime per click across all 100 entries.
- **Interactive Features:** Working search across stored anime, persistent bookmarks (backed by SQLite/API + browser state), anime detail view/drawer with full metadata (score, rank, episodes, status, genres, synopsis, trailer/MAL link), and functional News, Popular, and About sections/views.
- **Visual Constraints (User-Pinned):** Black general ground, white primary text, grey header links with white hover, blue octopus logo turning white on hover, fixed hero background restricted to first sight.

## Brand Commitments

- Name: **Octopalm 2**
- Logo: Provided blue octopus mascot mark (`logo.png` / crisp transparent mark with white hover state).
- Hero Artwork: Provided nocturnal harbor pier illustration (`hero-bg.jpg`).

## Evidence on Hand

- Live anime catalog data fetched via `requests` from `https://api.jikan.moe/v4/top/anime` (Top 100 records with titles, scores, member/scored_by counts, seasons, synopses, genres, episodes, and poster URLs).
- User-uploaded visual assets: header reference, hero background image, octopus logo image, and carousel card/hover reference.

## Product Principles

1. **Atmosphere before density:** Let the nocturnal hero and poster art breathe on pure black; reveal rich metadata on hover or selection rather than crowding the resting grid.
2. **Real persisted data:** Fetch and store the Top 100 anime locally in SQLite so navigation, search, and detail views never stutter or fail on transient API rate limits.
3. **Fluid spatial rhythm:** Keep the 5-card carousel centered inside the container and advance smoothly in 2-item increments across the 100-item catalog.
4. **Every header control works:** Logo, `News`, `Popular`, `About`, Search, and Bookmarks all lead to real, responsive functionality.
