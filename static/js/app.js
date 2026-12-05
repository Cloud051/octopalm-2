(() => {
  const dataEl = document.getElementById("octopalm-data");
  const allAnime = dataEl ? JSON.parse(dataEl.textContent) : [];
  const animeById = new Map(allAnime.map((item) => [item.mal_id, item]));

  const track = document.getElementById("carousel-track");
  const prevBtn = document.getElementById("carousel-prev");
  const nextBtn = document.getElementById("carousel-next");
  const rangeEl = document.getElementById("carousel-range");
  const meterFill = document.getElementById("carousel-meter-fill");
  const viewport = document.getElementById("carousel-viewport");

  const searchToggle = document.getElementById("search-toggle");
  const searchDrawer = document.getElementById("search-drawer");
  const searchInput = document.getElementById("search-input");
  const searchClose = document.getElementById("search-close");
  const searchResults = document.getElementById("search-results");
  const searchStatus = document.getElementById("search-status");

  const bookmarksToggle = document.getElementById("bookmarks-toggle");
  const bookmarksDrawer = document.getElementById("bookmarks-drawer");
  const bookmarksClose = document.getElementById("bookmarks-close");
  const bookmarksList = document.getElementById("bookmarks-list");
  const bookmarkCountEl = document.getElementById("bookmark-count");

  const backdrop = document.getElementById("backdrop");
  const detailModal = document.getElementById("detail-modal");
  const detailClose = document.getElementById("detail-close");
  const detailPoster = document.getElementById("detail-poster");
  const detailRank = document.getElementById("detail-rank");
  const detailTitle = document.getElementById("detail-title");
  const detailSubtitle = document.getElementById("detail-subtitle");
  const detailStats = document.getElementById("detail-stats");
  const detailSynopsis = document.getElementById("detail-synopsis");
  const detailTags = document.getElementById("detail-tags");
  const detailBookmarkBtn = document.getElementById("detail-bookmark-btn");
  const detailMalLink = document.getElementById("detail-mal-link");

  const syncBtn = document.getElementById("sync-btn");
  const syncTimestamp = document.getElementById("sync-timestamp");

  let offset = 0;
  let activeDetailId = null;

  function syncScrollLock() {
    const locked =
      (detailModal && detailModal.classList.contains("is-open")) ||
      (bookmarksDrawer && bookmarksDrawer.classList.contains("is-open"));
    document.documentElement.classList.toggle("is-locked", Boolean(locked));
    document.body.classList.toggle("is-locked", Boolean(locked));
  }

  function guardOverlayScroll(event) {
    const modalOpen = detailModal && detailModal.classList.contains("is-open");
    const drawerOpen = bookmarksDrawer && bookmarksDrawer.classList.contains("is-open");
    if (!modalOpen && !drawerOpen) return;

    const scrollHost = modalOpen
      ? event.target.closest(".detail-dialog")
      : event.target.closest(".drawer-list");

    if (!scrollHost || scrollHost.scrollHeight <= scrollHost.clientHeight) {
      event.preventDefault();
      return;
    }

    if (event.type === "wheel") {
      const atTop = scrollHost.scrollTop <= 0 && event.deltaY < 0;
      const atBottom =
        scrollHost.scrollTop + scrollHost.clientHeight >= scrollHost.scrollHeight - 1 &&
        event.deltaY > 0;
      if (atTop || atBottom) {
        event.preventDefault();
      }
    }
  }

  window.addEventListener("wheel", guardOverlayScroll, { passive: false });
  window.addEventListener("touchmove", guardOverlayScroll, { passive: false });

  function getVisibleCount() {
    if (!track) return 5;
    const raw = getComputedStyle(track).getPropertyValue("--visible-cards").trim();
    const parsed = parseInt(raw, 10);
    return Number.isFinite(parsed) && parsed > 0 ? parsed : 5;
  }

  function updateCarousel() {
    if (!track || allAnime.length === 0) return;
    const visible = getVisibleCount();
    const maxOffset = Math.max(0, allAnime.length - visible);
    offset = Math.max(0, Math.min(offset, maxOffset));
    track.style.setProperty("--offset", String(offset));

    const start = offset + 1;
    const end = Math.min(offset + visible, allAnime.length);
    if (rangeEl) {
      rangeEl.textContent = `${String(start).padStart(2, "0")}\u2013${String(end).padStart(2, "0")} / ${String(allAnime.length).padStart(2, "0")}`;
    }

    if (meterFill) {
      const widthPct = (visible / allAnime.length) * 100;
      const progress = maxOffset === 0 ? 0 : offset / maxOffset;
      meterFill.style.width = `${widthPct}%`;
      meterFill.style.transform = `translateX(${progress * ((100 / widthPct - 1) * 100)}%)`;
    }

    if (prevBtn) prevBtn.disabled = offset <= 0;
    if (nextBtn) nextBtn.disabled = offset >= maxOffset;
  }

  function stepCarousel(delta) {
    const visible = getVisibleCount();
    const maxOffset = Math.max(0, allAnime.length - visible);
    offset = Math.max(0, Math.min(offset + delta, maxOffset));
    updateCarousel();
  }

  if (prevBtn) prevBtn.addEventListener("click", () => stepCarousel(-2));
  if (nextBtn) nextBtn.addEventListener("click", () => stepCarousel(2));
  if (viewport) {
    viewport.addEventListener("keydown", (event) => {
      if (event.key === "ArrowRight") {
        event.preventDefault();
        stepCarousel(2);
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        stepCarousel(-2);
      }
    });
  }
  window.addEventListener("resize", updateCarousel);
  updateCarousel();

  // Detail Modal
  function openDetail(malId) {
    const item = animeById.get(Number(malId));
    if (!item) return;
    activeDetailId = item.mal_id;

    detailPoster.src = item.image_url;
    detailPoster.alt = `${item.title} poster`;
    detailRank.textContent = `RANK #${String(item.rank).padStart(2, "0")}`;
    detailTitle.textContent = item.title;
    detailSubtitle.textContent = [item.title_english, item.title_japanese]
      .filter((t) => t && t !== item.title)
      .join(" · ");

    const statsParts = [
      item.score != null ? `${Number(item.score).toFixed(2)} ★` : "Unscored",
      item.episodes ? `${item.episodes} eps` : "Ongoing / TBA",
      item.status || "",
      item.aired_string || "",
    ].filter(Boolean);
    detailStats.textContent = statsParts.join("  ·  ");
    detailSynopsis.textContent = item.synopsis || "No synopsis available.";

    detailTags.innerHTML = "";
    [...(item.genres || []), ...(item.studios || [])].forEach((tag) => {
      const span = document.createElement("span");
      span.className = "detail-tag";
      span.textContent = tag;
      detailTags.appendChild(span);
    });

    detailMalLink.href = item.mal_url || "https://myanimelist.net";
    syncDetailBookmarkLabel();

    detailModal.classList.add("is-open");
    detailModal.setAttribute("aria-hidden", "false");
    backdrop.classList.add("is-open");
    syncScrollLock();
    detailClose.focus();
  }

  function closeDetail() {
    detailModal.classList.remove("is-open");
    detailModal.setAttribute("aria-hidden", "true");
    activeDetailId = null;
    if (!bookmarksDrawer.classList.contains("is-open")) {
      backdrop.classList.remove("is-open");
    }
    syncScrollLock();
  }

  function syncDetailBookmarkLabel() {
    if (activeDetailId == null) return;
    const item = animeById.get(activeDetailId);
    const saved = Boolean(item && item.bookmarked);
    detailBookmarkBtn.classList.toggle("is-saved", saved);
    detailBookmarkBtn.textContent = saved ? "Bookmarked" : "Bookmark";
  }

  if (detailClose) detailClose.addEventListener("click", closeDetail);
  if (detailModal) {
    detailModal.addEventListener("click", (event) => {
      if (event.target === detailModal) closeDetail();
    });
  }

  // Bookmarks persistence via Flask API
  function syncBookmarkUI(malId, isBookmarked, count) {
    const item = animeById.get(Number(malId));
    if (item) item.bookmarked = isBookmarked;

    document
      .querySelectorAll(`[data-bookmark-btn="${malId}"]`)
      .forEach((btn) => {
        btn.classList.toggle("is-saved", isBookmarked);
        btn.setAttribute("aria-pressed", String(isBookmarked));
      });

    if (activeDetailId === Number(malId)) {
      syncDetailBookmarkLabel();
    }

    if (bookmarkCountEl) {
      bookmarkCountEl.textContent = String(count);
      bookmarkCountEl.hidden = count === 0;
    }
  }

  function renderBookmarksList(items) {
    bookmarksList.innerHTML = "";
    if (!items || items.length === 0) {
      const empty = document.createElement("p");
      empty.className = "drawer-empty";
      empty.textContent = "No anime bookmarked yet. Hover any poster or open its details to save it to your SQLite watchlist.";
      bookmarksList.appendChild(empty);
      return;
    }
    items.forEach((item) => {
      const row = document.createElement("div");
      row.className = "drawer-item";
      row.innerHTML = `
        <img src="${item.image_url}" alt="">
        <button type="button" class="drawer-item-open">
          <div class="drawer-item-title">${item.title}</div>
          <div class="drawer-item-meta tabular">#${String(item.rank).padStart(2, "0")} · ${item.score != null ? Number(item.score).toFixed(2) : "N/A"} ★</div>
        </button>
        <button type="button" class="drawer-remove">Remove</button>
      `;
      row.querySelector(".drawer-item-open").addEventListener("click", () => {
        closeBookmarksDrawer();
        openDetail(item.mal_id);
      });
      row.querySelector(".drawer-remove").addEventListener("click", () => {
        toggleBookmark(item.mal_id);
      });
      bookmarksList.appendChild(row);
    });
  }

  async function toggleBookmark(malId) {
    try {
      const res = await fetch(`/api/bookmarks/${malId}/toggle`, { method: "POST" });
      if (!res.ok) return;
      const data = await res.json();
      syncBookmarkUI(malId, data.bookmarked, data.count);
      if (bookmarksDrawer.classList.contains("is-open")) {
        renderBookmarksList(data.items);
      }
    } catch (err) {
      console.error("Bookmark toggle failed:", err);
    }
  }

  async function openBookmarksDrawer() {
    closeSearchDrawer();
    closeDetail();
    bookmarksDrawer.classList.add("is-open");
    bookmarksDrawer.setAttribute("aria-hidden", "false");
    bookmarksToggle.setAttribute("aria-expanded", "true");
    bookmarksToggle.classList.add("is-active");
    backdrop.classList.add("is-open");
    syncScrollLock();
    try {
      const res = await fetch("/api/bookmarks");
      const data = await res.json();
      renderBookmarksList(data.items);
    } catch {
      renderBookmarksList(allAnime.filter((a) => a.bookmarked));
    }
  }

  function closeBookmarksDrawer() {
    bookmarksDrawer.classList.remove("is-open");
    bookmarksDrawer.setAttribute("aria-hidden", "true");
    bookmarksToggle.setAttribute("aria-expanded", "false");
    bookmarksToggle.classList.remove("is-active");
    if (!detailModal.classList.contains("is-open")) {
      backdrop.classList.remove("is-open");
    }
    syncScrollLock();
  }

  if (bookmarksToggle) {
    bookmarksToggle.addEventListener("click", () => {
      if (bookmarksDrawer.classList.contains("is-open")) {
        closeBookmarksDrawer();
      } else {
        openBookmarksDrawer();
      }
    });
  }
  if (bookmarksClose) bookmarksClose.addEventListener("click", closeBookmarksDrawer);
  if (detailBookmarkBtn) {
    detailBookmarkBtn.addEventListener("click", () => {
      if (activeDetailId != null) toggleBookmark(activeDetailId);
    });
  }

  // Card clicks & bookmark clicks
  document.querySelectorAll(".anime-card").forEach((card) => {
    const malId = Number(card.dataset.malId);
    card.addEventListener("click", (event) => {
      if (event.target.closest("[data-bookmark-btn]")) return;
      openDetail(malId);
    });
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        if (document.activeElement && document.activeElement.hasAttribute("data-bookmark-btn")) return;
        event.preventDefault();
        openDetail(malId);
      }
    });
  });

  document.querySelectorAll("[data-bookmark-btn]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      toggleBookmark(Number(btn.dataset.bookmarkBtn));
    });
  });

  document.querySelectorAll("[data-open-detail]").forEach((el) => {
    el.addEventListener("click", () => openDetail(Number(el.dataset.openDetail)));
  });

  // Search Drawer (queries SQLite via Flask /api/anime?q=...)
  function openSearchDrawer() {
    closeBookmarksDrawer();
    searchDrawer.classList.add("is-open");
    searchToggle.setAttribute("aria-expanded", "true");
    searchToggle.classList.add("is-active");
    setTimeout(() => searchInput.focus(), 60);
  }

  function closeSearchDrawer() {
    searchDrawer.classList.remove("is-open");
    searchToggle.setAttribute("aria-expanded", "false");
    searchToggle.classList.remove("is-active");
  }

  let searchTimer = null;
  async function runSearch(query) {
    const q = query.trim();
    if (!q) {
      searchResults.innerHTML = "";
      searchStatus.textContent = `Type to filter ${allAnime.length} stored anime in SQLite`;
      return;
    }
    try {
      const res = await fetch(`/api/anime?q=${encodeURIComponent(q)}&limit=18`);
      const data = await res.json();
      searchStatus.textContent = `${data.count} match${data.count === 1 ? "" : "es"} for "${q}"`;
      searchResults.innerHTML = "";
      if (data.items.length === 0) {
        return;
      }
      data.items.forEach((item) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "search-result-item";
        btn.innerHTML = `
          <img src="${item.image_url}" alt="">
          <div class="search-result-info">
            <div class="search-result-title">${item.title}</div>
            <div class="search-result-sub tabular">#${String(item.rank).padStart(2, "0")} · ${item.score != null ? Number(item.score).toFixed(2) : "N/A"} ★</div>
          </div>
        `;
        btn.addEventListener("click", () => {
          closeSearchDrawer();
          openDetail(item.mal_id);
        });
        searchResults.appendChild(btn);
      });
    } catch (err) {
      searchStatus.textContent = "Search failed. Check Flask server status.";
    }
  }

  if (searchToggle) {
    searchToggle.addEventListener("click", () => {
      if (searchDrawer.classList.contains("is-open")) {
        closeSearchDrawer();
      } else {
        openSearchDrawer();
      }
    });
  }
  if (searchClose) searchClose.addEventListener("click", closeSearchDrawer);
  if (searchInput) {
    searchInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => runSearch(searchInput.value), 160);
    });
  }

  if (backdrop) {
    backdrop.addEventListener("click", () => {
      closeDetail();
      closeBookmarksDrawer();
    });
  }

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeSearchDrawer();
      closeBookmarksDrawer();
      closeDetail();
      return;
    }
    const modalOpen = detailModal && detailModal.classList.contains("is-open");
    const drawerOpen = bookmarksDrawer && bookmarksDrawer.classList.contains("is-open");
    if ((modalOpen || drawerOpen) && ["PageUp", "PageDown", "Home", "End", "ArrowUp", "ArrowDown"].includes(event.key)) {
      const scrollHost = modalOpen
        ? event.target.closest(".detail-dialog")
        : event.target.closest(".drawer-list");
      if (!scrollHost || scrollHost.scrollHeight <= scrollHost.clientHeight) {
        event.preventDefault();
      }
    }
  });

  // Live Jikan Sync button
  if (syncBtn) {
    syncBtn.addEventListener("click", async () => {
      syncBtn.disabled = true;
      syncBtn.textContent = "Syncing...";
      try {
        const res = await fetch("/api/sync", { method: "POST" });
        const data = await res.json();
        if (res.ok) {
          if (syncTimestamp && data.last_synced) {
            syncTimestamp.textContent = `Synced ${data.last_synced.slice(0, 10)}`;
          }
          window.location.reload();
        } else {
          syncBtn.textContent = "Sync failed";
          syncBtn.disabled = false;
        }
      } catch {
        syncBtn.textContent = "Offline / Retry";
        syncBtn.disabled = false;
      }
    });
  }
})();
