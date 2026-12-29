/* Работа приложения «Ступени к свету» без интернета.
   Страницы: сначала из сети, без сети — сохранённая копия.
   Картинки и видео (/_blob/): из памяти телефона, если уже сохранены. */
var V = 'v1';
var CORE = 'core-' + V, PAGES = 'pages-' + V, MEDIA = 'media-' + V, OTHER = 'other-' + V;
var KEEP = [CORE, PAGES, MEDIA, OTHER];
var PRECACHE = ['/', '/support.js', '/offline.html', '/manifest.webmanifest',
  '/app/icon-192.png', '/app/apple-touch-icon.png', '/app/install.js'];

self.addEventListener('install', function (e) {
  e.waitUntil((async function () {
    var c = await caches.open(CORE);
    await c.addAll(PRECACHE);
    // заодно сохраняем картинки главной страницы (если не получится — не страшно)
    try {
      var html = await (await c.match('/')).text();
      var ids = Array.from(new Set(html.match(/\/_blob\/[a-f0-9]{32}/g) || []));
      var m = await caches.open(MEDIA);
      await Promise.all(ids.map(function (u) {
        return fetch(u).then(function (r) {
          var t = r.headers.get('content-type') || '';
          if (r.ok && t.indexOf('video') < 0) return m.put(u, r);
        }).catch(function () {});
      }));
    } catch (err) {}
    self.skipWaiting();
  })());
});

self.addEventListener('activate', function (e) {
  e.waitUntil((async function () {
    var names = await caches.keys();
    await Promise.all(names.filter(function (n) { return KEEP.indexOf(n) < 0; }).map(function (n) { return caches.delete(n); }));
    await self.clients.claim();
  })());
});

async function trim(name, max) {
  var c = await caches.open(name), keys = await c.keys();
  for (var i = 0; i < keys.length - max; i++) await c.delete(keys[i]);
}

function pageKey(url) {
  var u = new URL(url);
  var p = u.pathname;
  if (p === '/index.html' || p === '/svet' || p === '/svet.html') p = '/';
  return p;
}

async function page(req) {
  var key = pageKey(req.url);
  try {
    var ctrl = new AbortController();
    var t = setTimeout(function () { ctrl.abort(); }, 6000);
    var res = await fetch(req, { signal: ctrl.signal });
    clearTimeout(t);
    if (res.ok) {
      var copy = res.clone();
      caches.open(PAGES).then(function (c) { return c.put(key, copy).then(function () { return trim(PAGES, 80); }); });
    }
    return res;
  } catch (err) {
    return (await caches.match(key)) || (await caches.match('/offline.html'));
  }
}

async function media(req) {
  var hit = await caches.match(req.url);
  if (hit) return hit;
  var res = await fetch(req);
  var type = res.headers.get('content-type') || '';
  if (res.ok && res.status === 200 && type.indexOf('video') < 0) {
    var copy = res.clone();
    caches.open(MEDIA).then(function (c) { return c.put(req.url, copy).then(function () { return trim(MEDIA, 150); }); });
  }
  return res;
}

async function fresh(req) {
  var c = await caches.open(OTHER);
  var hit = await c.match(req);
  var net = fetch(req).then(function (res) {
    if (res && (res.ok || res.type === 'opaque')) c.put(req, res.clone());
    return res;
  }).catch(function () { return hit; });
  return hit || net;
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  var url = new URL(req.url);
  var same = url.origin === self.location.origin;

  if (same && url.pathname.indexOf('/cdn-cgi/') === 0) return;
  if (same && url.pathname.indexOf('/api/') === 0) return; // свежие записи Рава — всегда из сети
  if (req.mode === 'navigate' || (same && /\.html$/.test(url.pathname))) { e.respondWith(page(req)); return; }
  if (same && url.pathname.indexOf('/_blob/') === 0) { e.respondWith(media(req)); return; }
  if (same || url.host === 'fonts.googleapis.com' || url.host === 'fonts.gstatic.com') { e.respondWith(fresh(req)); return; }
});
