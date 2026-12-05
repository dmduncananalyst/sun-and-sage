"""Keep citations on blog posts and approved resources on educational guides.

Source spans are removed without reserializing approved page content. Ordinary
uses of words such as income sources, source records, and a design sourcing step
are not citation sections and are preserved.
"""
import html
from html.parser import HTMLParser
import json
import re

VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
LANGUAGES = {'es','fa','hy','zh-CN','ko','tl','te','ru','ar'}
CITATION_CLASSES = {'references','sources','source-reference-links','article-sources','source-notes','resource-links'}
LABEL = re.compile(r'^(?:(?:primary|official|related|additional|further|selected|key|trusted)\s+)*(?:sources?|resources?|references?|citations?|further reading)(?:\s*(?:and|&)\s*(?:sources?|resources?|references?|citations?))*\s*[:.]?$',re.I)

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source, self.nodes, self.stack, self.offsets = source, [], [], [0]
        for line in source.splitlines(keepends=True):
            self.offsets.append(self.offsets[-1] + len(line))
        self.feed(source)
    def position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column
    def handle_starttag(self, tag, attrs):
        n = {'tag':tag,'attrs':dict(attrs),'parent':self.stack[-1] if self.stack else None,'children':[],'text':[],'start':self.position(),'end':None}
        self.nodes.append(n)
        if self.stack:
            self.stack[-1]['children'].append(n)
        if tag in VOID:
            n['end'] = self.position() + len(self.get_starttag_text())
        else:
            self.stack.append(n)
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                for n in self.stack[i:]:
                    n['end'] = self.source.find('>', self.position()) + 1
                del self.stack[i:]
                return
    def handle_data(self, text):
        for n in self.stack:
            n['text'].append(text)

def ancestors(node):
    while node:
        yield node
        node = node['parent']


BLOG_ROUTES=frozenset(['blog-2026-world-series-los-angeles.html', 'blog-401k-matters.html', 'blog-airbnb-aircover-rental-insurance.html', 'blog-california-condo-crisis-sb326-2026.html', 'blog-california-earnest-money-deposit.html', 'blog-california-proposition-19-homeowners.html', 'blog-can-the-dodgers-do-a-threepeat.html', 'blog-chatsworth-home-prices-2026.html', 'blog-coffee-or-tea.html', 'blog-dia-de-los-muertos-san-fernando-valley-2026.html', 'blog-encino-home-prices-2026.html', 'blog-fall-farmers-markets-san-fernando-valley-2026.html', 'blog-film-crew-rental.html', 'blog-football-season-is-back-does-your-team-play-at-sofi-this-year.html', 'blog-halloween-san-fernando-valley-2026.html', 'blog-having-children-in-your-40s.html', 'blog-homeschool-or-public-school.html', 'blog-how-to-stage-a-living-room.html', 'blog-is-it-time-for-divorce.html', 'blog-is-my-property-a-good-fit-for-airbnb.html', 'blog-lake-balboa-park-japanese-garden-fall-guide.html', 'blog-living-in-chatsworth.html', 'blog-living-in-mission-hills.html', 'blog-living-in-panorama-city.html', 'blog-living-in-porter-ranch.html', 'blog-living-in-sun-valley.html', 'blog-living-in-sylmar.html', 'blog-living-in-valley-village.html', 'blog-los-angeles-short-term-rental-rules-2026.html', 'blog-midterm-rentals-los-angeles.html', 'blog-northridge-housing-market-2026.html', 'blog-places-to-eat-san-fernando-valley.html', 'blog-porter-ranch-housing-market.html', 'blog-san-fernando-valley-home-down-payment.html', 'blog-san-fernando-valley-rental-income-short-long-term.html', 'blog-studio-city-home-prices-october-2026.html', 'blog-studio-city-or-valley-village-which-one-should-i-choose.html', 'blog-tapia-bros-pumpkin-patch-encino.html', 'blog-the-different-leagues-of-college-football.html', 'blog-thoughtful-home-staging-presentation.html', 'blog-trick-or-treating-san-fernando-valley-2026.html', 'blog-two-one-rate-buydown.html', 'blog-van-nuys-or-reseda-which-one-should-i-choose.html', 'blog-what-its-like-to-live-in-granada-hills.html', 'blog-what-its-like-to-live-in-north-hollywood.html', 'blog-what-its-like-to-live-in-pacoima.html', 'blog-what-its-like-to-live-in-winnetka.html', 'blog-why-budgeting-matters.html', 'blog.html'])
BLOG_ROUTES = BLOG_ROUTES.union({
    'free-christmas-activities-families-los-angeles-2026.html',
    'family-movies-theaters-holiday-season-2026.html',
    'inherited-property-family-disagreement-selling.html',
    'buying-a-home-in-2027-mortgage-rate-considerations.html',
    '1031-exchanges-real-estate-investors.html',
    'choosing-a-san-fernando-valley-neighborhood.html',
    'interior-design-trends-for-2027.html',
    'homeowners-insurance-california-home-purchase.html',
})


# Blog membership is explicit: service/location pages cannot become citation
# exceptions merely by using an <article> wrapper or Article structured data.
def individual_article(source, route):
    bits=route.split('/',1)
    if bits[0] in LANGUAGES and len(bits)==2:route=bits[1]
    if route.startswith(('locations/','services/','protection/')) or route in {'index.html','about.html','contact.html','services.html','pricing.html','packages.html','faq.html'}:return False
    return route in BLOG_ROUTES or bool(re.search(r'"@type"\s*:\s*"BlogPosting"',source))

ATTRIBUTION_CLASSES={'references','sources','source-reference-links','article-sources','source-notes','bibliography','citations','refs','ref-list','reference-list','reference-links','sources-list','source-list','sources-section','reference-section','references-section','research-attribution','citation-list'}
ATTRIBUTION_LABEL=re.compile(r'^(?:(?:primary|official|additional|further|selected|key|trusted)\s+)*(?:sources?|references?|citations?|bibliography|sources? and references?|Fuentes(?: y referencias)?|Referencias|منابع(?: و مآخذ)?|مراجع|المصادر(?: والمراجع)?|المراجع|Աղբյուրներ|Հղումներ|参考资料|参考文献|参考|來源|来源|참고\s*문헌|출처|참고\s*자료|Mga\s+sanggunian|Sanggunian|మూలాలు|వనరులు|సూచనలు|Источники(?: и ссылки)?|Ссылки|Литература)\s*[:.]?$',re.I)

LOAN_GUIDES = frozenset("""
adjustable-rate-mortgage bridge-loan calhfa-loan cash-out-refinance
commercial-real-estate-loan construction-loan conventional-loan down-payment-assistance
dscr-loan fha-loan first-time-homebuyer-loans fixed-rate-mortgage hard-money-loan
heloc home-equity-loan jumbo-loan land-loan multifamily-loan renovation-loan
rental-property-loan reverse-mortgage sba-504-loan sba-7a-loan seller-financing
usda-loan va-loan
10-6-arm 15-year-fixed-mortgage 30-year-fixed-mortgage 5-6-arm
7-6-arm bank-commercial-mortgage bank-multifamily bank-statement-mortgage
calhfa-conventional calhfa-fha calhfa-usda-loan calhfa-va-loan
calplus-access-conventional choicerenovation construction-only construction-to-permanent
conventional-2-to-4-unit conventional-97 conventional-cash-out conventional-investment-mortgage
deferred-payment-assistance dream-for-all fannie-mae-multifamily fha-2-to-4-unit
fha-203-b fha-203-k-limited fha-203-k-standard fha-221-d-4
fha-223-a-7 fha-223-f fha-241-a fha-cash-out
fha-streamline-refinance fix-and-flip forgivable-assistance freddie-mac-multifamily
hecm hecm-for-purchase home-possible home-purchase-bridge
homeone homeready homestyle-renovation improved-lot
interest-only-mortgage investment-bridge jumbo-adjustable-rate jumbo-fixed-rate
manufactured-home-loan myhome native-american-direct-loan private-ground-up-construction
proprietary-reverse-mortgage rate-and-term-refinance raw-land shared-appreciation-assistance
usda-direct usda-guaranteed usda-refinance usda-section-504-home-repair-loan
va-2-to-4-unit va-cash-out-refinance va-irrrl va-purchase
""".split())


def approved_loan_resources(document, route):
    parts = route.split('/')
    if parts[0] in LANGUAGES:
        parts = parts[1:]
    if (len(parts) != 4 or parts[:2] != ['considerations', 'loan']
            or parts[2] not in LOAN_GUIDES or parts[3] != 'index.html'):
        return set()
    for node in document.nodes:
        if node['tag'] != 'article' or node['attrs'].get('class') != 'ss4711-copy':
            continue
        children = node['children']
        if len(children) >= 2 and node['parent'] and node['parent']['tag'] == 'main':
            siblings = node['parent']['children']
            position = next(i for i, sibling in enumerate(siblings) if sibling is node)
            heading, listing = children[-2:]
            options_above = any('data-loan-options' in sibling['attrs']
                                for sibling in siblings[:position])
            options_below = (position + 1 < len(siblings)
                             and 'data-loan-options' in siblings[position + 1]['attrs'])
            if (heading['tag'] == 'h2' and listing['tag'] == 'ul'
                    and 'data-loan-resources' in listing['attrs']
                    and (options_above or options_below)):
                return {heading['start'], listing['start']}
        closing = next((i for i in range(len(children) - 1, -1, -1)
                        if children[i]['tag'] == 'h2'), -1)
        if closing >= 2:
            heading, listing = children[closing - 2:closing]
            if (heading['tag'] == 'h2' and listing['tag'] == 'ul'
                    and 'data-loan-resources' in listing['attrs']):
                return {heading['start'], listing['start']}
    return set()


EDUCATIONAL_RESOURCE_ROUTES = frozenset("""
considerations/investments.html
considerations/grants/workforce-initiative-subsidy-for-homeownership.html
considerations/grants/inglewood-homeownership-initiative.html
considerations/grants/tribal-hud-vash-program.html
considerations/grants/bureau-of-indian-affairs-housing-improvement-program-hip.html
considerations/grants/california-tribal-homeless-housing-assistance-and-prevention-grant-program.html
considerations/grants/california-tribal-multifamily-finance-funding.html
considerations/grants/hud-indian-housing-block-grant-program-ihbg.html
considerations/grants/hud-indian-housing-block-grant-competitive-program.html
considerations/grants/indian-community-development-block-grant-single-purpose-program.html
considerations/grants/indian-community-development-block-grant-imminent-threat-program.html
considerations/grants/hud-emergency-solutions-grants-program.html
considerations/grants/california-homeless-housing-assistance-and-prevention-grant-program.html
considerations/grants/hud-housing-opportunities-for-persons-with-aids-hopwa.html
considerations/grants/hud-continuum-of-care-program.html
considerations/grants/federal-home-loan-bank-affordable-housing-program-ahp.html
considerations/grants/national-housing-trust-fund-program.html
considerations/grants/california-no-place-like-home-program.html
considerations/grants/san-diego-housing-commission-adu-finance-program.html
considerations/grants/california-homekey-program.html
considerations/grants/california-tribal-homekey-program.html
considerations/grants/california-infill-infrastructure-grant-program.html
considerations/grants/california-prohousing-incentive-program.html
considerations/grants/fema-flood-mitigation-assistance-grant.html
considerations/grants/hud-green-and-resilient-retrofit-program.html
considerations/grants/california-local-housing-trust-fund-program.html
considerations/grants/california-permanent-local-housing-allocation-program.html
considerations/grants/fema-flood-mitigation-assistance-swift-current.html
considerations/grants/fema-hazard-mitigation-grant-program-hmgp.html
considerations/grants/earthquake-multi-unit-retrofit-grant.html
considerations/grants/california-low-income-weatherization-multifamily-program.html
considerations/grants/california-certified-local-government-grants.html
considerations/grants/african-american-cultural-heritage-action-fund.html
considerations/grants/national-fund-for-sacred-places.html
considerations/grants/american-red-cross-disaster-financial-assistance.html
considerations/grants/ladwp-water-conservation-rebates.html
considerations/grants/ladwp-high-efficiency-toilet-rebate.html
considerations/grants/ladwp-high-efficiency-clothes-washer-rebate.html
considerations/grants/save-americas-treasures-grant-program.html
considerations/grants/national-park-service-historic-preservation-fund.html
considerations/grants/national-trust-preservation-funds.html
considerations/grants/socal-watersmart-residential-rebate-program.html
considerations/grants/solano-county-lead-paint-abatement-program.html
considerations/grants/ventura-county-lead-abatement-program.html
considerations/grants/metropolitan-water-district-turf-replacement-rebate.html
considerations/grants/federal-homeowner-assistance-fund.html
considerations/grants/california-small-community-wastewater-funding-program.html
considerations/grants/california-safe-and-affordable-funding-for-equity-and-resilience-program-safer.html
considerations/grants/california-drinking-water-state-revolving-fund-principal-forgiveness-assistance.html
considerations/grants/hud-community-development-block-grant-disaster-recovery-program-cdbg-dr.html
considerations/grants/fema-displacement-assistance.html
considerations/grants/california-wildfire-mitigation-program.html
considerations/grants/california-mortgage-relief-program.html
considerations/grants/fema-rental-assistance.html
considerations/grants/fema-other-needs-assistance.html
considerations/grants/california-state-supplemental-grant-program.html
considerations/grants/recoverca-housing-recovery-program.html
considerations/grants/hud-older-adults-home-modification-grant-program.html
considerations/grants/fema-individuals-and-households-program.html
considerations/grants/fema-home-repair-assistance.html
considerations/grants/fema-home-replacement-assistance.html
considerations/grants/sacramento-lead-hazard-reduction-grant-program.html
considerations/grants/santa-clara-county-lead-safe-homes-program.html
considerations/grants/san-francisco-lead-hazard-remediation-program.html
considerations/grants/san-diego-lead-safety-and-healthy-homes-program.html
considerations/grants/fema-hazard-mitigation-grant-program-post-fire.html
considerations/grants/hud-lead-hazard-reduction-grant-program.html
considerations/grants/hud-lead-hazard-reduction-demonstration-grant-program.html
considerations/grants/los-angeles-county-lead-free-homes-program.html
considerations/grants/liheap-weatherization-services.html
considerations/grants/bayren-energy-efficiency-rebates.html
considerations/grants/earthquake-multi-unit-retrofit-grant-emr.html
considerations/grants/fema-hazard-mitigation-grant-program.html
considerations/grants/residential-solar-and-storage-equity-program.html
considerations/grants/solar-on-multifamily-affordable-housing-program-somah.html
considerations/grants/california-low-income-weatherization-program-solar-assistance.html
considerations/grants/grid-alternatives-solar-installation-assistance.html
considerations/grants/southern-california-edison-energy-savings-assistance-program.html
considerations/grants/socalgas-energy-savings-assistance-program.html
considerations/grants/disadvantaged-communities-single-family-solar-homes-dac-sash.html
considerations/grants/self-generation-incentive-program-sgip.html
considerations/grants/home-efficiency-rebates-homes.html
considerations/grants/tech-clean-california-incentive-program.html
considerations/grants/california-woodsmoke-reduction-program.html
considerations/grants/ladwp-home-energy-improvement-program.html
considerations/grants/california-low-income-weatherization-program.html
considerations/grants/arcadia-home-improvement-grant.html
considerations/grants/lakewood-fix-up-paint-up-grant.html
considerations/grants/long-beach-home-improvement-roof-grant-program.html
considerations/grants/pasadena-maintenance-assistance-homeowners-mash.html
considerations/grants/home-electrification-and-appliance-rebates-hear.html
considerations/grants/hud-cdbg-residential-rehabilitation-program.html
considerations/grants/california-calhome-owner-occupied-rehabilitation-assistance.html
considerations/grants/earthquake-brace-bolt-grant.html
considerations/grants/earthquake-soft-story-grant.html
considerations/grants/usda-housing-preservation-grant.html
considerations/grants/usda-rural-housing-site-programs.html
considerations/grants/usda-rural-decentralized-water-systems-grant.html
considerations/grants/rebuilding-together-home-repair-program.html
considerations/grants/officer-next-door-housing-assistance.html
considerations/grants/firefighter-next-door-housing-assistance.html
considerations/grants/usda-rural-disaster-home-repair-grant.html
considerations/grants/usda-mutual-self-help-housing-technical-assistance-grant.html
considerations/grants/hud-good-neighbor-next-door-program.html
considerations/grants/teacher-next-door-housing-grant-and-assistance-program.html
considerations/grants/gsfa-platinum-select-assistance-program.html
considerations/grants/homes-for-heroes-rewards-program.html
considerations/grants/habitat-for-humanity-aging-in-place-program.html
considerations/grants/weatherization-assistance-program.html
considerations/grants/energy-savings-assistance-program.html
considerations/grants/earthquake-brace-bolt-supplemental-grant.html
considerations/grants/rebuilding-together-safe-at-home-program.html
considerations/grants/habitat-for-humanity-critical-home-repair-program.html
considerations/grants/hud-section-202-supportive-housing.html
considerations/grants/older-adults-home-modification-grant-program.html
considerations/grants/hud-section-811-supportive-housing.html
considerations/grants/california-independent-living-services.html
considerations/grants/medi-cal-environmental-accessibility-adaptations.html
considerations/grants/los-angeles-handyworker-program.html
considerations/grants/purple-heart-homes-veterans-aging-in-place-program.html
considerations/grants/homes-for-our-troops-housing-program.html
considerations/grants/gary-sinise-foundation-rise-program.html
considerations/grants/habitat-for-humanity-veterans-build-program.html
considerations/grants/supportive-services-for-veteran-families.html
considerations/grants/california-veterans-housing-and-homelessness-prevention-program.html
considerations/grants/home-depot-foundation-veteran-housing-grants-program.html
considerations/grants/operation-homefront-critical-financial-assistance.html
considerations/grants/va-specially-adapted-housing-grant.html
considerations/grants/va-special-home-adaptation-grant.html
considerations/grants/va-temporary-residence-adaptation-grant.html
considerations/grants/va-home-improvements-structural-alterations-grant.html
considerations/grants/national-homebuyers-fund-down-payment-assistance.html
considerations/grants/california-calhome-program.html
considerations/grants/hud-home-investment-partnerships-program.html
considerations/grants/joe-serna-jr-farmworker-housing-grant.html
considerations/grants/sacramento-association-of-realtors-first-time-homebuyer-grant.html
considerations/grants/bank-of-america-americas-home-grant.html
considerations/grants/wells-fargo-homebuyer-access-grant.html
considerations/grants/us-bank-access-home-loan-assistance.html
considerations/grants/san-diego-low-income-closing-cost-grant.html
considerations/grants/san-diego-middle-income-closing-cost-grant.html
considerations/grants/california-association-of-realtors-pathway-to-home-grant.html
considerations/grants/bank-of-america-down-payment-grant.html
considerations/grants/chase-homebuyer-grant.html
considerations/grants/ladwp-turf-replacement-rebate.html
considerations/grants/long-beach-first-time-homebuyer-assistance-program.html
considerations/grants/los-angeles-county-greenline-home-program.html
considerations/grants/usda-section-504-home-repair-grant.html
considerations/grants/middle-income-downpayment-assistance.html
considerations/buying/first-time-home-buyer.html
considerations/buying/closing-costs-for-buyers.html
considerations/investments/real-estate-investing.html
considerations/investments/real-estate-investment-trusts.html
considerations/selling/capital-gains-taxes-when-selling-a-house.html
considerations/selling/closing-costs-for-sellers.html
considerations/selling/selling-a-house-checklist.html
considerations/selling/selling-a-house-in-poor-condition.html
considerations/selling/selling-a-house-without-a-realtor.html
considerations/selling/selling-an-inherited-house.html
considerations/selling/selling-your-house-fast.html
considerations/selling/selling-your-house-for-cash.html
considerations/calculators/mortgage-payment-calculator.html
considerations/calculators/mortgage-payoff-calculator.html
considerations/calculators/home-affordability-calculator.html
considerations/calculators/home-equity-loan-calculator.html
considerations/calculators/heloc-calculator.html
considerations/calculators/home-equity-calculator.html
considerations/calculators/closing-cost-calculator.html
considerations/calculators/buyer-closing-cost-calculator.html
considerations/calculators/seller-closing-cost-calculator.html
considerations/calculators/down-payment-and-closing-costs-calculator.html
considerations/calculators/seller-net-proceeds-calculator.html
considerations/calculators/fha-loan-closing-costs-calculator.html
considerations/calculators/va-loan-closing-costs-calculator.html
considerations/calculators/cash-closing-cost-calculator.html
considerations/programs/calhfa-myaccess-assistance-program.html
considerations/programs/calhfa-zero-interest-program-zip.html
considerations/programs/california-credit-union-zero-closing-cost-mortgage.html
considerations/programs/calplus-access-fha-loan-program.html
considerations/programs/calplus-conventional-loan-program.html
considerations/programs/calplus-fha-loan-program.html
considerations/programs/calready-conventional-loan-program.html
considerations/programs/calready-fha-loan-program.html
considerations/programs/calvet-home-loan-program.html
considerations/programs/chenoa-fund-forgivable-down-payment-assistance.html
considerations/programs/chenoa-fund-repayable-down-payment-assistance.html
considerations/programs/citi-lender-paid-assistance-program.html
considerations/programs/citi-mortgage-relationship-pricing-program.html
considerations/programs/excite-credit-union-closing-cost-credit-fast-track-rewards.html
considerations/programs/fha-adjustable-rate-mortgage-program.html
considerations/programs/fha-condominium-mortgage-program.html
considerations/programs/fha-energy-efficient-mortgage-program.html
considerations/programs/fha-section-203h-disaster-victims-mortgage.html
considerations/programs/fha-title-i-manufactured-home-loan-program.html
considerations/programs/fha-title-i-property-improvement-loan-program.html
considerations/programs/first-us-community-credit-union-closing-cost-assistance.html
considerations/programs/golden-1-on-my-way-closing-cost-credit.html
considerations/programs/gsfa-golden-opportunities-program.html
considerations/programs/gsfa-platinum-program.html
considerations/programs/habitat-la-affordable-homeownership.html
considerations/programs/habitat-la-downpayment-assistance-program.html
considerations/programs/hacla-section-8-homeownership-program.html
considerations/programs/lancaster-first-time-home-buyer-assistance.html
considerations/programs/los-angeles-county-hop150-program.html
considerations/programs/los-angeles-county-hop80-program.html
considerations/programs/los-angeles-low-income-purchase-assistance-lipa.html
considerations/programs/los-angeles-moderate-income-purchase-assistance-mipa.html
considerations/programs/los-angeles-mortgage-credit-certificate.html
considerations/programs/palmdale-down-payment-assistance-program.html
considerations/programs/pomona-mortgage-assistance-program-map.html
considerations/programs/sierra-central-credit-union-home-loan-closing-cost-credit.html
""".split())


def approved_educational_resources(document, route):
    first, _, rest = route.partition('/')
    if first in LANGUAGES:
        route = rest
    if route not in EDUCATIONAL_RESOURCE_ROUTES:
        return set()
    for node in document.nodes:
        if (node['tag'] == 'article' and node['attrs'].get('class') == 'ss4711-copy'
                and node['parent'] and node['parent']['tag'] == 'main'):
            children = node['children']
            for heading, listing in zip(children, children[1:]):
                if (heading['tag'] == 'h2' and listing['tag'] == 'ul'
                        and 'data-educational-resources' in listing['attrs']):
                    return {heading['start'], listing['start']}
    return set()


def inappropriate_spans(source,route):
    if individual_article(source,route):return []
    document=Document(source);found=[]
    approved = approved_loan_resources(document, route) | approved_educational_resources(document, route)
    def text(n):return ' '.join(html.unescape(''.join(n['text'])).split())
    def inside_body(n):return any(a['tag']=='body' for a in ancestors(n)) and not any(a['tag'] in {'script','style','nav','header','footer'} for a in ancestors(n))
    for n in document.nodes:
        if not n['end'] or n['start'] in approved or not inside_body(n):continue
        classes=set(n['attrs'].get('class','').split())
        if n['tag'] in {'section','aside','div'} and (classes & ATTRIBUTION_CLASSES or 'data-article-references' in n['attrs']):
            found.append((n['start'],n['end']));continue
        label=text(n)
        if n['tag'] in {'h2','h3','h4','h5','h6'} and (
            LABEL.fullmatch(label) or label.casefold() in {
                'recursos', 'منابع', 'ռեսուրսներ', '资源', '자원',
                'mga mapagkukunan', 'వనరులు', 'ресурсы', 'موارد',
            }
        ):
            parent=n['parent']
            siblings=parent['children'] if parent else []
            following=siblings[siblings.index(n)+1:]
            if following and following[0]['tag'] in {'ul','ol'} and following[0]['end']:
                listing=following[0]
                links=[a for a in document.nodes if a['tag']=='a' and listing['start'] < a['start'] < listing['end']]
                if links and all(re.match(r'https?://(?!((?:www\.)?dommydom\.com)(?:[/:?#]|$))', a['attrs'].get('href',''), re.I) for a in links):
                    found.append((n['start'], listing['end']))
                    continue
        if n['tag'] in {'h1','h2','h3','h4','h5','h6','strong'} and ATTRIBUTION_LABEL.fullmatch(label):
            parent=n['parent'];siblings=parent['children'] if parent else [];following=siblings[siblings.index(n)+1:];end=n['end']
            # A design process step called Source is not a research citation.
            if not any(c['tag'] in {'ul','ol'} for c in following) and not any(set(a['attrs'].get('class','').split()) & ATTRIBUTION_CLASSES or 'data-article-references' in a['attrs'] for a in ancestors(n)):
                continue
            if parent and parent['tag'] in {'div','section','aside'} and siblings and siblings[0] is n and all(c['tag'] in {'h1','h2','h3','h4','h5','h6','strong','p','ul','ol','div'} for c in siblings) and not any(c is not n and c['tag'] in {'h1','h2','h3','h4','h5','h6'} for c in siblings):
                if parent['end'] and not re.search(r'©|all rights reserved|photo(?:graph)?\s+credit|licensed under|CC[- ]BY',text(parent),re.I):
                    found.append((parent['start'],parent['end']));continue
            for following_node in following:
                if following_node['tag'] in {'ul','ol'} and following_node['end']:end=following_node['end'];break
                if following_node['tag']=='p' and following_node['end'] and any(c['tag']=='a' for c in following_node['children']):end=following_node['end'];continue
                break
            found.append((n['start'],end))
        if n['tag']=='p' and any(c['tag']=='a' for c in n['children']) and re.match(r'^(?:Sources?|References?|Citations?|Fuentes|منابع|المصادر|参考资料|출처|Источники)\s*:',label,re.I):found.append((n['start'],n['end']))
        if n['tag'] in {'sup','a'} and (classes & {'citation','cite','reference-marker'} or re.match(r'^#(?:cite|ref|source|fn)[-_]?\d',n['attrs'].get('href',''),re.I)) and re.fullmatch(r'\[?\d+(?:[,–-]\d+)*\]?',label):found.append((n['start'],n['end']))
    merged=[]
    for start,end in sorted(set(found)):
        if merged and start<=merged[-1][1]:merged[-1]=(merged[-1][0],max(end,merged[-1][1]))
        else:merged.append((start,end))
    return merged

def clean(source,route):
    for start,end in reversed(inappropriate_spans(source,route)):source=source[:start]+source[end:]
    return source
