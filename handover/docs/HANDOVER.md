# Перенос работы в другой чат (где подключён GitHub-плагин)

Файлы рабочей папки привязаны к **этому** чату (у каждой сессии своя папка), поэтому в новом чате
их не будет видно. Чтобы ничего не потерять — приложи к новому чату архив **`suno-arranger-handover.zip`**
(в корне проекта) и вставь текст ниже.

## Шаг 1. Открой чат/проект с подключённым GitHub

- Если в клиенте есть **«Переместить в проект» / «Move to project»** (меню «…» у чата) —
  выбери проект, к которому привязан GitHub-плагин: история и файлы переедут вместе с чатом.
- Если есть **«Дублировать» / «Поделиться» / «Ветка»** — сделай копию и открой её в проекте с плагином.
- Если такого нет — просто **создай новый чат в проекте с плагином** и перенеси туда содержимое.

## Шаг 2. Прикрепи архив `suno-arranger-handover.zip`

Внутри: `web/` (сайт + APK + PWA + политика, 27 файлов), `tools/github_publish.py`,
`docs/RELEASE_NOTES_v1.10.md`, `docs/rustore/card.md`, `docs/AUDIT_APK_v1.10.md`,
`SunoArranger-1.10.apk`, `SunoArranger-1.10.aab`, `README.md`.

## Шаг 3. Вставь это сообщение в новый чат

```
Контекст: публикуем Android-приложение «Suno Arranger» (бренд «Хомяк грызет яблоко») — конструктор промптов для Suno.
Приложение готово: версия 1.10 (versionCode 11), minSdk 24, targetSdk 36, APK 177 000 Б,
AAB 172 613 Б. Ключ подписи SHA-256: be58086f12f699c8baccf51a91b86b006932a242ac52ec452e7debdb31b0d8cd.
Разработчик: Верес Андрей, e-mail kiraveres26@gmail.com.

Задача: выложить сайт и APK на GitHub — создать публичный репозиторий suno-arranger,
залить содержимое папки web/ (27 файлов) в корень, включить GitHub Pages (ветка main, /),
создать релиз v1.10 с текстом из docs/RELEASE_NOTES_v1.10.md и прикрепить SunoArranger-1.10.apk.

В архиве всё готово: web/ (лендинг index.html, privacy.html, app/SunoArranger-1.10.apk, pwa/, скриншоты),
tools/github_publish.py — скрипт, который делает всё по GitHub REST API:
  python3 tools/github_publish.py --dry-run   # план
  python3 tools/github_publish.py             # сделать
Токен (если нужен) берётся из .secrets/github_token.txt или GITHUB_TOKEN (scope: repo, workflow).

Если у тебя есть GitHub-инструменты — сделай репозиторий, файлы, Pages и релиз сам.
Потом пришли ссылки: https://<логин>.github.io/suno-arranger/ , https://<логин>.github.io/suno-arranger/privacy.html ,
https://github.com/<логин>/suno-arranger/releases/tag/v1.10

После GitHub — следующий шаг: RuStore (бесплатно, VK ID): тексты в docs/rustore/card.md,
файлы в docs/rustore/assets/ (APK, иконка 512, 5 скриншотов), первая версия публикуется только через консоль.
```

## Шаг 4. После переезда

- Скажи новому чату: «проверь, какие GitHub-инструменты тебе доступны».
- Если плагина всё ещё не видно — попроси его проверить список инструментов и подсказать,
  какие права выданы (Contents/Pages/Administration: write).

## Если переносить не хочется

Можно не переносить: в этом чате я уже подготовил скрипт `tools/github_publish.py`.
Достаточно положить токен в `.secrets/github_token.txt` (scope `repo`, `workflow`) и сказать «запускай» —
я создам репозиторий, залью файлы, включу Pages и сделаю релиз.
