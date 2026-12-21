"""Publish the December joint venture announcement in the bilingual static release."""
import json
import re
import sys
from pathlib import Path

STORY = "uz-nukem-engineering"
PREVIOUS = "db548202c61a"
DATE = "2026-12-18"
SOURCES = [
    ("2026-12-18", "Muroosystems", "https://www.muroosystems.com/news20261218/"),
    ("2026-12-18", "Gazeta.uz", "https://www.gazeta.uz/ru/2026/12/18/uz-nukem/"),
    ("2026-12-19", "UzA", "https://uza.uz/en/posts/founding-documents-signed-for-the-establishment-of-the-uz-nukem-engineering-joint-venture_961558"),
    ("2026-12-20", "Qazinform", "https://qazinform.com/news/uzbekistan-taps-german-and-japanese-expertise-for-nuclear-power-development-1175aa"),
]
COPY = {
    "ja": [
        "NUKEMとウズベキスタン原子力庁、合弁会社Uz-Nukem Engineeringの設立文書に署名",
        "2026年12月18日、当社グループのドイツ企業NUKEMとウズベキスタン共和国原子力庁（UZATOM）は、同国の首都タシケントで、合弁会社Uz-Nukem Engineeringの設立文書に署名しました。",
        "発注者の立場から原子力発電所の建設を支援",
        "ウズベキスタン国営通信（UzA）によると、合弁会社は同国の原子力発電所建設計画で、発注者を技術面から支援するオーナーズエンジニアを務める予定です。UZATOMの発表を伝えたGazeta.uzは、設計内容の評価、機器の製造・納入状況の確認、建設工事の技術監督、試運転から運転開始までの支援を主な業務として挙げています。",
        "現地の技術者育成に向けて",
        "UZATOMのアジム・アフメドハジャエフ長官は、現地の技術者が将来、複雑な技術課題を自ら解決できるよう、人材を育成する意義を強調しました。当社グループは、ドイツの原子力工学の経験と日本の技術を生かし、ウズベキスタンの技術者とともに、同国の原子力産業の安全で持続的な発展に取り組みます。",
        "当社発表・関連報道", "更新日", "次の記事", "以前の記事"
    ],
    "en": [
        "NUKEM and Uzatom sign founding documents for Uz-Nukem Engineering",
        "On 18 December 2026, NUKEM, a German member of the Muroosystems Group, and Uzbekistan’s Atomic Energy Agency (Uzatom) signed the founding documents for their joint venture, Uz-Nukem Engineering, in Tashkent.",
        "Engineering support for the plant owner",
        "Uzbekistan’s national news agency, UzA, reports that the joint venture is expected to serve as the owner’s engineer during construction of Uzbekistan’s nuclear power plant. According to Gazeta.uz, citing Uzatom, its responsibilities will include reviewing designs, monitoring equipment manufacture and delivery, overseeing construction from a technical standpoint and supporting commissioning and entry into operation.",
        "Developing local engineering expertise",
        "Uzatom Director Azim Ahmedkhujayev highlighted the importance of training Uzbek engineers to resolve complex technical issues independently. Our group aims to bring German nuclear engineering experience and Japanese technology to the partnership, working with Uzbek specialists to support the safe, sustainable development of the country’s nuclear industry.",
        "Company announcement and media coverage", "Updated", "Newer article", "Older article"
    ]
}


def publish_news(root):
    sitemap = root / "sitemap.xml"
    xml = sitemap.read_text()
    for lang, copy in COPY.items():
        title, lead, role, scope, skills, training, sources, updated, newer, older = copy
        previous = root / lang / "archive" / PREVIOUS / "index.html"
        article = previous.parent.parent / STORY / "index.html"
        template = previous.read_text()
        old_title = re.search(r"<h1>(.*?)</h1>", template).group(1)
        old_url = re.search(r'<link rel="canonical" href="([^"]+)"', template).group(1)
        url = old_url.replace(PREVIOUS, STORY)
        if url in xml:
            continue
        if old_url not in xml:
            raise ValueError(old_url)
        xml = xml.replace("</urlset>", f"  <url><loc>{url}</loc></url>\n</urlset>")
        home = root / lang / "index.html"
        html = home.read_text()
        rows = re.findall(r'<a class="news-row".*?</a>', html, re.S)
        first = rows[0]
        href = re.search(r'href="([^"]+)"', first).group(1)
        target = href.replace(PREVIOUS, STORY)
        assert target != href and len(rows) == 3
        def revise(value):
            return value.replace(PREVIOUS, STORY).replace("2026-07-25", DATE).replace(old_title, title)
        home.write_text(html.replace(first, revise(first) + first, 1).replace(rows[-1], "", 1))
        page = root / lang / "news/index.html"
        html = page.read_text()
        card = re.search(r'<article class="catalog-item".*?</article>', html, re.S).group()
        new_card = re.sub(r'</strong><span>.*?</span>', f'</strong><span> {lead}</span>', revise(card), flags=re.S)
        assert title in new_card and lead in new_card
        html = html.replace(card, new_card + card, 1)
        page.write_text(re.sub(r'\b90(?= items| 件|件|</p>)', '91', html))
        links = "".join(f'<li><a href="{link}">{name}</a> · {date}</li>' for date, name, link in SOURCES)
        photo = url.split(f"/{lang}/archive/")[0] + "/assets/uz-nukem-signing.webp"
        photo_path = target.split(f"/{lang}/archive/")[0] + "/assets/uz-nukem-signing.webp"
        alt = ("UzatomとNUKEMの代表者が署名済みの設立文書を掲げる様子" if lang == "ja" else
               "Representatives of Uzatom and NUKEM holding the signed founding documents")
        caption = ("Uz-Nukem Engineering設立文書の調印式（2026年12月18日、タシケント）" if lang == "ja" else
                   "Signing ceremony for Uz-Nukem Engineering, Tashkent, 18 December 2026")
        figure = (f'<figure class="signing-photo" style="margin:1.5rem auto;max-width:100%">'
                  f'<a href="{photo_path}"><img src="{photo_path}" width="1280" height="853" alt="{alt}" '
                  f'style="display:block;width:100%;height:auto;object-fit:contain"></a>'
                  f'<figcaption style="margin-top:.6rem;font-size:.9em">{caption}</figcaption></figure>')
        body = (f'<p>{lead}</p>{figure}<h2>{role}</h2><p>{scope}</p><h2>{skills}</h2><p>{training}</p>'
                f'<h2>{sources}</h2><ul>{links}</ul><p>{updated} · <time datetime="2026-12-21">2026-12-21</time></p>')
        start = template.index('<div class="original-prose"')
        end = template.index('<a class="text-link article-back"', start)
        content = revise(template[:start]) + f'<div class="original-prose" lang="{lang}">{body}</div>'
        content += f'<nav class="article-pagination"><a href="{href}"><span>{older}</span><strong>{old_title}</strong><time datetime="2026-07-25">2026-07-25</time></a></nav>'
        content += revise(template[end:])
        content = content.replace('</head>', f'<meta property="og:image" content="{photo}">'
                                  f'<meta property="og:image:alt" content="{alt}">'
                                  f'<meta name="twitter:image" content="{photo}">'
                                  f'<meta name="twitter:image:alt" content="{alt}"></head>')
        content = content.replace('"@type":"Article"', f'"@type":"Article","image":"{photo}"')
        article.parent.mkdir(exist_ok=True)
        article.write_text(content.replace('"datePublished":"2026-12-18"', '"datePublished":"2026-12-18","dateModified":"2026-12-21"'))
        previous.write_text(re.sub(
            r'(<nav class="article-pagination"[^>]*>)', rf'\1<a href="{target}"><span>{newer}</span><strong>{title}</strong><time datetime="{DATE}">{DATE}</time></a>', template))
        text = " ".join(copy[:6])
        for kind in ("site", "source"):
            path = root / "assets" / f"{kind}-search-{lang}.json"
            data = json.loads(path.read_text())
            if kind == "site":
                entry = dict(route="archive/" + STORY, url=target, title=title, description=lead, body=text,
                             category="news", date=DATE, aliases="Uz-Nukem Engineering UZATOM Uzatom ウズアトム", prtimes=False)
                data.insert(next(i for i, row in enumerate(data) if row["route"] == "archive/" + PREVIOUS), entry)
            else:
                data[STORY] = dict(title=title, body=text, text=DATE + " " + text)
            path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    sitemap.write_text(xml)
    (root / "index.html").write_bytes((root / "ja/index.html").read_bytes())


if __name__ == "__main__":
    publish_news(Path(sys.argv[1]))
