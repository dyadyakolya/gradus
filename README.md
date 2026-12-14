# Градус

Разговорная игра для компании: один телефон ходит по кругу, человек читает вопрос, ставит себя на шкале от 0 до 10 или отвечает вслух — и передаёт дальше.

167 вопросов в 27 темах, четыре фазы с растущей температурой, три режима, свои карточки и таймер. 18+.

## Скачать

**[Градус 1.0.1 — APK](https://github.com/dyadyakolya/gradus/releases/download/v1.0.1/gradus-1.0.1-release.apk)** (6,6 МБ)

Остальные версии — на странице [релизов](https://github.com/dyadyakolya/gradus/releases).

Установка: скачать файл, открыть на телефоне, разрешить установку из неизвестных источников. Android 7.0 и выше.

## Стек

- Kotlin 2.0.21, Jetpack Compose (BOM 2024.09)
- AGP 8.13, Gradle 8.13, compileSdk 36, minSdk 24
- Без ViewModel, Room и сети: состояние в `object Game`, хранение в SharedPreferences
- Ноль разрешений — приложению не нужен интернет

## Структура

```
android/app/src/main/java/ru/gradus/party/
  MainActivity.kt        точка входа, edge-to-edge, инициализация
  game/Game.kt           состояние игры, фазы, очередь карточек, таймер
  game/TimerSound.kt     сигнал по завершении таймера (SoundPool)
  data/Cards.kt          загрузка колоды из assets, свои карточки, темы
  data/Prefs.kt          SharedPreferences: настройки, скрытые карточки
  ui/                    экраны: главный, темы, карточка, финал
android/app/src/main/assets/cards.json   колода вопросов
```

## Сборка

```powershell
$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jbr'
cd android
.\gradlew.bat assembleDebug
```

APK: `android/app/build/outputs/apk/debug/app-debug.apk`

Release требует `keystore.properties` в папке `android/` — файла в репозитории нет, он в `.gitignore`. Формат описан в [SIGNING.md](SIGNING.md).

## Документы

| Файл | Что внутри |
|---|---|
| [product-concept.md](product-concept.md) | продуктовая концепция, позиционирование |
| [topics.md](topics.md) | 27 тем и юридические ограничения контента |
| [screens.md](screens.md) | экраны и переходы |
| [store/description-ru.md](store/description-ru.md) | тексты карточки для сторов |
| [store/PUBLISHING.md](store/PUBLISHING.md) | публикация в RuStore и Google Play |
| [SIGNING.md](SIGNING.md) | ключ подписи и релизные сборки |

## Политика конфиденциальности

Приложение не собирает данные и не имеет доступа в интернет. Текст: [store/privacy.html](store/privacy.html), опубликован на GitHub Pages.

## Контакты

nikolay-v-petrov@yandex.ru
