"""Собирает статический сайт «Ступени к свету» из страниц макета (project/*.dc.html).
Использование: python3 build_static.py <папка project> <папка с файлами /_blob> <выходная папка>
"""
import os, re, shutil, sys

src, blobs, out = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(out):
    shutil.rmtree(out)
os.makedirs(os.path.join(out, '_blob'))

VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
used = set()
APP_HEAD = ('<link rel="manifest" href="/manifest.webmanifest">\n'
    '<meta name="theme-color" content="#02234C">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="/app/favicon-32.png">\n'
    '<link rel="apple-touch-icon" href="/app/apple-touch-icon.png">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Ступени">\n'
    '<script src="/app/install.js" defer></script>\n')
for name in sorted(os.listdir(src)):
    if not name.endswith('.dc.html'):
        continue
    html = open(os.path.join(src, name), encoding='utf-8').read()
    html = html.replace('<x-dc>', '<template id="dc">', 1).replace('</x-dc>', '</template>', 1)
    html = html.replace('<script src="./support.js"></script>', '<script src="/support.js"></script>', 1)
    if 'name="viewport"' not in html:
        html = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + VIEWPORT, 1)
    # приложение на телефон: значок, описание, работа без интернета
    html = html.replace('</head>', APP_HEAD + '</head>', 1)
    used.update(re.findall(r'/_blob/([a-f0-9]{32})', html))
    open(os.path.join(out, name), 'w', encoding='utf-8').write(html)
    if name == 'Main.dc.html':
        open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)
        # короткий дополнительный адрес /svet (та же главная страница)
        open(os.path.join(out, 'svet.html'), 'w', encoding='utf-8').write(
            html.replace('content="https://stupeni-k-svetu.pages.dev/"', 'content="https://stupeni-k-svetu.pages.dev/svet"'))

shutil.copy(os.path.join(os.path.dirname(here), 'static', 'support.js'), os.path.join(out, 'support.js'))
# файлы приложения на телефон
for f in ('sw.js', 'manifest.webmanifest', 'offline.html'):
    shutil.copy(os.path.join(os.path.dirname(here), 'static', f), os.path.join(out, f))
shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'app'), os.path.join(out, 'app'))
# видео сайта (короткие ролики, которые ещё не вышли на YouTube)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'video')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'video'), os.path.join(out, 'video'), dirs_exist_ok=True)
# «Книга в открытках» (Этапы развития души)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'kanal')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'kanal'), os.path.join(out, 'kanal'), dirs_exist_ok=True)

if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'kniga')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'kniga'), os.path.join(out, 'kniga'), dirs_exist_ok=True)
# «Живой родник» (открытки из книги «Вход на духовную ступень»)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'putevoditel')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'putevoditel'), os.path.join(out, 'putevoditel'), dirs_exist_ok=True)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'zoar')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'zoar'), os.path.join(out, 'zoar'), dirs_exist_ok=True)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'rodnik')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'rodnik'), os.path.join(out, 'rodnik'), dirs_exist_ok=True)
# «Пылающий терновник в Коцке» (истории в открытках)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'ternovnik')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'ternovnik'), os.path.join(out, 'ternovnik'), dirs_exist_ok=True)
# «Свет в окне» (воспоминания о РАБАШе в открытках)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'okno')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'okno'), os.path.join(out, 'okno'), dirs_exist_ok=True)
# «Тетрадь Учителя» (Шамати)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'shamati')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'shamati'), os.path.join(out, 'shamati'), dirs_exist_ok=True)
# «Письма Бааль Сулама» (открытки)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'pisma')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'pisma'), os.path.join(out, 'pisma'), dirs_exist_ok=True)
# «Врата молитвы» (открытки)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'vrata')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'vrata'), os.path.join(out, 'vrata'), dirs_exist_ok=True)
# «Зоар с пояснениями Рава Лайтмана» (/zoar-rav/)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'zoar-rav')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'zoar-rav'), os.path.join(out, 'zoar-rav'), dirs_exist_ok=True)
# «Точка в сердце» (книга с перелистыванием)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'tochka')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'tochka'), os.path.join(out, 'tochka'), dirs_exist_ok=True)
# «Открываем источник»: карта «Предисловия к Учению десяти сфирот» (/predislovie/)
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'predislovie')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'predislovie'), os.path.join(out, 'predislovie'), dirs_exist_ok=True)
# страничка «Приложение на телефон»
if os.path.isdir(os.path.join(os.path.dirname(here), 'static', 'telefon')):
    shutil.copytree(os.path.join(os.path.dirname(here), 'static', 'telefon'), os.path.join(out, 'telefon'), dirs_exist_ok=True)
# файлы подтверждения сайта для Google
sdir = os.path.join(os.path.dirname(here), 'static')
for f in os.listdir(sdir):
    if f.startswith('google') and f.endswith('.html'):
        shutil.copy(os.path.join(sdir, f), os.path.join(out, f))

# архив «Зёрна дня» (/zerna/) — собирается из всех стенограмм, новые зёрна попадают туда сами
sys.path.insert(0, here)
import zerna_archive
print('zerna:', zerna_archive.build(src, blobs, out))
# «Книга Зоар в открытках» (/zoar/) — все отрывки ZOHAR_Q с главной
import zoar_archive
print('zoar:', zoar_archive.build(src, os.path.join(os.path.dirname(here), 'static', 'zoar'), out))

# карта сайта и robots.txt для поисковиков
BASE = 'https://stupeni-k-svetu.pages.dev/'
urls = [BASE, BASE + 'kniga/', BASE + 'rodnik/', BASE + 'ternovnik/', BASE + 'okno/', BASE + 'shamati/', BASE + 'pisma/', BASE + 'vrata/', BASE + 'tochka/', BASE + 'predislovie/', BASE + 'zerna/', BASE + 'zoar/', BASE + 'zoar-rav/'] + [BASE + 'zoar-rav/' + d + '/' for d in ('golos', 'roza', 'molitva', 'svet', 'zamki', 'slezy', 'plod')] + [ BASE + 'telefon/'] + sorted(BASE + f for f in os.listdir(out) if f.endswith('.dc.html') and f != 'Main.dc.html')
open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join('  <url><loc>%s</loc></url>\n' % u for u in urls) + '</urlset>\n')
open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8').write('User-agent: *\nAllow: /\n\nSitemap: ' + BASE + 'sitemap.xml\n')

headers = ['/*.dc.html', '  Content-Type: text/html; charset=utf-8', '',
           '/sw.js', '  Cache-Control: no-cache', '',
           '/manifest.webmanifest', '  Content-Type: application/manifest+json', '']
missing = []
# Cloudflare читает только первые 100 правил _headers: видео и png идут первыми, им тип важнее всего
for bid in sorted(used, key=lambda b: (os.path.exists(os.path.join(blobs, b + '.jpg')), b)):
    found = None
    for ext in ('jpg', 'png', 'mp4', 'webp', 'gif'):
        p = os.path.join(blobs, bid + '.' + ext)
        if os.path.exists(p):
            found = (p, ext)
            break
    if not found:
        missing.append(bid)
        continue
    shutil.copy(found[0], os.path.join(out, '_blob', bid))
    ctype = {'jpg': 'image/jpeg', 'png': 'image/png', 'mp4': 'video/mp4', 'webp': 'image/webp', 'gif': 'image/gif'}[found[1]]
    headers += ['/_blob/' + bid, '  Content-Type: ' + ctype, '  Cache-Control: public, max-age=31536000, immutable', '']
open(os.path.join(out, '_headers'), 'w').write('\n'.join(headers))
print('pages:', sorted(f for f in os.listdir(out) if f.endswith('.html')))
print('assets:', len(used) - len(missing), 'missing:', missing)
