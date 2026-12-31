"""Add bilingual shortcuts and shared screen styles to the generated pages."""
from pathlib import Path
from shutil import copyfile
import re
import sys

LINKS = (
    ('company', '企業情報', 'Company'),
    ('business', '事業・技術', 'Business'),
    ('projects', '国際プロジェクト', 'Projects'),
    ('news', 'ニュース', 'News'),
    ('careers', '採用情報', 'Careers'),
    ('contact', 'お問い合わせ', 'Contact'),
)


def apply_presentation(root):
    copyfile(Path(__file__).with_name('presentation.css'), root / 'assets/presentation.css')
    for path in root.rglob('index.html'):
        source = path.read_text()
        if 'class="menu-toggle"' not in source or 'class="ms-links"' in source:
            continue
        logo = re.search(r'<a class="logo" href="(.*?/(ja|en)/)"', source)
        if not logo:
            raise ValueError(path)
        base, lang = logo.groups()
        prefix = base[:-3]
        other, label, search, nav = ('en', 'EN', 'サイト内検索', '主要ページ') if lang == 'ja' else ('ja', 'JA', 'Search', 'Quick links')
        target = re.search(r'<a href="([^"]+)" lang="'+other+r'" hreflang="'+other+'"', source)[1]
        links = []
        for route, ja, en in LINKS:
            current = ' aria-current="page"' if path.parent == root / lang / route else ''
            links.append(f'<a href="{base}{route}/"{current}>{ja if lang == "ja" else en}</a>')
        shortcuts = f'''<div role="navigation" class="ms-links" aria-label="{nav}">
          <div class="ms-pages">{''.join(links)}</div>
          <a class="ms-search" href="{base}search/" aria-label="{search}" title="{search}">
            <svg width="21" height="21" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
          </a>
          <a class="ms-language" aria-label="{'English' if other == 'en' else 'Japanese'}" href="{target}" lang="{other}" hreflang="{other}">{label}</a>
        </div>'''
        source = source.replace('<button type="button" class="menu-toggle"', shortcuts + '<button type="button" class="menu-toggle"', 1)
        style = f'<link rel="stylesheet" href="{prefix}assets/presentation.css?v=1" media="screen">'
        path.write_text(source.replace('</head>', style + '</head>', 1))


if __name__ == '__main__':
    apply_presentation(Path(sys.argv[1]))
