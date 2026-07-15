(function() {
    var banner = null;
    var badge = null;
    var isOnline = navigator.onLine;
    var syncInterval = null;

    function actualizarEstado() {
        isOnline = navigator.onLine;
        if (!banner) return;
        if (!isOnline) {
            banner.style.display = 'flex';
            banner.classList.remove('bg-success');
            banner.classList.add('bg-warning');
            banner.querySelector('.estado-texto').textContent = 'Sin conexión — modo offline';
            mostrarPendientes();
        } else {
            banner.style.display = 'none';
            sincronizarVentasPendientes();
        }
    }

    function mostrarPendientes() {
        if (!badge) return;
        TkDB.ventasPendientes().then(function(n) {
            badge.style.display = n > 0 ? 'inline' : 'none';
            if (n > 0) badge.textContent = n + ' venta(s) pendiente(s)';
        });
    }

    function sincronizarVentasPendientes() {
        if ('serviceWorker' in navigator && 'SyncManager' in window) {
            navigator.serviceWorker.ready.then(function(reg) {
                reg.sync.register('sync-ventas');
            });
        }
        // Fallback: sync via direct fetch
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.ready.then(function(reg) {
                reg.active.postMessage({ type: 'sync-ventas' });
            });
        }
        setTimeout(mostrarPendientes, 3000);
    }

    function crearBanner() {
        banner = document.createElement('div');
        banner.id = 'offline-banner';
        banner.style.cssText = 'display:none;position:fixed;top:0;left:0;right:0;z-index:9999;padding:6px 12px;font-size:13px;align-items:center;justify-content:space-between;color:#fff;';
        banner.innerHTML = '<span class="estado-texto">Sin conexión</span><span id="pendientes-badge" style="display:none;background:#fff;color:#856404;padding:2px 8px;border-radius:10px;font-size:11px;"></span>';
        document.body.prepend(banner);
        badge = document.getElementById('pendientes-badge');
    }

    function registrarSW() {
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js', { scope: '/' }).then(function(reg) {
                // Listen for messages from the SW
                reg.active.addEventListener('message', function(e) {
                    if (e.data && e.data.type === 'sync-complete') {
                        mostrarPendientes();
                    }
                });
            });
        }
    }

    function sincronizarDatos() {
        if (!navigator.onLine) return;
        fetch('/inventario/api/productos/').then(function(r) { return r.ok ? r.json() : []; }).then(TkDB.guardarProductos).catch(function() {});
        fetch('/clientes/api/clientes/').then(function(r) { return r.ok ? r.json() : []; }).then(TkDB.guardarClientes).catch(function() {});
        fetch('/ventas/api/tasas/').then(function(r) { return r.ok ? r.json() : {}; }).then(function(t) {
            if (t.USD) TkDB.guardarTasa('USD', t.USD);
            if (t.EUR) TkDB.guardarTasa('EUR', t.EUR);
        }).catch(function() {});
    }

    var refreshInterval = null;

    function iniciarSyncPeriodico() {
        if (syncInterval) clearInterval(syncInterval);
        syncInterval = setInterval(function() {
            if (navigator.onLine) {
                TkDB.ventasPendientes().then(function(n) {
                    if (n > 0) sincronizarVentasPendientes();
                });
            }
        }, 30000);
        // Refresh cached data every 5 minutes
        if (refreshInterval) clearInterval(refreshInterval);
        refreshInterval = setInterval(function() {
            if (navigator.onLine) sincronizarDatos();
        }, 300000);
    }

    var origFetch = window.fetch;
    window.fetch = function(input, init) {
        if (!navigator.onLine && init && init.body && typeof init.body === 'string') {
            try {
                var parsed = JSON.parse(init.body);
                if (parsed.items) {
                    var m = document.cookie.match(/csrftoken=([^;]+)/);
                    return TkDB.encolarVenta(parsed, m ? m[1] : '').then(function() {
                        actualizarEstado();
                        return new Response(JSON.stringify({
                            success: true, offline: true,
                            mensaje: 'Venta guardada offline. Se sincronizará al recuperar conexión.'
                        }), { status: 200, headers: { 'Content-Type': 'application/json' } });
                    });
                }
            } catch(e) {}
        }
        return origFetch.call(this, input, init);
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            crearBanner();
            actualizarEstado();
            registrarSW();
            sincronizarDatos();
            iniciarSyncPeriodico();
        });
    } else {
        crearBanner();
        actualizarEstado();
        registrarSW();
        sincronizarDatos();
        iniciarSyncPeriodico();
    }

    window.addEventListener('online', function() {
        actualizarEstado();
        sincronizarDatos();
    });
    window.addEventListener('offline', actualizarEstado);
})();
