# Ступени к свету

Сайт https://stupeni-k-svetu.pages.dev

- `project/` — страницы сайта (их обновляет утренняя задача Claude)
- `blobs/` — картинки и видео
- `scripts/build_static.py` — собирает готовый сайт в папку `site/`
- `site/` — готовый сайт, его публикует Cloudflare Pages

Сборка: `python3 scripts/build_static.py project blobs site`

## Важно: одна версия

Источник страниц — макет-холст в Claude (артефакт `1cc5620e-f1f4-4914-8865-f8b2caca0488`, файлы `project/*.dc.html`).
Утренняя задача каждый день переносит его в `project/` и собирает сайт.
Любую правку страницы делайте одинаково и в макете, и здесь, в `project/`, иначе утром она пропадёт
или новые данные из макета не попадут на сайт.
Всё, что не лежит в `project/` (приложение `static/app`, `sw.js`, сборка `scripts/`), правится только здесь.

## Блог Рава и статья М. Лайтмана

Обновляются сами: `functions/api/latest.js` (Cloudflare Pages Function, адрес `/api/latest`) читает ленты laitman.ru и michaellaitman.com, главная берёт оттуда самое новое.
Строки `const BLOG` и `const ARTICLE` в `Main.dc.html` — запасные, на случай если лента не открылась.

## Архив «Зёрна дня» (/zerna/)

Страницу `site/zerna/index.html` собирает `scripts/zerna_archive.py` (его вызывает `build_static.py`) из `const ZERNA` во всех `project/Lesson-*.dc.html`.
Отдельно её править не нужно: новое зерно попадает в архив само при утренней сборке.

## «Книга Зоар в открытках» (/zoar/)

Страницу собирает `scripts/zoar_archive.py` (из `build_static.py`) по списку `ZOHAR_Q` в `Main.dc.html`.
Новая открытка: строка в `ZOHAR_Q` (в макете и в `project/`) и картинка `static/zoar/zoar-NN.jpg` по номеру.
