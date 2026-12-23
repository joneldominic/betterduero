/**
 * Better Duero service worker. Adapted from Better Solano (MIT, Ramon Logan Jr.).
 * Saves the shell, the emergency numbers and the service pages on the first visit,
 * so they open without a signal.
 */

// Change this when the site changes. scripts/build_pages.py fills it in.
var CACHE_VERSION = '99cd05172b';
var STATIC_CACHE = 'betterduero-static-' + CACHE_VERSION;
var RUNTIME_CACHE = 'betterduero-runtime-' + CACHE_VERSION;

// The folder this file is served from, so the site also works from a sub-folder
var ROOT = new URL('./', self.location).href;
var OFFLINE_URL = ROOT + 'offline.html';

var PRECACHE_URLS = [
  '',
  'offline.html',
  'services/',
  'services/public-safety/',
  'services/business/',
  'services/tax-payments/',
  'contact/',
  'manifest.webmanifest',
  'data/search.json',
  'assets/css/style.css',
  'assets/css/responsive.css',
  'assets/css/accessibility.css',
  'assets/css/footer.css',
  'assets/css/duero.css',
  'assets/js/translations.js',
  'assets/js/i18n.js',
  'assets/js/main.js',
  'assets/js/info-bar.js',
  'assets/js/search.js',
  'assets/js/weather.js',
  'assets/images/logo/better-duero-logo.svg',
  'assets/images/logo/better-duero-logo-white.svg',
  'assets/images/logo/favicon.svg',
].map(function (path) {
  return ROOT + path;
});

// Nice to have offline, but the site must install even when these fail
var OPTIONAL_URLS = [
  'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css',
];

// Max items in runtime cache to prevent unbounded growth
var RUNTIME_CACHE_LIMIT = 80;

// Max age for runtime-cached responses (7 days)
var RUNTIME_MAX_AGE = 7 * 24 * 60 * 60 * 1000;

// ─── Install ────────────────────────────────────────────────────────────────
self.addEventListener('install', function (event) {
  event.waitUntil(
    caches
      .open(STATIC_CACHE)
      .then(function (cache) {
        OPTIONAL_URLS.forEach(function (url) {
          cache.add(url).catch(function () {});
        });
        // All or nothing: if one of our own files is missing, install fails
        return cache.addAll(PRECACHE_URLS);
      })
      .then(function () {
        return self.skipWaiting();
      })
  );
});

// ─── Activate ───────────────────────────────────────────────────────────────
self.addEventListener('activate', function (event) {
  var currentCaches = [STATIC_CACHE, RUNTIME_CACHE];
  event.waitUntil(
    caches
      .keys()
      .then(function (cacheNames) {
        return Promise.all(
          cacheNames
            .filter(function (name) {
              return currentCaches.indexOf(name) === -1;
            })
            .map(function (name) {
              return caches.delete(name);
            })
        );
      })
      .then(function () {
        return self.clients.claim();
      })
  );
});

// ─── Message handler — allow clients to trigger skipWaiting ─────────────────
self.addEventListener('message', function (event) {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
});

// ─── Helpers ────────────────────────────────────────────────────────────────

/**
 * Trim a cache to a max number of entries (FIFO)
 */
function trimCache(cacheName, maxItems) {
  caches.open(cacheName).then(function (cache) {
    cache.keys().then(function (keys) {
      if (keys.length > maxItems) {
        cache.delete(keys[0]).then(function () {
          trimCache(cacheName, maxItems);
        });
      }
    });
  });
}

/**
 * Check if a cached response is still fresh
 */
function isFresh(response, maxAge) {
  if (!response) return false;
  var dateHeader = response.headers.get('date');
  if (!dateHeader) return true; // no date = assume fresh
  var age = Date.now() - new Date(dateHeader).getTime();
  return age < maxAge;
}

/**
 * Determine if a request is for a static asset
 */
function isStaticAsset(url) {
  return /\.(css|js|svg|ico|png|jpg|jpeg|webp|woff2?|ttf|eot|json)(\?.*)?$/i.test(url.pathname);
}

/**
 * Determine if a request is for a data/API endpoint
 */
function isDataRequest(url) {
  return url.pathname.indexOf('/data/') !== -1 || url.hostname !== self.location.hostname;
}

// ─── Fetch Strategies ───────────────────────────────────────────────────────
self.addEventListener('fetch', function (event) {
  var url = new URL(event.request.url);

  // Skip non-GET requests and chrome-extension/devtools
  if (event.request.method !== 'GET') return;
  if (url.protocol !== 'http:' && url.protocol !== 'https:') return;

  // ── Navigation requests: Network-first with offline fallback ──
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request)
        .then(function (response) {
          // Cache successful navigation responses
          if (response.ok) {
            var clone = response.clone();
            caches.open(RUNTIME_CACHE).then(function (cache) {
              cache.put(event.request, clone);
            });
          }
          return response;
        })
        .catch(function () {
          // Try cached version first, then offline page
          return caches.match(event.request, { ignoreSearch: true }).then(function (cached) {
            return cached || caches.match(OFFLINE_URL);
          });
        })
    );
    return;
  }

  // ── Static assets: Stale-while-revalidate ──
  if (isStaticAsset(url)) {
    event.respondWith(
      caches.match(event.request).then(function (cached) {
        var fetchPromise = fetch(event.request)
          .then(function (response) {
            if (response.ok) {
              var clone = response.clone();
              caches.open(STATIC_CACHE).then(function (cache) {
                cache.put(event.request, clone);
              });
            }
            return response;
          })
          .catch(function () {
            return cached;
          });

        // Return cached immediately, update in background
        return cached || fetchPromise;
      })
    );
    return;
  }

  // ── Data/API requests: Network-first with short cache ──
  if (isDataRequest(url)) {
    event.respondWith(
      fetch(event.request)
        .then(function (response) {
          if (response.ok) {
            var clone = response.clone();
            caches.open(RUNTIME_CACHE).then(function (cache) {
              cache.put(event.request, clone);
              trimCache(RUNTIME_CACHE, RUNTIME_CACHE_LIMIT);
            });
          }
          return response;
        })
        .catch(function () {
          return caches.match(event.request);
        })
    );
    return;
  }

  // ── Everything else: Cache-first with network fallback ──
  event.respondWith(
    caches.match(event.request).then(function (cached) {
      if (cached && isFresh(cached, RUNTIME_MAX_AGE)) {
        return cached;
      }
      return fetch(event.request)
        .then(function (response) {
          if (response.ok) {
            var clone = response.clone();
            caches.open(RUNTIME_CACHE).then(function (cache) {
              cache.put(event.request, clone);
              trimCache(RUNTIME_CACHE, RUNTIME_CACHE_LIMIT);
            });
          }
          return response;
        })
        .catch(function () {
          return cached;
        });
    })
  );
});
