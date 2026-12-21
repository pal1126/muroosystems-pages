"""Connect the Uz-Nukem announcement to the current bilingual project pages."""
from html import unescape
from pathlib import Path
import json
import re
import sys


def update(root, lang):
    ja = lang == "ja"
    folder = root / lang
    index = root / "assets" / f"site-search-{lang}.json"
    rows = json.loads(index.read_text())
    pages = {row["route"].strip("./"): row for row in rows if "#" not in row["url"]}
    prefix = pages["projects"]["url"].removesuffix("projects/")
    project = prefix + "projects/#uzbekistan"
    news = prefix + "archive/uz-nukem-engineering/"
    stage = "合弁会社の設立文書に署名" if ja else "Joint venture documents signed"
    signing = (
        "2026年12月18日、NUKEMとウズベキスタン原子力庁（Uzatom）は、タシケントで合弁会社Uz-Nukem Engineeringの設立文書に署名しました。"
        if ja else
        "On 18 December 2026, NUKEM and Uzbekistan’s Atomic Energy Agency (Uzatom) signed the founding documents for Uz-Nukem Engineering in Tashkent."
    )
    announcement = "合弁会社設立に関する発表" if ja else "Joint venture announcement"
    country = "ウズベキスタンでの発注者支援" if ja else "Owner’s engineering in Uzbekistan"
    crosslink = f'<a class="text-link" href="{project}">{country}<span aria-hidden="true">→</span></a>'
    newslink = f'<a class="text-link" href="{news}">{announcement}</a>'
    for route in ("integration", "company", "history", "nuclear", "business", "archive/uz-nukem-engineering"):
        file = folder / route / "index.html"
        html = file.read_text()
        before, main = html.split('<main', 1)
        main, after = main.split('</main>', 1)
        if route == "integration":
            label = "ウズベキスタンの計算力センター構想を見る" if ja else "Explore the proposed computing centre in Uzbekistan"
            main = re.sub(r'href="[^"]*/projects/#uzbekistan">[^<]*</a>', f'href="{project}-computing">{label} →</a>', main)
        elif route == "company":
            main = re.sub(r'(<article id="nukem-technologies".*?</p><p>.*?)(</p>)',
                          rf'\1 <a href="{project}">Uz-Nukem Engineering</a>（ウズベキスタン）\2' if ja else rf'\1 <a href="{project}">Uz-Nukem Engineering</a> (Uzbekistan)\2',
                          main, count=1, flags=re.S)
        elif route == "history":
            date = "2026年12月" if ja else "December 2026"
            item = f'<li><time datetime="2026-12">{date}</time><div><h3>{stage}</h3><p>{signing}</p>{newslink}</div></li>'
            main = main.replace('</ol>', item + '</ol>', 1)
        elif route == "nuclear":
            title = "オーナーズエンジニアリング" if ja else "Owner’s engineering"
            main = re.sub(r'(<article class="nuclear-domain">.*?<h3>).*?</h3>(<p>.*?</p>)',
                          rf'\1{title}</h3>\2<p>Uz-Nukem Engineering · {crosslink}</p>', main, count=1, flags=re.S)
        elif route == "business":
            summary = ("原子力発電所の設計レビューや調達・建設段階の技術支援に取り組みます。放射性廃棄物管理や廃止措置にも対応します。"
                       if ja else "We support plant owners with design reviews, procurement and construction oversight. Our work also covers radioactive waste management and decommissioning.")
            main = re.sub(r'(href="[^"]*/nuclear/" data-number="06".*?class="business-directory-summary">).*?</span>',
                          rf'\1{summary}</span>', main, count=1, flags=re.S)
        else:
            main = main.replace('</div><nav class="article-pagination"', f'<p>{crosslink}</p></div><nav class="article-pagination"', 1)
        marker = "uzbekistan-computing" if route == "integration" else "Uz-Nukem Engineering"
        if (route != "business" and marker not in main) or (route.startswith("archive/") and crosslink not in main):
            raise ValueError(f"Missing Uzbekistan update in {file}")
        file.write_text(before + '<main' + main + '</main>' + after)
        body = main.split('>', 1)[1]
        pages[route]["body"] = " ".join(unescape(re.sub(r'<[^>]+>', ' ', body)).split())
    index.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")))


def publish_projects(root):
    for lang in ("ja", "en"):
        update(root, lang)
    (root / "index.html").write_bytes((root / "ja/index.html").read_bytes())


if __name__ == "__main__":
    publish_projects(Path(sys.argv[1]))
    from editorial import polish
    from evergreen import refresh
    polish(Path(sys.argv[1]))
    refresh(Path(sys.argv[1]))
