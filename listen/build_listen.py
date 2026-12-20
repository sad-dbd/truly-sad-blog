#!/usr/bin/env python3
"""Generate ad landing pages at /listen/{slug}/ from RELEASES below."""
import os, html, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
GA_ID = 'G-EV2ME4P7XY'
PIXEL_ID = '664176066024167'
# Cloudflare Worker that relays DSP clicks to the Meta Conversions API (see /worker).
# Empty = no server-side event; the pixel and GA4 still fire.
WORKER_URL = 'https://sad-capi.round-wood-3b4a.workers.dev'
# Cache-bust the stylesheet: in-app browsers (Instagram) hold on to old CSS.
CSS_VERSION = hashlib.md5(open(os.path.join(BASE, '..', 'assets', 'sad.css'), 'rb').read()).hexdigest()[:8]
PLATFORMS = ['Spotify', 'Apple Music', 'YouTube Music']
# Monochrome platform icons (Simple Icons, CC0), 24x24 viewBox.
ICONS = {
    'Spotify': 'M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z',
    'Apple Music': 'M23.994 6.124a9.23 9.23 0 00-.24-2.19c-.317-1.31-1.062-2.31-2.18-3.043a5.022 5.022 0 00-1.877-.726 10.496 10.496 0 00-1.564-.15c-.04-.003-.083-.01-.124-.013H5.986c-.152.01-.303.017-.455.026-.747.043-1.49.123-2.193.4-1.336.53-2.3 1.452-2.865 2.78-.192.448-.292.925-.363 1.408-.056.392-.088.785-.1 1.18 0 .032-.007.062-.01.093v12.223c.01.14.017.283.027.424.05.815.154 1.624.497 2.373.65 1.42 1.738 2.353 3.234 2.801.42.127.856.187 1.293.228.555.053 1.11.06 1.667.06h11.03a12.5 12.5 0 001.57-.1c.822-.106 1.596-.35 2.295-.81a5.046 5.046 0 001.88-2.207c.186-.42.293-.87.37-1.324.113-.675.138-1.358.137-2.04-.002-3.8 0-7.595-.003-11.393zm-6.423 3.99v5.712c0 .417-.058.827-.244 1.206-.29.59-.76.962-1.388 1.14-.35.1-.706.157-1.07.173-.95.045-1.773-.6-1.943-1.536a1.88 1.88 0 011.038-2.022c.323-.16.67-.25 1.018-.324.378-.082.758-.153 1.134-.24.274-.063.457-.23.51-.516a.904.904 0 00.02-.193c0-1.815 0-3.63-.002-5.443a.725.725 0 00-.026-.185c-.04-.15-.15-.243-.304-.234-.16.01-.318.035-.475.066-.76.15-1.52.303-2.28.456l-2.325.47-1.374.278c-.016.003-.032.01-.048.013-.277.077-.377.203-.39.49-.002.042 0 .086 0 .13-.002 2.602 0 5.204-.003 7.805 0 .42-.047.836-.215 1.227-.278.64-.77 1.04-1.434 1.233-.35.1-.71.16-1.075.172-.96.036-1.755-.6-1.92-1.544-.14-.812.23-1.685 1.154-2.075.357-.15.73-.232 1.108-.31.287-.06.575-.116.86-.177.383-.083.583-.323.6-.714v-.15c0-2.96 0-5.922.002-8.882 0-.123.013-.25.042-.37.07-.285.273-.448.546-.518.255-.066.515-.112.774-.165.733-.15 1.466-.296 2.2-.444l2.27-.46c.67-.134 1.34-.27 2.01-.403.22-.043.442-.088.663-.106.31-.025.523.17.554.482.008.073.012.148.012.223.002 1.91.002 3.822 0 5.732z',
    'YouTube Music': 'M12 0C5.376 0 0 5.376 0 12s5.376 12 12 12 12-5.376 12-12S18.624 0 12 0zm0 19.104c-3.924 0-7.104-3.18-7.104-7.104S8.076 4.896 12 4.896s7.104 3.18 7.104 7.104-3.18 7.104-7.104 7.104zm0-13.332c-3.432 0-6.228 2.796-6.228 6.228S8.568 18.228 12 18.228s6.228-2.796 6.228-6.228S15.432 5.772 12 5.772zM9.684 15.54V8.46L15.816 12l-6.132 3.54z',
}

def icon(name):
    return f'<svg class="listen-icon" viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'

def page(slug, title, kind, date, cover, links, artist='trulysad.'):
    t = html.escape(title)
    by = html.escape(artist)
    # Features: the credit line fills the eyebrow on its own (kind/date would wrap to a
    # third line), and listen-feature shrinks the cover to make room for the extra line.
    is_feature = artist != 'trulysad.'
    eyebrow = by if is_feature else f'{by} · {html.escape(kind)} · {html.escape(date)}'
    feature = ' listen-feature' if is_feature else ''
    buttons = '\n'.join(
        f'      <a class="listen-link" href="{html.escape(url)}" data-platform="{html.escape(name)}" data-source="button">'
        f'<span>{icon(name)}{html.escape(name)}</span><span class="listen-cta">Play →</span></a>'
        for name, url in links
    ) or '\n'.join(
        f'      <div class="listen-link listen-soon"><span>{icon(name)}{name}</span><span class="listen-cta">Soon</span></div>'
        for name in PLATFORMS
    )
    img = f'<img class="listen-cover" src="{cover}" alt="{t} cover art" width="400" height="400">'
    spotify = dict(links).get('Spotify')
    if spotify:
        img = f'<a href="{html.escape(spotify)}" data-platform="Spotify" data-source="cover">{img}</a>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t} - trulysad.</title>
  <meta name="description" content="Listen to {t} by {by.rstrip('.')}.">
  <link rel="canonical" href="https://trulysad.com/listen/{slug}/">
  <meta property="og:title" content="{t} - trulysad.">
  <meta property="og:image" content="https://trulysad.com{cover}">
  <meta property="og:url" content="https://trulysad.com/listen/{slug}/">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' fill='black'/><text y='78' x='50' font-size='72' text-anchor='middle' fill='white' font-family='monospace'>:(</text></svg>">
  <script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
  <script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
  <script>
    !function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
    n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;
    n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
    t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,
    document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('set','autoConfig',false,'{PIXEL_ID}');fbq('init','{PIXEL_ID}');fbq('track','PageView');
  </script>
  <noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={PIXEL_ID}&ev=PageView&noscript=1"></noscript>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@300;400;500&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/sad.css?v={CSS_VERSION}">
</head>
<body class="listen{feature}"><nav class="nav">
  <a class="wordmark" href="/">:(</a>
</nav>
<main>
  <div class="listen-backdrop" style="background-image:url('{cover}')"></div>
  <div class="listen-wrap listen-card fade-in">
    {img}
    <div class="track-eyebrow">{eyebrow}</div>
    <div class="track-title">{t}</div>
    <div class="listen-links">
{buttons}
    </div>
  </div>
</main>
<footer class="footer">
  <div class="footer-copy">© 2023–2026 SAD Ventures Limited</div>
  <div class="footer-links"><a class="footer-link" href="/privacy/">Privacy</a></div>
</footer>
<script>
  var WORKER_URL = '{WORKER_URL}';
  function cookie(name){{
    var m = document.cookie.match('(?:^|; )' + name + '=([^;]*)');
    return m ? decodeURIComponent(m[1]) : undefined;
  }}
  // One tracking path for every DSP click: the pixel and the Conversions API share an
  // event ID so Meta deduplicates them; GA4 gets the same parameters.
  function track(platform, source, url){{
    var done = false;
    function go(){{ if(!done){{ done = true; window.location.href = url; }} }}
    var p = {{platform: platform, source: source, release: '{slug}'}};
    var id = crypto.randomUUID();
    if (window.fbq) fbq('trackCustom', 'DSPClick', p, {{eventID: id}});
    if (WORKER_URL && navigator.sendBeacon) {{
      navigator.sendBeacon(WORKER_URL, JSON.stringify(Object.assign({{
        event_name: 'DSPClick', event_id: id, event_source_url: window.location.href,
        fbp: cookie('_fbp'), fbc: cookie('_fbc')
      }}, p)));
    }}
    gtag('event', 'dsp_click', Object.assign({{event_callback: go, transport_type: 'beacon'}}, p));
    setTimeout(go, 400);
  }}
  document.querySelectorAll('a[data-source]').forEach(function(a){{
    a.addEventListener('click', function(e){{
      // Browsers without randomUUID (pre-2022) follow the link untracked.
      if (!window.crypto || !crypto.randomUUID) return;
      e.preventDefault();
      track(a.dataset.platform, a.dataset.source, a.href);
    }});
  }});
</script>
</body></html>'''

RELEASES = [
    dict(slug='anon', title='ANON', kind='Single', date='30 Apr 2025',
         cover='/assets/sad_anon_cover_400x400.webp',
         links=[
             ('Spotify', 'https://open.spotify.com/album/7y3osUClWl8Nexdv0otqTA'),
             ('Apple Music', 'https://music.apple.com/nz/album/anon-single/1810484215'),
             ('YouTube Music', 'https://music.youtube.com/watch?v=SEr16YUh2B8'),
         ]),
    dict(slug='the-bad-guy', title='THE BAD GUY', kind='Single', date='10 Dec 2026',
         artist='Eliezer × Tony Montana × trulysad. × SarCa$t × Eyvre',
         cover='/assets/sad_the_bad_guy_cover_400x400.webp',
         links=[
             ('Spotify', 'https://open.spotify.com/track/5IXfU7Pf67aoCNFxl6IURk'),
             ('Apple Music', 'https://music.apple.com/nz/album/the-bad-guy-feat-s-ad/6842074680?i=6842074681'),
             ('YouTube Music', 'https://music.youtube.com/playlist?list=OLAK5uy_kbTKiozhX1pvRzAWPLO0DXuD9zpOY-62w'),
         ]),
]

for r in RELEASES:
    out_dir = os.path.join(BASE, r['slug'])
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'index.html')
    with open(out_path, 'w') as f:
        f.write(page(**r))
    print(f'wrote {out_path}')
