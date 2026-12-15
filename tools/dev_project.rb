# „Finance Dev“: прави project.yml за отделното тестово приложение (клон dev).
# Само приложението за iPhone — без джаджи и часовник (те не трябват за тестовете и искат ръчна настройка на App Group).
require 'yaml'
y = YAML.load_file('project.yml')
app = y['targets']['FinanceApp']
app['dependencies'] = (app['dependencies'] || []).reject { |d| %w[FinanceWidget FinanceWatch].include?(d['target']) }
y['targets'].select! { |k, _| k == 'FinanceApp' }
props = app['info']['properties']
props['CFBundleDisplayName'] = 'Finance Dev'
props['FinanceLocal'] = true
props['AppGroup'] = 'group.com.${TEAMID}.finance.dev'
# ☁️ iCloud (бекъп в iCloud Drive, после CloudKit за синхронизация и семейство).
# Контейнерът се създава веднъж на ръка в developer.apple.com (API-то на Apple не може).
container = 'iCloud.com.${TEAMID}.finance.dev'
props['ICloudContainer'] = container
app['entitlements'] = {
  'path' => 'Support/FinanceDev.entitlements',
  'properties' => {
    'com.apple.developer.icloud-container-identifiers' => [container],
    'com.apple.developer.ubiquity-container-identifiers' => [container],
    'com.apple.developer.icloud-services' => ['CloudDocuments', 'CloudKit'],
    'com.apple.developer.icloud-container-environment' => 'Production'
  }
}
base = app['settings']['base']
base['PRODUCT_BUNDLE_IDENTIFIER'] = 'com.${TEAMID}.finance.dev'
base['ASSETCATALOG_COMPILER_APPICON_NAME'] = 'AppIcon-Ocean'
app['settings']['configs']['Release']['PROVISIONING_PROFILE_SPECIFIER'] = 'match AppStore com.${TEAMID}.finance.dev'
File.write('project.yml', y.to_yaml)
puts "Finance Dev: #{y['targets'].keys.join(', ')}"
