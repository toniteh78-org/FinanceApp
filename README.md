# 💸 FinanceApp

iOS приложение за личното финансово табло. Страницата е `FinanceApp/Web/index.html`
(вградена в приложението), а около нея има:

- **Face ID** при отваряне и след повече от минута във фонов режим
- **Известия** в 9:00 в деня, в който крипто партида навършва година (без данък)
- **Само телефон:** данните са в iPhone-а, шифрован бекъп в iCloud, синхронизация през папка по избор. Без сървър.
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

Данните стоят само на телефона (и шифровано в iCloud / в избраната папка). **Никога не качвай бекъпи (`finance-*.json`) в това репо**:
то е публично (тайните на организацията работят само с публични репа при безплатния план).

## Без сървър (от Dev 2.33)
Umbrel вече не се ползва: няма сървър, вход, акаунти и Tailscale. Таблото е вградено в приложението,
затова новото табло идва с билд в TestFlight. Преди това се гледа на тестовата страница (долу).
Преди всяко качване на нов index.html: `python3 tools/stamp.py`.

## Автоматични обновявания
- **Тестова страница:** https://toniteh78-org.github.io/FinanceApp/ — качва се сама от „5. Tests“ след всяко качване в `main`, ако тестовете са минали.
  Същото табло + `web-test/` (лента „ТЕСТ“, измислени данни, заместител на телефона). Истински данни се внасят само от копие и остават в телефона.
- **Билд:** само ръчно („4. Build FinanceApp“ → Run workflow) и веднъж месечно.
- На iPhone: TestFlight → Finance Dev → Automatic Updates.
