# ShenWallPass

ShenWall собирается как **неподписанный IPA** и подписывается любым совместимым инструментом: ESign, Scarlet, AltStore, SideStore, Sideloadly, TrollStore (где применимо), сертификатом Apple Developer или бесплатным сертификатом. В проекте нет привязки к одному сертификату, Team ID, App Group или provisioning-профилю.

## Сборка (Codemagic)

`codemagic.yaml` распаковывает `ShenWall-project.zip`, применяет патчи из `fix-ios27.3/` (включая новый `chunk42` с диагностикой подписи) и собирает неподписанный `ShenWall-unsigned.ipa`.

Bundle ID задаётся переменной:

- `SHENWALL_BUNDLE_ID` (если задана в окружении Codemagic, используется она);
- иначе `BUNDLE_ID` из `codemagic.yaml` (сейчас `app.eggplant8720.plum1769`, рабочий ID для текущей подписи);
- новый Bundle ID проверяется скриптом `scripts/validate_ipa.py` до сборки.

Артефакты запуска: `ShenWall-unsigned.ipa`, `ShenWall-build.zip`, `ShenWall-project-universal.zip` (исходники со всеми применёнными патчами), `AstraIcon-4K.png` и логи.

Локальная сборка без подписи:

```sh
xcodebuild -project ShenWall.xcodeproj -scheme ShenWall \
  -configuration Release -sdk iphoneos \
  -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO \
  PRODUCT_BUNDLE_IDENTIFIER=com.example.shenwall build
```

## Что изменено для универсальной подписи (chunk42)

- **Динамическая идентификация.** `SigningDiagnostics.swift` и `hd_signing_info()` в `Hotd0gShim.m` читают через `SecTask` текущие Bundle ID, Team ID, App ID prefix, `application-identifier`, `signing identifier`, `com.apple.security.application-groups`, `keychain-access-groups` и реально доступные контейнеры App Group. Жёстко прописанных Team ID и App Group в коде нет.
- **Журнал и экран «Доступ к системе».** В журнал при каждом запуске пишутся строки `Signing: ...`: Bundle ID, Team ID, `application-identifier`, App Groups и доступные контейнеры, совпадение ID для Hotd0g, совместимость каждого движка и список ограничений. На экране «Доступ к системе» добавлена компактная карточка «Подпись» в том же стиле Liquid Glass; дизайн и остальные экраны не менялись.
- **App Groups без падений.** Если App Group нет или контейнер недоступен, Class-7 и WorseQuery отключаются с понятным сообщением, Escape переходит на MCM traversal, остальные функции и разделы работают. Приложение не выдаёт фиктивные разрешения и не обходит проверку подписи.
- **Hotd0g.** Проверка Siri Shortcuts сохранена. Диагностика показывает, совпадает ли `application-identifier` с Bundle ID, и при расхождении объясняет ошибку 4097 и каким Bundle ID собрать или подписать IPA.
- **Codemagic.** Добавлена проверка конфигурации подписи (нет `.entitlements`, `Info.plist` использует `$(PRODUCT_BUNDLE_IDENTIFIER)`, Bundle ID валиден), расширена проверка структуры IPA (заполненный `Info.plist`, встроенные `Frameworks` и их бинарники, локализации, отсутствие `_CodeSignature`, `embedded.mobileprovision`, `.xcent` и встроенных entitlements) и добавлен артефакт с исходниками.
- **Тесты.** `Tests/Signing/test_validate_ipa.py` дополнен проверками незаполненных build settings, `Frameworks`, локализаций и встроенных entitlements.

Подробная таблица требований по движкам: [SIGNING.md](SIGNING.md).

## Движки и требования к подписи

| Движок | App Group | Другие entitlements | Ограничение подписи |
| --- | --- | --- | --- |
| Hotd0g | не нужен | не нужен | Siri Shortcuts принимает только приложение, у которого `application-identifier` совпадает с Bundle ID; иначе 4097. |
| Escape | не обязателен | не нужен | С App Group работает Class-7 symlink; без него только MCM traversal. |
| WorseQuery | обязателен | не нужен | Нужен выданный профилем App Group с доступным контейнером. |
| Airlift | не нужен | не нужен | Нужны LocalDevVPN, локальная сеть, файл сопряжения и поддерживаемая версия iOS. |
| Class-7 | обязателен | не нужен | Без App Group недоступен. |

iOS не позволяет выдать App Group без профиля. Бесплатные сертификаты и большинство инструментов переподписи App Group не выдают, поэтому Class-7 и WorseQuery могут быть недоступны; остальные функции продолжат работать. Установку и работу частных механизмов по-прежнему определяют сертификат, профиль, устройство и версия iOS.

## Hotfix и патчи

Патчи лежат в `fix-ios27.3/` и применяются автоматически в Codemagic через `decode_apply.sh` (`chunk10..32`, `37..42`).

- Class-7: маршрут пробуется на каждой версии iOS, включая iOS 27.3 RC.
- hotd0g: отказ XPC 4097 не считается подключением; приложение повторяет попытку с новым соединением, закрывает мёртвые соединения и пишет в журнал личность подписи.
- Темы код-пароля (`.passthm`): установка через hotd0g FileProvider `fid`, запасной путь Class-7, восстановление созданных файлов.

## Подпись IPA

1. Скачайте `ShenWall-unsigned.ipa` из артефактов успешной сборки Codemagic (или соберите локально).
2. При необходимости соберите IPA с нужным Bundle ID через `SHENWALL_BUNDLE_ID`.
3. Подпишите IPA в ESign, Scarlet, AltStore, SideStore, Sideloadly, TrollStore или сертификатом Apple Developer. Для Class-7 и WorseQuery инструмент должен уметь выдать App Group entitlement; для Hotd0g `application-identifier` после подписи должен быть `<AppIDPrefix>.<Bundle ID>`.

Проверка структуры неподписанного IPA:

```sh
python3 scripts/validate_ipa.py ipa ShenWall-unsigned.ipa --bundle-id app.eggplant8720.plum1769
```

Проверка не заменяет установку на реальном устройстве: совместимость сертификата, профиля, инструмента подписи и фактическую работу движков на конкретном iPhone нужно проверять отдельно.
