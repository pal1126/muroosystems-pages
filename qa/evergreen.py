"""Keep capability pages independent of individual news releases."""
from pathlib import Path
from html import unescape, escape
from urllib.parse import quote
import sys,json,re

def executive_management(s, lang):
    def t(j,e): return j if lang == 'ja' else e
    label=t('顧問','Advisors')
    advisors=[
        (t('海外事業開発アドバイザー','Advisor for International Business Development'),
         t('勝亦 孝彦','Takahiko Katsumata'),
         t('元 駐トルコ日本国特命全権大使','Former Ambassador of Japan to Türkiye')),
        (t('原子力事業アドバイザー','Advisor for Nuclear Energy'),
         t('堀 雅人','Masato Hori'),
         t('元 国際原子力機関（IAEA）上級技術専門官','Former Senior Technical Officer, International Atomic Energy Agency (IAEA)')),
    ]
    cards=''.join(f'<div><dt>{role}</dt><dd>{name} <span class="corporate-secondary">{bio}</span></dd></div>' for role,name,bio in advisors)
    block=f'<aside id="advisors" class="leadership-auditor" aria-labelledby="advisors-title"><h3 id="advisors-title">{label}</h3><dl class="leadership-list advisor-list">{cards}</dl></aside>'
    role = t('執行役員', 'Executive Officer')
    name = t('高田　義史', 'Yoshifumi Takata')
    # Remove the former board placement before inserting the executive advisory group.
    s = re.sub(r'<aside id="advisors".*?</aside>', '', s, flags=re.S)
    start = s.index('<section class="wrap section organization-section"')
    end = s.index('<h3 id="departments-title"', start)
    section = s[start:end]
    if name not in section:
        pos = section.rindex('</dl>')
        section = section[:pos] + f'<div><dt>{role}</dt><dd>{name}</dd></div>' + section[pos:]
    if section.count(f'<dt>{role}</dt>') != 2 or section.count(name) != 1:
        raise ValueError('Expected two executive officers')
    return s[:start] + section + block + s[end:]


def refresh(root):
    for lang in ('ja','en'):
        ja=lang=='ja'
        def t(j,e):return j if ja else e
        folder=root/lang
        idx=root/'assets'/f'site-search-{lang}.json'
        data=json.loads(idx.read_text())
        rows={r['route'].strip('./'):r for r in data if '#' not in r['url']}
        base=rows['projects']['url'].removesuffix('projects/')
        def news(term,label):
            return f'<a class="text-link" href="{base}news/?q={quote(term)}#company-news">{label}<span aria-hidden="true"> →</span></a>'
        countries={
          'uzbekistan':(
            t('ウズベキスタン','Uzbekistan'), t('オーナーズエンジニアリング','Owner’s engineering'),
            t('原子力発電所の発注者支援','Engineering support for nuclear plant owners'),
            t('Uz-Nukem Engineeringは、原子力発電所の発注者を技術面から支えるための合弁会社です。設計の確認、機器の製造・調達、建設品質の確認、試運転支援、人材育成を対象としています。',
              'Uz-Nukem Engineering brings together NUKEM and Uzatom to support the nuclear plant owner. Its intended scope covers design review, equipment procurement and manufacturing oversight, construction quality, commissioning support and local training.'),
            t('Uz-Nukem Engineeringを通じた発注者支援と、SMRの電力を活用する計算力センター構想。','Owner’s engineering through Uz-Nukem Engineering and a separate concept for an SMR-powered computing centre.'),'integration'),
          'kazakhstan':(
            t('カザフスタン','Kazakhstan'),t('放射性廃棄物管理','Radioactive waste management'),
            t('処理・中間貯蔵と記録管理の一体化','Connecting treatment, interim storage and records'),
            t('低・中レベル放射性廃棄物の処理と中間貯蔵を、記録管理と一体で検討する事業化可能性調査です。ムロオシステムズがデジタル技術とプロジェクト管理を、NUKEMが施設と工程の技術評価を担います。',
              'The feasibility study considers how treatment and interim storage of low- and intermediate-level radioactive waste can be linked to digital records. Muroosystems contributes project management and digital systems, while NUKEM assesses facilities and processes.'),
            t('廃棄物の処理から中間貯蔵まで、施設計画とデジタル記録管理を組み合わせる事業化可能性調査。','A feasibility study linking waste treatment and storage facilities with digital records.'),'nuclear'),
          'kyrgyzstan':(
            t('キルギス','Kyrgyzstan'),t('水力発電','Hydropower'),
            t('チョン・ケミン川の水力発電計画','Chong Kemin hydropower development'),
            t('計画出力22.06 MWの流れ込み式水力発電計画です。河川の流量、発電設備、系統接続の条件を整理し、発電量の予測や保全記録の共有による運転支援も検討します。',
              'The proposed 22.06 MW run-of-river plant on the Chong Kemin River links river flow studies with equipment selection and grid connection planning. The operating concept also considers generation forecasts and shared maintenance records.'),
            t('河川の流れを利用するチョン・ケミン水力発電計画と、運転・保全を支えるデジタル技術。','Run-of-river hydropower on the Chong Kemin River and digital tools for operation and maintenance.'),'energy'),
          'turkmenistan':(
            t('トルクメニスタン','Turkmenistan'),t('計算インフラ','Computing infrastructure'),
            t('分散型計算力センター構想','Distributed computing centre concept'),
            t('計算設備の段階的な導入に合わせ、必要な電力容量と送変電設備の条件を検討する構想です。電力供給の条件や個別の契約は、事業ごとに協議します。',
              'The concept matches phased deployment of computing equipment to the power capacity, transmission lines and substations it would require. Power supply terms and contracts are subject to separate agreement for each project.'),'','computing'),
          'italy':(
            t('イタリア','Italy'),t('廃止措置・廃棄物管理','Decommissioning and waste management'),
            t('JRCイスプラのセメント固化設備','Waste conditioning at JRC Ispra'),
            t('欧州委員会共同研究センター（JRC）のイスプラ拠点で、廃止措置に伴う放射性廃棄物をセメントで固化する設備の計画です。NUKEMが率いる企業連合の担当範囲は、設計、供給、据付、試験、試運転です。',
              'The new grouting station at the European Commission’s Joint Research Centre in Ispra is designed to immobilise radioactive waste from decommissioning in cement. The NUKEM-led consortium’s scope covers design, supply, installation, testing and commissioning.'),'','nuclear/cases')}
        def card(key,n):
            name,field,title,body,_,route=countries[key]
            label={'integration':t('原子力と計算インフラの連携','Nuclear power and computing'),
                   'energy':t('エネルギー開発','Energy development'),'nuclear':t('原子力エンジニアリング','Nuclear engineering'),
                   'computing':t('計算インフラ','Computing infrastructure'),'nuclear/cases':t('NUKEM 事例ライブラリ','NUKEM project library')}[route]
            extra=''
            if key=='uzbekistan':
                sub=t('SMRと計算力センターの連携構想','SMR-powered computing centre concept')
                info=t('発注者支援とは別の構想です。小型モジュール炉（SMR）から約50 MWの電力供給を想定し、計算設備の電力・冷却条件や運用上の要件を検討します。','Separate from owner’s engineering, this concept examines the electrical, cooling and operating requirements for a computing centre with a planned power supply of approximately 50 MW from a small modular reactor (SMR).')
                extra=f'<h3 id="uzbekistan-computing">{sub}</h3><p>{info}</p>'
            if key=='kyrgyzstan':
                extra=f'<p><a class="text-link" href="{base}energy/#hydro-ai">{t("運転・保全支援の構想","Digital support for plant operation and maintenance")} →</a></p>'
            query=t('イスプラ','Ispra') if key=='italy' else name
            more=news(query,t(name+'の関連ニュース', 'News about '+name))
            return (f'<article id="{key}" class="projects-country-card" data-project-number="{n:02}">'
                    f'<div class="projects-country-meta" data-project-number="{n:02}"><p class="eyebrow">{name}</p><span class="status">{field}</span></div>'
                    f'<div><h2>{title}</h2><p>{body}</p>{extra}<a class="text-link" href="{base}{route}/">{label}<span aria-hidden="true"> →</span></a>'
                    f'<div class="project-evidence projects-evidence">{more}</div></div></article>')
        changes={
          '各案件の対象範囲と開発段階を掲載しています。':'各国の事業内容とグループ各社の役割を紹介します。',
          'Each project is presented with its scope and development stage.':'Explore the scope of each project and the roles of our group companies.',
          '現地のニーズを起点に、顧客、地域パートナー、専門チームと協力。公表済みの取り組みと各案件の進捗をご紹介します。':'地域ごとの課題に合わせて、お客様や現地のパートナーと協力し、施設計画と運用の両面から事業を組み立てます。',
          'We work with customers, local partners and specialist teams to address needs on the ground. Explore our publicly announced initiatives and the current stage of each project.':'We work with customers and local partners to design projects around regional needs, from facility planning to operations.',
          'ウズベキスタンでは、Uz-Nukem Engineeringを通じて発注者を支援する予定です。':'放射性廃棄物管理や廃止措置にも対応します。',
          'In Uzbekistan, Uz-Nukem Engineering is expected to serve as the owner’s engineer.':'Our work also covers radioactive waste management and decommissioning.',
          '検討内容と現在の開発段階をご紹介します。':'研究の目的と技術的な検討課題を紹介します。',
          'Explore the concepts under consideration and their current development stages.':'Explore the purpose of each concept and the technical questions it addresses.',
          '現在はプロトタイプ検証段階で、専門家による確認を前提にしています。':'試作システムの出力は専門家が確認します。',
          'The prototype is currently being validated, with expert review required.':'The prototype requires expert review of its outputs.',
          '現在はプロトタイプ検証段階で、実務での有用性と適用条件を確認しています。':'試作システムの出力は専門家が確認します。',
          'The prototype is being validated for practical usefulness and appropriate conditions of use.':'Experts review the prototype’s outputs before use.',
          '現在の検討段階と前提条件を専用ページで示しています。':'電力供給や冷却の条件を検討します。',
          'The dedicated page explains the current stage and assumptions.':'The concept addresses power supply and cooling requirements.',
          '構想開発段階':'研究開発構想','Concept development stage':'Research concept',
          'プロトタイプ検証段階':'社内向けプロトタイプ','Prototype validation stage':'Internal prototype',
          'NUKEM@SIは、現在、プロトタイプの検証を進めています。本格稼働や商用提供を示すものではありません。':'NUKEM@SIは専門家の検討を補助する社内向けの試作システムです。商用サービスとしての提供を前提としていません。',
          'NUKEM@SI is undergoing prototype validation. This does not indicate full operational deployment or commercial availability.':'NUKEM@SI is an internal prototype for expert review, not a commercial service.',
          'JRCイスプラの固化設備計画と現地調査の進捗。':'JRCイスプラのセメント固化設備とNUKEMの役割。',
          'Scope and progress of the new grouting station at JRC Ispra.':'The purpose of the grouting station and NUKEM’s role at JRC Ispra.',
          '発注者支援と計算力センター構想の進捗。':'発注者支援の役割と計算力センター構想の概要。',
          '計算インフラ向けの電力供給に関する事前合意。':'計算設備と電力供給の計画条件。',
          'Preliminary agreement on power for computing infrastructure.':'Power supply planning for computing infrastructure.'}
        def replace(s):
            for a,b in changes.items():s=s.replace(a,b)
            return s
        # The only dated content on the homepage is generated from the News catalogue.
        catalog=(folder/'news/index.html').read_text()
        entries=re.findall(r'<article class="catalog-item"[^>]*data-date="([\d-]+)"[^>]*>.*?<h3><a href="([^"]+)">(.*?)</a></h3>',catalog,re.S)
        latest=sorted(entries,key=lambda x:x[0],reverse=True)[:3]
        if len(latest)!=3:raise ValueError('Missing news catalogue')
        for path in folder.rglob('index.html'):
            route=path.parent.relative_to(folder).as_posix().strip('.')
            s=path.read_text()
            if 'http-equiv="refresh"' in s.lower() or route in ('news','history') or route.startswith('archive/'): continue
            old=s
            s=replace(s)
            if route=='company':
                s=executive_management(s,lang)
            if not route:
                heading=t('技術をつなぎ、<br>産業を支える。','Bringing technologies together to support industry.')
                copy=t('2006年に広島で創業したムロオシステムズは、物流や商取引を支える情報システムから、社会インフラへと事業を広げてきました。私たちの出発点は、いつも現場の声です。グループ各社が国や分野を越えて知恵と技術を持ち寄り、お客様や地域の皆さまとともに、長く役立つ仕組みをつくります。',
                       'Founded in Hiroshima in 2006, Muroosystems has grown from developing software for logistics and trade to working on infrastructure that communities rely on. We start by listening to the people who use these systems every day. Our teams bring together expertise from different countries and disciplines to build lasting solutions with customers and communities.')
                s,n=re.subn(r'(<p class="hf-kicker">COMPANY &amp; GROUP</p><h2>).*?(</h2><p class="hf-company-copy">).*?</p>',
                            lambda m:m[1]+heading+m[2]+copy+'</p>',s,flags=re.S)
                if n!=1:raise ValueError('Check homepage company introduction')
                for key in ('kazakhstan','uzbekistan','kyrgyzstan'):
                    fields=countries[key]
                    s=re.sub(r'(<a href="[^"]*/projects/#'+key+r'"><div><p class="project-country">[^<]+</p>.*?<span class="project-stage">).*?</span><p>.*?</p>',lambda m:m[1]+fields[1]+'</span><p>'+fields[4]+'</p>',s,count=1,flags=re.S)
                feed=iter(latest)
                def row(_):
                    date,href,title=next(feed)
                    return f'<a class="news-row" href="{href}"><time datetime="{date}">{date}</time><span class="news-brand">{t("ニュース","News")}</span><h3>{title}</h3><span aria-hidden="true">→</span></a>'
                s,num=re.subn(r'<a class="news-row".*?</a>',row,s,flags=re.S)
                if num!=3:raise ValueError('Homepage news rows')
            if route=='projects':
                start=s.index('<article id="uzbekistan"')
                end=s.index('</section>',s.index('<article id="turkmenistan"',start))
                s=s[:start]+''.join(card(k,i) for i,k in enumerate(countries,1))+s[end:]
                if 'href="#italy"' not in s:s=s.replace('<li><a href="#research-cooperation"',f'<li><a href="#italy">{countries["italy"][0]}</a></li><li><a href="#research-cooperation"',1)
            if route in ('nuclear','nuclear/cases'):
                s=re.sub(r'<p class="project-note">.*?</p>','',s,flags=re.S)
                marker='<div class="nuclear-reference-grid">' if route=='nuclear' else '</div><form id="case-filter"'
                s=s.replace(marker,'<p class="project-note">'+news('NUKEM',t('NUKEMの関連ニュース','NUKEM news'))+'</p>'+marker,1)
            if route=='energy':
                a=s.index('<p class="energy-project-lead">')
                b=s.index('<a class="energy-inline-link"',a)
                lead=t('キルギスのチョン・ケミン川で、河川の流れを活用する水力発電計画です。','The Chong Kemin project in Kyrgyzstan is designed to generate electricity from the natural flow of the river.')
                info=t('流量と地形を踏まえ、発電設備、送電網への接続、環境への配慮、運転・保全の条件を整理します。','We assess river flow and terrain alongside equipment requirements, grid connection, environmental considerations and maintenance needs.')
                s=s[:a]+f'<p class="energy-project-lead">{lead}</p><div class="energy-project-facts"><article><span>PLANNED CAPACITY</span><strong>22.06 MW</strong><p>{t("計画出力","Planned generating capacity")}</p></article><article><span>LOCATION</span><strong>{t("キルギス","Kyrgyzstan")}</strong><p>{t("チョン・ケミン川","Chong Kemin River")}</p></article></div><div class="energy-project-status"><p>{info}</p></div>'+s[b:]
                s=re.sub(r'<a class="text-link energy-publication-link" href="[^"]+/archive/088e5827c008/".*?</a>\s*<a [^>]*href="[^"]+/archive/072444cd4332/".*?</a>',news(countries["kyrgyzstan"][0],t("キルギスの関連ニュース","Kyrgyzstan news")),s,flags=re.S)
            if route=='triso':
                s=re.sub(r'<a class="text-link" href="[^"]*/archive/prtimes-000000019/">NUKEM.*?</a>\s*<a class="text-link" href="[^"]*/archive/prtimes-000000013/">.*?</a>',news('TRISO',t('TRISOの関連ニュース','TRISO news')),s,flags=re.S)
                s=re.sub(r'<dl><dt>(?:第1次覚書の締結|覚書の締結|First MoU signed|MoU signed).*?<dt>(?:締結当事者|Signatories)</dt>',f'<dl><dt>{t("研究協力機関","Research partners")}</dt>',s,flags=re.S)
            if route=='nukem-ai':
                s=s.replace('>CURRENT / 現在<','>VALIDATION / 検証<').replace('>CURRENT<','>VALIDATION<').replace('>DEVELOPMENT STATUS<','>RESEARCH SCOPE<')
            if route=='nukocean':
                s=s.replace('CURRENT STAGE','FEASIBILITY').replace('現在は、技術面と事業面の成立性を検討する段階です。','技術面と事業面の成立性を検討するための研究構想です。').replace('The current work assesses technical and commercial feasibility.','The research focuses on technical and commercial feasibility.')
            if route in ('','projects','business','nuclear','nuclear/cases','energy','triso','nukem-ai','nukocean') or s!=old:
                if route in ('projects','business','nuclear','energy') and re.search(r'2026-12-1[68]|2028年3月|March 2028|Joint venture documents signed|Site survey complete|現地調査完了|合弁会社の設立文書に署名',s.split('<main')[1].split('</main>')[0]):
                    raise ValueError('Dated progress belongs in News: '+route)
                path.write_text(s)
                if route in rows:
                    entry=rows[route]
                    main=s.split('<main',1)[1].split('>',1)[1].split('</main>',1)[0]
                    if not route:main=main.split('id="news"')[0].rsplit('<',1)[0]
                    main=main.split('id="related-business-information"')[0].rsplit('<',1)[0]
                    if route!='nuclear/cases':entry['body']=' '.join(unescape(re.sub('<[^>]+>',' ',main)).split())
                    else:entry['body']=re.sub(r'^.*?(?=NUKEM 事例ライブラリ|NUKEM project library)','',entry['body'],count=1)
        for item in data:
            if item['route'].startswith('archive/'):continue
            for key in ('title','body','description'):
                if key in item:item[key]=replace(item[key])
        idx.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
        print(lang,'News feed:',[r[0] for r in latest])
    (root/'index.html').write_bytes((root/'ja/index.html').read_bytes())

if __name__=='__main__':
    refresh(Path(sys.argv[1]))
