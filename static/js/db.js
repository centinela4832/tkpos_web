var DB_NAME = 'tkpos_offline';
var DB_VERSION = 1;

function openDB() {
    return new Promise(function(resolve, reject) {
        var req = indexedDB.open(DB_NAME, DB_VERSION);
        req.onupgradeneeded = function(e) {
            var db = e.target.result;
            if (!db.objectStoreNames.contains('pending_sales')) {
                db.createObjectStore('pending_sales', { keyPath: 'id', autoIncrement: true });
            }
            if (!db.objectStoreNames.contains('productos')) {
                db.createObjectStore('productos', { keyPath: 'id' });
            }
            if (!db.objectStoreNames.contains('clientes')) {
                db.createObjectStore('clientes', { keyPath: 'id' });
            }
            if (!db.objectStoreNames.contains('tasas')) {
                db.createObjectStore('tasas', { keyPath: 'moneda' });
            }
        };
        req.onsuccess = function(e) { resolve(e.target.result); };
        req.onerror = function(e) { reject(e.target.error); };
    });
}

var TkDB = {
    guardarProductos: function(productos) {
        return openDB().then(function(db) {
            var tx = db.transaction('productos', 'readwrite');
            var store = tx.objectStore('productos');
            productos.forEach(function(p) { store.put(p); });
            return new Promise(function(rs) { tx.oncomplete = rs; });
        });
    },
    obtenerProductos: function() {
        return openDB().then(function(db) {
            return new Promise(function(resolve) {
                var req = db.transaction('productos', 'readonly').objectStore('productos').getAll();
                req.onsuccess = function() { resolve(req.result); };
            });
        });
    },
    guardarClientes: function(clientes) {
        return openDB().then(function(db) {
            var tx = db.transaction('clientes', 'readwrite');
            var store = tx.objectStore('clientes');
            clientes.forEach(function(c) { store.put(c); });
            return new Promise(function(rs) { tx.oncomplete = rs; });
        });
    },
    obtenerClientes: function() {
        return openDB().then(function(db) {
            return new Promise(function(resolve) {
                var req = db.transaction('clientes', 'readonly').objectStore('clientes').getAll();
                req.onsuccess = function() { resolve(req.result); };
            });
        });
    },
    guardarTasa: function(moneda, valor) {
        return openDB().then(function(db) {
            var tx = db.transaction('tasas', 'readwrite');
            tx.objectStore('tasas').put({ moneda: moneda, valor: valor });
            return new Promise(function(rs) { tx.oncomplete = rs; });
        });
    },
    obtenerTasa: function(moneda) {
        return openDB().then(function(db) {
            return new Promise(function(resolve) {
                var req = db.transaction('tasas', 'readonly').objectStore('tasas').get(moneda);
                req.onsuccess = function() { resolve(req.result ? req.result.valor : null); };
            });
        });
    },
    encolarVenta: function(data, csrf) {
        return openDB().then(function(db) {
            var tx = db.transaction('pending_sales', 'readwrite');
            tx.objectStore('pending_sales').add({ data: data, csrf: csrf, creado: Date.now() });
            return new Promise(function(rs) { tx.oncomplete = rs; });
        });
    },
    ventasPendientes: function() {
        return openDB().then(function(db) {
            return new Promise(function(resolve) {
                var req = db.transaction('pending_sales', 'readonly').objectStore('pending_sales').count();
                req.onsuccess = function() { resolve(req.result); };
            });
        });
    }
};
