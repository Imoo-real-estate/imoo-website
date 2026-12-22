// IMOO Real Estate site. Pages come from the GitHub repo (main branch), so a push publishes in ~5 minutes.
// Home page code (app.js, chat.js, style.css, logos) lives in KV under "pro:<path>".
const RAW = 'https://raw.githubusercontent.com/imoo-real-estate/imoo-website/main/';
const HOST = 'imoo-real-estate.com';
const T = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'text/javascript; charset=utf-8', json: 'application/json; charset=utf-8', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', txt: 'text/plain; charset=utf-8', xml: 'application/xml; charset=utf-8', md: 'text/markdown; charset=utf-8' };
const KV_FILES = new Set(['/style.css', '/app.js', '/chat.js', '/favicon.svg', '/IMOO-horizontal-white-transparent.svg', '/IMOO-horizontal-navy-transparent.svg']);
const REPO_FILES = { '/': 'site/index.html', '/data.json': 'site/data.json', '/projects.md': 'site/projects.md', '/sitemap.xml': 'sitemap.xml', '/robots.txt': 'robots.txt', '/llms.txt': 'llms.txt', '/compare': 'index.html', '/en/': 'en/index.html' };
const csp = (script, frame) => `default-src 'self'; script-src 'self'${script} https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' https: data:; ${frame}connect-src 'self' https://cloudflareinsights.com; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'; upgrade-insecure-requests`;
const CSP_HOME = csp('', '');
const CSP_PAGE = csp(" 'unsafe-inline'", 'frame-src https://maps.google.com https://www.google.com https://www.youtube-nocookie.com; ');
const SEC = {
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'x-content-type-options': 'nosniff',
  'x-frame-options': 'DENY',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
  'cross-origin-opener-policy': 'same-origin',
};
const NOT_FOUND = '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>الصفحة مش موجودة | IMOO</title><p style="font-family:system-ui;padding:40px">الصفحة دي مش موجودة. <a href="/">ارجع للرئيسية</a></p></html>';

function repoFile(path) {
  if (Object.hasOwn(REPO_FILES, path)) return REPO_FILES[path];
  if (/^\/(en\/)?[pdc]\/[a-z0-9-]+\/$/.test(path)) return path.slice(1) + 'index.html';
  if (/^\/assets\/[\w-]+\.(svg|png|jpg)$/.test(path) || /^\/social\/posts\/[\w-]+\.jpg$/.test(path)) return path.slice(1);
  return null;
}
// Repo first (edge-cached 5 minutes). If GitHub fails, serve the last copy saved in KV.
async function fromRepo(file, env, ctx) {
  const key = 'repo:' + file;
  try {
    const r = await fetch(RAW + file, { cf: { cacheEverything: true, cacheTtlByStatus: { '200-299': 300, '404': 60, '500-599': 0 } } });
    if (r.ok) {
      const buf = await r.arrayBuffer();
      if (/\.(html|json|md|xml|txt)$/.test(file)) ctx.waitUntil(save(env, key, buf));
      return buf;
    }
    if (r.status === 404) return null;
  } catch {}
  return env.FILES.get(key, { type: 'arrayBuffer' });
}
// Refresh each saved copy at most once a week to stay inside KV write limits.
async function save(env, key, buf) {
  try {
    const { metadata } = await env.FILES.getWithMetadata(key, { type: 'stream', cacheTtl: 3600 });
    if (metadata && Date.now() - metadata.t < 7 * 864e5) return;
    await env.FILES.put(key, buf, { metadata: { t: Date.now() } });
  } catch {}
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    let path = url.pathname;
    if (path === '/api/chat' || path === '/api/lead') return env.API.fetch(req);
    if (url.hostname !== HOST) return Response.redirect('https://' + HOST + path + url.search, 301);
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', { status: 405, headers: { allow: 'GET, HEAD', ...SEC } });
    // One address per page
    let clean = path.replace(/\/index\.html$/, '/');
    if (/^\/(en|(en\/)?[pdc]\/[a-z0-9-]+)$/.test(clean)) clean += '/';
    if (clean === '/compare/') clean = '/compare';
    if (clean !== path) return Response.redirect(url.origin + clean + url.search, 301);

    let body = null, name = path;
    if (KV_FILES.has(path)) body = await env.FILES.get('pro:' + path, { type: 'arrayBuffer', cacheTtl: 60 });
    else {
      const file = repoFile(path);
      if (file) { name = file; body = await fromRepo(file, env, ctx); }
      if (body == null && path === '/') body = await env.FILES.get('pro:/index.html', { type: 'arrayBuffer', cacheTtl: 60 });
      if (body == null && path === '/data.json') body = await env.FILES.get('pro:/data.json', { type: 'arrayBuffer', cacheTtl: 60 });
    }
    if (body == null) return new Response(req.method === 'HEAD' ? null : NOT_FOUND, { status: 404, headers: { 'content-type': T.html, 'cache-control': 'no-store', 'content-security-policy': CSP_HOME, ...SEC } });
    const ext = name.split('.').pop();
    const age = ext === 'html' || ext === 'json' ? 300 : 3600;
    return new Response(req.method === 'HEAD' ? null : body, { headers: { 'content-type': T[ext], 'cache-control': `public, max-age=${age}`, 'content-security-policy': path === '/' ? CSP_HOME : CSP_PAGE, ...SEC } });
  },
};
