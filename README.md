# 💸 FinanceApp

iOS приложение за личното финансово табло. Страницата е `FinanceApp/Web/index.html`
(същата като на Umbrel), а около нея има:

- **Face ID** при отваряне и след повече от минута във фонов режим
- **Известия** в 9:00 в деня, в който крипто партида навършва година (без данък)
- **Синхронизация с Umbrel** (`🔗 Сървър` в приложението, по подразбиране `http://umbrel.local:8088`)
- **Експорт** през менюто за споделяне
- **Уиджети** за началния и заключения екран
- **Apple Watch** приложение и complications (данните идват от iPhone)

Билдва се изцяло в GitHub Actions, без Mac, със същите тайни като Loop (Browser Build).

## Тайни (от организацията)

`TEAMID`, `FASTLANE_ISSUER_ID`, `FASTLANE_KEY_ID`, `FASTLANE_KEY`, `GH_PAT`, `MATCH_PASSWORD`

Сертификатите се четат от `<организация>/Match-Secrets`. Тук никога не се правят nuke;
подновяването им остава на Loop.

## Първоначална настройка (еднократно)

0. **developer.apple.com → Identifiers → + → App Groups**: `group.com.<TEAMID>.finance`
1. **Actions → 1. Validate Secrets → Run workflow**: проверява тайните и достъпа до Match-Secrets.
2. **Actions → 2. Add Identifiers → Run workflow**: регистрира 4 bundle ID-та
   (`com.<TEAMID>.finance`, `.widget`, `.watchkitapp`, `.watchkitapp.widget`).
   После за всеки от тях в developer.apple.com → Identifiers: **App Groups → Configure** → групата → Save.
3. **App Store Connect → Apps → + → New App**
   - Platform: iOS, Name: каквото искаш (трябва да е уникално в App Store, напр. „Финанси <име>“)
   - Bundle ID: `com.<TEAMID>.finance`, SKU: `finance`
4. **Actions → 3. Create Certificates → Run workflow**: прави профила за подписване.
5. **Actions → 4. Build FinanceApp → Run workflow**: билд и качване в TestFlight.
6. **App Store Connect → приложението → TestFlight → Internal Testing**: добави себе си.

После билдът тръгва сам всеки месец, за да не изтече в TestFlight (90 дни).

## Данните

Данните стоят само на телефона и на Umbrel. **Никога не качвай бекъпи (`finance-*.json`) в това репо**:
то е публично (тайните на организацията работят само с публични репа при безплатния план).

## Umbrel (сървър)

`umbrel/install.sh` + `FinanceApp/Web/index.html` в една папка на Umbrel → `bash install.sh`.
Сървърът (`umbrel/server.py`, само стандартна Python библиотека) пази семейните акаунти и записите в SQLite
(`~/umbrel/home/finance-data`), прави нощно копие на базата и JSON бекъпи в `Downloads/finance-backups`.
Отвън: само през Tailscale.

## Таблото от Umbrel (от v2.5)
Приложението сваля `index.html` от твоя Umbrel (вкъщи или през Tailscale) и при следващо отваряне ползва по-новото
от двете — по `<meta name="finance-build">`. Ако страницата от Umbrel не тръгне до 12 сек, се връща вградената.
Преди всяко качване на нов index.html: `python3 tools/stamp.py`.
Билд в TestFlight трябва само при промени в iOS частта (лента, уиджети, часовник, Face ID).

## Автоматични обновявания (от v2.7)

- **Таблото:** Umbrel сваля `FinanceApp/Web/index.html` от `main` веднъж на час (само ако е по-ново, по `finance-build`) в `finance-data/web/`. Изключване: създай файл `finance-data/web/off`.
- **Приложението:** проверява Umbrel при всяко отваряне; ако няма отворен прозорец, презарежда само.
- **Сървърът (`server.py`) — само на ръка:** `bash ~/umbrel/home/finance-app/src/update.sh`.
- **Билд:** пуш с промени по Swift/джаджи/часовник/`project.yml` пуска „4. Build FinanceApp“ сам. Промени само по `FinanceApp/Web/` не пускат билд.
- На iPhone: TestFlight → Финанси → Automatic Updates.

## След обновяване на umbrelOS
Данните (`~/umbrel/home/finance-data`) и файловете (`~/umbrel/home/finance-app`) са в домашната папка и остават.
Ако сървърът не тръгне след обновяване: `bash ~/umbrel/home/finance-app/src/install.sh`.
За напълно автоматично пускане: инсталирай Dockge от App Store на Umbrel и създай стек от `~/umbrel/home/finance-app/docker-compose.yml`
(първо `sudo docker rm -f finance`).
