#!/usr/bin/env python3
"""
Script to create English translations where msgstr equals msgid
"""

import re

def create_english_translations():
    # Read the Hindi translation file to get the structure
    with open('translations/hi/LC_MESSAGES/messages.po', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace Hindi metadata with English
    content = content.replace('# Hindi translations for PROJECT.', '# English translations for PROJECT.')
    content = content.replace('"Language: hi\\n"', '"Language: en\\n"')
    content = content.replace('"Language-Team: hi <LL@li.org>\\n"', '"Language-Team: en <LL@li.org>\\n"')
    
    # Find all msgid/msgstr pairs and set English msgstr to be the same as msgid
    lines = content.split('\n')
    result_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        result_lines.append(line)
        
        # Look for msgid lines
        if line.startswith('msgid ') and not line.startswith('msgid ""'):
            # Extract the message
            msgid = line[6:]  # Remove 'msgid '
            # Find the corresponding msgstr line
            i += 1
            while i < len(lines) and not lines[i].startswith('msgstr '):
                result_lines.append(lines[i])
                i += 1
            
            if i < len(lines) and lines[i].startswith('msgstr '):
                # Replace msgstr with the same content as msgid (English)
                result_lines.append(f'msgstr {msgid}')
                i += 1
                continue
        
        i += 1
    
    # Write to English translation file
    with open('translations/en/LC_MESSAGES/messages.po', 'w', encoding='utf-8') as f:
        f.write('\n'.join(result_lines))
    
    print("✅ English translations created!")

if __name__ == '__main__':
    create_english_translations()
