// Receives DSP clicks from /listen/ pages (navigator.sendBeacon) and forwards them to the
// Meta Conversions API. The browser pixel fires the same event with the same event ID, so
// Meta deduplicates the pair. Never logs IP addresses, user agents or cookie values.

const ALLOWED_ORIGINS = ['https://trulysad.com', 'https://www.trulysad.com'];
const ALLOWED_HOSTS = ['trulysad.com', 'www.trulysad.com'];
const EVENT_NAME = 'DSPClick';
const PLATFORMS = ['Spotify', 'Apple Music', 'YouTube Music'];
const SOURCES = ['button', 'cover'];
const MAX_BODY = 2048;
// A /listen/ page path, trailing slash optional; the slug is checked separately.
const LISTEN_PATH = /^\/listen\/([^/]+)\/?$/;
const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const MAX_SLUG = 64;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
// _fbp / _fbc look like fb.<subdomain index>.<timestamp>.<value>
const FB_COOKIE = /^fb\.\d\.\d+\.[\w.-]{1,400}$/;

function cors(origin) {
  return {
    'Access-Control-Allow-Origin': origin,
    'Access-Control-Allow-Methods': 'POST',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function reject(status, reason, headers = {}) {
  console.log(`rejected ${status}: ${reason}`);
  return new Response(null, { status, headers });
}

// Returns a failure reason, or null if the payload is valid.
function invalid(body) {
  if (body === null || typeof body !== 'object' || Array.isArray(body)) return 'body not an object';
  if (body.event_name !== EVENT_NAME) return 'event_name';
  if (!PLATFORMS.includes(body.platform)) return 'platform';
  if (!SOURCES.includes(body.source)) return 'source';
  if (typeof body.event_id !== 'string' || !UUID.test(body.event_id)) return 'event_id';
  if (typeof body.event_source_url !== 'string') return 'event_source_url';
  let url;
  try { url = new URL(body.event_source_url); } catch { return 'event_source_url unparseable'; }
  if (url.protocol !== 'https:' || !ALLOWED_HOSTS.includes(url.hostname)) return 'event_source_url host';
  const match = url.pathname.match(LISTEN_PATH);
  if (!match) return 'event_source_url path';
  const slug = match[1];
  if (slug.length > MAX_SLUG || !SLUG.test(slug)) return 'bad_slug';
  if (body.release !== slug) return 'release_mismatch';
  return null;
}

async function send(event, env) {
  const payload = { data: [event] };
  if (env.TEST_EVENT_CODE) payload.test_event_code = env.TEST_EVENT_CODE;
  const endpoint = `https://graph.facebook.com/${env.API_VERSION}/${env.PIXEL_ID}/events`;
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${env.ACCESS_TOKEN}` },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      console.log(`capi ${res.status}`);
    } else {
      const err = await res.json().catch(() => ({}));
      console.log(`capi ${res.status}: ${err.error?.code ?? ''} ${err.error?.message ?? ''}`);
    }
  } catch (e) {
    console.log(`capi fetch failed: ${e.message}`);
  }
}

export default {
  async fetch(request, env, ctx) {
    const origin = request.headers.get('Origin');
    if (!ALLOWED_ORIGINS.includes(origin)) return reject(403, 'origin');
    const headers = cors(origin);

    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });
    if (request.method !== 'POST') return reject(405, 'method', { ...headers, Allow: 'POST, OPTIONS' });

    // Fails open: if the limiter itself errors, the click is still forwarded.
    if (env.LIMITER) {
      try {
        const { success } = await env.LIMITER.limit({ key: request.headers.get('CF-Connecting-IP') || 'unknown' });
        if (!success) return reject(429, 'rate limit', headers);
      } catch (e) {
        console.log(`limiter error: ${e.message}`);
      }
    }

    const length = Number(request.headers.get('Content-Length') || 0);
    if (length > MAX_BODY) return reject(400, 'content-length', headers);
    const text = await request.text();
    if (text.length > MAX_BODY) return reject(400, 'body size', headers);

    let body;
    try { body = JSON.parse(text); } catch { return reject(400, 'json', headers); }
    const reason = invalid(body);
    if (reason) return reject(400, reason, headers);

    const user_data = {
      client_ip_address: request.headers.get('CF-Connecting-IP') || undefined,
      client_user_agent: request.headers.get('User-Agent') || undefined,
    };
    if (typeof body.fbp === 'string' && FB_COOKIE.test(body.fbp)) user_data.fbp = body.fbp;
    if (typeof body.fbc === 'string' && FB_COOKIE.test(body.fbc)) user_data.fbc = body.fbc;

    const event = {
      event_name: EVENT_NAME,
      event_time: Math.floor(Date.now() / 1000),
      event_id: body.event_id,
      action_source: 'website',
      // Passed through unchanged: the DSP Click custom conversion matches on it.
      event_source_url: body.event_source_url,
      user_data,
      custom_data: { platform: body.platform, source: body.source, release: body.release },
    };

    ctx.waitUntil(send(event, env));
    return new Response(null, { status: 204, headers });
  },
};
