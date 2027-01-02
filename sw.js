/* 한·히 대조 성경 — PWA 오프라인 캐시 서비스 워커 (sw.js)
   전략:
   - HTML/CSS/JS/매니페스트/아이콘/data/index.json: Network-First (모바일 Chrome에서 최신 배포를 바로 반영)
   - data/books/*.json: Stale-While-Revalidate (한 번 연 책·장은 오프라인에서도 즉시 표시하고 온라인일 때 백그라운드 갱신) */
(function () {
  'use strict';

  var ASSET_VER = '20270102b';
  var SHELL_CACHE = 'hhb-shell-' + ASSET_VER;
  var DATA_CACHE = 'hhb-data-v1';

  var SHELL_URLS = [
    './',
    './index.html',
    './manifest.json',
    './icons/icon.svg',
    './icons/icon-192.png',
    './icons/icon-512.png',
    './css/oled.css?v=' + ASSET_VER,
    './js/core.js?v=' + ASSET_VER,
    './js/store.js?v=' + ASSET_VER,
    './js/sidebar.js?v=' + ASSET_VER,
    './js/reader.js?v=' + ASSET_VER,
    './js/app.js?v=' + ASSET_VER,
    './js/ppt.js?v=' + ASSET_VER,
    './data/index.json'
  ];

  function isCacheable(res) {
    return !!res && res.ok && res.type === 'basic' && !res.redirected;
  }

  function relPathFromScope(url) {
    var scopePath = new URL(self.registration.scope).pathname;
    if (url.pathname.indexOf(scopePath) !== 0) return null;
    return url.pathname.slice(scopePath.length);
  }

  function isBookDataPath(relPath) {
    return typeof relPath === 'string' && /^data\/books\/[^/]+\.json$/.test(relPath);
  }

  function networkFirst(request, isNavigate) {
    var netReq = isNavigate ? request : new Request(request.url, { cache: 'no-cache' });
    return fetch(netReq).then(function (res) {
      if (isCacheable(res)) {
        var copy1 = res.clone();
        var copy2 = isNavigate ? res.clone() : null;
        return caches.open(SHELL_CACHE).then(function (cache) {
          var ops = [cache.put(request.url, copy1)];
          if (copy2) ops.push(cache.put('./index.html', copy2));
          return Promise.all(ops);
        }).catch(function () {}).then(function () {
          return res;
        });
      }
      return res;
    }).catch(function () {
      return caches.open(SHELL_CACHE).then(function (cache) {
        return cache.match(request.url).then(function (hit) {
          if (hit) return hit;
          if (isNavigate) {
            return cache.match('./index.html').then(function (idx) {
              return idx || cache.match('./');
            });
          }
          return cache.match(request.url, { ignoreSearch: true });
        });
      }).then(function (fallback) {
        if (fallback) return fallback;
        return Response.error();
      });
    });
  }

  function staleWhileRevalidateBook(event, url) {
    var cacheKey = url.origin + url.pathname;
    var updatePromise = caches.open(DATA_CACHE).then(function (cache) {
      return fetch(cacheKey, { cache: 'no-cache' }).then(function (res) {
        if (isCacheable(res)) {
          var copy = res.clone();
          return cache.put(cacheKey, copy).catch(function () {}).then(function () {
            return res;
          });
        }
        return res;
      });
    });
    event.waitUntil(updatePromise.catch(function () {}));

    return caches.open(DATA_CACHE).then(function (cache) {
      return cache.match(cacheKey).then(function (cached) {
        return cached || updatePromise;
      });
    });
  }

  self.addEventListener('install', function (event) {
    event.waitUntil(
      caches.open(SHELL_CACHE)
        .then(function (cache) {
          return cache.addAll(SHELL_URLS);
        })
        .then(function () {
          return self.skipWaiting();
        })
    );
  });

  self.addEventListener('activate', function (event) {
    event.waitUntil(
      caches.keys()
        .then(function (keys) {
          return Promise.all(
            keys.map(function (key) {
              if (key !== SHELL_CACHE && key !== DATA_CACHE) {
                return caches.delete(key);
              }
              return Promise.resolve();
            })
          );
        })
        .then(function () {
          return self.clients.claim();
        })
    );
  });

  self.addEventListener('fetch', function (event) {
    var req = event.request;
    if (req.method !== 'GET') return;

    var url = new URL(req.url);
    if (url.origin !== self.location.origin) return;

    var relPath = relPathFromScope(url);
    if (relPath === null) return;

    if (isBookDataPath(relPath)) {
      event.respondWith(staleWhileRevalidateBook(event, url));
      return;
    }

    event.respondWith(networkFirst(req, req.mode === 'navigate'));
  });
})();
