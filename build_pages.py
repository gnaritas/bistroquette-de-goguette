#!/usr/bin/env python3
"""Bistroquette de Goguette (Santa Rosa CA) — page generator.
Builds every public/*.html + style.css + sitemap.xml + robots.txt + favicon.svg
from the fact set in grounding.json; unsourced details (phone, per-item prices,
wine producer names, social handles) are omitted. Design is site-specific:
Parisian hidden-wine-bar identity (forest-green/midnight wall, mosaic checker
bands, brass rules, bordeaux CTA, italic serif accented watermark) — deliberately
unlike sibling lane sites. Deterministic.
Run: python3 build_pages.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
os.makedirs(PUB, exist_ok=True)

SLUG = "bistroquette-de-goguette"
ORIGIN = "https://" + SLUG + "-demo.up.railway.app"
BUILT = "2026-11-30"

NAME = "Bistroquette de Goguette"
SHORT = "Bistroquette"
ADDR1 = "59 Montgomery Drive"
CITYST = "Santa Rosa, CA"
ZIP = "95404"
ADDR_FULL = ADDR1 + ", " + CITYST + " " + ZIP
GEO_LAT, GEO_LON = 38.4422695, -122.7034696
EMAIL = "info" + "@" + "goguettebread.com"
MAP_Q = "59+Montgomery+Drive,+Santa+Rosa,+CA+95404"
MAP_EMBED = "https://www.google.com/maps?q=" + MAP_Q + "&output=embed"
MAP_LINK = "https://www.google.com/maps?q=" + MAP_Q
HOURS_LINE = "Wednesday–Saturday, 1:30–9 pm"
O_G = "https://schema.org"

assert ZIP in ADDR_FULL

# ------------------------------------------------------------------ JSON-LD
def ld_bar():
    return {
        "@context": O_G, "@type": "BarOrPub",
        "@id": ORIGIN + "/#bar",
        "name": NAME,
        "additionalType": "https://schema.org/WineBar",
        "url": ORIGIN + "/",
        "image": ORIGIN + "/og.png",
        "description": ("A 20-seat hidden wine bar adjoining Goguette Bread at " + ADDR_FULL +
                        " — six or seven French and Sonoma County wines by the glass, mostly $10 to $14, "
                        "with baskets of the bakery’s bread, charcuterie and baguette sandwiches. "
                        "Open " + HOURS_LINE + ". Opened October 22, 2026."),
        "address": {"@type": "PostalAddress", "streetAddress": ADDR1,
                    "addressLocality": "Santa Rosa", "addressRegion": "CA",
                    "postalCode": ZIP, "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": GEO_LAT, "longitude": GEO_LON},
        "hasMap": MAP_LINK,
        "priceRange": "$$",
        "servesCuisine": "French",
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "13:30", "closes": "21:00"}],
    }

def ld_service(name, stype, desc, path):
    return {
        "@context": O_G, "@type": "Service",
        "name": name, "serviceType": stype, "description": desc,
        "url": ORIGIN + path,
        "areaServed": {"@type": "City", "name": "Santa Rosa, California"},
        "provider": {"@type": "BarOrPub", "name": NAME,
                     "address": {"@type": "PostalAddress", "streetAddress": ADDR1,
                                 "addressLocality": "Santa Rosa", "addressRegion": "CA",
                                 "postalCode": ZIP, "addressCountry": "US"}},
    }

def ld_breadcrumb(items):
    return {"@context": O_G, "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                 "name": n, "item": ORIGIN + p}
                                for i, (n, p) in enumerate(items)]}

def ld_faq(qa):
    return {"@context": O_G, "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in qa]}

HOME_FAQ = [
    ("Where is Bistroquette de Goguette?",
     "At " + ADDR_FULL + ", in the room adjoining Goguette Bread. There is no sign on the "
     "door — enter through the bakery and ask about seating."),
    ("When is the wine bar open?",
     "Open " + HOURS_LINE + ". Closed Sunday through Tuesday."),
    ("Do I need a reservation?",
     "Reservations are recommended — email " + EMAIL + ". There are some tables available "
     "for walk-ins; for parties of six or more, email ahead."),
    ("What’s on the wine list?",
     "Six or seven French and Sonoma County wines chosen for easy drinkability, mostly $10 "
     "to $14 a glass: Champagne and other sparkling wines, fruity red Gamay served chilled, "
     "rosé, and a couple of whites — usually a Chardonnay from Burgundy and a local "
     "Sauvignon Blanc."),
    ("What’s on the menu?",
     "A basket of assorted breads with French salted butter, charcuterie, baguette "
     "sandwiches — ham and cheese or ham and butter — and a green olive and roasted sweet "
     "pepper fougasse made especially for the wine bar. The bakery’s custard-style ice "
     "cream comes by the cup or as an affogato."),
    ("Can I bring my kids?",
     "Yes — children are welcome at the wine bar, and apple juice is available for them."),
    ("How do I order?",
     "Through a small window looking into the bakery. Orders stay casual so the room stays "
     "quiet and nobody is hurried."),
]

CONTACT_FAQ = [
    ("How do I reserve a table?",
     "Email " + EMAIL + " — the bakery answers. Reservations are recommended; some tables "
     "are kept for walk-ins. For six or more guests, email ahead."),
    ("Where exactly is it? I don’t see a sign.",
     "That’s intentional. Bistroquette is at " + ADDR_FULL + ", adjoining Goguette Bread. "
     "Enter through the bakery and ask about seating at the counter."),
    ("When are you open?",
     "Open " + HOURS_LINE + ". Closed Sunday through Tuesday."),
    ("Is there parking nearby?",
     "Bistroquette sits on Montgomery Drive beside Goguette Bread, in downtown Santa Rosa. "
     "Use the map above to plan the approach."),
]

# ---------------------------------------------------------------------- CSS
CSS = """@charset "UTF-8";
:root{--wall:#18262c;--wall2:#24353d;--walldeep:#0f181d;--paper:#f7f2e6;--card:#fffdf7;
--cream:#f2ecdd;--mist:#cfc8b6;--ink:#26231e;--ink2:#5c564b;--brass:#b28f52;--bordeaux:#6f2b35;
--line:#d9d1bf;--mos1:#14181a;--mos2:#f5f1e6;}
*{box-sizing:border-box;margin:0;padding:0}
html{background:var(--paper)}
body{font-family:Georgia,"Times New Roman",serif;font-size:17px;line-height:1.65;
color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}
.skip{position:absolute;left:-9999px}
.skip:focus{left:8px;top:8px;z-index:10;background:var(--walldeep);color:var(--cream);
padding:8px 14px;border:1px solid var(--brass)}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
.mosaic{height:14px;background:repeating-conic-gradient(var(--mos1) 0% 25%, var(--mos2) 0% 50%) 0 0/24px 24px}
/* header */
.site-head{background:linear-gradient(180deg,var(--wall2),var(--wall));color:var(--cream)}
.brandbar{display:flex;flex-wrap:wrap;align-items:baseline;gap:10px 18px;padding:26px 0 8px}
.wordmark{font-size:30px;letter-spacing:.14em;text-transform:uppercase;font-weight:700;color:var(--cream);text-decoration:none}
.wordmark em{font-style:italic;text-transform:lowercase;letter-spacing:.02em;color:var(--brass)}
.hideline{font-size:13.5px;color:var(--mist);letter-spacing:.08em}
.site-head nav{display:flex;flex-wrap:wrap;gap:6px 22px;padding:10px 0 24px}
.site-head nav a{color:var(--cream);text-decoration:none;font-size:15px;letter-spacing:.12em;text-transform:uppercase;padding:4px 0;border-bottom:1px solid transparent}
.site-head nav a:hover,.site-head nav a:focus{color:var(--brass);border-bottom-color:var(--brass)}
/* hero */
.hero{position:relative;overflow:hidden;background:radial-gradient(120% 140% at 12% 8%, var(--wall2) 0%, var(--wall) 55%, var(--walldeep) 100%);color:var(--cream);padding:74px 0 66px}
.hero .watermark{position:absolute;top:-60px;right:2vw;font-style:italic;font-weight:700;font-size:clamp(240px,34vw,520px);line-height:1;color:rgba(242,236,221,.07);pointer-events:none;user-select:none}
.kicker{font-size:13px;letter-spacing:.22em;text-transform:uppercase;color:var(--brass);margin-bottom:18px}
.hero h1{font-size:clamp(34px,5vw,56px);line-height:1.12;max-width:22ch;font-weight:700;margin-bottom:20px}
.hero p.lede{font-size:19.5px;color:var(--mist);max-width:56ch;margin-bottom:30px}
.ctarow{display:flex;flex-wrap:wrap;gap:14px;margin-bottom:22px}
.btn{display:inline-block;background:var(--bordeaux);color:var(--cream);border:1px solid var(--bordeaux);padding:14px 26px;font-size:15.5px;letter-spacing:.09em;text-transform:uppercase;text-decoration:none}
.btn:hover,.btn:focus{background:#7e333f}
.btn.ghost{background:transparent;border-color:var(--brass);color:var(--brass)}
.btn.ghost:hover,.btn.ghost:focus{color:var(--cream);border-color:var(--cream)}
.hero .note{font-size:15px;color:var(--mist)}
.hero .note b{color:var(--cream);font-weight:700}
/* sections */
main{padding:0}
section.band{padding:60px 0}
h2{font-size:clamp(27px,3.6vw,38px);line-height:1.18;max-width:24ch;margin-bottom:14px}
.lede2{color:var(--ink2);max-width:62ch;margin-bottom:34px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;margin-top:34px}
.card{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--brass);padding:28px 26px 24px}
.card .tag{display:block;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--brass);margin-bottom:12px}
.card h3{font-size:22px;margin-bottom:10px}
.card p{color:var(--ink2);font-size:15.5px;margin-bottom:16px}
.card a.more{color:var(--bordeaux);text-decoration:none;font-size:15px;letter-spacing:.06em;border-bottom:1px solid var(--bordeaux)}
.card a.more:hover{color:var(--ink)}
/* quote band */
.quoteband{background:var(--walldeep);color:var(--cream);text-align:center}
.quoteband blockquote{font-style:italic;font-size:clamp(21px,2.8vw,29px);line-height:1.5;max-width:34ch;margin:0 auto 18px}
.quoteband .att{font-size:12.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--brass)}
/* recognition strip */
.award{border-top:1px solid var(--brass);border-bottom:1px solid var(--brass);background:#efe8d6}
.award p{padding:16px 24px;text-align:center;font-size:15px;color:var(--ink)}
.award b{letter-spacing:.08em}
/* menu lists */
.menocard{max-width:760px}
.menugroup{margin-bottom:44px}
.menugroup h3{font-size:15px;letter-spacing:.2em;text-transform:uppercase;color:var(--brass);margin-bottom:6px}
.menugroup p.intro{color:var(--ink2);margin-bottom:18px;max-width:60ch}
.mrow{display:flex;justify-content:space-between;gap:18px;border-bottom:1px dotted var(--line);padding:14px 2px}
.mrow .mname{font-size:18px;font-weight:700}
.mrow .mdesc{color:var(--ink2);font-size:15px;max-width:52ch;margin-top:3px}
.mrow .mwhen{white-space:nowrap;color:var(--brass);font-size:14px;letter-spacing:.06em;text-transform:uppercase;padding-top:4px}
a.grouplink{color:var(--bordeaux);text-decoration:none;border-bottom:1px solid var(--bordeaux);font-size:15.5px}
/* prose */
.prose{max-width:720px}
.prose p{margin-bottom:20px}
.prose blockquote{border-left:3px solid var(--brass);padding:4px 0 4px 22px;font-style:italic;color:var(--ink2);margin:28px 0}
.prose ul{margin:0 0 22px 22px}
.prose ul li{margin-bottom:10px}
.prose h2 + p{margin-top:8px}
/* visit / map */
.visitgrid{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:30px;align-items:start}
.visitinfo h3{font-size:20px;margin-bottom:10px}
.visitinfo address{font-style:normal;margin-bottom:16px}
.visitinfo .hoursline{color:var(--bordeaux);font-weight:700;margin-bottom:16px}
.visitinfo ol{margin:0 0 18px 22px}
.visitinfo ol li{margin-bottom:8px}
.mapwrap{width:100%}
.mapwrap iframe{width:100%;height:400px;border:0;display:block;background:var(--card)}
.mapnote{font-size:14px;color:var(--ink2);margin-top:10px}
/* form */
form.cform{max-width:640px;margin-top:26px}
form.cform label{display:block;font-size:13px;letter-spacing:.16em;text-transform:uppercase;color:var(--ink2);margin-top:18px}
form.cform input,form.cform textarea{width:100%;padding:12px 14px;margin-top:7px;border:1px solid var(--line);background:var(--card);font:inherit;font-size:16px;color:var(--ink)}
form.cform textarea{min-height:150px}
form.cform input:focus,form.cform textarea:focus{outline:2px solid var(--brass);outline-offset:1px}
form.cform button{margin-top:22px}
/* footer */
.site-foot{background:var(--walldeep);color:var(--mist);margin-top:40px}
.site-foot .inner{padding:44px 24px 34px;text-align:center}
.site-foot .fname{color:var(--cream);font-size:20px;letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px}
.site-foot address{font-style:normal;margin-bottom:8px}
.site-foot .fhours{color:var(--brass);margin-bottom:8px}
.site-foot a{color:var(--cream)}
.site-foot .footline{font-size:12.5px;letter-spacing:.14em;text-transform:uppercase;color:#8d8778;margin-top:18px}
.smallcaps-note{font-size:14px;color:var(--ink2);margin-top:14px}
@media (max-width:820px){
 .cards{grid-template-columns:1fr}
 .visitgrid{grid-template-columns:1fr}
 .hero{padding:54px 0 48px}
 .hero .watermark{font-size:clamp(180px,42vw,300px);top:-30px;opacity:.85}
 section.band{padding:44px 0}
 .mapwrap iframe{height:320px}
 .mosaic{height:10px}
 .mrow{flex-direction:column;gap:4px}
 .mrow .mwhen{padding-top:0}
 .wordmark{font-size:24px}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

# --------------------------------------------------------------- page bodies
def head(title, desc, ld_blocks, canonical_path):
    ld = "".join('<script type="application/ld+json">\n' +
                 json.dumps(b, ensure_ascii=False) + '\n</script>\n'
                 for b in ld_blocks)
    is_util = canonical_path in ("/404", "/thanks")
    og = "" if is_util else (
        '<meta property="og:title" content="' + title + '">\n' +
        '<meta property="og:description" content="' + desc + '">\n' +
        '<meta property="og:image" content="' + ORIGIN + '/og.png">\n' +
        '<meta property="og:url" content="' + ORIGIN + canonical_path + '">\n' +
        '<meta property="og:type" content="website">\n' +
        '<meta property="og:site_name" content="' + NAME + '">\n' +
        '<meta name="twitter:card" content="summary_large_image">\n')
    return ('<!DOCTYPE html>\n<html lang="en">\n<head>\n' +
        '<meta charset="utf-8">\n' +
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n' +
        '<meta name="robots" content="noindex, nofollow">\n' +
        '<title>' + title + '</title>\n' +
        '<meta name="description" content="' + desc + '">\n' +
        '<link rel="canonical" href="' + ORIGIN + canonical_path + '">\n' +
        '<link rel="icon" href="/favicon.svg">\n' +
        '<link rel="stylesheet" href="/style.css">\n' +
        og + ld + '</head>\n<body>\n' +
        '<a class="skip" href="#main">Skip to content</a>\n')

NAV = (
    '<div class="mosaic"></div>\n' +
    '<header class="site-head"><div class="wrap">\n' +
    '<div class="brandbar"><a class="wordmark" href="/">Bistroquette <em>de Goguette</em></a>' +
    '<span class="hideline">No sign on the door · ' + HOURS_LINE + '</span></div>\n' +
    '<nav aria-label="Site">\n' +
    '<a href="/menu">Menu</a>\n<a href="/the-wine-list">Wine</a>\n' +
    '<a href="/bread-and-board">Bread &amp; Board</a>\n<a href="/the-story">Our Story</a>\n' +
    '<a href="/contact">Visit &amp; Reserve</a>\n</nav>\n</div></header>\n')

FOOTER = (
    '<footer class="site-foot"><div class="mosaic"></div><div class="wrap inner">\n' +
    '<div class="fname">' + NAME + '</div>\n' +
    '<address>' + ADDR_FULL + ' · inside Goguette Bread</address>\n' +
    '<p class="fhours">' + HOURS_LINE + ' · closed Sunday–Tuesday</p>\n' +
    '<p>Enter through the bakery and ask about seating · <a href="mailto:' + EMAIL + '">' + EMAIL + '</a></p>\n' +
    '<p class="footline">© 2026 ' + NAME + ' · Santa Rosa, California</p>\n' +
    '</div></footer>\n')

def page(path, title, desc, body, ld_blocks):
    return (head(title, desc, ld_blocks, path) + NAV +
            '<main id="main">\n' + body + '</main>\n' + FOOTER +
            '</body>\n</html>\n')

HOME = (
    '<section class="hero"><span class="watermark" aria-hidden="true">é</span><div class="wrap">\n' +
    '<p class="kicker">No sign on the door · Santa Rosa, California</p>\n' +
    '<h1>Find the wine bar through the bakery.</h1>\n' +
    '<p class="lede">Twenty-odd seats, black-and-white mosaic floors, wine by the glass — in the ' +
    'room next to Goguette Bread. No sign, no sandwich board, no rush to turn tables. Open ' +
    'Wednesday through Saturday, 1:30 to 9.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/contact">Reserve a table</a>' +
    '<a class="btn ghost" href="/menu">See the menu</a></div>\n' +
    '<p class="note"><b>Enter through the bakery</b> on Montgomery Drive and ask about seating — ' +
    'some tables stay open for walk-ins.</p>\n</div></section>\n' +
    '<section class="band"><div class="wrap">\n' +
    '<p class="kicker">What you’ll find</p>\n' +
    '<h2>A short list, chosen to be drunk.</h2>\n' +
    '<p class="lede2">"The idea is to keep it simple, not overwhelm people." Everything here comes ' +
    'from that one sentence — a handful of bottles, the bakery’s bread, and time to linger.</p>\n' +
    '<div class="cards">\n' +
    '<div class="card"><span class="tag">Drink</span><h3>The wine list</h3>\n' +
    '<p>Six or seven French and Sonoma County wines chosen for easy drinkability — mostly $10 to $14 ' +
    'a glass. Champagne and bubbles, fruity Gamay served cold, rosé, and a couple of whites.</p>\n' +
    '<a class="more" href="/the-wine-list">Read the list →</a></div>\n' +
    '<div class="card"><span class="tag">Eat</span><h3>Bread &amp; board</h3>\n' +
    '<p>A basket of assorted breads with French salted butter, charcuterie, ham-and-cheese or ' +
    'ham-and-butter baguette sandwiches — and a fougasse made for this room alone.</p>\n' +
    '<a class="more" href="/bread-and-board">See what’s on →</a></div>\n' +
    '<div class="card"><span class="tag">Linger</span><h3>The room</h3>\n' +
    '<p>Opened October 22, 2026 by bakers Najine Shariat and Nas Salamati — built from Parisian ' +
    'memories, antique mirrors, iron tables from France, and pews from a Portuguese church.</p>\n' +
    '<a class="more" href="/the-story">Read our story →</a></div>\n' +
    '</div></div></section>\n' +
    '<section class="band quoteband"><div class="wrap">\n' +
    '<blockquote>"This is just a place to be and in the moment, to be transported somewhere else ' +
    '— and then walk out and go on with your life."</blockquote>\n' +
    '<p class="att">Najine Shariat · Sonoma Magazine, November 2026</p>\n</div></section>\n' +
    '<section class="band"><div class="wrap visitgrid">\n' +
    '<div class="visitinfo">\n<h2>Find us</h2>\n' +
    '<address>' + ADDR_FULL + '</address>\n' +
    '<p class="hoursline">' + HOURS_LINE + ' · closed Sunday–Tuesday</p>\n' +
    '<ol><li>Park yourself on Montgomery Drive, next to Goguette Bread.</li>' +
    '<li>There is no sign on the wine-bar door — that’s on purpose.</li>' +
    '<li>Enter through the bakery and ask about seating.</li>' +
    '<li>Reserve ahead by email if the evening matters to you.</li></ol>\n' +
    '<div class="ctarow"><a class="btn" href="mailto:' + EMAIL + '?subject=Table%20at%20Bistroquette">Email to reserve</a></div>\n' +
    '</div>\n' +
    '<div class="mapwrap"><iframe src="' + MAP_EMBED + '" title="Map: ' + NAME + ', ' + ADDR1 + ', Santa Rosa" loading="eager" referrerpolicy="no-referrer-when-downgrade"></iframe>' +
    '<p class="mapnote">The room adjoins the bakery at the same address.</p></div>\n' +
    '</div></section>\n' +
    '<div class="award"><p><b>"Best Secret Spot"</b> · the best new Sonoma County restaurants of 2026 — The Press Democrat, November 2026</p></div>\n')

MENU = (
    '<section class="hero"><span class="watermark" aria-hidden="true">é</span><div class="wrap">\n' +
    '<p class="kicker">Menu</p>\n<h2>Small on purpose.</h2>\n' +
    '<p class="lede">The menu leans on the bakery next door and stops there — bread, board, a few ' +
    'bottles, something sweet at the end. "The idea is to keep it simple, not overwhelm people."</p>\n' +
    '<div class="ctarow"><a class="btn" href="/contact">Reserve a table</a>' +
    '<a class="btn ghost" href="/the-wine-list">Wine list in detail</a></div>\n</div></section>\n' +
    '<section class="band"><div class="wrap menocard">\n' +
    '<div class="menugroup"><h3>Drink</h3>\n' +
    '<p class="intro">Six or seven French and Sonoma County wines, chosen for easy drinkability — ' +
    'mostly <b>$10 to $14 a glass</b>. Champagne and other sparkling, fruity red Gamay served ' +
    'chilled, rosé, and a couple of whites. <a class="grouplink" href="/the-wine-list">The full list →</a></p></div>\n' +
    '<div class="menugroup"><h3>Eat</h3>\n' +
    '<p class="intro">Everything is built from what the bakery turns out next door. ' +
    '<a class="grouplink" href="/bread-and-board">Bread &amp; board in detail →</a></p>\n' +
    '<div class="mrow"><div><span class="mname">Basket of assorted breads</span>\n' +
    '<p class="mdesc">Whatever the ovens made that day, with French salted butter.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Charcuterie</span>\n' +
    '<p class="mdesc">A simple board to share, made for a glass of Gamay.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Baguette sandwiches</span>\n' +
    '<p class="mdesc">Ham and cheese, or ham and butter. The two options, because two is enough.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Fougasse</span>\n' +
    '<p class="mdesc">Green olive and roasted sweet pepper — baked especially for the wine bar.</p></div></div></div>\n' +
    '<div class="menugroup"><h3>To finish</h3>\n' +
    '<div class="mrow"><div><span class="mname">Custard-style ice cream</span>\n' +
    '<p class="mdesc">From the bakery, by the cup — or as an affogato with espresso.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Apple juice</span>\n' +
    '<p class="mdesc">For the kids. Children are welcome here.</p></div></div></div>\n' +
    '<p class="smallcaps-note">Order at the small window looking into the bakery. ' +
    'Open ' + HOURS_LINE + '.</p>\n' +
    '</div></section>\n')

WINE = (
    '<section class="band"><div class="wrap menocard">\n' +
    '<p class="kicker">The wine list</p>\n' +
    '<h2>Six or seven bottles. That’s the whole list.</h2>\n' +
    '<p class="lede2">Chosen for easy drinkability, not for length — mostly $10 to $14 a glass. ' +
    'France and Sonoma County, nothing that makes you work at it.</p>\n' +
    '<div class="mrow"><div><span class="mname">Champagne &amp; other sparkling</span>\n' +
    '<p class="mdesc">For arrivals, toasts, and ordinary Wednesdays alike.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Gamay</span>\n' +
    '<p class="mdesc">Fruity red, served chilled — the house idea of a wine-bar glass.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Rosé</span>\n' +
    '<p class="mdesc">On the list because afternoons exist.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Chardonnay</span>\n' +
    '<p class="mdesc">From Burgundy — usually there, usually the white with the bread basket.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Sauvignon Blanc</span>\n' +
    '<p class="mdesc">Grown in Sonoma County, close to home.</p></div></div>\n' +
    '<p class="smallcaps-note">Bottles rotate; the idea doesn’t — a few wines that taste good ' +
    'right now, served the way they would be in Paris: with bread, slowly. Most glasses $10–$14.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/contact">Reserve a table</a></div>\n' +
    '</div></section>\n')

BOARD = (
    '<section class="band"><div class="wrap menocard">\n' +
    '<p class="kicker">Bread &amp; board</p>\n' +
    '<h2>The bakery next door, at your table.</h2>\n' +
    '<p class="lede2">Bread has the starring role — it would be strange if it didn’t. Everything ' +
    'below comes from the ovens you’ll walk past to get here.</p>\n' +
    '<div class="mrow"><div><span class="mname">Basket of assorted breads</span>\n' +
    '<p class="mdesc">The day’s loaves, sliced, with French salted butter.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Charcuterie</span>\n' +
    '<p class="mdesc">A board for the middle of the table and the long conversation.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Baguette sandwich — ham and cheese</span>\n' +
    '<p class="mdesc">Or ham and butter. Order one, eat it slowly.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Green olive &amp; roasted sweet pepper fougasse</span>\n' +
    '<p class="mdesc">Made especially for the wine bar — you won’t find this one in the bakery case.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Custard-style ice cream, by the cup or affogato</span>\n' +
    '<p class="mdesc">The bakery’s, with espresso poured over at the counter.</p></div></div>\n' +
    '<div class="mrow"><div><span class="mname">Apple juice</span>\n' +
    '<p class="mdesc">For children, who are welcome at the wine bar.</p></div></div>\n' +
    '<p class="smallcaps-note">Order at the small window into the bakery — casual by design. ' +
    'Open ' + HOURS_LINE + '.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/contact">Reserve a table</a></div>\n' +
    '</div></section>\n')

STORY = (
    '<section class="hero"><span class="watermark" aria-hidden="true">é</span><div class="wrap">\n' +
    '<p class="kicker">Our story</p>\n' +
    '<h2>There was no sign, because the feeling was the point.</h2>\n' +
    '<p class="lede">Bistroquette de Goguette opened Thursday, October 22, 2026 in the room adjoining ' +
    'Goguette Bread — the wine bar Najine Shariat wanted for Santa Rosa, modeled on the Paris ' +
    'neighborhood bars of her childhood.</p>\n</div></section>\n' +
    '<section class="band"><div class="wrap prose">\n' +
    '<p>Najine Shariat and her husband Nas Salamati bake at Goguette Bread. The room next door was ' +
    'supposed to become a bigger production kitchen — at least that was Nas’s plan. Najine had ' +
    'something else in mind: a place like the ones she grew up with, where families sat for hours ' +
    'over bread, cheese and a glass of wine without anyone watching the clock.</p>\n' +
    '<blockquote>"I really wanted this for me."</blockquote>\n' +
    '<p>She decided in August to build it — a tribute to her parents and the evenings her family ' +
    'spent in those bars, after her mother died in May. "I had to do something," she said.</p>\n' +
    '<h2>Every piece has a story</h2>\n' +
    '<p>The room is dressed like the memory it came from:</p>\n' +
    '<ul>\n' +
    '<li>Black-and-white mosaic floor tiles, dim lighting, and long banquettes built for lingering.</li>\n' +
    '<li>Walls painted a hard-to-pin-down shade between dark forest green and midnight blue — the color of the bars she remembers, or close to it.</li>\n' +
    '<li>Mismatched antique mirrors brought back from Southern California, strapped to the roof of her car.</li>\n' +
    '<li>Impossibly heavy wrought-iron bistro tables shipped from France.</li>\n' +
    '<li>Upholstered wooden church pews, donated and installed by members of a Portuguese church.</li>\n' +
    '<li>Najine’s sister’s original artwork on the walls.</li>\n' +
    '</ul>\n' +
    '<h2>How it works</h2>\n' +
    '<p>There is no sign on the door and no sandwich board outside — the bar is hidden in plain ' +
    'sight, known to bakery regulars and by word of mouth. Orders go through a small window into ' +
    'the bakery. The owners stop by to talk with friends, but they spend most of their time in the ' +
    'ovens, so the room runs at its own pace. Nobody is turned out.</p>\n' +
    '<blockquote>"If you know, you know."</blockquote>\n' +
    '<p>The Press Democrat’s dining editor called it <b>"Best Secret Spot"</b> in its roundup of ' +
    'the year’s best new Sonoma County restaurants (November 2026). "Something almost unheard of ' +
    'in the United States: Who has three hours to drink wine and eat bread?" Najine built a place ' +
    'where the answer can be yes.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/contact">Reserve a table</a>' +
    '<a class="btn ghost" href="/menu">See the menu</a></div>\n' +
    '</div></section>\n')

CONTACT = (
    '<section class="band"><div class="wrap">\n' +
    '<p class="kicker">Visit &amp; reserve</p>\n' +
    '<h2>Enter through the bakery.</h2>\n' +
    '<div class="visitgrid" style="margin-top:26px">\n' +
    '<div class="visitinfo">\n' +
    '<h3>Where</h3>\n<address>' + ADDR_FULL + '<br>inside / adjoining Goguette Bread — no sign on the wine-bar door</address>\n' +
    '<h3>Hours</h3>\n<p class="hoursline">' + HOURS_LINE + '<br>Closed Sunday through Tuesday</p>\n' +
    '<h3>Getting a table</h3>\n<ol>\n' +
    '<li>Reservations are recommended — email <a href="mailto:' + EMAIL + '">' + EMAIL + '</a>.</li>\n' +
    '<li>Some tables stay open for walk-ins; ask at the bakery counter.</li>\n' +
    '<li>For parties of six or more, email ahead.</li>\n' +
    '<li>Children are welcome; apple juice is on the menu.</li></ol>\n' +
    '<h3>Or send a note</h3>\n' +
    '<form class="cform" action="/contact" method="post" accept-charset="utf-8">\n' +
    '<label for="f-name">Your name</label>\n' +
    '<input id="f-name" name="name" type="text" autocomplete="name" required>\n' +
    '<label for="f-contact">Email (so we can answer)</label>\n' +
    '<input id="f-contact" name="contact" type="email" autocomplete="email" required>\n' +
    '<label for="f-msg">Your message — dates, party size, anything we should know</label>\n' +
    '<textarea id="f-msg" name="message" required></textarea>\n' +
    '<button class="btn" type="submit">Send</button>\n' +
    '</form>\n' +
    '<p class="smallcaps-note">Messages reach the bistro by email. For a same-week reservation, ' +
    'emailing ' + EMAIL + ' directly is fastest.</p>\n' +
    '</div>\n' +
    '<div class="mapwrap"><iframe src="' + MAP_EMBED + '" title="Map: ' + NAME + ', ' + ADDR1 + ', Santa Rosa" loading="eager" referrerpolicy="no-referrer-when-downgrade"></iframe>' +
    '<p class="mapnote">Look for the bakery — the wine-bar door is the unmarked one.</p></div>\n' +
    '</div></div></section>\n')

PRIVACY = (
    '<section class="band"><div class="wrap prose">\n' +
    '<p class="kicker">Privacy</p>\n<h2>What this site knows about you</h2>\n' +
    '<p>Almost nothing, by design. This site sets no cookies, runs no third-party scripts, and ' +
    'places no advertising. Pages load from the bistro’s own files.</p>\n' +
    '<p>What you send through the contact form — your name, your email address, and your message ' +
    '— is delivered by email to the owners of Bistroquette de Goguette so they can answer you. ' +
    'It is not sold, shared, or used for anything else. Server logs keep a visit record for ' +
    'operations only.</p>\n' +
    '<p>Questions about this page? Email <a href="mailto:' + EMAIL + '">' + EMAIL + '</a>.</p>\n' +
    '<p class="smallcaps-note">Last updated ' + BUILT + '.</p>\n' +
    '</div></section>\n')

FOUNDFOUR = (
    '<section class="band"><div class="wrap prose">\n' +
    '<p class="kicker">404</p>\n<h2>Not this door.</h2>\n' +
    '<p>The page you were looking for isn’t here — and this being Bistroquette, there probably ' +
    'wasn’t a sign on it either. Try the menu, the story, or the road back.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/">Back home</a>' +
    '<a class="btn ghost" href="/menu">See the menu</a>' +
    '<a class="btn ghost" href="/contact">Visit &amp; reserve</a></div>\n' +
    '</div></section>\n')

THANKS = (
    '<section class="band"><div class="wrap prose">\n' +
    '<p class="kicker">Sent</p>\n<h2>Your note is on its way to the bakery.</h2>\n' +
    '<p>Thank you for writing. The owners answer between bakes — if a table this week matters, ' +
    'emailing <a href="mailto:' + EMAIL + '">' + EMAIL + '</a> directly is fastest.</p>\n' +
    '<div class="ctarow"><a class="btn" href="/">Back home</a></div>\n' +
    '</div></section>\n')

PAGES = [
    ("/", "index", "Bistroquette de Goguette — Hidden Wine Bar in Santa Rosa, CA",
     "A 20-seat hidden wine bar adjoining Goguette Bread at 59 Montgomery Drive, Santa Rosa. Six or seven French and Sonoma wines by the glass, the bakery’s bread, and nowhere to be. Open Wed–Sat, 1:30–9 pm.",
     HOME, [ld_bar(), ld_faq(HOME_FAQ), ld_breadcrumb([("Home", "/")])]),
    ("/menu", "menu", "The Menu — Wine, Bread & Board | Bistroquette de Goguette, Santa Rosa",
     "The short menu of Bistroquette de Goguette: six or seven wines by the glass, bread baskets with French salted butter, charcuterie, baguette sandwiches, and a fougasse made for the wine bar.",
     MENU, [ld_service("Wine, bread and board menu", "Menu",
            "A deliberately short menu: six or seven French and Sonoma wines, mostly $10 to $14 a glass, with the bakery’s bread, charcuterie, baguette sandwiches and a wine-bar fougasse.", "/menu"),
           ld_breadcrumb([("Home", "/"), ("Menu", "/menu")])]),
    ("/the-wine-list", "the-wine-list", "The Wine List — French & Sonoma Wines by the Glass | Bistroquette de Goguette, Santa Rosa",
     "Six or seven French and Sonoma County wines chosen for easy drinkability, mostly $10 to $14 a glass: Champagne and sparkling, chilled Gamay, rosé, Burgundy Chardonnay and Sonoma Sauvignon Blanc.",
     WINE, [ld_service("Wine list", "Wine service",
            "Six or seven French and Sonoma County wines by the glass, mostly $10 to $14 — Champagne and sparkling, fruity Gamay served chilled, rosé, Chardonnay from Burgundy, and a local Sauvignon Blanc.", "/the-wine-list"),
           ld_breadcrumb([("Home", "/"), ("The Menu", "/menu"), ("Wine list", "/the-wine-list")])]),
    ("/bread-and-board", "bread-and-board", "Bread Baskets, Charcuterie & Baguette Sandwiches | Bistroquette de Goguette, Santa Rosa",
     "Assorted breads with French salted butter, charcuterie, ham-and-cheese or ham-and-butter baguette sandwiches, and a green olive and roasted sweet pepper fougasse made for the wine bar.",
     BOARD, [ld_service("Bread and board", "Food service",
            "Baskets of the bakery’s assorted breads with French salted butter, charcuterie, baguette sandwiches, the wine-bar fougasse, and custard-style ice cream by the cup or as an affogato.", "/bread-and-board"),
           ld_breadcrumb([("Home", "/"), ("The Menu", "/menu"), ("Bread & board", "/bread-and-board")])]),
    ("/the-story", "the-story", "Our Story — A Hidden Parisian Wine Bar Built by Bakers | Bistroquette de Goguette",
     "How Goguette Bread’s owners turned the room next door into a 20-seat hidden wine bar, opened October 22, 2026 — mosaic floors, French bistro tables, church pews, and a tribute to Paris evenings.",
     STORY, [ld_bar(), ld_breadcrumb([("Home", "/"), ("Our Story", "/the-story")])]),
    ("/contact", "contact", "Visit & Reserve — Bistroquette de Goguette, 59 Montgomery Drive, Santa Rosa",
     "Enter through Goguette Bread at 59 Montgomery Drive and ask about seating. Open Wed–Sat 1:30–9 pm; reservations recommended by email; walk-in tables available.",
     CONTACT, [ld_faq(CONTACT_FAQ), ld_breadcrumb([("Home", "/"), ("Visit & Reserve", "/contact")])]),
    ("/privacy", "privacy", "Privacy — Bistroquette de Goguette, Santa Rosa",
     "No cookies, no third-party scripts, no advertising. Contact-form notes go by email to the bistro’s owners and nowhere else.",
     PRIVACY, [{"@context": O_G, "@type": "WebPage", "name": "Privacy — " + NAME,
                "url": ORIGIN + "/privacy", "description": "What this site collects: form messages only, delivered to the owners by email."},
               ld_breadcrumb([("Home", "/"), ("Privacy", "/privacy")])]),
    ("/404", "404", "Page Not Found — Bistroquette de Goguette",
     "This page isn’t part of the wine bar’s site. Find the menu, the story, or the way back home.",
     FOUNDFOUR, []),
    ("/thanks", "thanks", "Message Sent — Bistroquette de Goguette",
     "Your contact-form note is on its way to the bistro’s owners. For a same-week reservation, email works fastest.",
     THANKS, []),
]

for path, fname, title, desc, body, ld in PAGES:
    html = page(path, title, desc, body, ld)
    with open(os.path.join(PUB, fname + ".html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("page", fname + ".html", os.path.getsize(os.path.join(PUB, fname + ".html")), "bytes")

with open(os.path.join(PUB, "style.css"), "w", encoding="utf-8") as f:
    f.write(CSS)
print("style.css", os.path.getsize(os.path.join(PUB, "style.css")), "bytes")

sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
core = [p for p, *_ in PAGES if p not in ("/404", "/thanks")]
for p in core:
    sitemap += '  <url><loc>' + ORIGIN + p + '</loc><lastmod>' + BUILT + '</lastmod></url>\n'
sitemap += "</urlset>\n"
with open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap)
print("sitemap.xml", len(core), "core urls")

with open(os.path.join(PUB, "robots.txt"), "w", encoding="utf-8") as f:
    f.write("User-agent: *\nAllow: /\nDisallow: /open\nDisallow: /pixel.gif\n\nSitemap: " + ORIGIN + "/sitemap.xml\n")

FAVICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' +
    '<rect width="64" height="64" rx="8" fill="#0f181d"/>' +
    '<path d="M17 10h30l-3 20a8.5 8.5 0 0 1-8 7.2V48h9v5H23v-5h9v-10.8a8.5 8.5 0 0 1-8-7.2z" fill="#f2ecdd"/>' +
    '<rect x="17" y="10" width="30" height="8" fill="#6f2b35"/>' +
    '<rect x="8" y="57" width="8" height="7" fill="#f5f1e6"/><rect x="24" y="57" width="8" height="7" fill="#f5f1e6"/>' +
    '<rect x="40" y="57" width="8" height="7" fill="#f5f1e6"/><rect x="16" y="50" width="8" height="7" fill="#f5f1e6"/>' +
    '<rect x="32" y="50" width="8" height="7" fill="#f5f1e6"/><rect x="48" y="50" width="8" height="7" fill="#f5f1e6"/>' +
    '</svg>\n')
with open(os.path.join(PUB, "favicon.svg"), "w", encoding="utf-8") as f:
    f.write(FAVICON)
print("favicon.svg written")
print("BUILD OK — 9 pages + css + sitemap + robots + favicon")
