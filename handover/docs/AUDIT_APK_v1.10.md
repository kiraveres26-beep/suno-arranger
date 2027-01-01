# Аудит сборки: SunoArranger-1.10.apk и SunoArranger-1.10.aab

- `SunoArranger-1.10.apk` — 177 000 байт, SHA-256 `b37f37011923f01e63469c96ff5f53429714c8b77068d92622dbcf17bd8b1aca`
- `SunoArranger-1.10.aab` — 172 613 байт, SHA-256 `855eb8847fbf38524f25d13816ecfebdfb1ba25548592ddf8e10a3415c30d80c`
- Дата проверки: 2027-01-01
- Метод: тот же, что для 1.0–1.9 (`aapt2`, `apksigner`, `jarsigner`, `bundletool dump`, дифф `assets/index.html` с исходником, `clamscan`).
- Заменяет `SunoArranger-1.9.apk` (файл 1.9 и его аудит удалены из поставки).

## Что изменилось относительно 1.9

| | 1.9 | 1.10 |
|---|---|---|
| versionCode / versionName | 10 / 1.9 | **11 / 1.10** |
| targetSdk | 34 (Android 14) | **36 (Android 16)** — требование Play с 31.08.2026 |
| minSdk | 24 | 24 |
| Размер APK | 181 096 Б | 177 000 Б |
| `assets/index.html` | 377 844 Б | 365 653 Б |
| `classes.dex` | 25 404 Б | 26 272 Б |
| Формат поставки | APK | **APK + AAB** (Android App Bundle) |
| Разрешения | INTERNET | INTERNET (без изменений) |
| Подпись | v2+v3, тот же ключ | v2+v3 (APK) / jarsigner (AAB), тот же ключ |

### 1. Вкладка «6 · Из Suno» — безопасная для Google Play версия

Убрано (политика Play, Intellectual Property — «загрузчики» чужого аудио и обход Encrypted Media):

- кнопки «⬇ Скачать M4A», «MP3», «WAV», «🖼 Скачать обложку», «Ссылка на аудио», «🎧 WAV через Vocuno ↗»;
- кнопка «Скачать» в архиве треков;
- JS-код загрузки/конвертации из Suno: `downloadTrackByUrl`, `sunoDownloadAs`, `sunoGetAudioBytes`,
  `probeAudio`, `window.__sunoDownload`, `sunoAudioUrl`, `sunoAudioCandidates`, `fileExt`, `sunoSafeName`,
  `sunoHasNativeDownload`, поля `SUNO.audio/candidates/sig/ok/busy/saved/localUrl`;
- прослушивание аудио через `<audio>` (`sunoVerify` теперь просто переводит статус в «Ссылка разобрана»).

Осталось: разбор ссылки (в т.ч. короткой `suno.com/s/…` через нативный 307-редирект), карточка трека
(id, обложка, название, статус), кнопки «Открыть в Suno», «Скопировать ссылку», «＋ В архив проекта»,
архив треков (обложка, название, дата, «Открыть», 🔗, ✕). Конвертер своего файла (MP3/WAV) — без изменений.

### 2. Фикс выбора пресета (`S.presetId`)

Правка круга 12 (`loadPreset` / `saveCustomPreset` / `deleteCustomPreset` / `init`) теперь входит в сборку:
после загрузки пресета список показывает именно его.

### 3. MainActivity: edge-to-edge (targetSdk 36)

При `Build.VERSION.SDK_INT >= 35` на WebView вешается `OnApplyWindowInsetsListener`: padding на
`systemBars() | displayCutout() | ime()`, `WindowInsets.CONSUMED`. На Android 15+ приложение рисуется
«от края до края» — контент больше не залезает под статус-бар и клавиатуру. На Android 7–14 поведение прежнее.

### 4. Сборка

- `android/build-apk.sh` переведён на build-tools 36.0.0 / platform android-36, `--target-sdk-version 36`;
- добавлен `android/build-aab.sh`: `aapt2 link --proto-format` → модуль `base` (`manifest/`, `resources.pb`,
  `res/`, `assets/`, `dex/`) → `bundletool build-bundle` (1.18.3) → `jarsigner` (SHA256withRSA).

Сети не добавилось: новых доменов и разрешений нет, `Runtime.exec` 0, `DexClassLoader` 0, `Socket` 0,
Telephony/Camera/Location 0.

## Подпись

- APK: `apksigner verify` → **Verifies** (v2 + v3), `CN=Suno Arranger`,
  SHA-256 `be58086f12f699c8baccf51a91b86b006932a242ac52ec452e7debdb31b0d8cd` — тот же ключ.
- AAB: `jarsigner -verify` → OK (`META-INF/SUNOARRA.RSA`, SHA-256withRSA). Это upload-ключ: при создании
  приложения в Play Console включить **Play App Signing**.
- Проверка бандла: `bundletool build-apks --mode=universal` → `universal.apk`: `versionCode 11`,
  `versionName 1.10`, `minSdk 24`, **`targetSdk 36`**, label `Suno Arranger`, одно разрешение INTERNET.
- `bundletool dump manifest` AAB: `package="com.sunoarranger.app"`, `versionCode=11`, `targetSdkVersion=36`.

## Антивирус

`clamscan -d daily.cvd`: APK → `Scanned files: 1, Infected files: 0`; AAB → `Scanned files: 1, Infected files: 0`.
(Запуск сразу по двум файлам падал с rc=137 — нехватка памяти; по одному — чисто.)

## Тесты (все FAILS 0)

- `node --check /tmp/app_full.js` → SYNTAX_OK
- `/tmp/test_pure.js` → ERRORS 0
- `suno-arranger.html`: `ui-test.js`, `ui-test2.js`, `ui-test3.js`, `ui-test4.js`, `ui-test5.js`, `ui-test6.js`,
  `ui-test16.js`, `ui-test17.js`, `ui-test17b.js`, **`ui-test18.js`** (новый — вкладка 6 без скачивания);
- `assets/index.html`: `ui-test7.js`, `ui-test15.js` (конвертер), `ui-test18.js`;
- `ui-test2.js` обновлён: вместо проверки «кандидат аудио CloudFront» теперь проверяется, что ссылок на аудио
  и кнопок скачивания/Vocuno в карточке нет;
- тесты 8–14 (`ui-test8`…`ui-test14`) выведены из набора в `/tmp/domtest/retired/` — они проверяли удалённый
  функционал (скачивание M4A/MP3/WAV, обложка, Vocuno, шифрование).

## Вывод

**Вредоносного кода нет.** Сборка 1.10 соответствует требованиям Google Play по targetSdk (36) и формату (AAB);
функционал скачивания аудио Suno удалён.
