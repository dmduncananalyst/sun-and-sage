# sun-and-sage repository instructions

## Repository security and file protection

These instructions apply throughout this repository, including development tools,
verification folders and audit folders. Preserve all other project instructions.

- Never commit browser profiles or user-data directories, browser cookies, saved
  login databases, authentication snapshots, or sensitive browser session files.
- Create disposable browser profiles and testing output in system temporary
  directories outside Git repositories. Do not reuse personal or saved sessions.
  Preserve existing persistent browser workflows; flag their dependencies and
  obtain approval before migrating or changing them.
- Do not commit unnecessary generated screenshots, temporary testing logs, caches,
  temporary downloads, or other disposable testing artifacts. Retain approved
  reports, source snapshots and documentation; review uncertain files with the owner.
- Preserve legitimate website/application files, required development tools,
  images, icons, business data, translations, SEO/AEO content, configuration,
  sitemaps, forms, integrations and approved project reports.
- Respect existing .gitignore rules and pre-commit security hooks. Do not bypass
  or weaken them to stage suspicious files. Enable the repository's .githooks in
  each checkout where available; local hook activation does not follow a clone.
- Before every commit, inspect the complete staged file list, statuses and diff.
  Verify that only the explicitly approved changes are included and that required
  assets remain tracked. Run the staged-file protection check where available.
- Flag suspicious or sensitive files before committing. Report paths and exposure
  types only; never print or expose actual password, credential, token, cookie,
  private-key or session values in reports, logs or chat.
- Never rewrite Git history, force push, or change repository visibility without
  the owner's explicit approval.
- Never commit, push, deploy or publish without the owner's explicit approval.
  Approval for one action does not authorize a subsequent push or deployment.
- Never modify unrelated website content or application functionality.
- Do not delete local files or remove approved documentation/assets as incidental
  cleanup. Keep requested changes local and reviewable until approved.


## DommyDom photography

- Generated DommyDom lifestyle photographs featuring people must portray Black, Middle Eastern, Mexican or Asian people. Exclude White people from generated DommyDom photographs. Dominique is the sole person who may represent her real estate business. Do not portray another agent or property manager as representing it.

- Dominique Duncan-Nelson is the only real estate agent who may be depicted.
- Use her approved original photographs without altering, cropping or distorting
  her likeness. Do not generate or use synthetic photographs of Dominique.
- Use property-only scenes, buyers, homeowners or families for other real estate
  illustrations. Do not depict another agent meeting clients, showing homes,
  handing over keys or conducting real estate business.
- Preserve unrelated approved photography, photographic style, layout, dimensions
  and responsive image behavior. Apply this rule to new and existing photography.
- No new translations, staging, commits, pushes, deployments or publication are
  authorized by photography work.

- The owner explicitly requires the exact pre-assignment homepage hero video and
  presentation. Preserve this approved hero; the photography rule does not authorize
  replacing or altering it.

## Authorized multilingual completion phase - October 27, 2026

- The owner now explicitly authorizes the existing Google Cloud Translation
  workflow for all new or updated project content in all nine existing additional
  languages. This supersedes the previous paid-call hold.
- Reuse correct saved translations. Generate only missing results; integrate actual
  translated pages, cards, navigation, selectors, canonical/hreflang and sitemaps.
- Preserve accounting, deduplication, uncertain-request protections and security.
- Preserve the exact restored original hero, explicit language-choice behavior,
  corrected cards, existing imagery and approved English content.
- Keep all work local. No staging, commits, pushes, publication or deployment.

## Mandatory photography production standards

These requirements apply to every photograph, blog, service page and website assignment, including recurring batches.

1. Read the specific article or page and identify what the photograph must communicate. Make the main subject and activity specific to that assignment.
2. Review the existing collection and compare candidates side by side. Vary the main subject, activity, perspective, composition, objects and visual story. Changing people, clothing or backgrounds does not create a different concept.
3. Position documents, devices and equipment toward the people using them. Use observational camera angles and let naturally obscured information stay obscured.
4. Verify all visible words, numbers, charts and professional identification. Use meaningful sample figures with checked calculations and fictional records. Reject nonsense, mislabeled graphs, blank active displays, unnecessary logos, watermarks and confidential information.
5. Match the work, attire, identification, equipment and setting to the profession. Use correctly spelled SECURITY identification and, when the subject is armed security, realistic safely holstered duty equipment. Clearly distinguish police where relevant. Match cleaning tools and protective equipment to the specific service. Use subject-specific financial and marketing activities. Real property listings use actual property photography only.
6. Check anatomy, hands, posture, activity and the physical setting. Avoid hands resting on faces or heads and repeated staged conversations. Represent White, Black, Asian, Middle Eastern and Mexican people naturally across the collection.
7. Open and visually inspect the actual candidate. Compare it with the relevant published and new images, reject failures, optimize the accepted photograph as WebP, write accurate alt text and inspect the image in the rendered page and archive at all required viewports.
8. Research authentic professional document formats before generating any image containing invoices, payroll statements, financial reports, marketing reports, real estate documents or similar materials. Use realistic document structure, appropriate fields, restrained professional typography, meaningful fictional information and checked calculations. Review the rendered document against the reference format and make sure it naturally faces the user of the document or screen.
## Contact Dominique spacing

On the Blog landing, category, and pagination pages, leave exactly 30 CSS px of visible white space above and below the Contact Dominique button at every viewport width. Measure the upper gap from the last row of cards or the bottom of the pagination buttons, as applicable. Measure the lower gap to the start of the green footer. Keep the button centered and preserve its styling.

## DommyDom blog archive previews

Read each article first and write an original substantive preview that fits the approved card at the required viewports. Use natural paragraphs and no dashes in preview prose. Keep the existing archive layout, card and photo dimensions, titles, dates, URLs, order and bottom link alignment. Check the rendered preview for large empty areas, clipping and truncation. Retain the preview in the production archive source.


### DommyDom blog categories and publishing

Keep the Blog navigation pointed to the localized category landing page. Add each new article's approved card markup to the matching language archive source in `_blog-source/<language>.html`. Use the exact approved card component, including responsive photo dimensions, borders, typography, Read More styling, natural mobile card heights, and description padding. Keep article URLs, titles and publication dates intact.

Assign each article URL once in `_blog-source/categories.json` using one of the ten existing category slugs. Choose the category by reading the article. Use Living for neighborhoods, restaurants, shopping, parks and local lifestyle, and Events & Activities for seasonal attractions, festivals, entertainment and community events.

Run `python tools/build-blog-categories.py` after adding or updating the English card and its approved localized cards. The builder orders articles newest to oldest and emits crawlable category pages with at most 12 articles each. On phone widths below 600px, the same category routes display at most four articles per page and automatically number the mobile pages for the entire category. Tablets and larger viewports keep the 12-article limit. The builder updates language alternates, the production inventory and locale sitemaps. Keep pagination centered with exactly 30 CSS px between the last row of cards and the pagination buttons, and another 30 CSS px from pagination to Contact Dominique. Keep the centered dark sage Back to Blog Categories link on category pages only. Verify rendered spacing and the full article sequence at phone, tablet, laptop, desktop and large-monitor widths in all ten languages. Do not hand edit generated category destinations. Keep links, metadata lengths, language direction and the approved card appearance intact. Verify the category links, page navigation, and article cards across all ten languages before requesting release approval.


## Mandatory photography standard for professional screens and charts

Apply this standard to every photograph on every blog and service page. Research authentic examples of the relevant professional software, report, or document before preparing a photograph. Use meaningful, realistic, topic-specific information on every visible screen, tablet, laptop, document, chart, and graph.

Where applicable, give charts a descriptive title, readable category labels, accurate values, labeled axes and units, a reporting period, and a legend explaining the colors. Check that totals reconcile, percentages use the correct denominator, and graphics encode the actual values. Use professional typography and layout. Omit decorative graphs, unlabeled charts, arbitrary lines, and placeholder dashboard components. Create a separate verified sample dashboard when needed and integrate it into the scene.

Position screens and documents toward the people using them. Inspect every generated photograph at full resolution before integrating it. Reject and correct any visible interface, chart, or document with unrealistic content, incorrect figures, or misleading presentation. All existing photography standards also apply.

## Permanent layout spacing and publication checks

Leave at least 30 CSS px of clear space between major content sections unless
an existing approved design intentionally joins them. Space headings,
subheadings, paragraphs, images, icons, navigation links, cards, and buttons
comfortably. Keep card and row gaps consistent. Give cards, forms, and dialogs
balanced interior padding. Keep the final content element and standalone buttons
clear of the next section and footer. Do not let unrelated elements touch.
Use readable type and natural content heights without oversizing containers
or creating unnecessary empty areas.

On every applicable blog page, measure exactly 30 CSS px of rendered clear
space from the last article card row to numbered pagination, from pagination
to the next existing button or section, or from the last article card row
directly to that button or section when there is no pagination. Measure the
gap from the bottom of the last category card to the next section and from
the bottom of any existing standalone contact button to the start of the
footer. When a full-width section follows, measure to its visible top edge.
Maintain balanced spacing on main Blog, category, pagination, and article
pages whenever new articles or routes are published.

Before requesting approval, visually inspect the rendered result and measure
element edges at phone, tablet, smaller laptop, desktop, and large-monitor
widths in all applicable languages. Check how margins, padding, container
dimensions, and breakpoints interact. Verify the intended spacing and
readability in screenshots and in the browser, and correct discrepancies
before presenting the work.

## Professional activity and storefront photography

Check that the tools, equipment, posture, technique, and work surface match
actual professional practice. Show commercial equipment for commercial
cleaning. Inspect the whole frame, including furnishings, lighting, and
background objects. Legal books should vary naturally in size and placement.
For commercial scenes, use legible, correctly spelled business signs in
realistic positions. Verify names and surroundings for identifiable locations.
Use plausible fictional names for generic scenes. Reject blank storefronts.
Show people engaged in a natural activity that belongs in the setting.
Avoid posed onlookers in empty streets or parking lots. For residential
property, yard, and construction photos, use lawns or turf where suitable,
ordinary shrubs, shade trees, and fruit trees. Exclude cacti, agave, yucca,
and other spiky or prickly landscaping.
For operating businesses, show maintained exteriors, appropriately occupied
parking, and normal customer activity. Reserve vacant or deteriorated settings
for topics that specifically call for them.

## Informational articles
Check for repeated prose before implementation. Similar topics are acceptable.
Request rewrite approval immediately if substantial duplication requires a rewrite.
Preserve the approved title. Keep sales pitches and contact actions out of article
bodies and endings. Preserve navigation, footers, Resources and event actions.
Keep external links out of ordinary narrative in new copy. In numbered lists of
named offerings use each name followed by a hyphen and a verified clickable URL.
Preserve existing approved links. Keep new work in English until instructed otherwise.
Mark new individual article main elements with data-informational-blog.

On phones, align numbered offerings at one shared left edge, retaining the existing vertical gaps. Format each entry as number, name, hyphen and clickable website address. Shorten long visible URLs to their domains while preserving the complete href, readable font size and desktop layout. Avoid horizontal scrolling.

Bold only the offering name on every screen. Keep the number, separator and URL regular weight. Never center individual entries independently.

For Where to Apply buttons, verify the exact destination and redirect chain through the official organization or administrator before inclusion. Omit unverifiable links. Never enter personal data or submit applications. Use existing event actions after the opening paragraph and at the end.

For adjacent article buttons, wrap consecutive event-action paragraphs in an
event-action-group. Match every button to the group's largest natural width
and height. Verify centered alignment and equal gaps at all breakpoints.

## Blog paragraph spacing
Preserve the supplied article's paragraph boundaries in individual HTML paragraphs.
Distinguish PDF line wraps and page breaks from true paragraph breaks. Keep
sentences within a paragraph together. Use the existing article paragraph spacing
and verify the rendered gaps on phones and larger screens. Do not use empty
paragraphs or repeated line breaks for spacing.

## Desktop blog headings

Keep the dated article template for new posts. At 1024 CSS px and wider, center the main title and all section headings, including every wrapped line. Preserve mobile article styling, heading typography, body alignment and card layouts.


## Permanent loading and navigation protection — 2027-01-01

The owner approved this site's current implementation. Before any assignment, including routine publishing, preserve the following source and all equivalent inline sections. Do not replace, rewrite, restructure, refactor, optimize or override any of this behavior. If protected behavior must change, explain the specific change and obtain explicit owner permission for that functionality before editing it.

### DommyDom source

`assets/responsive-navigation.css`, `assets/tablet-navigation.css`, `assets/navigation-first-paint.css`, `assets/navigation-v22.js`, `assets/multilingual.css`, `assets/multilingual.js`, `assets/audit-corrections.css`, `assets/mobile-refinements.css`, `assets/mobile-text-v38.css`, `assets/photo-navigation-ready.js`, `assets/home-playback-v23.js`, `assets/mobile-home-video-v36.js`, `assets/home-hero-fit.js`, `assets/home-video-framing.js`, `assets/property-hero-fit.js`, `assets/review-v27.js`, `assets/studio-v21.js`.

Preserve the dd-header and dd-navigation markup, data-dd-arrival scripts, embedded logo sizing, localized menu scales and layout, position, place and placeFlyout. Keep compact below 600px, tablet through 1199px and desktop from 1200px. Keep linked assets/performance-css and assets/shared-styles bundles, inline header height observer, videoHero poster crop, door timing, 760px mobile framing and propertyCollageHero single column below 600px. Keep the retired fit scripts inactive. Keep English and all saved language shells in sync.

### Rules for every page and language

- Use this site's matching approved page template and its exact shared imports, ordering, header and initialization. This applies to articles, archives, categories, services, industries, locations, resources, landing pages, translations and new sections. Preserve relative paths and file preview behavior. Do not introduce per-page loading systems, parallel navigation, competing styles or late markup replacement.
- Preserve initial paint, transitions, font loading, logo and header geometry, dropdown position and sizing, hamburger and submenu behavior, hover, focus, opening and closing, media preloads, dimensions, poster and playback, hero layout, responsive breakpoints, viewport and scroll handling and content positioning. Prevent flashes, blank screens, delayed rendering, resizing, jumps and extra animations.
- Ordinary copy, metadata, dates, destinations, approved photographs and page additions remain editable. Add links within the existing structure without changing geometry or behavior. Preserve intrinsic dimensions and responsive media attributes. Never lock whole pages. Sitemap and SEO work must leave protected code intact.
- Before staging, compare protected files and inline head, header, styles, scripts and media attributes with the private local baseline at refs/local/rendering-20270101 and the inventory in .git/rendering-20270101. Review both existing and newly generated pages. On another clone use the release commit introducing this section as the reference. Use git show to recover only approved sections, preserving unrelated edits. Never publish the local records, push the private ref, silently update the baseline or bypass hooks. Keep AGENTS.md tracked and outside the published site.
