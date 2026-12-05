#!/usr/bin/env python3
"""Generate ad landing pages at /listen/{slug}/ from RELEASES below."""
import os, html

BASE = os.path.dirname(os.path.abspath(__file__))
GA_ID = 'G-EV2ME4P7XY'
PIXEL_ID = '664176066024167'
PLATFORMS = ['Spotify', 'Apple Music', 'YouTube Music']

def page(slug, title, kind, date, cover, links, artist='S.AD'):
    t = html.escape(title)
    by = html.escape(artist)
    # Features: the credit line fills the eyebrow on its own (kind/date would wrap to a
    # third line), and listen-feature shrinks the cover to make room for the extra line.
    is_feature = artist != 'S.AD'
    eyebrow = by if is_feature else f'{by} · {html.escape(kind)} · {html.escape(date)}'
    feature = ' listen-feature' if is_feature else ''
    buttons = '\n'.join(
        f'      <a class="listen-link" href="{html.escape(url)}" data-platform="{html.escape(name)}">'
        f'<span>{html.escape(name)}</span><span class="listen-cta">Play →</span></a>'
        for name, url in links
    ) or '\n'.join(
        f'      <div class="listen-link listen-soon"><span>{name}</span><span class="listen-cta">Soon</span></div>'
        for name in PLATFORMS
    )
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t} - S.AD</title>
  <meta name="description" content="Listen to {t} by {by}.">
  <link rel="canonical" href="https://trulysad.com/listen/{slug}/">
  <meta property="og:title" content="{t} - S.AD">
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
  <link rel="stylesheet" href="/assets/sad.css">
</head>
<body class="listen{feature}"><nav class="nav">
  <a class="wordmark" href="/">:(</a>
</nav>
<main>
  <div class="listen-backdrop" style="background-image:url('{cover}')"></div>
  <div class="listen-wrap listen-card fade-in">
    <img class="listen-cover" src="{cover}" alt="{t} cover art" width="400" height="400">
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
  document.querySelectorAll('a.listen-link').forEach(function(a){{
    a.addEventListener('click', function(e){{
      e.preventDefault();
      var url = a.href, done = false;
      function go(){{ if(!done){{ done = true; window.location.href = url; }} }}
      var p = {{platform: a.dataset.platform, release: '{slug}'}};
      if (window.fbq) fbq('trackCustom', 'DSPClick', p);
      gtag('event', 'dsp_click', Object.assign({{event_callback: go, transport_type: 'beacon'}}, p));
      setTimeout(go, 400);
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
         artist='Eliezer × Tony Montana × S.AD × Sarcast × Eyvre',
         cover='/assets/sad_the_bad_guy_cover_400x400.webp',
         links=[]),
]

for r in RELEASES:
    out_dir = os.path.join(BASE, r['slug'])
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'index.html')
    with open(out_path, 'w') as f:
        f.write(page(**r))
    print(f'wrote {out_path}')
