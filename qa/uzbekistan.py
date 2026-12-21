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
    headline = "原子力発電所の建設を発注者の立場から支援" if ja else "Owner’s engineering for Uzbekistan’s nuclear power plant"
    signing = (
        "2026年12月18日、NUKEMとウズベキスタン原子力庁（Uzatom）は、タシケントで合弁会社Uz-Nukem Engineeringの設立文書に署名しました。"
        if ja else
        "On 18 December 2026, NUKEM and Uzbekistan’s Atomic Energy Agency (Uzatom) signed the founding documents for Uz-Nukem Engineering in Tashkent."
    )
    role = (
        "合弁会社はオーナーズエンジニアとして、設計内容の評価、機器の製造・納入状況の確認、建設工事の技術監督、試運転から運転開始までの支援を担う予定です。現地の技術者の育成にも取り組みます。"
        if ja else
        "As the owner’s engineer, the joint venture is expected to review designs, monitor equipment manufacture and delivery, oversee construction quality and support commissioning and entry into operation. The partners also plan to train local engineers."
    )
    concept = "SMRと計算力センターの連携構想" if ja else "Proposed SMR-powered computing centre"
    brief = (
        "Uz-Nukem Engineeringによる原子力発電所の発注者支援と、別途検討中のSMR直結型計算力センター構想。"
        if ja else
        "Uz-Nukem Engineering will support the plant owner. A separate study explores a computing centre powered by an SMR."
    )
    announcement = "合弁会社設立に関する発表" if ja else "Joint venture announcement"
    country = "ウズベキスタンでの発注者支援" if ja else "Owner’s engineering in Uzbekistan"
    crosslink = f'<a class="text-link" href="{project}">{country}<span aria-hidden="true">→</span></a>'
    newslink = f'<a class="text-link" href="{news}">{announcement}</a>'
    for route in ("", "projects", "integration", "company", "history", "nuclear", "business", "archive/uz-nukem-engineering"):
        file = folder / route / "index.html"
        html = file.read_text()
        before, main = html.split('<main', 1)
        main, after = main.split('</main>', 1)
        if route == "":
            main = re.sub(r'(<p class="project-country">UZBEKISTAN</p>.*?<span class="project-stage">).*?</span><p>.*?</p>',
                          rf'\1{stage}</span><p>{brief}</p>', main, count=1, flags=re.S)
        elif route == "projects":
            start = main.index('<article id="uzbekistan"')
            end = main.index('</article>', start)
            block = main[start:end]
            block = re.sub(r'<span class="status">.*?</span>', f'<span class="status">{stage}</span>', block)
            block = re.sub(r'<h2>.*?</h2>', f'<h2>{headline}</h2><p>{signing}</p><p>{role}</p><h3 id="uzbekistan-computing">{concept}</h3>', block)
            block = re.sub(r'(<p class="projects-evidence-label">.*?</p>)', rf'\1{newslink} ', block)
            main = main[:start] + block + main[end:]
        elif route == "integration":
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
            summary = ("原子力発電所の設計レビューや調達・建設段階の技術支援に取り組みます。ウズベキスタンでは、Uz-Nukem Engineeringを通じて発注者を支援する予定です。"
                       if ja else "We support plant owners with design reviews, procurement and construction oversight. In Uzbekistan, Uz-Nukem Engineering is expected to serve as the owner’s engineer.")
            main = re.sub(r'(href="[^"]*/nuclear/" data-number="06".*?class="business-directory-summary">).*?</span>',
                          rf'\1{summary}</span>', main, count=1, flags=re.S)
        else:
            main = main.replace('</div><nav class="article-pagination"', f'<p>{crosslink}</p></div><nav class="article-pagination"', 1)
        marker = "uzbekistan-computing" if route == "integration" else "Uz-Nukem Engineering"
        if marker not in main or (route.startswith("archive/") and crosslink not in main):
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
    polish(Path(sys.argv[1]))
