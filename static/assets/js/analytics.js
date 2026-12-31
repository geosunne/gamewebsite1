// Unified GA4 event instrumentation for BTW game with production-host guard.
((root) => {
    const PRODUCTION_HOSTS = new Set(['btwgame.com', 'www.btwgame.com']);
    const ENGAGED_DELAY_MS = 30000;
    const SEARCH_DEBOUNCE_MS = 600;
    const HEARTBEAT_MILESTONES_SEC = [15, 45, 120, 300];
    const HEARTBEAT_TICK_MS = 1000;

    const AUTOMATION_UA_PATTERN = /HeadlessChrome|Playwright|Puppeteer|Selenium|PhantomJS/i;

    function isProductionHost(hostname) {
        const host = String(hostname || '').toLowerCase().trim();
        return PRODUCTION_HOSTS.has(host);
    }

    function isAutomatedBrowser(win) {
        const nav = (win && win.navigator) || null;
        if (!nav) return false;
        if (nav.webdriver === true) return true;
        return AUTOMATION_UA_PATTERN.test(String(nav.userAgent || ''));
    }

    function isNoTrackEnabled(win) {
        const search = String((win && win.location && win.location.search) || '');
        const storage = win && win.localStorage;
        if (/(?:^|[?&])notrack=0(?:&|$)/i.test(search)) {
            try {
                if (storage && typeof storage.removeItem === 'function') {
                    storage.removeItem('btw_notrack');
                }
            } catch (e) {}
            return false;
        }
        if (/(?:^|[?&])notrack=1(?:&|$)/i.test(search)) {
            try {
                if (storage && typeof storage.setItem === 'function') {
                    storage.setItem('btw_notrack', '1');
                }
            } catch (e) {}
            return true;
        }
        try {
            if (storage && typeof storage.getItem === 'function' && storage.getItem('btw_notrack') === '1') {
                return true;
            }
        } catch (e) {}
        return false;
    }

    function cleanParam(value, maxLen = 100) {
        const text = String(value || '').replace(/\s+/g, ' ').trim();
        return text.length > maxLen ? text.slice(0, maxLen) : text;
    }

    function detectSection(element) {
        if (!element || typeof element.closest !== 'function') return 'page';
        if (element.closest('header')) return 'header';
        if (element.closest('footer')) return 'footer';
        if (element.closest('.side-rail')) return 'side_rail';
        if (element.closest('.play-next-panel')) return 'play_next';
        if (element.closest('.related-games')) return 'related_games';
        if (element.closest('.geo-answer-section')) return 'home_geo';
        if (element.closest('.category-guide')) return 'guide';
        if (element.closest('.home-category-shelf')) return 'home_shelf';
        if (element.closest('.priority-shelf')) return 'home_popular';
        if (element.closest('.games-section')) return 'catalog_grid';
        return 'page';
    }

    function extractSlug(pathname, prefix) {
        if (!pathname || !pathname.startsWith(prefix)) return '';
        return pathname.slice(prefix.length).replace(/\/+$/, '').replace(/\.html$/, '');
    }

    function createTracker(options = {}) {
        const win = options.window || (typeof window !== 'undefined' ? window : null);
        const doc = options.document || (typeof document !== 'undefined' ? document : null);
        const hostname = options.hostname !== undefined
            ? options.hostname
            : (win && win.location ? win.location.hostname : '');
        const enabled = isProductionHost(hostname) && !isAutomatedBrowser(win) && !isNoTrackEnabled(win);
        const sendFn = options.send || ((eventName, params) => {
            if (win && typeof win.gtag === 'function') {
                win.gtag('event', eventName, params);
            }
        });

        let playStarted = false;
        let engagedSent = false;
        let engagedTimer = null;
        let searchTimer = null;
        let heartbeatInterval = null;
        let visibleElapsedSec = 0;
        let lastReportedVisibleSec = 0;
        let nextMilestoneIndex = 0;
        let lastSearchSent = '';
        const seenFaqs = new Set();
        const milestones = Array.isArray(options.heartbeatMilestonesSec)
            ? options.heartbeatMilestonesSec
            : HEARTBEAT_MILESTONES_SEC;
        const tickMs = options.heartbeatTickMs !== undefined ? options.heartbeatTickMs : HEARTBEAT_TICK_MS;

        function getGameContext() {
            const body = doc && doc.body;
            const ds = (body && body.dataset) || {};
            return {
                pageType: ds.pageType || 'page',
                gameSlug: ds.gameSlug || '',
                gameTitle: ds.gameTitle || '',
                gameCategory: ds.gameCategory || '',
                gameSource: ds.gameSource || '',
            };
        }

        function track(eventName, params = {}) {
            if (!enabled || !eventName) return false;
            const cleaned = {};
            for (const [key, value] of Object.entries(params)) {
                if (value === undefined || value === null || value === '') continue;
                cleaned[key] = typeof value === 'string' ? cleanParam(value) : value;
            }
            sendFn(eventName, cleaned);
            return true;
        }

        function scheduleEngagedPlay(ctx) {
            if (engagedSent || engagedTimer) return;
            const timerHost = win || globalThis;
            engagedTimer = timerHost.setTimeout(() => {
                engagedTimer = null;
                if (engagedSent) return;
                if (doc && doc.hidden) return;
                engagedSent = true;
                track('game_play_engaged', {
                    game_slug: ctx.gameSlug,
                    game_name: ctx.gameTitle,
                    game_category: ctx.gameCategory,
                    game_source: ctx.gameSource,
                    engaged_seconds: Math.round(ENGAGED_DELAY_MS / 1000),
                });
            }, options.engagedDelayMs !== undefined ? options.engagedDelayMs : ENGAGED_DELAY_MS);
        }

        function markPlayStart(trigger) {
            const ctx = getGameContext();
            if (ctx.pageType !== 'game' || !ctx.gameSlug) return false;
            if (playStarted) return false;
            playStarted = true;
            const sent = track('game_play_start', {
                game_slug: ctx.gameSlug,
                game_name: ctx.gameTitle,
                game_category: ctx.gameCategory,
                game_source: ctx.gameSource,
                trigger: trigger || 'interaction',
            });
            if (sent) scheduleEngagedPlay(ctx);
            return sent;
        }

        function trackSearch(rawQuery, surface, resultCount) {
            const query = cleanParam(rawQuery, 80).toLowerCase();
            if (query.length < 2 || query === lastSearchSent) return false;
            lastSearchSent = query;
            return track('site_search', {
                search_term: query,
                search_surface: surface || 'catalog',
                result_count: typeof resultCount === 'number' ? resultCount : undefined,
            });
        }

        function stopHeartbeat() {
            if (heartbeatInterval !== null) {
                const timerHost = win || globalThis;
                timerHost.clearInterval(heartbeatInterval);
                heartbeatInterval = null;
            }
        }

        function flushHeartbeatRemainder(ctx) {
            const remainderSec = visibleElapsedSec - lastReportedVisibleSec;
            if (remainderSec < 5) return;
            lastReportedVisibleSec = visibleElapsedSec;
            track('game_play_heartbeat', {
                game_slug: ctx.gameSlug,
                game_name: ctx.gameTitle,
                game_category: ctx.gameCategory,
                game_source: ctx.gameSource,
                elapsed_seconds: visibleElapsedSec,
                engagement_time_msec: remainderSec * 1000,
                transport_type: 'beacon',
            });
        }

        function startVisibleHeartbeat(ctx) {
            if (!enabled || ctx.pageType !== 'game' || !ctx.gameSlug || !milestones.length) return;
            if (heartbeatInterval !== null) return;
            const timerHost = win || globalThis;
            const tickSec = Math.max(1, Math.round(tickMs / 1000));
            heartbeatInterval = timerHost.setInterval(() => {
                if (doc && (doc.hidden || doc.visibilityState === 'hidden')) return;
                visibleElapsedSec += tickSec;
                while (nextMilestoneIndex < milestones.length && visibleElapsedSec >= milestones[nextMilestoneIndex]) {
                    const milestone = milestones[nextMilestoneIndex];
                    nextMilestoneIndex += 1;
                    const deltaSec = Math.max(1, milestone - lastReportedVisibleSec);
                    lastReportedVisibleSec = milestone;
                    track('game_play_heartbeat', {
                        game_slug: ctx.gameSlug,
                        game_name: ctx.gameTitle,
                        game_category: ctx.gameCategory,
                        game_source: ctx.gameSource,
                        elapsed_seconds: milestone,
                        engagement_time_msec: deltaSec * 1000,
                    });
                }
                if (nextMilestoneIndex >= milestones.length) {
                    stopHeartbeat();
                }
            }, tickMs);
            if (win && typeof win.addEventListener === 'function') {
                win.addEventListener('pagehide', () => {
                    flushHeartbeatRemainder(ctx);
                    stopHeartbeat();
                }, { once: true });
            }
        }

        function init() {
            if (!doc || !win) return;
            const ctx = getGameContext();

            // 1. Game detail view & visible-only engagement heartbeat (fixes cross-origin iframe 0s blind spot)
            if (ctx.pageType === 'game' && ctx.gameSlug) {
                track('game_view', {
                    game_slug: ctx.gameSlug,
                    game_name: ctx.gameTitle,
                    game_category: ctx.gameCategory,
                    game_source: ctx.gameSource,
                });
                startVisibleHeartbeat(ctx);

                // Detect first focus entering the game iframe.
                win.addEventListener('blur', () => {
                    const iframe = doc.getElementById('gameIframe');
                    if (iframe && doc.activeElement === iframe) {
                        markPlayStart('iframe_focus');
                    }
                });

                const fsBtn = doc.getElementById('fullscreenBtn');
                if (fsBtn) {
                    fsBtn.addEventListener('click', () => {
                        const target = doc.getElementById('gameIframe') || doc.getElementById('gameContainer');
                        if (target) {
                            const req = target.requestFullscreen || target.webkitRequestFullscreen || target.msRequestFullscreen;
                            if (typeof req === 'function') {
                                try {
                                    req.call(target);
                                } catch (_) {
                                    // Ignore browser gesture/policy errors.
                                }
                            }
                        }
                        markPlayStart('fullscreen_button');
                        track('game_fullscreen', {
                            game_slug: ctx.gameSlug,
                            game_name: ctx.gameTitle,
                            game_category: ctx.gameCategory,
                        });
                    });
                }
            }

            // 2. Delegated link & button click tracking
            doc.addEventListener('click', (event) => {
                const target = event.target;
                if (!target || typeof target.closest !== 'function') return;

                const loadMore = target.closest('#loadMoreBtn, #categoryLoadMoreBtn');
                if (loadMore) {
                    track('catalog_load_more', {
                        page_type: ctx.pageType,
                        page_path: win.location ? win.location.pathname : '',
                        button_id: loadMore.id,
                    });
                    return;
                }

                const playNowAnchor = target.closest('a[href="#gameContainer"]');
                if (playNowAnchor) {
                    markPlayStart('play_now_button');
                    return;
                }

                const anchor = target.closest('a[href]');
                if (!anchor) return;
                const href = anchor.getAttribute('href') || '';
                const section = detectSection(anchor);

                if (anchor.getAttribute('rel') === 'external' && ctx.pageType === 'game') {
                    track('source_link_click', {
                        game_slug: ctx.gameSlug,
                        game_source: ctx.gameSource,
                        destination_url: href,
                    });
                    return;
                }

                if (href.startsWith('/categories/')) {
                    track('category_click', {
                        category_slug: extractSlug(href, '/categories/'),
                        source_page_type: ctx.pageType,
                        source_section: section,
                    });
                    return;
                }

                if (href.startsWith('/best/')) {
                    track('best_guide_click', {
                        guide_slug: extractSlug(href, '/best/'),
                        source_page_type: ctx.pageType,
                        source_section: section,
                    });
                    return;
                }

                if (href.startsWith('/games/') && ctx.pageType === 'game') {
                    track('related_game_click', {
                        from_slug: ctx.gameSlug,
                        target_slug: extractSlug(href, '/games/'),
                        source_section: section,
                    });
                }
            });

            // 3. Header search submit
            const navInput = doc.getElementById('navSearchInput');
            if (navInput && navInput.form) {
                navInput.form.addEventListener('submit', () => {
                    trackSearch(navInput.value, 'header_nav');
                });
            }

            // 4. Catalog search input (debounced)
            const catalogInput = doc.getElementById('searchInput');
            if (catalogInput) {
                const timerHost = win || globalThis;
                catalogInput.addEventListener('input', () => {
                    timerHost.clearTimeout(searchTimer);
                    searchTimer = timerHost.setTimeout(() => {
                        const countNode = doc.getElementById('resultsCount');
                        const match = countNode ? String(countNode.textContent || '').match(/\d+/) : null;
                        trackSearch(catalogInput.value, 'catalog_filter', match ? Number(match[0]) : undefined);
                    }, options.searchDebounceMs !== undefined ? options.searchDebounceMs : SEARCH_DEBOUNCE_MS);
                });
            }

            // 5. FAQ expand tracking
            doc.querySelectorAll('details.faq-item').forEach((details) => {
                details.addEventListener('toggle', () => {
                    if (!details.open) return;
                    const summary = details.querySelector('summary');
                    const question = cleanParam(summary ? summary.textContent : '', 100);
                    if (!question || seenFaqs.has(question)) return;
                    seenFaqs.add(question);
                    track('faq_toggle', {
                        question,
                        page_type: ctx.pageType,
                        page_path: win.location ? win.location.pathname : '',
                    });
                });
            });
        }

        return {
            enabled,
            track,
            markPlayStart,
            trackSearch,
            stopHeartbeat,
            init,
        };
    }

    const api = {
        isProductionHost,
        isAutomatedBrowser,
        isNoTrackEnabled,
        createTracker,
        PRODUCTION_HOSTS,
        HEARTBEAT_MILESTONES_SEC,
    };
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = api;
    }
    if (root && typeof root === 'object') {
        root.BTWAnalytics = api;
        if (typeof document !== 'undefined') {
            const tracker = createTracker({ window: root, document });
            root.BTWAnalytics.tracker = tracker;
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', () => tracker.init(), { once: true });
            } else {
                tracker.init();
            }
        }
    }
})(typeof window !== 'undefined' ? window : globalThis);
