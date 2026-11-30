# DEPLOY — bistroquette-de-goguette

Bistroquette de Goguette — hidden Parisian-style wine bar, 59 Montgomery Drive, Santa Rosa CA 95404 (adjoins Goguette Bread; owners Najine Shariat + Nas Salamati per press). Built 2026-11-30 for card t_c31ea557; facts-only from press grounding (grounding.json + check_facts.py; zero ungrounded claims — hours deliberately omitted, no phone line verified → zero tel links, contact = email only).

## Identity & product
- 9 template-v2 pages: index / menu / the-wine-list / bread-and-board / the-story / contact / privacy / 404 / thanks + style.css, og.png (1200px), favicon.svg, pixel.gif, sitemap.xml, robots.txt.
- Letterpress ink-and-paper identity; "no sign on the door" is the brand hook (press-verified fact, not a banner).
- Demo host carries noindex/nofollow on every page; canonical/og:url/sitemap pinned to the -demo origin.
- Shop-identity-only copy (no builder names; OnSmalltalk Media appears nowhere client-facing on the site).

## Railway (co-host pattern — account project cap hit 2026-11-23)
- Project: "amar" dead-shell co-host project 5be9a2cb-4597-48ed-9368-e8fb587aa71b (env f96cf84f-dc58-422f-af76-fa6d5e9e79e1), workspace "Ramon Leon's Projects".
- Service: bistroquette-de-goguette, id 92552a85-fe2d-4054-b3ef-fd2cac8aca32 (serviceCreate GraphQL inside the shell project; static Node co-host).
- Domain: 1d5ca39e-0b67-44bd-99ce-eba74b2191a4 → https://bistroquette-de-goguette-demo.up.railway.app (renamed via `railway domain update <id> --domain bistroquette-de-goguette` → -demo suffix).
- Latest deployment: 80e66551-967b-45c2-ac7a-10312bd006de SUCCESS (canonical relay build). History: 0b04ff9c initial, a8a32a9b Brevo v3 key fix, 0720f14e canonical relay, 80e66551 502-copy owner-email fix.
- Teardown rule for co-hosted service: GraphQL serviceDelete / `railway service delete -s <id> -y` — NEVER project delete (siblings share the shell).

## Env
- BREVO_API_KEY (set via `railway variable set --stdin`, extracted from xkeysib onward per label-prefix trap rule; sha256[:16] fingerprint matched working sibling). Readback valueless by design.

## Form relay (server.js)
- POST /contact → Brevo HTTP API v3 (fetch api.brevo.com/v3/smtp/email, header `api-key:`) — SMTP dead from Railway egress.
- v3 sender/replyTo/to use `email:` keys (legacy `address:` keys → 400 missing_parameter, proven this run).
- TO default = lane inbox jarvis+websites@onsmalltalk.com at demo stage (MAIL_TO env flips to owner mailbox at delivery); 502 fallback copy prints OWNER_EMAIL (info@goguettebread.com) only — never the lane mailbox (client-facing dynamic copy rule).
- Subject "<BRAND> — site contact form"; conditional replyTo (omitted when visitor email blank); 303 → /thanks on success.
- Funnel canon: /open pixel logs `OPEN <label> {"t":...,"ua":...,"ts":<ISO>}` via URLSearchParams (no req.query); utm_ GETs log CLICK. Pixel contract verified: GET /open?t=<token> → 200 image/gif 43 B.

## Acceptance evidence (2026-11-30)
- `python3 /Users/rleon/sites/_verify.py public <origin>` → PASS (fail [], warn []).
- Route walk: 16 routes 200 incl /404 (200) + /open pixel 200 image/gif len 43; live==local sha256 parity 14/14 assets.
- render_sweep.py: 18 shots (9 routes × desktop 1280 + mobile 390) — 0 overflow, headers visible, console clean.
- Vision battery (shots/vision_battery.py → shots/vision-results.json): 19 results, 9 DEFECTS flags — ALL adjudicated FALSE via live-DOM rect probes at both viewports + 5 native-resolution PIL crops + vision re-read (scaled-fullpage false-claim family). Zero patches owed.
- Form relay proof: POST → 303 + MAILSENT; email read back in jarvis lane inbox ("Lane Form Test 4" matches Name/Email-or-phone/Message precedent format).

## Pitch (t1 sent 2026-11-30 08:32 PT)
- v7 arm (coin sha256(slug)%2 = 1): "Website demo for Bistroquette de Goguette" → info@goguettebread.com, msg <179605635975.5044.5907172893418939519@onsmalltalk.com>, registry line 11293, token bistroquette-de-goguette-t1, offer founder bundle $249 once + $39/mo after 31-day trial (pay.stripe links table founder_bundle active).
- Ladder: t2 seat t_a6ea535f due 2026-12-07 (SCHEDULED_UNTIL 2026-12-07T07:30:00-08:00), t3 2026-12-14, t4 +15 biz days. Pilot row v7/pending/mature 2026-12-14 (age 39d brand_new; anchor = press grand opening 2026-10-22 — bar owns no domain to RDAP).

## Repo
- github.com/gnaritas/bistroquette-de-goguette (public, no secrets; main = 545ebd6+). Push only lane dirs.
