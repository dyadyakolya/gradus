# Подпись и релиз

## Что где лежит

| Файл | Назначение |
|---|---|
| `android/keystore/gradus-release.jks` | ключ подписи, алиас `gradus` |
| `android/keystore.properties` | пароли к ключу (в git не попадает) |
| `dist/gradus-1.0.0-release.apk` | APK для RuStore и ручной установки |
| `dist/gradus-1.0.0-release.aab` | AAB для Google Play |

## Параметры

- **Пакет:** `ru.gradus.party`
- **Версия:** versionCode 1, versionName 1.0.0
- **Ключ:** RSA 4096, срок действия 10 950 дней (30 лет)
- **SHA-256 отпечаток сертификата:** `8b6f80e4a66c6033a2e1551195c342c477b910825c7b56c37dcab611b07b551f`
- **SHA-1:** `b88fb4ac35326072955b5df3bcd94a5836f2c291`

Пароль лежит в `android/keystore.properties`. Он же выдавался в чате при генерации.

## Что сделать прямо сейчас

Скопируй `gradus-release.jks` и `keystore.properties` в надёжное место — облако, флешку, менеджер паролей. **Если ключ потеряется, обновить приложение в сторе будет невозможно**: Google Play не примет APK с другой подписью, а старую версию придётся снимать с публикации.

## Как собрать заново

```powershell
$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jbr'
Set-Location C:\ai\holywar\android
.\gradlew.bat assembleRelease bundleRelease
```

Результат:
- `app/build/outputs/apk/release/app-release.apk`
- `app/build/outputs/bundle/release/app-release.aab`

## Перед каждой новой версией

В `android/app/build.gradle.kts` поднять `versionCode` на 1, `versionName` — по смыслу (1.0.1, 1.1.0). Сторы не примут сборку с тем же или меньшим versionCode.

## Что заливать

- **RuStore** — APK. Загружается в консоли разработчика, проверка занимает до нескольких суток.
- **Google Play** — AAB. Play подпишет его своим ключом (App Signing), наш ключ остаётся ключом загрузки.
