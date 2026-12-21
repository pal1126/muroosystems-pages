"""Apply static page security controls after all asset and URL rewrites."""
import base64
import hashlib
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit

def digest(data):
    return 'sha384-' + base64.b64encode(hashlib.sha384(data).digest()).decode('ascii')

def harden(root):
    scripts = {p.name:digest(p.read_bytes()) for p in (root/'assets').glob('*.js')}
    pages = references = 0
    for path in root.rglob('*.html'):
        html = path.read_text(encoding='utf-8')
        charset = re.search(r'<meta\s+charset=["\']?utf-8["\']?\s*/?>',html,re.I)
        if not charset:
            raise ValueError(f'UTF-8 declaration required: {path}')
        html = re.sub(r'<meta data-site-policy="1" [^>]*>', '', html)
        inline = set()
        def secure_script(m):
            nonlocal references
            attrs,body=m.groups()
            src=re.search(r'\bsrc="([^"]+)"',attrs)
            if not src:
                if 'application/ld+json' not in attrs:
                    if 'http-equiv="refresh"' not in html.lower():
                        raise ValueError(f'Unexpected inline script: {path}')
                    inline.add("'"+digest(body.encode())+"'")
                return m[0]
            url=urlsplit(unescape(src[1]))
            file=Path(url.path)
            if url.netloc or url.scheme or file.parent.name!='assets' or file.name not in scripts:
                raise ValueError(f'Expected packaged JS: {path}')
            attrs=re.sub(r'\s+integrity="[^"]*"','',attrs)
            references+=1
            return f'<script{attrs} integrity="{scripts[file.name]}">{body}</script>'
        html=re.sub(r'<script\b([^>]*)>(.*?)</script>',secure_script,html,flags=re.S|re.I)
        def protect(m):
            tag=m[0]
            if not re.search(r'target="_blank"',tag,re.I):return tag
            rel=re.search(r'\brel="([^"]*)"',tag)
            tokens=rel[1].split() if rel else []
            tokens=[t for t in tokens if t.lower()!='opener']
            if 'noopener' not in tokens:tokens.append('noopener')
            new='rel="'+' '.join(tokens)+'"'
            return tag[:rel.start()]+new+tag[rel.end():] if rel else tag[:-1]+' '+new+'>'
        html=re.sub(r'<a\s+[^>]*>',protect,html,flags=re.I)
        source=" ".join(sorted(inline)) if inline else ("'self'" if '<script ' in html else "'none'")
        policy=("default-src 'none'; base-uri 'none'; object-src 'none'; form-action 'self'; "
                "script-src "+source+"; script-src-attr 'none'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "img-src 'self' data:; font-src 'self' data: https://fonts.gstatic.com; connect-src 'self'; "
                "media-src 'self'; frame-src 'none'; worker-src 'none'; manifest-src 'self'")
        meta=(f'<meta data-site-policy="1" http-equiv="Content-Security-Policy" content="{policy}">'
              '<meta data-site-policy="1" name="referrer" content="strict-origin-when-cross-origin">')
        html=html.replace(charset[0],charset[0]+meta,1)
        if html.count('http-equiv="Content-Security-Policy"')!=1:
            raise ValueError(f'Unexpected CSP count: {path}')
        path.write_text(html,encoding='utf-8')
        pages+=1
    print('Static policies:',pages,'script integrity attributes:',references)

if __name__=='__main__':
    harden(Path(sys.argv[1]))
