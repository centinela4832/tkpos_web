const CACHE = 'tkpos-v2';
const STATIC_URLS = [
    '/static/css/bootstrap.min.css',
    '/static/css/bootstrap-icons.css',
    '/static/webfonts/bootstrap-icons.woff2',
    '/static/js/bootstrap.bundle.min.js',
    '/static/js/html2canvas.min.js',
    '/static/js/db.js',
    '/static/js/pwa.js',
    '/static/manifest.json',
    '/static/offline.html',
];
const PAGE_CACHE = 'tkpos-pages-v1';
const API_CACHE = 'tkpos-api-v1';

self.addEventListener('install', function(e) {
    e.waitUntil(
        caches.open(CACHE).then(function(cache) {
            return cache.addAll(STATIC_URLS);
        })
    );
    self.skipWaiting();
});

self.addEventListener('activate', function(e) {
    e.waitUntil(
        caches.keys().then(function(keys) {
            return Promise.all(keys.filter(function(k) {
                return k !== CACHE && k !== PAGE_CACHE && k !== API_CACHE;
            }).map(function(k) { return caches.delete(k); }));
        })
    );
    self.clients.claim();
});

self.addEventListener('fetch', function(e) {
    var url = new URL(e.request.url);
    if (url.origin !== self.location.origin) return;

    var path = url.pathname;

    // Static files: cache-first
    if (path.startsWith('/static/')) {
        e.respondWith(cacheFirst(e.request, CACHE));
        return;
    }

    // API calls: network-first, fallback to API cache
    if (path.startsWith('/ventas/api/') || path.startsWith('/inventario/api/') || path.startsWith('/clientes/api/')) {
        e.respondWith(networkFirst(e.request, API_CACHE));
        return;
    }

    // HTML pages: network-first, fallback to page cache
    if (e.request.mode === 'navigate' || e.request.headers.get('Accept').includes('text/html')) {
        e.respondWith(
            fetch(e.request).then(function(resp) {
                if (resp.ok) {
                    return caches.open(PAGE_CACHE).then(function(cache) {
                        cache.put(e.request, resp.clone());
                        return resp;
                    });
                }
                return resp;
            }).catch(function() {
                return caches.match(e.request).then(function(cached) {
                    if (cached) return cached;
                    return caches.match('/static/offline.html');
                });
            })
        );
        return;
    }

    // Other requests (POST, etc): network only
    e.respondWith(fetch(e.request).catch(function() {
        return new Response(JSON.stringify({ error: 'offline' }), {
            status: 503, headers: { 'Content-Type': 'application/json' }
        });
    }));
});

function cacheFirst(request, cacheName) {
    return caches.match(request).then(function(resp) {
        return resp || fetch(request).then(function(fetchResp) {
            if (!fetchResp.ok) return fetchResp;
            return caches.open(cacheName).then(function(cache) {
                cache.put(request, fetchResp.clone());
                return fetchResp;
            });
        });
    });
}

function networkFirst(request, cacheName) {
    return fetch(request).then(function(resp) {
        if (resp.ok) {
            return caches.open(cacheName).then(function(cache) {
                cache.put(request, resp.clone());
                return resp;
            });
        }
        return resp;
    }).catch(function() {
        return caches.match(request).then(function(resp) {
            return resp || new Response(JSON.stringify({ error: 'offline' }), {
                status: 503, headers: { 'Content-Type': 'application/json' }
            });
        });
    });
}

// Listen for sync messages from the page (fallback when Background Sync is unreliable)
self.addEventListener('message', function(e) {
    if (e.data && e.data.type === 'sync-ventas') {
        e.waitUntil(syncVentas());
    }
});

// Background Sync
self.addEventListener('sync', function(e) {
    if (e.tag === 'sync-ventas') {
        e.waitUntil(syncVentas());
    }
});

function syncVentas() {
    return new Promise(function(resolve, reject) {
        var req = indexedDB.open('tkpos_offline', 1);
        req.onsuccess = function() {
            var db = req.result;
            var tx = db.transaction('pending_sales', 'readonly');
            var store = tx.objectStore('pending_sales');
            var getAll = store.getAll();
            getAll.onsuccess = function() {
                var sales = getAll.result;
                if (!sales || sales.length === 0) { resolve(); return; }
                var pendientes = sales.length;
                sales.forEach(function(sale) {
                    fetch('/ventas/procesar/', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': sale.csrf },
                        body: JSON.stringify(sale.data)
                    }).then(function(r) {
                        if (r.ok) {
                            var delTx = db.transaction('pending_sales', 'readwrite');
                            delTx.objectStore('pending_sales').delete(sale.id);
                        }
                        pendientes--;
                        if (pendientes === 0) resolve();
                    }).catch(function() { pendientes--; if (pendientes === 0) resolve(); });
                });
            };
        };
        req.onerror = function() { reject(); };
    });
}
