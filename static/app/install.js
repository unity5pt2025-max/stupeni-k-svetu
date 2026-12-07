/* Приложение «Ступени к свету»: работа без интернета и подсказка «Установить». */
(function () {
  if ('serviceWorker' in navigator) {
    addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); });
  }

  var standalone = matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
  if (standalone) return;
  var KEY = 'stupeni-install-hidden';
  try { if (localStorage.getItem(KEY)) return; } catch (e) {}

  var ua = navigator.userAgent;
  var ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var iosSafari = ios && /Safari/.test(ua) && !/CriOS|FxiOS|EdgiOS|YaBrowser|Telegram|Instagram|FBAN|FBAV/.test(ua);
  var deferred = null;

  function bar(html, onMain) {
    if (document.getElementById('stupeni-install')) return;
    var b = document.createElement('div');
    b.id = 'stupeni-install';
    b.setAttribute('role', 'dialog');
    b.setAttribute('aria-label', 'Установить приложение');
    b.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:460px;margin:0 auto;' +
      'background:#02234C;color:#fff;border:2px solid #F5872A;border-radius:16px;padding:14px 14px 14px 16px;' +
      'display:flex;gap:12px;align-items:center;font:15px/1.4 Inter,system-ui,sans-serif;box-shadow:0 8px 28px rgba(2,35,76,.35)';
    b.innerHTML = '<img src="/app/icon-192.png" width="44" height="44" alt="" style="border-radius:11px;flex:none">' +
      '<div style="flex:1">' + html + '</div>' +
      '<button type="button" aria-label="Закрыть" style="flex:none;width:36px;height:36px;border:none;background:transparent;color:#B9C8DD;font-size:24px;line-height:1;cursor:pointer">×</button>';
    var close = b.querySelector('button[aria-label="Закрыть"]');
    close.onclick = function () { try { localStorage.setItem(KEY, '1'); } catch (e) {} b.remove(); };
    var main = b.querySelector('.go');
    if (main && onMain) main.onclick = onMain;
    document.body.appendChild(b);
  }

  addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    setTimeout(function () {
      bar('<b>Приложение «Ступени к свету»</b><br><button type="button" class="go" style="margin-top:8px;padding:8px 14px;border:none;border-radius:9px;background:#F5872A;color:#02234C;font:inherit;font-weight:700;cursor:pointer">Установить</button>',
        function () {
          var b = document.getElementById('stupeni-install');
          if (b) b.remove();
          deferred.prompt();
          deferred.userChoice.then(function (r) { if (r.outcome === 'accepted') try { localStorage.setItem(KEY, '1'); } catch (e) {} });
        });
    }, 4000);
  });

  addEventListener('appinstalled', function () {
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
    var b = document.getElementById('stupeni-install'); if (b) b.remove();
  });

  if (iosSafari) {
    setTimeout(function () {
      bar('<b>Поставьте «Ступени» на экран телефона</b><br>Нажмите <span aria-label="Поделиться" style="display:inline-block;vertical-align:-3px"><svg width="16" height="18" viewBox="0 0 16 18" fill="none" stroke="#F5872A" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M8 11V1M4.5 4.5L8 1l3.5 3.5M3 7H1.5v10h13V7H13"/></svg></span> внизу, затем «На экран "Домой"».');
    }, 4000);
  }
})();
