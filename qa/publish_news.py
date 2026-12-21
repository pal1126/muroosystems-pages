"""Publish December project news in the bilingual static release."""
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



def align_navigation(root):
    for lang, name in (("ja", "イタリア"), ("en", "Italy")):
        for path in (root / lang).rglob("*.html"):
            old = path.read_text()
            s = old.replace("NTES", "NUKEM")
            if "projects/#italy" not in s or 'projects/#italy" class="ia-link"' not in s:
                def extend(m):
                    extra = m[0].replace("#turkmenistan", "#italy").replace("トルクメニスタン", name).replace("Turkmenistan", name)
                    return m[0] + extra
                s = re.sub(r'<li class="ia-node"><a href="[^"]*/projects/#turkmenistan" class="ia-link">[^<]+</a></li>', extend, s)
                s = re.sub(r'<a href="[^"]*/projects/#turkmenistan">[^<]+</a>', extend, s)
            if old != s:
                path.write_text(s)
    for path in (root / "assets").glob("*search*.json"):
        old = path.read_text()
        if "NTES" in old:
            path.write_text(old.replace("NTES", "NUKEM"))

def publish_news(root):
    align_navigation(root)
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
        ja = lang == "ja"
        it_title = ("イタリア・JRCイスプラの放射性廃棄物固化設備計画、第2のマイルストーンを達成" if ja else
                    "NUKEM reaches second milestone on new grouting station at JRC Ispra")
        it_lead = ("NUKEMが率いる企業連合は、欧州委員会共同研究センター（JRC）のイスプラ拠点で、新たな放射性廃棄物固化設備の建設に向けた初期計画書の提出と現地調査を終えました。" if ja else
                   "The NUKEM-led consortium has submitted the initial plans and completed a site survey for a new radioactive waste conditioning facility at the European Commission’s Joint Research Centre in Ispra, Italy.")
        it_scope = ("JRCは2025年12月に同企業連合に発注しました。NUKEMとイタリアのACTA Srlが、指定下請企業のFucina Italia Srlとともに、66カ月にわたり設計、機器の供給、据付、試験、試運転を担当します。" if ja else
                    "JRC awarded the contract in December 2025. NUKEM and its consortium partner ACTA Srl, supported by nominated subcontractor Fucina Italia Srl, will design, supply, install, test and commission the station over 66 months.")
        it_progress = ("2026年1月のキックオフ会議を経て、既存建屋の3Dレーザースキャンを含む現地調査を実施しました。NUKEMは12月16日、同月中旬に第2のマイルストーンに到達したと発表しました。" if ja else
                       "After the January 2026 kick-off meeting, the team surveyed the existing building using 3D laser scanning. On 16 December, NUKEM announced that the project had reached its second milestone in mid-December.")
        it_target = href.replace(PREVIOUS, "jrc-ispra")
        it_url = old_url.replace(PREVIOUS, "jrc-ispra")
        xml = xml.replace("</urlset>", f"<url><loc>{it_url}</loc></url></urlset>")
        def italy(value):
            return value.replace(PREVIOUS, "jrc-ispra").replace("2026-07-25", "2026-12-16").replace(old_title, it_title)
        def revise(value):
            return value.replace(PREVIOUS, STORY).replace("2026-07-25", DATE).replace(old_title, title)
        home.write_text(html.replace(first, revise(first) + italy(first) + first, 1).replace(rows[-2], "", 1).replace(rows[-1], "", 1))
        page = root / lang / "news/index.html"
        html = page.read_text()
        card = re.search(r'<article class="catalog-item".*?</article>', html, re.S).group()
        new_card = re.sub(r'</strong><span>.*?</span>', f'</strong><span> {lead}</span>', revise(card), flags=re.S)
        assert title in new_card and lead in new_card
        it_card = re.sub(r'</strong><span>.*?</span>', f'</strong><span> {it_lead}</span>', italy(card), flags=re.S)
        html = html.replace(card, new_card + it_card + card, 1)
        page.write_text(re.sub(r'\b90(?= items| 件|件|</p>)', '92', html))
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
        old_link = f'<a href="{href}"><span>{older}</span><strong>{old_title}</strong><time datetime="2026-07-25">2026-07-25</time></a>'
        new_link = f'<a href="{target}"><span>{newer}</span><strong>{title}</strong><time datetime="{DATE}">{DATE}</time></a>'
        content += f'<nav class="article-pagination">{italy(old_link)}</nav>'
        source = "https://www.nukemtechnologies.de/en/news/nukem-launches-major-project-to-build-the-new-grouting-station-at-jrc-ispra"
        project = it_target.replace("archive/jrc-ispra/", "projects/#italy")
        label = "イタリアのプロジェクト" if ja else "Project in Italy"
        it_body = (f'<div class="original-prose" lang="{lang}"><p>{it_lead}</p><p>{it_scope}</p><p>{it_progress}</p>'
                   f'<p><a href="{source}">NUKEM Technologies · 2026-12-16</a></p><p><a href="{project}">{label}</a></p></div>'
                   f'<nav class="article-pagination">{new_link}{old_link}</nav>')
        it_file = previous.parent.parent / "jrc-ispra/index.html"
        it_file.parent.mkdir(exist_ok=True)
        it_file.write_text(italy(template[:start]) + it_body + italy(template[end:]))
        link = f'<a class="text-link" href="{it_target}">{it_title}</a>'
        country = "イタリア" if ja else "Italy"
        stage = "現地調査完了" if ja else "Site survey complete"
        name = "JRCイスプラの放射性廃棄物固化設備" if ja else "New grouting station at JRC Ispra"
        block = (f'<article id="italy" class="projects-country-card" data-project-number="05">'
                 f'<div class="projects-country-meta" data-project-number="05"><p class="eyebrow">{country}</p>'
                 f'<span class="status">{stage}</span></div><div><h2>{name}</h2><p>{it_lead}</p>'
                 f'<div class="project-evidence projects-evidence">{link}</div></div></article>')
        for route, marker in [("projects", 'id="turkmenistan"'), ("nuclear", '<div class="nuclear-reference-grid">'), ("nuclear/cases", '</div><form id="case-filter"')]:
            file = root / lang / route / "index.html"
            value = file.read_text()
            pos = value.index(marker)
            if route == "projects":
                pos = value.index("</article>", pos) + len("</article>")
                value = value[:pos] + block + value[pos:]
                value = value.replace('<li><a href="#research-cooperation"', f'<li><a href="#italy">{country}</a></li><li><a href="#research-cooperation"', 1)
            else:
                value = value[:pos] + f'<p>2026-12-16 · {link}</p>' + value[pos:]
            file.write_text(value)
        content += revise(template[end:])
        content = content.replace('</head>', f'<meta property="og:image" content="{photo}">'
                                  f'<meta property="og:image:alt" content="{alt}">'
                                  f'<meta name="twitter:image" content="{photo}">'
                                  f'<meta name="twitter:image:alt" content="{alt}"></head>')
        content = content.replace('"@type":"Article"', f'"@type":"Article","image":"{photo}"')
        article.parent.mkdir(exist_ok=True)
        article.write_text(content.replace('"datePublished":"2026-12-18"', '"datePublished":"2026-12-18","dateModified":"2026-12-21"'))
        previous.write_text(re.sub(
            r'(<nav class="article-pagination"[^>]*>)', r'\1' + italy(old_link).replace(older, newer), template))
        text = " ".join(copy[:6])
        for kind in ("site", "source"):
            path = root / "assets" / f"{kind}-search-{lang}.json"
            data = json.loads(path.read_text())
            if kind == "site":
                entry = dict(route="archive/" + STORY, url=target, title=title, description=lead, body=text,
                             category="news", date=DATE, aliases="Uz-Nukem Engineering UZATOM Uzatom ウズアトム", prtimes=False)
                it_entry = dict(entry, route="archive/jrc-ispra", url=it_target, title=it_title, description=it_lead,
                                body=" ".join([it_title,it_lead,it_scope,it_progress]), aliases="Italy Italia JRC Ispra イタリア イスプラ", date="2026-12-16")
                for row in data:
                    if row["route"].strip("./") in ("news", "nuclear/cases") and "#" not in row["url"]:
                        row["body"] = it_title + " " + row["body"]
                data.insert(next(i for i, row in enumerate(data) if row["route"] == "archive/" + PREVIOUS), it_entry)
                data.insert(next(i for i, row in enumerate(data) if row["route"] == "archive/" + PREVIOUS) - 1, entry)
            else:
                data["jrc-ispra"] = dict(title=it_title, body=it_entry["body"], text="2026-12-16 " + it_entry["body"])
                data[STORY] = dict(title=title, body=text, text=DATE + " " + text)
            path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    sitemap.write_text(xml)
    (root / "index.html").write_bytes((root / "ja/index.html").read_bytes())


if __name__ == "__main__":
    publish_news(Path(sys.argv[1]))
