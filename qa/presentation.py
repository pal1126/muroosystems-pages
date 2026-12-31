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


def responsive_photos(root, source, cache):
    """Keep the original file as fallback and reuse variants across languages."""
    from PIL import Image, ImageOps

    def variants(match):
        tag, url, name = match[0], match[1], match[2]
        if 'srcset=' in tag:
            return tag
        path = root / 'assets' / name
        if not path.exists() or path.stat().st_size < 160000:
            return tag
        if name not in cache:
            choices = []
            with Image.open(path) as original:
                photo = ImageOps.exif_transpose(original)
                for width in (480, 800, 1200, 1680):
                    size = min(width, photo.width)
                    target = path.with_name(f'{path.stem}-{size}w.webp')
                    photo.resize((size, round(size * photo.height / photo.width)), Image.Resampling.LANCZOS).save(target, quality=88)
                    choices.append((target.name, size))
                    if size == photo.width:
                        break
            cache[name] = choices
        srcset = ', '.join(f'{url[:-len(name)]}{file} {w}w' for file, w in cache[name])
        return tag[:-1] + f' srcset="{srcset}" sizes="(max-width: 800px) 100vw, 58vw">'

    return re.sub(r'<img [^>]*?src="([^"]*/assets/(hydro\.png|campus\.png|nukocean-vision\.png|triso\.jpg))"[^>]*>', variants, source)


def apply_presentation(root):
    cache = {}
    script = root / 'assets/site.js'
    viewer = Path(__file__).with_name('diagram-viewer.js').read_text()
    if viewer not in script.read_text():
        with script.open('a') as out:
            out.write('\n' + viewer)
    copyfile(Path(__file__).with_name('presentation.css'), root / 'assets/presentation.css')
    for path in root.rglob('index.html'):
        source = path.read_text()
        if 'class="menu-toggle"' not in source or 'class="ms-links"' in source:
            continue
        source = responsive_photos(root, source, cache)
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
        style = f'<link rel="stylesheet" href="{prefix}assets/presentation.css?v=2" media="screen">'
        path.write_text(source.replace('</head>', style + '</head>', 1))


if __name__ == '__main__':
    apply_presentation(Path(sys.argv[1]))
