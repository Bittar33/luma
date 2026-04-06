from django.core.management.base import BaseCommand
from django.conf import settings
import os

class Command(BaseCommand):
    help = 'Setup internationalization for Chinese, Russian, and Japanese markets'

    def handle(self, *args, **options):
        locales = ['zh_Hans', 'ru', 'ja']
        
        for locale in locales:
            locale_dir = os.path.join(settings.BASE_DIR, 'international', 'locale', locale)
            lc_messages_dir = os.path.join(locale_dir, 'LC_MESSAGES')
            
            os.makedirs(lc_messages_dir, exist_ok=True)
            
            # Create .po file if it doesn't exist
            po_file = os.path.join(lc_messages_dir, 'django.po')
            if not os.path.exists(po_file):
                with open(po_file, 'w', encoding='utf-8') as f:
                    f.write(f'''# {locale} translation for Luma
# Copyright (C) 2024 Luma Platform
# This file is distributed under the same license as the Luma package.
#
msgid ""
msgstr ""
"Project-Id-Version: Luma 1.0\\n"
"Report-Msgid-Bugs-To: \\n"
"POT-Creation-Date: 2024-01-01 00:00+0000\\n"
"PO-Revision-Date: 2024-01-01 00:00+0000\\n"
"Last-Translator: Luma Team <team@luma.com>\\n"
"Language-Team: {locale}\\n"
"Language: {locale}\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Content-Transfer-Encoding: 8bit\\n"

''')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully setup i18n for locales: {", ".join(locales)}')
        )
