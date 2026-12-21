"""Editorial cross-links and responsive reading styles for both releases."""
import json, re, shutil, sys
from pathlib import Path
from html import escape

CSS = """
@media screen {
  html{scroll-padding-top:5.5rem}
  main :is(h1,h2,h3,figcaption,.article-pagination strong){overflow-wrap:anywhere}
  main :is(h1,h2,h3){text-wrap:balance}
  :lang(ja) main :is(h1,h2,h3,p,li){line-break:strict}
  main :is(.original-prose,.related-information-card,.article-pagination a,.projects-country-card>div){min-width:0}
  main .original-prose :is(p,li){line-height:1.9;overflow-wrap:anywhere;text-wrap:pretty}
  html[lang=en] main .original-prose :is(p,li){line-height:1.74}
  main .original-prose a:not(.text-link){text-decoration:underline;text-underline-offset:.22em}
  main .original-prose figure.editorial{margin:1.7rem auto 2rem;max-width:100%;background:none}
  main figure.editorial img{display:block;width:100%;height:auto;max-width:100%;object-fit:contain}
  main figure.editorial figcaption{font-size:.875rem;line-height:1.65;color:#435768;margin-top:.65rem}
  main figure.editorial small{display:block;font-size:.8rem;margin-top:.25rem}
  main .related-information-card{position:relative;overflow-wrap:anywhere}
  main .related-information-card h3 a::after{content:"";position:absolute;inset:0}
  main .related-information-card:focus-within{outline:2px solid #12609a;outline-offset:3px}
  main .project-note{border-inline-start:3px solid #247197;padding:.75rem 1rem;margin:1.2rem 0;background:#f2f7fa;color:#193d53;line-height:1.65}
  main .project-note time{display:block;font-size:.83rem;font-variant-numeric:tabular-nums}
  main .project-note a.text-link{display:inline;overflow-wrap:anywhere}
  main :is(a,button,select,input):focus-visible,footer a:focus-visible,header a:focus-visible{outline:3px solid #1279b2;outline-offset:4px;box-shadow:0 0 0 4px white}
  @media(max-width:640px){
    main .article-pagination,main .related-information-links{grid-template-columns:minmax(0,1fr)!important}
    main .article-pagination a{padding-block:1rem;white-space:normal}
    main .original-prose :is(p,li){font-size:1rem}
    main .original-prose figure.editorial{margin-block:1.25rem}
    main .projects-country-card h2,main .related-information-card h3{word-break:normal;overflow-wrap:anywhere}
    main .original-prose table{display:block;max-width:100%;overflow-x:auto}
  }
  @media(prefers-reduced-motion:reduce){
    html{scroll-behavior:auto!important}
    *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
  }
}
@media print{figure.editorial{break-inside:avoid}figure.editorial img{max-width:100%;height:auto}}
"""

def topics(route):
    key = route.split("/")[-1]
    if route.startswith("archive/"):
        if key == "jrc-ispra": return "projects/#italy nuclear nuclear/cases"
        if key == "uz-nukem-engineering": return "projects/#uzbekistan nuclear integration"
        if key in ("65ebc4c467ee","prtimes-000000017"): return "projects/#kazakhstan nuclear fremes"
        if key in ("072444cd4332","088e5827c008","2ff3646bf912","06d12f95dfad"): return "projects/#kyrgyzstan energy history"
        if key in ("9158002c7375","bc4fe22a4d29"): return "projects/#turkmenistan computing energy"
        if key in ("db548202c61a","official-707d17e5a5b3"): return "contact company news"
        if key in ("official-01a5583839a7","1c1655791439","official-0444d9d41b96","official-6db49767243f","c88841ae8ad9","prtimes-000000004"): return "company/#nukem-technologies history nuclear"
        if key == "prtimes-000000013": return "triso nuclear nuclear/cases"
        if key == "prtimes-000000006": return "computing integration projects"
        if key.startswith(("official-","prtimes-")) or key in ("7d6d19a84ed9","ae4d88abbf9d"): return "nuclear nuclear/cases projects"
        if key in ("54d5f0c34113","5def172e4c02"): return "products/mps policies/merchant contact"
        if key in ("b1b911dcd3a2","2b979b3b0a98"): return "products/customer-flow business/digital-solutions contact"
        if key in ("c8b98ef03a48","471f2ada8147"): return "products/trade-dx business/digital-solutions contact"
        if key in ("5e5a6412a842","f40c101075a3","f5425e08ef85","931cde5891cc","c5a5e8497ba9"): return "products/catchbox business/digital-solutions contact"
        if key in ("0b08e36cfb17","6637dbec15a9","7ff10f56fd08","f0ce16096ff6"): return "business/digital-solutions products/sl-wms contact"
        if key in ("0029bb110c6e","17ebd7dc58d2","ba7d40ecbc1b","7ce060a05baa","95bfb4e5f77f","c237da22e74d","a32a3457188b"): return "history company news"
        return "history business news"
    if route.startswith("products/"):
        return "business/digital-solutions business contact" if key not in ("trade-dx","mps") else "business company contact"
    if route.startswith("policies/"): return "news company contact"
    if route.startswith("energy/"): return "energy projects contact"
    return {"nuclear":"nuclear/cases projects contact","nuclear/cases":"nuclear projects contact",
            "nukocean":"integration computing nuclear","integration":"computing nuclear nukocean",
            "triso":"nuclear nuclear/cases contact","nukem-ai":"nuclear nuclear/cases careers",
            "computing":"integration projects contact","energy":"projects computing contact",
            "careers/nukem":"careers nuclear contact","company/foundation":"company company/governance history",
            "business/digital-solutions":"business products/trade-dx contact"}.get(route,"")


def distinguish_news(root):
    # Preserve the original event dates, disambiguate two English archive headlines.
    key = "66f82ece8d40"
    old = "Hiroshima Economic Report features Visual Desk 2"
    new = "Hiroshima Economic Report covers off-site Visual Desk 2 demonstrations"
    for path in (root/"en").rglob("index.html"):
        s = path.read_text()
        if old not in s or key not in s:
            continue
        if path.parent.name == key:
            s = s.replace(old,new)
        else:
            s = re.sub(r'(<a [^>]*href="[^"]*/archive/66f82ece8d40/"[^>]*>(?:(?!</a>).)*?)'+re.escape(old),lambda m:m[1]+new,s,flags=re.S)
        path.write_text(s)
    for name in ("site","source"):
        p=root/"assets"/(name+"-search-en.json")
        data=json.loads(p.read_text())
        record=next(r for r in data if r['route']=="archive/"+key) if name=="site" else data[key]
        for k,v in record.items():
            if isinstance(v,str):record[k]=v.replace(old,new)
        p.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")))


def verify_pages(root):
    pairs={}
    for lang in ["ja","en"]:
        titles=set()
        for path in (root/lang).rglob("index.html"):
            s=path.read_text()
            if 'http-equiv="refresh"' in s.lower():
                continue
            route=path.parent.relative_to(root/lang).as_posix()
            title=re.search(r'<title>(.*?)</title>',s,re.S)[1]
            if title in titles or len(re.findall(r'<h1\b',s))!=1:
                raise ValueError(f"Review title or main heading: {path}")
            titles.add(title)
            if 'reading-v2.css' not in s or 'lang="'+lang+'"' not in s:
                raise ValueError(str(path))
            cards=re.findall(r'class="related-information-card"><h3><a href="([^"]+)"',s)
            targets=[href.split("/"+lang+"/")[-1] for href in cards]
            if len(set(targets))!=len(targets) or route+"/" in targets:
                raise ValueError(f"Duplicate or self-referencing card: {path}")
            if lang=="ja":
                pairs[route]=targets
            elif pairs[route]!=targets:
                print("Review language-specific cards",route,pairs[route],targets)
            for graph in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
                json.loads(graph)
        print(lang,len(titles),"unique document titles")

def polish(root):
    distinguish_news(root)
    for name in ("ispra-campus.webp","ispra-equipment.webp"):
        dest = root / "assets" / name
        if not dest.exists():
            shutil.copyfile(Path(__file__).resolve().parents[1] / "assets" / name, dest)
    (root / "assets/reading-v2.css").write_text(CSS)
    for lang in ("ja","en"):
        ja = lang == "ja"
        def local(a,b): return a if ja else b
        folder = root / lang
        data = json.loads((root / f"assets/site-search-{lang}.json").read_text())
        pages = {row["route"].strip("./"):row for row in data if "#" not in row["url"]}
        prefix = pages["projects"]["url"].removesuffix("projects/")
        assets = prefix.removesuffix(lang+"/") + "assets/"
        paths = {p.parent.relative_to(folder).as_posix():p for p in folder.rglob("index.html") if 'http-equiv="refresh"' not in p.read_text().lower()}
        titles = {}
        for key,p in paths.items():
            val = p.read_text()
            titles[key] = re.sub(r'<[^>]+>', '', re.search(r'<h1\b[^>]*>(.*?)</h1>',val,re.S)[1])
        titles["computing"] = local("計算インフラ","Computing infrastructure")
        labels = {
          "italy":local("イタリアのプロジェクト","Project in Italy"),
          "uzbekistan":local("ウズベキスタンのプロジェクト","Projects in Uzbekistan"),
          "kazakhstan":local("カザフスタンのプロジェクト","Project in Kazakhstan"),
          "kyrgyzstan":local("キルギスの水力発電","Hydropower in Kyrgyzstan"),
          "turkmenistan":local("トルクメニスタンのプロジェクト","Project in Turkmenistan"),
          "nukem-technologies":"NUKEM Technologies"}
        summaries = {
          "italy":local("JRCイスプラの固化設備計画と現地調査の進捗。","Scope and progress of the new grouting station at JRC Ispra."),
          "uzbekistan":local("発注者支援と計算力センター構想の進捗。","Owner’s engineering and the separate computing centre study."),
          "kazakhstan":local("放射性廃棄物管理の事業化可能性調査。","Feasibility study for radioactive waste management."),
          "kyrgyzstan":local("チョン・ケミン水力発電計画の概要。","The Chong Kemin hydropower development."),
          "turkmenistan":local("計算インフラ向けの電力供給に関する事前合意。","Preliminary agreement on power for computing infrastructure."),
          "nukem-technologies":local("ドイツのグループ会社とその役割。","Our German engineering company and its role."),
          "nuclear":local("発注者支援から廃棄物管理、廃止措置まで。","Owner’s engineering, waste management and decommissioning."),
          "news":local("グループの発表と技術資料を探す。","Browse announcements and technical resources."),
          "contact":local("ご相談窓口と電話受付時間をご案内します。","Find the right contact and telephone hours."),
          "company":local("会社概要、役員、グループ各社の役割。","Company profile, management and group structure."),
          "history":local("設立から現在までの主な出来事。","Key events since the company was founded."),
          "business":local("デジタル、インフラ・エネルギーの事業一覧。","Explore digital services, infrastructure and energy."),
          "business/digital-solutions":local("業務分野から製品やサービスを探す。","Find products and services by business need.")}
        count = 0
        for route,path in paths.items():
            s=path.read_text()
            if 'reading-v2.css' in s: continue
            s=s.replace('</head>',f'<link rel="stylesheet" href="{assets}reading-v2.css"></head>',1)
            if route == "archive/jrc-ispra":
                campus = assets+"ispra-campus.webp"
                model = assets+"ispra-equipment.webp"
                url = re.search(r'<link rel="canonical" href="([^"]+)"',s)[1].split('/'+lang+'/')[0]+'/assets/ispra-campus.webp'
                alt=local("JRCイスプラの研究施設と、その奥に広がるマッジョーレ湖","Research buildings at JRC Ispra with Lake Maggiore in the background")
                diagram=local("タンクや配管、作業用足場を示す固化設備の3Dイメージ","Rendering of the grouting equipment showing tanks, pipework and access platforms")
                cap=local("欧州委員会共同研究センター（JRC）イスプラ拠点（イタリア）","European Commission Joint Research Centre, Ispra, Italy")
                mod=local("新設するセメント固化設備のイメージ図","Illustration of the proposed cementation equipment")
                note=local("WebP形式に変換","Converted to WebP")
                ec="https://joint-research-centre.ec.europa.eu/about-us/jrc-sites-across-europe/jrc-ispra-italy_en"
                nk="https://www.nukemtechnologies.de/en/news/nukem-launches-major-project-to-build-the-new-grouting-station-at-jrc-ispra"
                photo=(f'<figure class="editorial"><a href="{campus}"><img src="{campus}" width="991" height="556" fetchpriority="high" alt="{alt}"></a>'
                       f'<figcaption>{cap}<small><a href="{ec}">© European Union · JRC</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · {note}</small></figcaption></figure>')
                drawing=(f'<figure class="editorial"><a href="{model}"><img src="{model}" width="800" height="500" loading="lazy" alt="{diagram}"></a>'
                         f'<figcaption>{mod}<small><a href="{nk}">NUKEM Technologies · 2026-12-16</a></small></figcaption></figure>')
                purpose=local("廃止措置に伴う放射性廃棄物の管理","Waste management during decommissioning")
                detail=local("新設備は、イスプラ拠点の放射線管理区域内にある既存建屋に設置する計画です。放射性廃棄物をセメントで固化し、最終処分まで適切な容器で安全に中間貯蔵できるようにします。","The station is planned for existing buildings in the site's radiologically controlled area. It will immobilise radioactive waste in cement so that it can be stored safely in suitable containers pending final disposal.")
                timeline=local("契約から現地調査まで","From contract award to site survey")
                pos=s.index('</p>',s.index('<div class="original-prose"'))+4
                s=s[:pos]+photo+f'<h2>{purpose}</h2><p>{detail}</p>'+drawing+f'<h2>{timeline}</h2>'+s[pos:]
                s=s.replace(f'<p><a href="{nk}">NUKEM Technologies · 2026-12-16</a></p>',"")
                s=s.replace('"@type":"Article"',f'"@type":"Article","image":"{url}","dateModified":"2026-12-21"')
                s=re.sub(r'<meta (?:name|property)="(?:og|twitter):image(?::alt)?"[^>]*>',"",s)
                meta=''.join(f'<meta {attr}="{key}:image" content="{url}"><meta {attr}="{key}:image:alt" content="{alt}">' for attr,key in [('property','og'),('name','twitter')])
                s=s.replace('</head>',meta+'</head>')
            if route in ('archive/jrc-ispra','archive/uz-nukem-engineering'):
                s=s.replace('name="twitter:card" content="summary"','name="twitter:card" content="summary_large_image"')
            if route in ('nuclear','nuclear/cases'):
                s=s.replace('<p>2026-12-16 · <a class="text-link"', '<p class="project-note"><time datetime="2026-12-16">2026-12-16</time><a class="text-link"')
            if topics(route) and 'class="related-information-card"' in s:
                cards=[]
                for item in topics(route).split():
                    key,_,frag=item.partition('/#')
                    title=labels[frag] if frag else titles[key]
                    desc=summaries.get(frag or key) or pages.get(key,{}).get("description","")
                    if not desc: raise ValueError(item)
                    href=prefix+key+'/'+('#'+frag if frag else '')
                    cards.append(f'<article class="related-information-card"><h3><a href="{href}">{title}</a></h3><p>{escape(desc)}</p></article>')
                old=re.findall(r'<article class="related-information-card">.*?</article>',s,re.S)
                if len(old)==3:
                    s=s.replace(s[s.index(old[0]):s.index(old[-1])+len(old[-1])],''.join(cards),1)
                    count+=1
            path.write_text(s)
        print(lang,len(paths),"pages,",count,"contextual link groups")
    verify_pages(root)
    (root/"index.html").write_bytes((root/"ja/index.html").read_bytes())

if __name__ == "__main__":
    polish(Path(sys.argv[1]))
