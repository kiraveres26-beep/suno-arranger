# Сайт-витрина Suno Arranger — `web/`

Готовая статика для **Cloudflare Pages** и **GitHub Pages**: лендинг, APK, веб-версия (PWA),
политика конфиденциальности и скриншоты. Ничего собирать не нужно — папку можно выкладывать как есть.

## Что внутри

```
web/
├── index.html                    лендинг (самодостаточный: стили и превью скриншотов внутри файла)
├── privacy.html                  политика конфиденциальности (та же, что docs/play/privacy-policy.html)
├── icon-512.png, icon-120.png, feature-graphic.png
├── app/
│   ├── SunoArranger-1.10.apk     APK 1.10 (177 000 Б)
│   └── latest.apk                копия того же файла — постоянная ссылка «последняя версия»
├── pwa/                          веб-версия: index.html, manifest.json, sw.js, icons/
├── screenshots/                  5 скриншотов 1080×1920 + thumbs/ (превью для лендинга)
├── _headers                      заголовки для Cloudflare Pages (Content-Type для .apk, безопасность)
├── _redirects                    заготовка (сейчас не обязательна)
└── README.md                     этот файл
```

## Cloudflare Pages (рекомендую — трафик без лимита)

1. Зайдите на <https://dash.cloudflare.com> → **Workers & Pages → Create → Pages → Upload assets**.
2. Имя проекта: `suno-arranger` (получится адрес `https://suno-arranger.pages.dev`).
3. Перетащите **папку `web`** целиком (если интерфейс предложит архив — подойдёт `web.zip` из корня проекта).
4. **Deploy site** → через ~30 секунд сайт готов.
5. Проверьте: `.../app/SunoArranger-1.10.apk` должен скачиваться (не открываться текстом) — за это отвечает `_headers`.

Обновления версии: заново **Create deployment → Upload assets** с новой папкой (или `wrangler pages deploy web --project-name=suno-arranger` из CLI).

**Свой домен:** Pages → Custom domains → Add domain → DNS-запись (если домен уже в Cloudflare — в один клик).

## GitHub Pages + Releases (один репозиторий, бесплатно)

1. Создайте **публичный** репозиторий, например `suno-arranger`.
2. Положите в него **содержимое папки `web`** в корень (не саму папку):

   ```bash
   cd web
   git init
   git add .
   git commit -m "Suno Arranger 1.10 — site + APK"
   git branch -M main
   git remote add origin https://github.com/<ваш-логин>/suno-arranger.git
   git push -u origin main
   ```
3. Settings → **Pages** → Source: *Deploy from a branch* → Branch: `main` / `/ (root)` → Save.
   Через пару минут: `https://<логин>.github.io/suno-arranger/`.
4. **Releases** → Draft a new release → Tag `v1.10` → заголовок `Suno Arranger 1.10` →
   текст из `docs/RELEASE_NOTES_v1.10.md` → прикрепите файл `app/SunoArranger-1.10.apk` → Publish release.
   Прямая ссылка на скачивание: `https://github.com/<логин>/suno-arranger/releases/download/v1.10/SunoArranger-1.10.apk`

> GitHub Pages отдаёт `.apk` как `application/octet-stream` — браузер сохранит файл, это нормально.
> `_headers` и `_redirects` GitHub Pages игнорирует — они только для Cloudflare Pages.

**Бонус:** релизы читает апдейтер [Obtainium](https://github.com/ImranR98/Obtainium) — пользователь
добавляет ссылку на репозиторий и получает уведомления о новых версиях.

## Обновить версию (когда выйдет 1.11)

1. Заменить `app/SunoArranger-1.10.apk` на новый файл, `app/latest.apk` — копия нового файла.
2. В `index.html` поправить: размер, `versionCode`, хеши (блок "Полные хеши"), подписи «1.10».
3. В `_headers` поправить имена файлов (Content-Disposition).
4. Новый релиз на GitHub Releases; Cloudflare — загрузить папку заново.

## Проверка перед выкладкой

- Должны открываться: `/` (лендинг), `/pwa/` (веб-версия), `/pwa/manifest.json`, `/privacy.html`.
- Кнопка «Скачать APK» отдаёт файл 177 000 Б, SHA-256 `b37f37011923f01e63469c96ff5f53429714c8b77068d92622dbcf17bd8b1aca`.
- На телефоне: APK ставится (Android 7+), веб-версия устанавливается из Chrome («Установить приложение»).
