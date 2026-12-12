(function () {
    "use strict";

    const FAV_KEY = "tah_favorites";
    const COMPARE_KEY = "tah_compare";
    const COMPARE_HISTORY_KEY = "tah_compare_history";
    const RECENT_VIEWS_KEY = "tah_recent_views";
    const RECENT_SEARCH_KEY = "tah_recent_searches";
    const THEME_KEY = "tah_theme";

    function getStoredList(key) {
        try {
            const raw = localStorage.getItem(key);
            const parsed = raw ? JSON.parse(raw) : [];
            return Array.isArray(parsed) ? parsed : [];
        } catch (_err) {
            return [];
        }
    }

    function getStoredIds(key) {
        return getStoredList(key).map(Number).filter((n) => !Number.isNaN(n) && n > 0);
    }

    function getFavorites() {
        return getStoredIds(FAV_KEY);
    }

    function saveFavorites(ids) {
        localStorage.setItem(FAV_KEY, JSON.stringify(Array.from(new Set(ids))));
        syncFavoriteUI();
    }

    function getCompared() {
        return getStoredIds(COMPARE_KEY).slice(0, 4);
    }

    function saveCompared(ids) {
        const unique = Array.from(new Set(ids)).slice(0, 4);
        localStorage.setItem(COMPARE_KEY, JSON.stringify(unique));
        syncCompareUI();
    }

    function recordRecentSearch(term) {
        const clean = (term || "").trim();
        if (clean.length < 2) return;
        const list = getStoredList(RECENT_SEARCH_KEY).filter((t) => String(t).toLowerCase() !== clean.toLowerCase());
        list.unshift(clean);
        localStorage.setItem(RECENT_SEARCH_KEY, JSON.stringify(list.slice(0, 6)));
    }

    function escapeHtml(str) {
        return String(str || "").replace(/[&<>"']/g, (ch) => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        }[ch]));
    }

    function showToast(message) {
        const toastEl = document.getElementById("tahToast");
        const msgEl = document.getElementById("tahToastMessage");
        if (!toastEl || !msgEl || typeof bootstrap === "undefined") return;
        msgEl.textContent = message;
        bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 2400 }).show();
    }

    // Dark / Light Theme
    function initThemeToggle() {
        const btn = document.getElementById("themeToggleBtn");
        const icon = document.getElementById("themeToggleIcon");
        function syncIcon() {
            const current = document.documentElement.getAttribute("data-theme") || "light";
            if (icon) {
                icon.classList.toggle("fa-sun", current === "dark");
                icon.classList.toggle("fa-moon", current !== "dark");
            }
        }
        syncIcon();
        if (btn) {
            btn.addEventListener("click", () => {
                const current = document.documentElement.getAttribute("data-theme") || "light";
                const next = current === "dark" ? "light" : "dark";
                document.documentElement.setAttribute("data-theme", next);
                localStorage.setItem(THEME_KEY, next);
                syncIcon();
            });
        }
    }

    function syncFavoriteUI() {
        const favs = getFavorites();
        const navBadge = document.getElementById("navFavCount");
        if (navBadge) {
            navBadge.textContent = String(favs.length);
            navBadge.classList.toggle("d-none", favs.length === 0);
        }

        document.querySelectorAll(".favorite-toggle-btn").forEach((btn) => {
            const appId = Number(btn.dataset.appId);
            const isFav = favs.includes(appId);
            btn.classList.toggle("is-favorite", isFav);
            const icon = btn.querySelector("i");
            if (icon) {
                icon.classList.toggle("fa-solid", isFav);
                icon.classList.toggle("fa-regular", !isFav);
            }
            const labelSpan = btn.querySelector("span");
            if (labelSpan) labelSpan.textContent = isFav ? "Saved" : "Save";
        });
    }

    function syncCompareUI() {
        const compared = getCompared();
        const compareHref = compared.length ? `/compare?ids=${compared.join(",")}` : "/compare";

        const navBadge = document.getElementById("navCompareCount");
        if (navBadge) {
            navBadge.textContent = String(compared.length);
            navBadge.classList.toggle("d-none", compared.length === 0);
        }
        const navCompareLink = document.getElementById("navCompareLink");
        if (navCompareLink) navCompareLink.href = compareHref;

        const tray = document.getElementById("compareTray");
        const trayLabel = document.getElementById("compareTrayLabel");
        const trayGo = document.getElementById("compareTrayGo");
        if (tray && trayLabel && trayGo) {
            const onComparePage = window.location.pathname === "/compare";
            tray.classList.toggle("d-none", compared.length === 0 || onComparePage);
            trayLabel.textContent = `${compared.length} of 4 platform${compared.length === 1 ? "" : "s"} selected for comparison`;
            trayGo.href = compareHref;
        }

        document.querySelectorAll(".compare-toggle-btn").forEach((btn) => {
            const appId = Number(btn.dataset.appId);
            const isSelected = compared.includes(appId);
            btn.classList.toggle("is-compared", isSelected);
            const labelSpan = btn.querySelector("span");
            if (labelSpan) labelSpan.textContent = isSelected ? "Added" : "Compare";
        });
    }

    function bindCardActions(root = document) {
        root.querySelectorAll(".favorite-toggle-btn").forEach((btn) => {
            if (btn.dataset.bound === "1") return;
            btn.dataset.bound = "1";
            btn.addEventListener("click", () => {
                const appId = Number(btn.dataset.appId);
                const appName = btn.dataset.appName || "Application";
                let favs = getFavorites();
                if (favs.includes(appId)) {
                    favs = favs.filter((id) => id !== appId);
                    showToast(`Removed ${appName} from Favorites.`);
                    if (document.getElementById("favoritesContainer")) loadFavoritesPage();
                } else {
                    favs.push(appId);
                    showToast(`Saved ${appName} to Favorites.`);
                }
                saveFavorites(favs);
            });
        });

        root.querySelectorAll(".compare-toggle-btn").forEach((btn) => {
            if (btn.dataset.bound === "1") return;
            btn.dataset.bound = "1";
            btn.addEventListener("click", () => {
                const appId = Number(btn.dataset.appId);
                const appName = btn.dataset.appName || "Application";
                let compared = getCompared();
                if (compared.includes(appId)) {
                    compared = compared.filter((id) => id !== appId);
                    showToast(`Removed ${appName} from Compare.`);
                } else {
                    if (compared.length >= 4) {
                        showToast("You can compare up to 4 platforms at a time.");
                        return;
                    }
                    compared.push(appId);
                    showToast(`Added ${appName} to Compare.`);
                }
                saveCompared(compared);
            });
        });

        root.querySelectorAll(".share-app-btn").forEach((btn) => {
            if (btn.dataset.bound === "1") return;
            btn.dataset.bound = "1";
            btn.addEventListener("click", async () => {
                const shareUrl = btn.dataset.shareUrl || window.location.href;
                const shareTitle = btn.dataset.shareTitle || document.title;
                if (navigator.share) {
                    try {
                        await navigator.share({ title: shareTitle, url: shareUrl });
                        return;
                    } catch (_err) {}
                }
                try {
                    await navigator.clipboard.writeText(shareUrl);
                    showToast("Application link copied to clipboard.");
                } catch (_err) {
                    showToast("Share URL: " + shareUrl);
                }
            });
        });

        root.querySelectorAll(".track-outbound-link").forEach((link) => {
            if (link.dataset.trackBound === "1") return;
            link.dataset.trackBound = "1";
            link.addEventListener("click", () => {
                const appId = link.dataset.appId;
                const csrfMeta = document.querySelector('meta[name="csrf-token"]');
                const token = csrfMeta ? csrfMeta.getAttribute("content") : "";
                if (appId) {
                    fetch(`/api/track-click/${appId}`, {
                        method: "POST",
                        headers: token ? { "X-CSRF-Token": token } : {},
                        keepalive: true
                    }).catch(() => {});
                }
            });
        });
    }

    function initCompareTrayAndPage() {
        const clearBtn = document.getElementById("compareTrayClear");
        if (clearBtn) {
            clearBtn.addEventListener("click", () => {
                saveCompared([]);
                showToast("Cleared comparison list.");
            });
        }

        const pickerForm = document.getElementById("comparePickerForm");
        if (pickerForm) {
            const selects = Array.from(document.querySelectorAll(".compare-slot-select"));
            if (!window.location.search && getCompared().length > 0) {
                window.location.replace(`/compare?ids=${getCompared().join(",")}`);
                return;
            }

            // Record comparison history if 2+ apps are shown
            const params = new URLSearchParams(window.location.search);
            const currentIds = (params.get("ids") || "").split(",").map(Number).filter((n) => n > 0);
            if (currentIds.length >= 2) {
                const labels = selects.filter((s) => Number(s.value) > 0).map((s) => s.options[s.selectedIndex].text.split(" (")[0]);
                const history = getStoredList(COMPARE_HISTORY_KEY).filter((h) => h.ids !== currentIds.join(","));
                history.unshift({ ids: currentIds.join(","), label: labels.join(" vs ") });
                localStorage.setItem(COMPARE_HISTORY_KEY, JSON.stringify(history.slice(0, 5)));
            }

            const histSection = document.getElementById("compareHistorySection");
            const histList = document.getElementById("compareHistoryList");
            const savedHist = getStoredList(COMPARE_HISTORY_KEY);
            if (histSection && histList && savedHist.length > 0) {
                histSection.classList.remove("d-none");
                histList.innerHTML = savedHist.map((h) => `
                    <a href="/compare?ids=${encodeURIComponent(h.ids)}" class="btn btn-sm btn-outline-navy rounded-pill">
                        ${escapeHtml(h.label)}
                    </a>
                `).join("");
            }

            pickerForm.addEventListener("submit", (e) => {
                e.preventDefault();
                const ids = selects.map((s) => Number(s.value)).filter((n) => n > 0);
                saveCompared(ids);
                window.location.href = ids.length ? `/compare?ids=${ids.join(",")}` : "/compare";
            });

            const resetBtn = document.getElementById("resetCompareBtn");
            if (resetBtn) {
                resetBtn.addEventListener("click", () => {
                    saveCompared([]);
                    window.location.href = "/compare";
                });
            }

            // Highlight differences only switch
            const diffSwitch = document.getElementById("highlightDiffSwitch");
            const matrix = document.getElementById("compareMatrixTable");
            if (diffSwitch && matrix) {
                const rows = Array.from(matrix.querySelectorAll("tr.compare-row"));
                rows.forEach((row) => {
                    const values = Array.from(row.querySelectorAll(".compare-cell")).map((td) => td.textContent.trim());
                    const isDiff = new Set(values).size > 1;
                    row.dataset.isDiff = isDiff ? "1" : "0";
                    if (isDiff) row.classList.add("compare-row-diff");
                });
                diffSwitch.addEventListener("change", () => {
                    const onlyDiff = diffSwitch.checked;
                    rows.forEach((row) => {
                        row.classList.toggle("d-none", onlyDiff && row.dataset.isDiff === "0");
                    });
                });
            }
        }
    }

    // Dynamic search, combinable filters, sort & pagination
    function initDynamicDirectoryFilter() {
        const form = document.getElementById("directoryFilterForm");
        const gridContainer = document.getElementById("applicationsGridContainer");
        const skeleton = document.getElementById("directoryLoadingSkeleton");
        if (!form || !gridContainer) return;

        const apiUrl = gridContainer.dataset.apiUrl;
        const searchInput = document.getElementById("filterSearchInput");
        const categorySelect = document.getElementById("filterCategorySelect");
        const platformSelect = document.getElementById("filterPlatformSelect");
        const pricingSelect = document.getElementById("filterPricingSelect");
        const regionSelect = document.getElementById("filterRegionSelect");
        const brokerSelect = document.getElementById("filterBrokerSelect");
        const sortSelect = document.getElementById("filterSortSelect");
        const countBadge = document.getElementById("resultsCountBadge");

        const chkApi = document.getElementById("filterApi");
        const chkAlgo = document.getElementById("filterAlgo");
        const chkVerified = document.getElementById("filterVerified");
        const chkBeginner = document.getElementById("filterBeginner");
        const chkOpenSource = document.getElementById("filterOpenSource");

        let debounceTimer = null;

        function bindPaginationLinks() {
            gridContainer.querySelectorAll(".tah-page-link").forEach((a) => {
                a.addEventListener("click", (e) => {
                    e.preventDefault();
                    const p = Number(a.dataset.page);
                    if (p > 0) fetchFilteredApps(p);
                });
            });
        }

        async function fetchFilteredApps(page = 1) {
            const qVal = (searchInput ? searchInput.value : "").trim();
            if (qVal.length >= 2) recordRecentSearch(qVal);

            const params = new URLSearchParams({
                q: qVal,
                category: categorySelect ? categorySelect.value : "",
                platform: platformSelect ? platformSelect.value : "",
                pricing: pricingSelect ? pricingSelect.value : "",
                region: regionSelect ? regionSelect.value : "",
                broker: brokerSelect ? brokerSelect.value : "",
                sort: sortSelect ? sortSelect.value : "popular",
                page: String(page)
            });
            if (chkApi && chkApi.checked) params.set("api", "1");
            if (chkAlgo && chkAlgo.checked) params.set("algo", "1");
            if (chkVerified && chkVerified.checked) params.set("verified", "1");
            if (chkBeginner && chkBeginner.checked) params.set("beginner", "1");
            if (chkOpenSource && chkOpenSource.checked) params.set("open_source", "1");

            if (skeleton) skeleton.classList.remove("d-none");
            try {
                const response = await fetch(`${apiUrl}?${params.toString()}`);
                if (!response.ok) return;
                const data = await response.json();
                gridContainer.innerHTML = data.html;
                if (countBadge) {
                    const c = data.count;
                    countBadge.textContent = `${c} ${c === 1 ? "Application" : "Applications"}`;
                }
                if (Array.isArray(data.categories) && categorySelect) {
                    const countMap = new Map(data.categories.map((c) => [c.slug, c]));
                    Array.from(categorySelect.options).forEach((opt) => {
                        if (!opt.value) return;
                        const info = countMap.get(opt.value);
                        if (info) opt.textContent = `${info.category_name} (${info.app_count})`;
                    });
                }
                bindCardActions(gridContainer);
                bindPaginationLinks();
                syncFavoriteUI();
                syncCompareUI();

                if (window.location.pathname === "/applications") {
                    const cleanParams = new URLSearchParams();
                    for (const [k, v] of params.entries()) {
                        if (v && !(k === "sort" && v === "popular") && !(k === "page" && v === "1")) {
                            cleanParams.set(k, v);
                        }
                    }
                    const nextQuery = cleanParams.toString();
                    window.history.replaceState({}, "", nextQuery ? `/applications?${nextQuery}` : "/applications");
                }
            } catch (_err) {
                // Keep SSR fallback
            } finally {
                if (skeleton) skeleton.classList.add("d-none");
            }
        }

        form.addEventListener("submit", (e) => {
            e.preventDefault();
            fetchFilteredApps(1);
        });

        [categorySelect, platformSelect, pricingSelect, regionSelect, brokerSelect, sortSelect,
         chkApi, chkAlgo, chkVerified, chkBeginner, chkOpenSource].forEach((el) => {
            if (el) el.addEventListener("change", () => fetchFilteredApps(1));
        });

        if (searchInput) {
            searchInput.addEventListener("input", () => {
                clearTimeout(debounceTimer);
                debounceTimer = setTimeout(() => fetchFilteredApps(1), 240);
            });
        }

        bindPaginationLinks();
    }

    // Hero live search dropdown + Quick Search Modal (with Recent & Popular searches)
    function initSearchAutocomplete() {
        const heroInput = document.getElementById("heroSearchInput");
        const heroDrop = document.getElementById("heroSearchDropdown");
        const heroForm = document.getElementById("heroSearchForm");
        if (heroForm && heroInput) {
            heroForm.addEventListener("submit", () => recordRecentSearch(heroInput.value));
        }

        if (heroInput && heroDrop) {
            let heroTimer = null;
            heroInput.addEventListener("input", () => {
                clearTimeout(heroTimer);
                const q = (heroInput.value || "").trim();
                if (q.length < 2) {
                    heroDrop.classList.add("d-none");
                    heroDrop.innerHTML = "";
                    return;
                }
                heroTimer = setTimeout(async () => {
                    try {
                        const resp = await fetch(`/api/search/suggestions?q=${encodeURIComponent(q)}`);
                        if (!resp.ok) return;
                        const data = await resp.json();
                        if (!data.suggestions.length) {
                            heroDrop.innerHTML = `<div class="p-2 small text-muted">Press Enter to run full fuzzy search for "${escapeHtml(q)}"</div>`;
                            heroDrop.classList.remove("d-none");
                            return;
                        }
                        heroDrop.innerHTML = data.suggestions.map((app) => `
                            <a href="/applications/${encodeURIComponent(app.slug)}" class="d-flex justify-content-between align-items-center p-2 rounded-3 text-decoration-none text-navy">
                                <div>
                                    <div class="fw-semibold small">${escapeHtml(app.app_name)}</div>
                                    <div class="text-muted" style="font-size: 0.74rem;">${escapeHtml(app.category_name)} &middot; ${escapeHtml(app.pricing_model)}</div>
                                </div>
                                <span class="badge bg-info text-dark">View</span>
                            </a>
                        `).join("");
                        heroDrop.classList.remove("d-none");
                    } catch (_err) {}
                }, 200);
            });

            document.addEventListener("click", (e) => {
                if (!heroDrop.contains(e.target) && e.target !== heroInput) {
                    heroDrop.classList.add("d-none");
                }
            });
        }

        const input = document.getElementById("modalSearchInput");
        const resultsEl = document.getElementById("modalLiveResults");
        const modalEl = document.getElementById("quickSearchModal");
        const recentEl = document.getElementById("modalRecentSearches");
        const popularEl = document.getElementById("modalPopularSearches");
        const modalForm = document.getElementById("modalSearchForm");
        if (!input || !resultsEl) return;

        if (modalForm) {
            modalForm.addEventListener("submit", () => recordRecentSearch(input.value));
        }

        async function renderModalHistory() {
            if (recentEl) {
                const recent = getStoredList(RECENT_SEARCH_KEY);
                recentEl.innerHTML = recent.length
                    ? `<div class="small text-white-50 mb-1">Recent Searches:</div>` +
                      recent.map((t) => `<a href="/applications?q=${encodeURIComponent(t)}" class="badge rounded-pill bg-white bg-opacity-10 text-white text-decoration-none me-1 mb-1">${escapeHtml(t)}</a>`).join("")
                    : "";
            }
            if (popularEl) {
                try {
                    const r = await fetch("/api/search/suggestions");
                    if (r.ok) {
                        const d = await r.json();
                        if (d.popular_searches && d.popular_searches.length) {
                            popularEl.innerHTML = `<div class="small text-white-50 mb-1">Popular Searches:</div>` +
                                d.popular_searches.map((p) => `<a href="/applications?q=${encodeURIComponent(p.query_text)}" class="badge rounded-pill bg-info bg-opacity-25 text-info text-decoration-none me-1 mb-1">${escapeHtml(p.query_text)}</a>`).join("");
                        }
                    }
                } catch (_err) {}
            }
        }

        if (modalEl) {
            modalEl.addEventListener("shown.bs.modal", () => {
                input.focus();
                renderModalHistory();
            });
        }

        let timer = null;
        input.addEventListener("input", () => {
            clearTimeout(timer);
            const q = (input.value || "").trim();
            if (q.length < 2) {
                resultsEl.innerHTML = "";
                return;
            }
            timer = setTimeout(async () => {
                try {
                    const resp = await fetch(`/api/applications/search?q=${encodeURIComponent(q)}&limit=5`);
                    if (!resp.ok) return;
                    const data = await resp.json();
                    if (!data.applications.length) {
                        resultsEl.innerHTML = `<div class="text-white-50 small py-2">No matching trading apps found for "${escapeHtml(q)}".</div>`;
                        return;
                    }
                    resultsEl.innerHTML = data.applications.map((app) => `
                        <a href="/applications/${encodeURIComponent(app.slug)}" class="d-flex justify-content-between align-items-center p-2 rounded-3 text-decoration-none text-white border border-secondary border-opacity-25 mb-2 bg-white bg-opacity-10">
                            <div>
                                <div class="fw-semibold">${escapeHtml(app.app_name)}</div>
                                <div class="small text-white-50">${escapeHtml(app.category_name)} &middot; ${escapeHtml(app.pricing_model || "Free")} &middot; ${escapeHtml((app.platforms || []).join(", ") || "Web")}</div>
                            </div>
                            <span class="badge bg-info text-dark">View</span>
                        </a>
                    `).join("");
                } catch (_err) {
                    resultsEl.innerHTML = "";
                }
            }, 220);
        });
    }

    // Recently Viewed Applications (details tracker + deduped view beacon + homepage renderer)
    async function initRecentlyViewed() {
        const detailHeader = document.querySelector("[data-track-recent-id]");
        if (detailHeader) {
            const id = Number(detailHeader.dataset.trackRecentId);
            if (id > 0) {
                const list = getStoredIds(RECENT_VIEWS_KEY).filter((x) => x !== id);
                list.unshift(id);
                localStorage.setItem(RECENT_VIEWS_KEY, JSON.stringify(list.slice(0, 6)));
                const viewUrl = detailHeader.dataset.trackViewUrl;
                const csrfMeta = document.querySelector('meta[name="csrf-token"]');
                const token = csrfMeta ? csrfMeta.getAttribute("content") : "";
                if (viewUrl) {
                    fetch(viewUrl, {
                        method: "POST",
                        headers: token ? { "X-CSRF-Token": token } : {},
                        keepalive: true
                    }).catch(() => {});
                }
            }
        }

        const section = document.getElementById("recentlyViewedSection");
        const grid = document.getElementById("recentlyViewedGrid");
        const clearBtn = document.getElementById("clearRecentViewsBtn");
        if (!section || !grid) return;

        const ids = getStoredIds(RECENT_VIEWS_KEY).slice(0, 3);
        if (!ids.length) return;

        try {
            const resp = await fetch(`/api/favorites?ids=${ids.join(",")}`);
            if (!resp.ok) return;
            const data = await resp.json();
            if (data.count > 0) {
                grid.innerHTML = data.html;
                section.classList.remove("d-none");
                bindCardActions(grid);
                syncFavoriteUI();
                syncCompareUI();
            }
        } catch (_err) {}

        if (clearBtn) {
            clearBtn.addEventListener("click", () => {
                localStorage.removeItem(RECENT_VIEWS_KEY);
                section.classList.add("d-none");
            });
        }
    }

    async function loadFavoritesPage() {
        const container = document.getElementById("favoritesContainer");
        const clearBtn = document.getElementById("clearFavoritesBtn");
        if (!container) return;

        const favs = getFavorites();
        if (clearBtn) {
            clearBtn.classList.toggle("d-none", favs.length === 0);
            if (!clearBtn.dataset.bound) {
                clearBtn.dataset.bound = "1";
                clearBtn.addEventListener("click", () => {
                    saveFavorites([]);
                    loadFavoritesPage();
                    showToast("Cleared all saved favorites.");
                });
            }
        }

        if (!favs.length) {
            container.innerHTML = `
                <div class="text-center py-5 px-3 tah-surface-card rounded-4 shadow-sm border">
                    <div class="tah-empty-icon mx-auto mb-3"><i class="fa-regular fa-bookmark fs-2 text-info"></i></div>
                    <h2 class="h5 fw-bold text-navy mb-2">No Favorites Saved Yet</h2>
                    <p class="text-muted mb-4">Click the bookmark icon on any trading application card to save it here for quick access.</p>
                    <a href="/applications" class="btn btn-navy px-4">Browse Trading Applications</a>
                </div>
            `;
            return;
        }

        try {
            const resp = await fetch(`/api/favorites?ids=${favs.join(",")}`);
            if (!resp.ok) throw new Error("Failed");
            const data = await resp.json();
            container.innerHTML = data.html;
            bindCardActions(container);
            syncFavoriteUI();
            syncCompareUI();
        } catch (_err) {
            container.innerHTML = `<div class="alert alert-warning">Unable to load favorites right now.</div>`;
        }
    }

    async function initMarketStrip() {
        const strip = document.getElementById("marketStrip");
        const itemsEl = document.getElementById("marketStripItems");
        const tsEl = document.getElementById("marketStripTimestamp");
        if (!strip || !itemsEl || !tsEl) return;

        try {
            const resp = await fetch("/api/market-strip", { headers: { Accept: "application/json" } });
            if (!resp.ok) return;
            const data = await resp.json();
            if (!data || !data.available || !Array.isArray(data.items) || !data.items.length || !data.delayed_label) {
                strip.classList.add("d-none");
                return;
            }

            itemsEl.innerHTML = data.items.map((item) => {
                const priceNum = Number(item.price);
                const prefix = item.currency === "INR" ? "₹" : "$";
                const formattedPrice = Number.isFinite(priceNum)
                    ? prefix + priceNum.toLocaleString("en-IN", { maximumFractionDigits: 2 })
                    : "-";
                let chgHtml = "";
                if (item.change_pct !== null && item.change_pct !== undefined && Number.isFinite(Number(item.change_pct))) {
                    const chg = Number(item.change_pct);
                    const cls = chg >= 0 ? "text-success" : "text-danger";
                    const sign = chg >= 0 ? "+" : "";
                    chgHtml = `<span class="${cls} fw-semibold ms-1">${sign}${chg.toFixed(2)}%</span>`;
                }
                return `<span class="tah-market-pill"><strong class="text-white">${escapeHtml(item.label || item.symbol)}</strong> <span class="text-info ms-1">${escapeHtml(formattedPrice)}</span>${chgHtml}</span>`;
            }).join("");

            tsEl.textContent = data.delayed_label;
            strip.classList.remove("d-none");
        } catch (_err) {
            strip.classList.add("d-none");
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        initThemeToggle();
        initMarketStrip();
        bindCardActions(document);
        syncFavoriteUI();
        syncCompareUI();
        initCompareTrayAndPage();
        initDynamicDirectoryFilter();
        initSearchAutocomplete();
        initRecentlyViewed();
        loadFavoritesPage();
    });
})();
