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
app.delete('entitlements')
base = app['settings']['base']
base['PRODUCT_BUNDLE_IDENTIFIER'] = 'com.${TEAMID}.finance.dev'
base['ASSETCATALOG_COMPILER_APPICON_NAME'] = 'AppIcon-Ocean'
app['settings']['configs']['Release']['PROVISIONING_PROFILE_SPECIFIER'] = 'match AppStore com.${TEAMID}.finance.dev'
File.write('project.yml', y.to_yaml)
puts "Finance Dev: #{y['targets'].keys.join(', ')}"
