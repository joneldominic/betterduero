/**
 * Better Duero service worker. Adapted from Better Solano (MIT, Ramon Logan Jr.).
 * Saves the shell, the emergency numbers and the service pages on the first visit,
 * so they open without a signal.
 */

// Change this when the site changes. scripts/build_pages.py fills it in.
var CACHE_VERSION = 'e455aeb074';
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
  'assets/css/icons.css?v=0e041664',
  'assets/css/style.css?v=708d1641',
  'assets/css/responsive.css?v=137d9022',
  'assets/css/accessibility.css?v=9e571e88',
  'assets/css/footer.css?v=9d85226c',
  'assets/css/duero.css?v=d88b602f',
  'assets/fonts/inter-latin.woff2',
  'assets/js/translations.js?v=757eb1f7',
  'assets/js/i18n.js?v=0d06942f',
  'assets/js/main.js?v=a02ea454',
  'assets/js/info-bar.js?v=cb2b10be',
  'assets/js/search.js?v=dd36c1a7',
  'assets/js/weather.js?v=f296c4b9',
  'assets/images/logo/mark.svg',
  'assets/images/logo/mark-white.svg',
  'assets/images/logo/favicon.svg',
].map(function (path) {
  return ROOT + path;
});

// Max items in runtime cache to prevent unbounded growth
var RUNTIME_CACHE_LIMIT = 80;

// Max age for runtime-cached responses (7 days)
var RUNTIME_MAX_AGE = 7 * 24 * 60 * 60 * 1000;

/**
 * Save one of our own files.
 * no-cache asks the server whether the browser's copy is still current. Without it, an update
 * could save last month's stylesheet again.
 * Hosts that redirect offline.html to /offline give a response that browsers refuse to show
 * as a page, so a redirected one is saved as a plain copy.
 */
function save(cache, url) {
  return fetch(url, { cache: 'no-cache' }).then(function (response) {
    if (!response.ok) throw new Error(url + ' answered ' + response.status);
    if (!response.redirected) return cache.put(url, response);
    return response.blob().then(function (body) {
      return cache.put(
        url,
        new Response(body, { headers: { 'Content-Type': response.headers.get('Content-Type') } })
      );
    });
  });
}

// ─── Install ────────────────────────────────────────────────────────────────
self.addEventListener('install', function (event) {
  event.waitUntil(
    caches
      .open(STATIC_CACHE)
      .then(function (cache) {
        // All or nothing: if one of our own files is missing, install fails
        return Promise.all(
          PRECACHE_URLS.map(function (url) {
            return save(cache, url);
          })
        );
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
 * Determine if a request is for one of our data files
 */
function isDataRequest(url) {
  return url.pathname.indexOf('/data/') !== -1;
}

// ─── Fetch Strategies ───────────────────────────────────────────────────────
self.addEventListener('fetch', function (event) {
  var url = new URL(event.request.url);

  // Only our own files. Map tiles, weather and exchange rates go straight to the network:
  // a saved copy would show old numbers as if they were current.
  if (event.request.method !== 'GET') return;
  if (url.origin !== self.location.origin) return;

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
            if (cached) return cached;
            if (url.pathname.slice(-1) === '/') return caches.match(OFFLINE_URL);
            // /services is saved as /services/, so send the visitor there
            var folder = url.origin + url.pathname + '/';
            return caches.match(folder).then(function (page) {
              return page ? Response.redirect(folder) : caches.match(OFFLINE_URL);
            });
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

  // ── Data files: Network-first with short cache ──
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
