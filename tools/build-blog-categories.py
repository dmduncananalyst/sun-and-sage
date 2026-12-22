"""Build static, crawlable Blog categories from the approved localized archives."""
from collections import Counter
from datetime import datetime
from html import escape, unescape
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '_blog-source'
ORIGIN = 'https://dommydom.com/'
PER_PAGE = 12
MOBILE_PER_PAGE = 4
CATEGORIES = (
    'buying-a-home', 'selling-a-home', 'real-estate-market', 'real-estate-investing',
    'property-management', 'mortgage-financing', 'interior-design', 'homeownership',
    'sfv-la-living', 'sfv-la-events-activities',
    'sfv-la-schools-childcare', 'commercial-real-estate',
)
CARD = re.compile(r'<article\b[^>]*class="[^"]*\bloanHubItem\b[^"]*"[^>]*>.*?</article>', re.S)
TOPIC = re.compile(r'<div class="topic"[^>]*>(.*?)</div>', re.S)
ALTERNATES = re.compile(r'(?:<link rel="alternate" hreflang="[^"]+" href="[^"]+"\s*/?>)+')
LOCALE = re.compile(r'(<script id="dommydom-locale"[^>]*>)(.*?)(</script>)', re.S)

SHORT_TOPICS = {
    'es': {8: 'Vida en el Valle y Los Ángeles', 9: 'Eventos en el Valle y Los Ángeles'},
    'tl': {8: 'Buhay sa Valley at Los Angeles', 9: 'Mga Aktibidad sa Valley at LA'},
    'te': {9: 'వ్యాలీ మరియు లాస్ ఏంజిల్స్ కార్యక్రమాలు'},
    'ar': {9: 'أنشطة وادي سان فرناندو ولوس أنجلوس'},
    'ru': {8: 'Жизнь в долине и Лос Анджелесе', 9: 'События в долине и Лос Анджелесе'},
    'hy': {8: 'Կյանքը հովտում և Լոս Անջելեսում', 9: 'Միջոցառումներ հովտում և Լոս Անջելեսում'},
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, result):
    content = result.encode('utf-8')
    if not path.exists() or path.read_bytes() != content:
        path.write_bytes(content)


def route(lang, page):
    return page if lang == 'en' else f'{lang}/{page}'


def filename(category, page=1):
    suffix = '' if page == 1 else f'-{page}'
    return f'blog-category-{category}{suffix}.html'


def card_destination(card):
    return unescape(re.findall(r'href="([^"]+)"', card)[-1])


def article_key(card):
    return Path(urlsplit(card_destination(card)).path).name


def metadata(lang, index, page, labels):
    category = labels[0][index]
    topic = SHORT_TOPICS.get(lang, {}).get(index, category)
    page_name = numbered(labels[6], page)
    suffix = f' · {page_name}' if page > 1 else ''
    words = ['DommyDom', *labels[7:10]]
    title_options = (
        f'{topic} | {" · ".join(parts)}{suffix}'
        for size in range(1, 5) for parts in combinations(words, size)
    )
    candidates = [value for value in [topic + suffix, *title_options] if 50 <= len(value) <= 60]
    if not candidates:
        # The longer localized names already identify region and subject.
        topic = topic.replace('San Fernando Valley', 'SFV')
        candidates = [
            f'{topic} | {" · ".join(parts)}{suffix}'
            for size in range(1, 5) for parts in combinations(words, size)
            if 50 <= len(f'{topic} | {" · ".join(parts)}{suffix}') <= 60
        ]
    if not candidates:
        raise ValueError(f'{lang} title length: {topic} {page}')
    intro = labels[10].format(topic=topic if lang != 'en' else topic.lower())
    if page > 1:
        intro = f'{page_name}. {intro}'
    opportunities = [
        ' '.join((intro, *parts)).strip()
        for size in range(4) for parts in combinations(labels[11:], size)
    ]
    choices = [value for value in opportunities if 140 <= len(value) <= 160]
    if not choices:
        raise ValueError(f'{lang} description length: {topic} {page}: {[len(x) for x in opportunities]}')
    if lang == 'en' and page == 1:
        descriptions = {
            'sfv-la-schools-childcare': 'Find school enrollment dates, childcare information, and guidance on educational options for families in the San Fernando Valley and Los Angeles.',
            'commercial-real-estate': 'Read about commercial properties in the San Fernando Valley and Los Angeles, including retail vacancies, new legislation, and grocery store redevelopment.',
        }
        if CATEGORIES[index] in descriptions:
            return candidates[0], descriptions[CATEGORIES[index]]
    return candidates[0], choices[0]


def numbered(label, page):
    return label.format(n=page) if '{n}' in label else f'{label} {page}'


def replace_meta(html, names, value):
    def update(match):
        tag = match.group()
        if any(re.search(r'\b(?:name|property)="' + re.escape(name) + '"', tag) for name in names):
            return re.sub(r'\bcontent="[^"]*"', lambda _: f'content="{escape(value)}"', tag)
        return tag
    return re.sub(r'<meta\b[^>]*>', update, html)


def category_head(html, lang, pagefile, title, description, alternates, paths):
    canonical = ORIGIN + route(lang, pagefile)
    html = re.sub(r'<title>.*?</title>', lambda _: f'<title>{escape(title)}</title>', html, count=1, flags=re.S)
    html = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + canonical, html, count=1)
    html = replace_meta(html, ('description', 'og:description', 'twitter:description'), description)
    html = replace_meta(html, ('og:title', 'twitter:title'), title)
    html = replace_meta(html, ('og:url',), canonical)
    tags = ''.join(
        f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{target}">'
        for code, target in alternates.items()
    )
    if 'en' in alternates:
        tags += f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{alternates["en"]}">'
    html, found = ALTERNATES.subn(lambda _: tags, html, count=1)
    if found != 1:
        raise ValueError(f'Missing hreflang block in {lang}')
    def page_schema(match):
        data = json.loads(match[2])
        if data.get('@type') != 'WebPage':
            return match[0]
        data.update(name=title, description=description, url=canonical)
        return match[1] + json.dumps(data, ensure_ascii=False) + match[3]

    html = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',
                  page_schema, html, flags=re.S)

    def locale(match):
        cfg = json.loads(match[2])
        cfg.update(path=pagefile, alternatePaths=paths)
        return match[1] + json.dumps(cfg, ensure_ascii=False) + match[3]
    return LOCALE.sub(locale, html, count=1)


def mobile_route(lang, category, page):
    desktop_index, offset = divmod((page - 1) * MOBILE_PER_PAGE, PER_PAGE)
    url = route(lang, filename(category, desktop_index + 1))
    return f'{url}?blog-page={page}' if offset else url


def category_pager(lang, category, current, total, labels, mobile=False):
    def page_url(page):
        if mobile:
            return mobile_route(lang, category, page)
        return route(lang, filename(category, page))
    if total <= 1:
        return ''
    links = []
    if current > 1:
        previous = page_url(current - 1)
        links.append(f'<a rel="prev" href="{previous}">{escape(labels[3])}</a>')
    for page in range(1, total + 1):
        if page == current:
            links.append(f'<span aria-current="page">{page}</span>')
        else:
            url = page_url(page)
            label = escape(numbered(labels[6], page))
            links.append(f'<a href="{url}" aria-label="{label}">{page}</a>')
    if current < total:
        following = page_url(current + 1)
        links.append(f'<a rel="next" href="{following}">{escape(labels[4])}</a>')
    return f'<nav class="blog-category-pagination" aria-label="{escape(labels[5])}">{"".join(links)}</nav>'


def mobile_pagers(lang, category, page, card_count, total_cards, labels):
    first = (page - 1) * PER_PAGE // MOBILE_PER_PAGE + 1
    last = first + (card_count - 1) // MOBILE_PER_PAGE
    total = (total_cards + MOBILE_PER_PAGE - 1) // MOBILE_PER_PAGE
    templates = []
    for current in range(first, last + 1):
        pager = category_pager(lang, category, current, total, labels, mobile=True)
        templates.append(f'<template data-page="{current}">{pager}</template>')
    return (f'<div class="blog-category-mobile-pages" hidden data-page-size="{MOBILE_PER_PAGE}">'
            + ''.join(templates) + '</div>')


def gallery(lang, labels):
    tiles = []
    photo_alts = {
        'sfv-la-living': 'Traffic beneath an Interstate 405 North sign descending toward the San Fernando Valley and distant mountains',
        'sfv-la-schools-childcare': 'Preschool children building a wooden block bridge together',
        'commercial-real-estate': 'Restaurant, florist, optician, and bakery storefronts along a San Fernando Valley street',
    } if lang == "en" else {}
    for category, topic in zip(CATEGORIES, labels[0]):
        url = route(lang, filename(category))
        label = f'{labels[1]} · {topic}'
        alt = escape(photo_alts.get(category, ""))
        photo = f'<img src="assets/blog-category-photos/{category}.webp" alt="{alt}" width="900" height="675" decoding="async">'
        if lang == "en" and category in ("sfv-la-schools-childcare", "commercial-real-estate"):
            photo = f'<picture><source media="(width < 768px)" srcset="assets/blog-category-photos/{category}-mobile.webp">{photo}</picture>'
        tiles.append(f'<li><a class="blog-category-tile" href="{url}" aria-label="{escape(label)}"><div class="blog-category-panel" dir="auto"><h2>{escape(topic)}</h2><span class="blog-category-view">{escape(labels[1])}</span></div><div class="blog-category-photo">{photo}</div></a></li>')
    return '<ul class="blog-category-tiles">' + ''.join(tiles) + '</ul>'


def split_archive(source):
    main = re.search(r'<main\b[^>]*>.*?</main>', source, re.S)
    if not main:
        raise ValueError('Missing archive main')
    cards = list(CARD.finditer(main[0]))
    if not cards:
        raise ValueError('Missing approved archive cards')
    return main, cards


def build():
    labels = read_json(SOURCE / 'labels.json')
    assignments = read_json(SOURCE / 'categories.json')
    templates = {lang: (SOURCE / f'{lang}.html').read_text(encoding='utf-8') for lang in labels}
    archives = {lang: split_archive(template) for lang, template in templates.items()}
    english = [m[0] for m in archives['en'][1]]
    order = {}
    for position, card in enumerate(english):
        date = unescape(TOPIC.search(card)[1]).strip()
        order[article_key(card)] = (datetime.strptime(date, 'Posted %B %d, %Y'), -position)
    if len(order) != len(english) or set(order) != set(assignments) or not set(assignments.values()) <= set(CATEGORIES):
        raise ValueError('Assign each English archive card to exactly one recognized category.')
    grouped = {}
    pages = {}
    for lang, (_, cards) in archives.items():
        grouped[lang] = {category: [] for category in CATEGORIES}
        seen = set()
        for match in sorted(cards, key=lambda match: order[article_key(match[0])], reverse=True):
            card = match[0]
            key = article_key(card)
            if key in seen or not (ROOT / urlsplit(card_destination(card)).path.lstrip('/')).is_file():
                raise ValueError(f'Duplicate or missing article destination: {lang} {key}')
            seen.add(key)
            # Keep the original local category until a translated landing page is available.
            category = assignments[key]
            if category == 'sfv-la-schools-childcare' and len(labels[lang][0]) <= 10:
                category = 'sfv-la-living'
            grouped[lang][category].append(card)
        pages[lang] = {category: (len(cards) + PER_PAGE - 1) // PER_PAGE for category, cards in grouped[lang].items()}

    destinations = {lang: [] for lang in labels}
    output = {}
    css = '<link rel="stylesheet" href="assets/blog-categories.css">\n'
    for lang, template in templates.items():
        text = labels[lang]
        main, originals = archives[lang]
        base_main = main[0]
        first, last = originals[0].start(), originals[-1].end()
        available = CATEGORIES[:len(text[0])]
        if any(not grouped[lang][key] for key in available):
            raise ValueError(f'Every category needs at least one archive card in {lang}.')
        landing_main = base_main[:first].split('</section>', 1)[0] + '</section>' + gallery(lang, text) + '</main>'
        output[route(lang, 'blog.html')] = (template[:main.start()] + landing_main + template[main.end():]).replace('</head>', css + '</head>', 1)
        for index, category in enumerate(available):
            total = pages[lang][category]
            for page in range(1, total + 1):
                pagefile = filename(category, page)
                destination = route(lang, pagefile)
                destinations[lang].append(pagefile)
                cards = grouped[lang][category][(page - 1) * PER_PAGE:page * PER_PAGE]
                section = base_main[:first] + '\n'.join(cards) + base_main[last:]
                back = f'<a class="blog-category-back" href="{route(lang, "blog.html")}">{escape(text[2])}</a>'
                heading = f'<h1>{escape(text[0][index])}</h1>{back}'
                section = re.sub(r'<h1[^>]*>.*?</h1>', lambda _: heading, section, count=1, flags=re.S)
                desktop = category_pager(lang, category, page, total, text)
                mobile = mobile_pagers(lang, category, page, len(cards), len(grouped[lang][category]), text)
                section = section.replace('</main>', desktop + mobile + '</main>', 1)
                title, desc = metadata(lang, index, page, text)
                alternates = {code: route(code, pagefile) for code in labels if pages[code][category] >= page}
                paths = {code: pagefile if code in alternates else (filename(category) if pages[code][category] else "blog.html") for code in labels}
                html = template[:main.start()] + section + template[main.end():]
                script = '<script defer src="assets/blog-category-pagination.js"></script>\n'
                output[destination] = category_head(html, lang, pagefile, title, desc, alternates, paths).replace('</head>', css + script + '</head>', 1)
    for path, html in output.items():
        save(ROOT / path, html)
    sync_inventory(destinations)
    print(f'{sum(len(matches) for _, matches in archives.values())} cards, {len(output) - len(labels)} category pages, {len(labels)} landing pages')


def sync_inventory(destinations):
    manifest_path = ROOT / 'tools/production-pages.json'
    manifest = read_json(manifest_path)
    for lang, entries in destinations.items():
        original = manifest['english'] if lang == 'en' else manifest['locales'][lang]
        stale = set(name for name in original if name.startswith('blog-category-')) - set(entries)
        if stale:
            raise ValueError(f'Review obsolete category URLs for {lang} before rebuilding: {sorted(stale)}')
        original[:] = [name for name in original if not name.startswith('blog-category-')] + entries
        sitemap = ROOT / f'sitemap-{lang}.xml'
        previous = sitemap.read_text(encoding="utf-8")
        dates = dict(re.findall(r'<loc>([^<]+)</loc>\s*(<lastmod>[^<]+</lastmod>)', previous))
        baseline = re.sub(r'<url><loc>https://dommydom\.com/(?:[^/]+/)?blog-category-[^<]+</loc>(?:\s*<lastmod>[^<]+</lastmod>)?</url>', '', previous)
        additions = ''.join(f'<url><loc>{ORIGIN}{route(lang, name)}</loc>{dates.get(ORIGIN + route(lang, name), "")}</url>' for name in entries)
        save(sitemap, baseline.replace('</urlset>', additions + '</urlset>', 1))
    save(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    build()
