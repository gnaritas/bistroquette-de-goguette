// Bistroquette de Goguette — static server + contact-form relay via Brevo HTTP API.
// Same proven pattern as ampersand-grand-rapids (2026-11-30).
// Funnel canon (websites-build 2026-11-28): URLSearchParams — never req.query; OPEN only on /open.
const http = require('http');
const fs = require('fs');
const path = require('path');

const PUBLIC = path.join(__dirname, 'public');
const PORT = process.env.PORT || 8080;
const SITE = 'bistroquette-de-goguette';
const BRAND = 'Bistroquette de Goguette';
const TO = process.env.MAIL_TO || ('jarvis+websites@' + 'onsmalltalk.com'); // demo stage: lane inbox; at delivery set MAIL_TO to the shop inbox
const FROM = process.env.MAIL_FROM || ('jarvis+websites@' + 'onsmalltalk.com'); // Brevo-verified alias
const OWNER_EMAIL = 'info@goguettebread.com'; // published on the owners' own contact page — printed on client-facing fallback copy only
const PIXEL_GIF = fs.readFileSync(path.join(PUBLIC, 'pixel.gif')); // 1x1, file is truth

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.gif': 'image/gif',
  '.jpg': 'image/jpeg',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.ico': 'image/x-icon',
};

function ext(p) { return path.extname(p).toLowerCase(); }

function serveStatic(req, res) {
  let p = decodeURIComponent(req.url.split('?')[0]);
  let file = path.join(PUBLIC, p === '/' ? 'index.html' : p);
  if (!file.startsWith(PUBLIC)) { res.writeHead(403); return res.end(); }
  if (!path.extname(file) && !fs.existsSync(file)) file += '.html';
  let data;
  try { data = fs.readFileSync(file); }
  catch (e) {
    const err404 = fs.readFileSync(path.join(PUBLIC, '404.html'));
    res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(err404);
  }
  const type = MIME[ext(file)] || 'application/octet-stream';
  res.writeHead(200, { 'Content-Type': type });
  res.end(data);
}

// funnel event lines: `<EVENT> <label> {json}` — funnel_aggregate buckets by service name.
function logEvent(label, obj) {
  try { console.log(label + ' ' + SITE + ' ' + JSON.stringify(obj)); } catch (e) {}
}

function readBody(req, cb) {
  let body = '';
  req.on('data', (c) => { body += c; if (body.length > 1e6) req.destroy(); });
  req.on('end', () => cb(body));
}

function parseForm(body) {
  const out = {};
  body.split('&').forEach((kv) => {
    const i = kv.indexOf('=');
    if (i < 0) return;
    const k = decodeURIComponent(kv.slice(0, i).replace(/\+/g, ' '));
    const v = decodeURIComponent(kv.slice(i + 1).replace(/\+/g, ' '));
    if (['name', 'email', 'phone', 'contact', 'message'].includes(k)) out[k] = v.slice(0, 4000);
  });
  return out;
}

// Brevo HTTP API over 443 (direct SMTP from Railway egress is dead).
async function sendViaBrevo(payload) {
  const key = process.env.BREVO_API_KEY;
  if (!key) throw new Error('BREVO_API_KEY not set');
  const r = await fetch('https://api.brevo.com/v3/smtp/email', {
    method: 'POST',
    headers: { 'api-key': key, 'content-type': 'application/json', 'accept': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!r.ok) {
    const t = await r.text();
    throw new Error('Brevo ' + r.status + ' ' + t.slice(0, 300));
  }
  return r.json();
}

const server = http.createServer(async (req, res) => {
  res.setHeader('x-robots-tag', 'noindex, nofollow');
  const u = new URL(req.url, 'http://localhost');
  const sp = u.searchParams;
  // utm-tagged visits log a CLICK event; pixel opens log OPEN (token-joinable to pitch rows)
  if (req.method === 'GET' && u.pathname !== '/open' && [...sp.keys()].some((k) => k.startsWith('utm_'))) {
    logEvent('CLICK', { c: sp.get('utm_content') || '', path: u.pathname, ua: (req.headers['user-agent'] || '').slice(0, 60), ts: new Date().toISOString(), ip: (req.headers['x-forwarded-for'] || '').split(',')[0].trim(), ref: req.headers['referer'] || '' });
  }
  if (u.pathname === '/healthz') { res.writeHead(200, { 'Content-Type': 'text/plain' }); return res.end('ok'); }
  if (u.pathname === '/open') {
    logEvent('OPEN', { t: sp.get('t') || 'none', ua: (req.headers['user-agent'] || '').slice(0, 60), ts: new Date().toISOString(), ip: (req.headers['x-forwarded-for'] || '').split(',')[0].trim() });
    res.writeHead(200, { 'Content-Type': 'image/gif', 'Cache-Control': 'no-store, no-cache, must-revalidate', 'Content-Length': PIXEL_GIF.length });
    return res.end(PIXEL_GIF);
  }
  if (req.method === 'POST' && u.pathname === '/contact') {
    return readBody(req, async (body) => {
      const f = parseForm(body);
      const replyTo = (f.email || f.contact || '').trim();
      const subject = BRAND + ' — site contact form';
      const text = [
        'You got a contact-form note from your site:',
        '',
        'Name: ' + (f.name || 'unnamed'),
        'Email or phone: ' + (replyTo || 'not given'),
        '',
        'Message:',
        f.message || '(no message)',
        '',
        f.phone ? 'Phone: ' + f.phone : '',
      ].filter(Boolean).join('\n');
      try {
        await sendViaBrevo({
          sender: { name: BRAND, email: FROM },
          ...(replyTo ? { replyTo: { name: f.name || 'Visitor', email: replyTo } } : {}),
          to: [{ name: BRAND, email: TO }],
          subject,
          textContent: text,
          htmlContent: '<p><b>' + (f.name || 'unnamed') + '</b> &lt;' + replyTo + '&gt;</p><pre>' + (f.message || '') + '</pre>' + (f.phone ? '<p>Phone: ' + f.phone + '</p>' : ''),
        });
        console.log('MAILSENT', subject);
        res.writeHead(303, { Location: '/thanks' });
        res.end();
      } catch (err) {
        console.log('MAILERR', err.message);
        res.writeHead(502, { 'Content-Type': 'text/html; charset=utf-8' });
        res.end('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Message pending — Bistroquette de Goguette</title></head><body style="font-family:Georgia,serif;max-width:40em;margin:3em auto;padding:0 1em;line-height:1.6;color:#26231e;background:#f7f2e6"><p style="letter-spacing:.2em;text-transform:uppercase;color:#b28f52;font-size:.85em">Message pending</p><h1>Your message couldn\u2019t be delivered just now.</h1><p>Please try again, or email us directly at <a href="mailto:' + OWNER_EMAIL + '" style="color:#6f2b35">' + OWNER_EMAIL + '</a>.</p><p><a href="/contact" style="color:#6f2b35">Back to the contact form</a></p></body></html>');
      }
    });
  }
  serveStatic(req, res);
});

server.listen(PORT, () => console.log('listening on ' + PORT));
