/* «Ступени к свету» — маленький движок страниц сайта.
   Берёт разметку страницы из <template id="dc"> (или <x-dc>), подставляет
   данные из renderVals(), повторяет <sc-for>, показывает <sc-if> и
   обновляет страницу после setState(), не пересоздавая видео и поля ввода. */
(function () {
  'use strict';

  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(patch) {
      const next = typeof patch === 'function' ? patch(this.state, this.props) : patch;
      this.state = Object.assign({}, this.state, next);
      schedule();
    }
    renderVals() { return {}; }
  }
  window.DCLogic = DCLogic;

  let inst = null, tpl = null, root = null, pending = false;

  function lookup(scope, expr) {
    expr = String(expr).trim();
    if (expr === 'true') return true;
    if (expr === 'false') return false;
    if (expr === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(expr)) return +expr;
    const q = expr.match(/^(['"])(.*)\1$/);
    if (q) return q[2];
    const parts = expr.split('.');
    let v = scope[parts[0]];
    for (let i = 1; i < parts.length && v != null; i++) v = v[parts[i]];
    return v;
  }
  const FULL = /^\s*(?:\{\{([^}]*)\}\}|\{([A-Za-z_$][\w.$]*)\})\s*$/;
  const HOLES = /\{\{([^}]*)\}\}/g;
  function attrVal(str, scope) {
    const m = str.match(FULL);
    if (m) return lookup(scope, m[1] != null ? m[1] : m[2]);
    return str.replace(HOLES, (_, e) => { const v = lookup(scope, e); return v == null ? '' : String(v); });
  }
  function textVal(str, scope) {
    return str.replace(HOLES, (_, e) => { const v = lookup(scope, e); return v == null ? '' : String(v); });
  }

  const BOOL_ATTRS = { autoplay: 1, muted: 1, loop: 1, playsinline: 1, controls: 1, disabled: 1, checked: 1, selected: 1, open: 1, hidden: 1, required: 1, readonly: 1, multiple: 1 };

  function build(node, scope, out) {
    if (node.nodeType === 3) { out.push(document.createTextNode(textVal(node.data, scope))); return; }
    if (node.nodeType !== 1) return;
    const name = node.localName;
    if (name === 'helmet') return;
    if (name === 'sc-for') {
      const list = attrVal(node.getAttribute('list') || '', scope) || [];
      const as = node.getAttribute('as') || 'item';
      Array.from(list).forEach((item, i) => {
        const s = Object.assign({}, scope); s[as] = item; s.$index = i;
        node.childNodes.forEach((c) => build(c, s, out));
      });
      return;
    }
    if (name === 'sc-if') {
      if (attrVal(node.getAttribute('value') || '', scope)) node.childNodes.forEach((c) => build(c, scope, out));
      return;
    }
    const el = node.namespaceURI && node.namespaceURI !== 'http://www.w3.org/1999/xhtml'
      ? document.createElementNS(node.namespaceURI, node.tagName)
      : document.createElement(name);
    el.__h = {}; el.__p = {};
    for (const a of Array.from(node.attributes)) {
      const an = a.name;
      if (an.indexOf('hint-') === 0 || an === 'data-locked') continue;
      const v = a.value.indexOf('{') >= 0 ? attrVal(a.value, scope) : a.value;
      if (an.length > 2 && an.indexOf('on') === 0 && (typeof v === 'function' || a.value.indexOf('{') >= 0)) {
        if (typeof v === 'function') el.__h[an.slice(2)] = v;
        continue;
      }
      if (an === 'value' && (name === 'input' || name === 'textarea' || name === 'select')) { el.__p.value = v == null ? '' : String(v); continue; }
      if (BOOL_ATTRS[an.toLowerCase()]) {
        const on = v === true || v === '' || v === 'true' || (typeof v === 'string' && v !== 'false' && v !== '');
        if (an === 'checked' || an === 'muted') el.__p[an] = on;
        if (on) el.setAttribute(an, '');
        continue;
      }
      if (v === false || v == null) continue;
      el.setAttribute(an, v === true ? '' : String(v));
    }
    const kids = [];
    const src = node.localName === 'template' ? node.content : node;
    src.childNodes.forEach((c) => build(c, scope, kids));
    kids.forEach((k) => el.appendChild(k));
    applyLive(el, el);
    out.push(el);
  }

  function dispatch(e) { const f = this.__h && this.__h[e.type]; if (f) f(e); }
  function applyLive(target, from) {
    target.__h = from.__h || {};
    target.__ht = target.__ht || {};
    for (const t in target.__h) if (!target.__ht[t]) { target.addEventListener(t, dispatch); target.__ht[t] = 1; }
    const p = from.__p || {};
    if ('value' in p && target.value !== p.value) target.value = p.value;
    if ('checked' in p) target.checked = p.checked;
    if ('muted' in p) target.muted = p.muted;
  }

  function morphChildren(parent, fresh) {
    const old = Array.from(parent.childNodes);
    fresh.forEach((n, i) => {
      const o = old[i];
      if (!o) { parent.appendChild(n); return; }
      if (o.nodeType === n.nodeType && o.nodeName === n.nodeName && o.namespaceURI === n.namespaceURI) {
        if (o.nodeType === 3) { if (o.data !== n.data) o.data = n.data; return; }
        if (o.nodeType === 1) {
          for (const a of Array.from(o.attributes)) if (!n.hasAttribute(a.name)) o.removeAttribute(a.name);
          for (const a of Array.from(n.attributes)) if (o.getAttribute(a.name) !== a.value) o.setAttribute(a.name, a.value);
          applyLive(o, n);
          // Видео уже играет в этом окне и выбрано то же самое — не трогаем плеер.
          if (o.__ytPlaying && o.__ytPlaying === n.getAttribute('data-yt')) return;
          if (o.__keep) return;
          o.__ytPlaying = null;
          morphChildren(o, Array.from(n.childNodes));
          return;
        }
      }
      parent.replaceChild(n, o);
    });
    for (let i = fresh.length; i < old.length; i++) parent.removeChild(old[i]);
  }

  function render() {
    pending = false;
    const out = [];
    const vals = inst.renderVals() || {};
    tpl.childNodes.forEach((c) => build(c, vals, out));
    morphChildren(root, out);
    decorateVideos();
    if (window.__svVisitorMap) window.__svVisitorMap();
  }

  // ---- YouTube: обложки из самого видео и просмотр прямо на странице ----
  function ytParse(url) {
    if (!url) return null;
    const m = String(url).match(/(?:youtube\.com\/(?:watch\?(?:.*&)?v=|embed\/|shorts\/)|youtu\.be\/)([\w-]{11})/);
    if (!m) return null;
    const l = String(url).match(/[?&]list=([\w-]+)/);
    const ix = String(url).match(/[?&]index=(\d+)/);
    return { id: m[1], list: l ? l[1] : '', index: ix ? ix[1] : '' };
  }
  function cover(el, id, shade) {
    el.style.backgroundImage = (shade ? 'linear-gradient(rgba(2,35,76,0.15), rgba(2,35,76,0.45)), ' : '') + 'url(https://i.ytimg.com/vi/' + id + '/hqdefault.jpg)';
    el.style.backgroundSize = 'cover';
    el.style.backgroundPosition = 'center';
  }
  function decorateVideos() {
    root.querySelectorAll('[data-yt]').forEach((el) => {
      const v = ytParse(el.getAttribute('data-yt'));
      if (v && !el.__ytPlaying) cover(el, v.id, true);
    });
    root.querySelectorAll('[data-yt-bg]').forEach((el) => {
      const v = ytParse(el.getAttribute('data-yt-bg'));
      if (!v) return;
      el.style.backgroundImage = 'linear-gradient(rgba(2,35,76,0.35), rgba(2,35,76,0.85)), url(https://i.ytimg.com/vi/' + v.id + '/hqdefault.jpg)';
      el.style.backgroundSize = 'cover';
      el.style.backgroundPosition = 'center';
      el.style.borderColor = 'transparent';
      el.querySelectorAll('span').forEach((c) => { c.style.color = '#FFFFFF'; });
    });
    root.querySelectorAll('[data-cover-img]').forEach((el) => {
      const u = el.getAttribute('data-cover-img');
      if (!/^https:\/\//.test(u || '')) return;
      el.style.backgroundImage = 'url("' + u.replace(/"/g, '') + '")';
      el.style.backgroundSize = 'cover';
      el.style.backgroundPosition = 'center';
      el.style.color = 'transparent';
      el.style.boxShadow = '0 6px 14px rgba(2,35,76,0.25)';
    });
    root.querySelectorAll('[data-yt-thumb]').forEach((el) => {
      const v = ytParse(el.getAttribute('data-yt-thumb'));
      if (v) {
        cover(el, v.id, false);
        Array.from(el.children).forEach((c) => { c.style.visibility = 'hidden'; });
      }
    });
  }
  document.addEventListener('click', (e) => {
    const el = e.target.closest && e.target.closest('[data-yt]');
    if (!el || !root || !root.contains(el)) return;
    if (el.__ytPlaying) { e.preventDefault(); return; }
    const v = ytParse(el.getAttribute('data-yt'));
    if (!v) return;
    e.preventDefault();
    el.__ytPlaying = el.getAttribute('data-yt');
    el.style.backgroundImage = 'none';
    // Плейлист целиком; номер серии у YouTube считается с нуля.
    const src = v.list && v.index
      ? 'https://www.youtube-nocookie.com/embed?listType=playlist&list=' + v.list + '&index=' + (Math.max(1, +v.index) - 1) + '&autoplay=1&rel=0'
      : 'https://www.youtube-nocookie.com/embed/' + v.id + '?autoplay=1&rel=0' + (v.list ? '&list=' + v.list : '');
    el.innerHTML = '<iframe src="' + src + '" title="Видео" style="width:100%;height:100%;border:0;display:block" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>';
    el.style.display = 'block';
  }, true);
  function schedule() { if (!pending && inst) { pending = true; requestAnimationFrame(render); } }

  function start() {
    let holder = document.getElementById('dc');
    if (holder && holder.content) tpl = holder.content;
    else {
      const x = document.querySelector('x-dc');
      if (!x) return;
      const t = document.createElement('template');
      t.innerHTML = x.innerHTML; x.remove(); tpl = t.content; holder = null;
    }
    const helmet = tpl.querySelector('helmet');
    if (helmet) Array.from(helmet.childNodes).forEach((n) => { if (n.nodeType === 1) document.head.appendChild(n.cloneNode(true)); });
    const sc = document.querySelector('script[data-dc-script]');
    let props = {};
    if (sc) {
      try {
        const decl = JSON.parse(sc.getAttribute('data-props') || '{}');
        for (const k in decl) if (k[0] !== '$' && decl[k] && 'default' in decl[k]) props[k] = decl[k].default;
      } catch (e) { /* без настроек */ }
    }
    let Component = DCLogic;
    if (sc) Component = new Function('DCLogic', sc.textContent + '\n;return typeof Component !== "undefined" ? Component : DCLogic;')(DCLogic);
    root = document.createElement('div');
    root.id = 'site';
    document.body.insertBefore(root, document.body.firstChild);
    inst = new Component(props);
    if (!inst.props) inst.props = props;
    render();
    if (typeof inst.componentDidMount === 'function') inst.componentDidMount();
    if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();

/* ---- Карта посетителей: страна каждого посетителя (без IP) → таблица → точки на карте ---- */
(function () {
  'use strict';
  const C = {
    UA:[49,32,'Украина'],RU:[56,38,'Россия'],IL:[31.5,34.9,'Израиль'],BY:[53.7,28,'Беларусь'],MD:[47,28.6,'Молдова'],KZ:[48,67,'Казахстан'],
    UZ:[41.3,64.5,'Узбекистан'],KG:[41.2,74.7,'Кыргызстан'],TJ:[38.8,71,'Таджикистан'],TM:[39,59.5,'Туркменистан'],AZ:[40.3,47.7,'Азербайджан'],
    AM:[40.2,45,'Армения'],GE:[42.2,43.5,'Грузия'],LV:[56.9,24.6,'Латвия'],LT:[55.3,23.9,'Литва'],EE:[58.6,25,'Эстония'],PL:[52,19.4,'Польша'],
    DE:[51.2,10.4,'Германия'],FR:[46.6,2.3,'Франция'],IT:[42.8,12.6,'Италия'],ES:[40.4,-3.7,'Испания'],PT:[39.6,-8,'Португалия'],GB:[53,-1.5,'Великобритания'],
    IE:[53.2,-8,'Ирландия'],NL:[52.2,5.5,'Нидерланды'],BE:[50.6,4.6,'Бельгия'],CH:[46.8,8.2,'Швейцария'],AT:[47.6,14.1,'Австрия'],CZ:[49.8,15.5,'Чехия'],
    SK:[48.7,19.7,'Словакия'],HU:[47.2,19.4,'Венгрия'],RO:[45.9,24.9,'Румыния'],BG:[42.7,25.5,'Болгария'],GR:[39.1,22,'Греция'],RS:[44,20.9,'Сербия'],
    HR:[45.1,15.2,'Хорватия'],SI:[46.1,14.8,'Словения'],ME:[42.7,19.3,'Черногория'],TR:[39,35.2,'Турция'],CY:[35.1,33.4,'Кипр'],FI:[61.9,25.7,'Финляндия'],
    SE:[60.1,18.6,'Швеция'],NO:[60.5,8.5,'Норвегия'],DK:[56,9.5,'Дания'],IS:[64.9,-18.6,'Исландия'],US:[39.8,-98.6,'США'],CA:[56,-106,'Канада'],
    MX:[23.6,-102.5,'Мексика'],BR:[-14.2,-51.9,'Бразилия'],AR:[-38.4,-63.6,'Аргентина'],CL:[-35.7,-71.5,'Чили'],CO:[4.6,-74.3,'Колумбия'],
    PE:[-9.2,-75,'Перу'],VE:[6.4,-66.6,'Венесуэла'],UY:[-32.5,-55.8,'Уругвай'],AU:[-25.3,133.8,'Австралия'],NZ:[-40.9,174.9,'Новая Зеландия'],
    CN:[35.9,104.2,'Китай'],JP:[36.2,138.3,'Япония'],KR:[35.9,127.8,'Южная Корея'],IN:[20.6,79,'Индия'],TH:[15.9,100.9,'Таиланд'],VN:[14.1,108.3,'Вьетнам'],
    ID:[-0.8,113.9,'Индонезия'],PH:[12.9,121.8,'Филиппины'],SG:[1.35,103.8,'Сингапур'],MY:[4.2,101.98,'Малайзия'],AE:[23.4,53.8,'ОАЭ'],
    EG:[26.8,30.8,'Египет'],ZA:[-30.6,22.9,'ЮАР'],MA:[31.8,-7.1,'Марокко'],NG:[9.1,8.7,'Нигерия'],KE:[-0.02,37.9,'Кения'],ET:[9.1,40.5,'Эфиопия'],
    IR:[32.4,53.7,'Иран'],JO:[30.6,36.2,'Иордания'],LB:[33.9,35.9,'Ливан'],SA:[23.9,45.1,'Саудовская Аравия'],MN:[46.9,103.8,'Монголия'],
    HK:[22.3,114.2,'Гонконг'],TW:[23.7,121,'Тайвань'],LU:[49.8,6.1,'Люксембург'],MT:[35.9,14.4,'Мальта'],AL:[41.2,20.2,'Албания'],
    MK:[41.6,21.7,'Северная Македония'],BA:[43.9,17.7,'Босния и Герцеговина'],PA:[8.5,-80.8,'Панама'],CR:[9.7,-83.8,'Коста-Рика'],
    DO:[18.7,-70.2,'Доминикана'],CU:[21.5,-77.8,'Куба'],EC:[-1.8,-78.2,'Эквадор'],BO:[-16.3,-63.6,'Боливия'],PY:[-23.4,-58.4,'Парагвай']
  };
  let started = false;
  function word(n) { const a = n % 10, b = n % 100; return (a === 1 && b !== 11) ? 'посещение' : (a >= 2 && a <= 4 && (b < 12 || b > 14)) ? 'посещения' : 'посещений'; }
  function draw(el, counts) {
    el.innerHTML = '';
    const max = Math.max(1, ...Object.values(counts));
    // подсказка: страна и число посещений (мышкой, пальцем или клавиатурой)
    const tip = document.createElement('span');
    tip.setAttribute('role', 'status');
    tip.style.cssText = 'position:absolute;z-index:2;display:none;padding:5px 10px;border-radius:8px;background:#FFFFFF;color:#02234C;font:600 13px/1.3 Inter,system-ui,sans-serif;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,0.3);pointer-events:none';
    let pinned = null;
    const show = (hit, text) => {
      tip.textContent = text;
      tip.style.display = 'block';
      const W = el.clientWidth, H = el.clientHeight, tw = tip.offsetWidth, th = tip.offsetHeight;
      const cx = hit.offsetLeft + hit.offsetWidth / 2, cy = hit.offsetTop + hit.offsetHeight / 2;
      let left = Math.max(4, Math.min(W - tw - 4, cx - tw / 2));
      let top = cy - th - 12; if (top < 4) top = cy + 14;
      tip.style.left = left + 'px'; tip.style.top = Math.min(H - th - 4, top) + 'px';
    };
    const hide = () => { if (!pinned) tip.style.display = 'none'; };
    // крупные кружки снизу, мелкие сверху — чтобы соседние страны не закрывали друг друга
    Object.keys(counts).sort((p, q) => counts[q] - counts[p]).forEach((code) => {
      const c = C[code];
      if (!c) return;
      const n = counts[code];
      const size = Math.round(7 + 9 * Math.sqrt(n / max));
      const x = (c[1] + 180) / 360 * 100;
      const y = (78 - c[0]) / 135 * 100;
      const text = c[2] + ' — ' + n + ' ' + word(n);
      const hit = document.createElement('span');
      const box = Math.max(16, size + 6);
      hit.tabIndex = 0;
      hit.setAttribute('aria-label', text);
      hit.style.cssText = 'position:absolute;left:calc(' + x.toFixed(1) + '% - ' + box / 2 + 'px);top:calc(' + y.toFixed(1) + '% - ' + box / 2 + 'px);width:' + box + 'px;height:' + box + 'px;display:flex;align-items:center;justify-content:center;cursor:pointer;outline:none';
      const d = document.createElement('span');
      d.style.cssText = 'width:' + size + 'px;height:' + size + 'px;border-radius:50%;background:#F5872A;box-shadow:0 0 10px 3px rgba(245,135,42,0.5)';
      hit.appendChild(d);
      hit.addEventListener('mouseenter', () => show(hit, text));
      hit.addEventListener('mouseleave', hide);
      hit.addEventListener('focus', () => show(hit, text));
      hit.addEventListener('blur', () => { pinned = null; hide(); });
      hit.addEventListener('click', (e) => { e.stopPropagation(); pinned = pinned === hit ? null : hit; if (pinned) show(hit, text); else hide(); });
      el.appendChild(hit);
    });
    el.appendChild(tip);
    el.addEventListener('click', () => { pinned = null; hide(); });
  }
  function today() { const t = new Date(); return t.getFullYear() + '-' + (t.getMonth() + 1) + '-' + t.getDate(); }
  function seenToday() { try { return localStorage.getItem('sv-visit') === today(); } catch (e) { return true; } }
  function markSeen() { try { localStorage.setItem('sv-visit', today()); } catch (e) { /* ничего */ } }
  function start() {
    const el = document.querySelector('[data-visitor-map]');
    if (!el || started) return;
    const api = el.getAttribute('data-api');
    if (!api) return;
    started = true;
    el.__keep = true;
    el.innerHTML = '';
    const load = () => fetch(api).then((r) => r.json()).then((counts) => draw(el, counts || {})).catch(() => {});
    if (seenToday()) { load(); return; }
    fetch('/cdn-cgi/trace').then((r) => r.text()).then((t) => {
      const m = t.match(/^loc=([A-Z]{2})$/m);
      markSeen();
      if (!m) return load();
      return fetch(api, { method: 'POST', mode: 'no-cors', body: new URLSearchParams({ type: 'visit', country: m[1] }) }).then(load, load);
    }).catch(load);
  }
  window.__svVisitorMap = start;
})();
