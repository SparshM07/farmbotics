#!/bin/bash

# Digital Farm Management Portal - Translation Setup Script
echo "🌍 Setting up Multi-Language Support..."

# Create messages.pot file
echo "📝 Extracting translatable strings..."
pybabel extract -F babel.cfg -k _l -o messages.pot .

# Initialize translations for supported languages
echo "🚀 Creating translation files..."

# English (default - no need to create)
echo "✅ English (en) - Default language"

# Spanish
pybabel init -i messages.pot -d translations -l es
echo "✅ Spanish (es) translation files created"

# French  
pybabel init -i messages.pot -d translations -l fr
echo "✅ French (fr) translation files created"

# German
pybabel init -i messages.pot -d translations -l de  
echo "✅ German (de) translation files created"

# Hindi
pybabel init -i messages.pot -d translations -l hi
echo "✅ Hindi (hi) translation files created"

# Chinese
pybabel init -i messages.pot -d translations -l zh
echo "✅ Chinese (zh) translation files created"

echo ""
echo "🎉 Multi-language setup complete!"
echo "📁 Translation files created in 'translations/' directory"
echo "📝 Edit the .po files in translations/[lang]/LC_MESSAGES/messages.po"
echo "⚡ Run 'pybabel compile -d translations' to compile translations"
