"""Generate Cloudflare Pages edge routes for retired games and Markdown negotiation."""
import json
import re
from pathlib import Path


MARKDOWN_EDGE_ROUTES = [
    "/",
    "/games",
    "/about",
    "/contact",
    "/privacy",
    "/terms",
    "/editorial-policy",
    "/best/*",
    "/categories/*",
]

WORKER_SOURCE = """const retiredPaths = new Set(__RETIRED_PATHS__);
const markdownEnabled = __MARKDOWN_ENABLED__;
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
  if (/^\\/best\\/[a-z0-9-]+$/.test(pathname)) {
    return '/md' + pathname + '.md';
  }
  if (/^\\/categories\\/[a-z0-9-]+$/.test(pathname)) {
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
    const normalized = url.pathname === '/' ? '/' : url.pathname.replace(/\\/+$/, '').replace(/\\.html$/, '');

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
"""


def write_retired_game_routes(games, output_dir="static_html", manifest_path=None, include_markdown_routes=False):
    manifest_path = Path(manifest_path) if manifest_path else Path(__file__).with_name("retired_games.json")
    retired = json.loads(manifest_path.read_text(encoding="utf-8"))["retired_game_slugs"]
    if any(not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) for slug in retired):
        raise ValueError("Retired game slugs must be literal game identifiers")
    active = {game["slug"] for game in games}
    paths = sorted(f"/games/{slug}" for slug in set(retired) - active)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if not paths and not include_markdown_routes:
        for name in ("_worker.js", "_routes.json"):
            (output_dir / name).unlink(missing_ok=True)
        return 0
    routes = [path + suffix for path in paths for suffix in ("", ".html", "/")]
    if include_markdown_routes:
        routes.extend(MARKDOWN_EDGE_ROUTES)
    if len(routes) > 100 or any(len(route) > 100 for route in routes):
        raise ValueError("Edge routes exceed Cloudflare Pages invocation limits")
    worker_js = (
        WORKER_SOURCE
        .replace("__RETIRED_PATHS__", json.dumps(paths))
        .replace("__MARKDOWN_ENABLED__", "true" if include_markdown_routes else "false")
    )
    (output_dir / "_worker.js").write_text(worker_js, encoding="utf-8")
    (output_dir / "_routes.json").write_text(
        json.dumps({"version": 1, "include": routes, "exclude": []}, indent=2) + "\n", encoding="utf-8"
    )
    return len(paths)
