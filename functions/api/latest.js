// Свежая запись блога Рава и свежая статья М. Лайтмана — прямо из их лент (RSS).
// Cloudflare Pages Function: https://stupeni-k-svetu.pages.dev/api/latest
// Если лента не открылась, поле = null, и страница показывает запасную запись из Main.dc.html.
const BLOG_FEED = 'https://www.laitman.ru/feed/';
const ARTICLE_FEED = 'https://www.michaellaitman.com/ru/feed/';
const NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', laquo: '«', raquo: '»', ndash: '–', mdash: '—', hellip: '…' };

const text = (s) => s.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/<[^>]+>/g, '')
  .replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) => {
    if (e[0] !== '#') return NAMED[e.toLowerCase()] || m;
    const n = /^#x/i.test(e) ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
    return n > 0 && n <= 0x10ffff ? String.fromCodePoint(n) : m;
  }).replace(/\s+/g, ' ').trim();

export function newest(xml, prefix, skip) {
  let best = null;
  for (const [, item] of xml.matchAll(/<item\b[^>]*>([\s\S]*?)<\/item>/g)) {
    const get = (tag) => text((item.match(new RegExp('<' + tag + '\\b[^>]*>([\\s\\S]*?)</' + tag + '>')) || [])[1] || '');
    const title = get('title'), href = get('link'), at = Date.parse(get('pubDate'));
    if (!title || !href.startsWith(prefix) || !at || (skip && skip.test(title))) continue;
    if (!best || at > best.at) best = { title, href, at };
  }
  if (!best) return null;
  const date = new Intl.DateTimeFormat('ru-RU', { timeZone: 'Europe/Kiev', day: '2-digit', month: '2-digit', year: 'numeric' }).format(best.at);
  return { title: best.title, href: best.href, date };
}

async function load(url, prefix, skip) {
  try {
    const r = await fetch(url, { headers: { 'User-Agent': 'stupeni-k-svetu.pages.dev (RSS)', Accept: 'application/rss+xml, text/xml' }, signal: AbortSignal.timeout(8000) });
    return r.ok ? newest(await r.text(), prefix, skip) : null;
  } catch (e) { return null; }
}

export async function onRequestGet({ request, waitUntil }) {
  const cache = caches.default, key = new Request(new URL('/api/latest', request.url));
  const hit = await cache.match(key);
  if (hit) return hit;
  const [blog, article] = await Promise.all([
    load(BLOG_FEED, 'https://www.laitman.ru/', /^Уроки и лекции/i),
    load(ARTICLE_FEED, 'https://www.michaellaitman.com/ru/articles/'),
  ]);
  const res = new Response(JSON.stringify({ blog, article }), { headers: {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'public, max-age=' + (blog && article ? 900 : 60),
  } });
  waitUntil(cache.put(key, res.clone()));
  return res;
}
