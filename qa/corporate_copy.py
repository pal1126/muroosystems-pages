"""Bilingual editorial copy applied after localization and before search indexing."""
import json
from pathlib import Path

from lxml import etree, html


HOME = {
    'h1': ('現場から生まれ、\n社会を支える技術。', 'Technology shaped by the people who use it.'),
    'section[@id="business"]//div[@class="hf-heading"]/p': (
        '業務の流れと、設備が稼働する環境。\n設計の出発点は、お客様の現場です。',
        'We start with the people who use each system and the conditions in which it must operate.'),
    'article[contains(@class,"hf-pillar-digital")]/p': (
        '物流、流通、教育の現場に合わせて、業務システムの設計から導入後の保守までを担います。',
        'We design, deploy and maintain software for logistics providers, retailers and educational institutions.'),
    '(//p[@class="hf-pillar-copy"])[2]': (
        '計算設備の電源や冷却の計画から、水力発電の事業調査、原子力施設の技術評価までを手がけます。',
        'We plan power and cooling for computing facilities, study hydropower sites and assess nuclear facilities.'),
    'section[@id="company"]//h2': ('日本を拠点に、\n各国の専門家と働く。', 'Based in Japan, working across borders.'),
    'p[@class="hf-company-copy"]': (
        '2006年設立のムロオシステムズは、東京の本社で事業を企画し、案件ごとにチームを編成します。技術を担うグループ会社と各地域の事業を支えるメンバーが、計画の段階から協力します。',
        'Founded in 2006, Muroosystems plans projects and assembles teams at its Tokyo headquarters. Engineers from our group companies work with regional teams from the earliest stages of each project.'),
    'section[@id="projects"]//h2': ('地域とともに進める\n国際プロジェクト', 'International projects with local partners'),
    'p[@class="hf-section-intro"]': (
        '現地の電力需要や設備の運用条件を、お客様や地域のパートナーと調べます。各地で進めている調査や協力の状況をご紹介します。',
        'We work with customers and local partners to assess power demand and operating conditions. See how these studies and partnerships are progressing in each region.'),
    'section[@id="research"]//h2': ('将来の事業に向けた\n研究開発', 'Research and concepts under development'),
}

BUSINESS = {
    'p[@class="business-approach-copy"]': (
        'お客様の業務を支えるシステムの開発と、当社自身の事業運営。どちらにも、必要な情報を、判断する人が使える形で届ける仕組みが欠かせません。',
        'Whether we are developing software for a customer or managing a project ourselves, we start by asking who needs to make a decision and what information they need.'),
    '(//p[@class="business-os-description"])[1]': (
        '例えば倉庫管理では、拠点ごとの入出荷情報をまとめ、担当者が荷主別の在庫を確認できるようにします。',
        'In a warehouse network, for example, we bring together receipts and shipments so staff can check each client’s stock across locations.'),
    '(//p[@class="business-os-description"])[2]': (
        '社内では、過去の案件で得た知見を共有し、事業計画の検討やプロジェクトの進め方の見直しに活用します。',
        'Our teams draw on lessons from earlier projects when evaluating business plans and reviewing how they manage work.'),
    'p[@class="business-os-cycle"]': (
        'お客様との業務で得た情報は、情報管理のルールに従って取り扱います。共有できる知見を整理し、次の提案や業務改善に生かします。',
        'Our information management rules govern how we handle customer information. We identify which lessons we can share internally and use them to improve future proposals and operations.'),
}


def apply_corporate_copy(root):
    leads = json.loads(Path(__file__).with_suffix('.json').read_text())
    for route, pair in leads.items():
        for lang, index in [('ja', 0), ('en', 1)]:
            paths = [root / lang / route.strip('/') / 'index.html']
            if route == '/' and lang == 'ja':
                paths.append(root / 'index.html')
            for path in paths:
                tree = html.parse(str(path))
                lead = pair[index]
                for meta in tree.xpath('//meta[@name="description" or @name="twitter:description" or @property="og:description"]'):
                    meta.set('content', lead)
                for script in tree.xpath('//script[@type="application/ld+json"]'):
                    data = json.loads(script.text)
                    for item in data.get('@graph', []):
                        if item.get('@type') == 'WebPage':
                            item['description'] = lead
                    script.text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
                blocks = {}
                # The camera introduction reproduces the approved source verbatim.
                if route != 'products/cloud-security-camera':
                    blocks['p[@class="intro" or @class="hf-intro" or @class="nk-hero-intro"]'] = pair
                blocks.update({'/': HOME, 'business': BUSINESS}.get(route, {}))
                for selector, translations in blocks.items():
                    query = selector if selector.startswith('(') else '//main//' + selector
                    matches = tree.xpath(query)
                    if len(matches) != 1:
                        raise ValueError(f'{path}: {query} matched {len(matches)} nodes')
                    node = matches[0]
                    for child in list(node):
                        node.remove(child)
                    first, _, second = translations[index].partition('\n')
                    node.text = first
                    if second:
                        etree.SubElement(node, 'br').tail = second
                path.write_bytes(html.tostring(tree, encoding='utf-8', method='html', doctype='<!doctype html>'))


def publish(root):
    apply_corporate_copy(root)
    leads = json.loads(Path(__file__).with_suffix('.json').read_text())
    for i, language in enumerate(('ja','en')):
        index = root / 'assets' / f'site-search-{language}.json'
        rows = json.loads(index.read_text())
        updated = set()
        for row in rows:
            route = row['route'].strip('./') or '/'
            if route not in leads:
                continue
            updated.add(route)
            row['description'] = leads[route][i]
            tree = html.parse(str(root / language / route.strip('/') / 'index.html'))
            main, = tree.xpath('//main')
            for block in main.xpath('.//*[@id="related-business-information"] | .//section[@id="news"]'):
                block.drop_tree()
            if route != 'nuclear/cases':
                row['body'] = ' '.join(' '.join(main.itertext()).split())
            else:
                row['body'] = row['description'] + ' ' + row['body']
        if updated != leads.keys():
            raise ValueError(leads.keys() - updated)
        index.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))


if __name__ == '__main__':
    import sys
    publish(Path(sys.argv[1]))
