# Ступени к свету

Сайт https://stupeni-k-svetu.pages.dev

- `project/` — страницы сайта (их обновляет утренняя задача Claude)
- `blobs/` — картинки и видео
- `scripts/build_static.py` — собирает готовый сайт в папку `site/`
- `site/` — готовый сайт, его публикует Cloudflare Pages

Сборка: `python3 scripts/build_static.py project blobs site`
