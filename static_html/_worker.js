const retiredPaths = new Set(["/games/chess", "/games/dta-6", "/games/epic-mine", "/games/five-nights-at-candys", "/games/five-nights-at-cat-freddy", "/games/granny", "/games/granny-2", "/games/idle-vlogger", "/games/jelly-car-simulator", "/games/obby-but-youre-on-a-bike", "/games/obby-draw-and-jump", "/games/obby-find-100-cats", "/games/obby-find-sprunki", "/games/obby-parkour-lava", "/games/obby-prison-escape", "/games/only-up-obby", "/games/rainbow-obby-parkour", "/games/survival-race", "/games/tb-world"]);
const markdownEnabled = true;
const markdownPageMap = {
  '/': '/md/index.md',
  '/games': '/md/games.md',
  '/about': '/md/about.md',
  '/contact': '/md/contact.md',
  '/privacy': '/md/privacy.md',
  '/terms': '/md/terms.md',
  '/editorial-policy': '/md/editorial-policy.md',
};

function resolveMarkdownAsset(pathname) {
  if (markdownPageMap[pathname]) {
    return markdownPageMap[pathname];
  }
  if (/^\/best\/[a-z0-9-]+$/.test(pathname)) {
    return '/md' + pathname + '.md';
  }
  if (/^\/categories\/[a-z0-9-]+$/.test(pathname)) {
    return '/md' + pathname + '.md';
  }
  return null;
}

function acceptsMarkdown(request) {
  const accept = (request.headers.get('Accept') || '').toLowerCase();
  if (!accept.includes('text/markdown')) {
    return false;
  }
  if (!accept.includes('text/html')) {
    return true;
  }
  return accept.indexOf('text/markdown') < accept.indexOf('text/html');
}

const AGENT_LINK_HEADER = '</llms.txt>; rel="alternate"; type="text/markdown", </sitemap.xml>; rel="sitemap"';

function appendVaryAccept(headers) {
  const existing = headers.get('Vary');
  if (!existing) {
    headers.set('Vary', 'Accept');
  } else if (!existing.toLowerCase().split(',').map((part) => part.trim()).includes('accept')) {
    headers.set('Vary', `${existing}, Accept`);
  }
}

function appendAgentLink(headers) {
  if (!headers.get('Link')) {
    headers.set('Link', AGENT_LINK_HEADER);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const normalized = url.pathname === '/' ? '/' : url.pathname.replace(/\/+$/, '').replace(/\.html$/, '');

    if (retiredPaths.has(normalized)) {
      const page = await env.ASSETS.fetch(new Request(new URL('/404', url), {method: 'GET'}));
      const headers = new Headers(page.headers);
      headers.set('Cache-Control', 'no-store');
      headers.set('CDN-Cache-Control', 'no-store');
      headers.set('Cloudflare-CDN-Cache-Control', 'no-store');
      headers.set('X-Robots-Tag', 'noindex, follow');
      headers.delete('ETag');
      headers.delete('Age');
      return new Response(request.method === 'HEAD' ? null : page.body, {
        status: 404,
        statusText: 'Not Found',
        headers,
      });
    }

    if (markdownEnabled && (request.method === 'GET' || request.method === 'HEAD')) {
      const mdAsset = resolveMarkdownAsset(normalized);
      if (mdAsset) {
        if (acceptsMarkdown(request)) {
          const mdResponse = await env.ASSETS.fetch(new Request(new URL(mdAsset, url), {method: 'GET'}));
          if (mdResponse.ok) {
            const headers = new Headers(mdResponse.headers);
            headers.set('Content-Type', 'text/markdown; charset=utf-8');
            headers.delete('X-Robots-Tag');
            appendVaryAccept(headers);
            appendAgentLink(headers);
            return new Response(request.method === 'HEAD' ? null : mdResponse.body, {
              status: 200,
              headers,
            });
          }
        }
        const assetResponse = await env.ASSETS.fetch(request);
        const headers = new Headers(assetResponse.headers);
        appendVaryAccept(headers);
        appendAgentLink(headers);
        return new Response(request.method === 'HEAD' ? null : assetResponse.body, {
          status: assetResponse.status,
          statusText: assetResponse.statusText,
          headers,
        });
      }
    }

    return env.ASSETS.fetch(request);
  },
};
