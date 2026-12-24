#!/usr/bin/env python3
"""Build the blog pages from _blog/posts.json.

Run from the repo root:  python3 _blog/build.py
Writes blog/index.html and blog/<slug>/index.html, and refreshes sitemap.xml.
Links are relative with explicit index.html so the pages also work in the
Claude preview; vercel.json's cleanUrls/trailingSlash serve them as /blog/<slug>/.
"""
import html
import json
import os
from datetime import date

SITE = 'https://zendurancewellness.com'
AUTHOR = 'Meghan Fanning MA, NRP, LMHC/LCMHC'
EMAIL = 'zendurancewellnessllc@gmail.com'
LINKEDIN = 'https://www.linkedin.com/in/meghan-fanning-ma-nrp-lmhc-lcmhc-3642a9210/'
PSYCH_TODAY = 'https://www.psychologytoday.com/us/therapists/meghan-fanning-salem-nh/1757353'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

e = html.escape


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f'{d:%B} {d.day}, {d.year}'


def summary(post, n=200):
    text = post.get('summary') or next(t for tag, t in post['blocks'] if tag == 'p')
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(' ', 1)[0].rstrip(',;:—-')
    return cut + '…'


def render_blocks(blocks):
    out, in_list = [], False
    for tag, text in blocks:
        if tag == 'li' and not in_list:
            out.append('<ul>')
            in_list = True
        if tag != 'li' and in_list:
            out.append('</ul>')
            in_list = False
        out.append(f'<{tag}>{e(text)}</{tag}>')
    if in_list:
        out.append('</ul>')
    return '\n'.join(out)


def head(title, description, canonical, image, up, extra=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="author" content="{AUTHOR}">
<meta name="theme-color" content="#1E3B34">
<link rel="icon" href="{up}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{up}favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="{up}favicon-48.png">
<link rel="icon" type="image/png" sizes="192x192" href="{up}icon-192.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<meta property="og:site_name" content="Zendurance Wellness">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{image}">
{extra}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&amp;family=Figtree:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="{up}blog/blog.css">
</head>
<body>
<div class="page">
'''


def header(up, home):
    return f'''<div class="appbar" id="appbar" role="region" aria-label="Announcement">
<p><span class="appbar-tag">Coming soon</span>The Zendurance Wellness app: personalized wellness, wherever life takes you. <a href="{home}#app">Learn more</a></p>
<button type="button" class="appbar-x" id="appbar-x" aria-label="Close announcement">&times;</button>
</div>
<script>try{{if(localStorage.getItem('zw-appbar-closed'))document.getElementById('appbar').hidden=true;}}catch(e){{}}</script>
<header class="site-header">
<nav aria-label="Main" class="nav">
<a href="{home}#top" class="brand">
<img src="{up}logo.png" alt="Zendurance Wellness" width="220" height="48">
<span>{AUTHOR}</span>
</a>
<div class="nav-links">
<a href="{home}#about">About</a>
<a href="{home}#who">Who I Help</a>
<a href="{home}#services">Services</a>
<a href="{home}#faq">FAQ</a>
<a href="{up}blog/index.html" aria-current="page">Blog</a>
<a class="btn btn-primary" href="mailto:{EMAIL}?subject=Appointment%20request">Request an Appointment</a>
</div>
</nav>
</header>
'''


def footer(up):
    return f'''<section id="get-started" class="cta-wrap">
<div class="cta">
<div class="cta-text">
<h2>Ready to get started?</h2>
<p>Reach out to discuss your needs, explore available services, and schedule your first appointment.</p>
</div>
<a class="btn btn-light" href="mailto:{EMAIL}?subject=Appointment%20request">Request an Appointment</a>
</div>
</section>

<footer class="site-footer">
<div class="footer-inner">
<div class="footer-logo"><img src="{up}logo.png" alt="Zendurance Wellness" width="320" height="70"></div>
<div class="footer-links">
<a href="{PSYCH_TODAY}" target="_blank" rel="noopener">Psychology Today profile</a>
<a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>
</div>
<div class="crisis">
<div class="crisis-title">In Crisis</div>
<p>If you are in immediate danger, call 911. For mental health crisis support, call or text 988.</p>
</div>
</div>
<div class="copyright">© {date.today().year} Zendurance Wellness LLC</div>
</footer>

</div>
<script src="{up}blog/blog.js"></script>
</body>
</html>
'''


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1) + '\n</script>\n'


def post_page(p):
    up, home = '../../', '../../index.html'
    url = f'{SITE}/blog/{p["slug"]}/'
    img_url = f'{SITE}/blog/{p["image"]}' if p.get('image') else f'{SITE}/og-image.jpg'
    desc = summary(p, 155)
    data = {
        '@context': 'https://schema.org', '@type': 'BlogPosting',
        'headline': p['title'], 'datePublished': p['date'], 'image': img_url,
        'mainEntityOfPage': url, 'url': url, 'description': desc,
        'author': {'@type': 'Person', '@id': f'{SITE}/#meghan', 'name': 'Meghan Fanning',
                   'honorificSuffix': 'MA, NRP, LMHC/LCMHC', 'url': f'{SITE}/'},
        'publisher': {'@id': f'{SITE}/#practice'},
        'isPartOf': {'@type': 'Blog', '@id': f'{SITE}/blog/#blog'},
    }
    figure = ''
    if p.get('image'):
        w, h = p['image_size']
        figure = (f'<figure class="post-figure"><img src="../{e(p["image"])}" alt="{e(p["image_alt"])}" '
                  f'width="{w}" height="{h}"></figure>\n')
    sub = f'<p class="post-sub">{e(p["subtitle"])}</p>\n' if p.get('subtitle') else ''
    link = ''
    if p.get('link'):
        link = (f'<p class="post-link"><a class="btn btn-primary" href="{e(p["link"]["href"])}" '
                f'target="_blank" rel="noopener">{e(p["link"]["label"])}</a></p>\n')
    return (head(f'{p["title"]} | Zendurance Wellness', desc, url, img_url, up,
                 '<meta property="og:type" content="article">\n'
                 f'<meta property="article:published_time" content="{p["date"]}">\n' + ld(data))
            + header(up, home) +
            f'''<main>
<article class="post">
<a class="back" href="../index.html">&larr; All posts</a>
<h1>{e(p["title"])}</h1>
{sub}<p class="post-meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time> · {AUTHOR}</p>
{figure}<div class="post-body">
{render_blocks(p["blocks"])}
</div>
{link}<p class="post-origin">Originally posted on <a href="{e(p["linkedin"])}" target="_blank" rel="noopener">LinkedIn</a>.</p>
</article>
</main>

''' + footer(up))


def index_page(posts):
    up, home = '../', '../index.html'
    url = f'{SITE}/blog/'
    desc = (f'Reflections from {AUTHOR} on trauma, burnout, resilience and healing, '
            'for first responders, healthcare professionals and high achievers.')
    data = {
        '@context': 'https://schema.org', '@type': 'Blog', '@id': f'{SITE}/blog/#blog',
        'name': 'Zendurance Wellness Blog', 'url': url, 'description': desc,
        'publisher': {'@id': f'{SITE}/#practice'},
        'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'datePublished': p['date'],
                      'url': f'{SITE}/blog/{p["slug"]}/'} for p in posts],
    }
    items = '\n'.join(
        f'''<li class="post-item">
<a href="{p["slug"]}/index.html">
<time datetime="{p["date"]}">{nice_date(p["date"])}</time>
<h2>{e(p["title"])}</h2>
<p>{e(summary(p))}</p>
<span class="read">Read more &rarr;</span>
</a>
</li>''' for p in posts)
    return (head('Blog | Zendurance Wellness', desc, url, f'{SITE}/og-image.jpg', up,
                 '<meta property="og:type" content="website">\n' + ld(data))
            + header(up, home) +
            f'''<main>
<section class="blog-intro">
<p class="kicker">Blog</p>
<h1>Reflections on resilience, burnout and healing</h1>
<p>Writing from Meghan on trauma, the nervous system, and what it takes to care for yourself when you are the one everyone leans on.</p>
</section>
<ol class="post-list">
{items}
</ol>
</main>

''' + footer(up))


def sitemap(posts):
    today = date.today().isoformat()
    urls = [f'''  <url>
    <loc>{SITE}/</loc>
    <lastmod>{today}</lastmod>
    <image:image><image:loc>{SITE}/meghan.jpg</image:loc></image:image>
  </url>''', f'''  <url>
    <loc>{SITE}/blog/</loc>
    <lastmod>{posts[0]["date"]}</lastmod>
  </url>''']
    for p in posts:
        img = (f'\n    <image:image><image:loc>{SITE}/blog/{p["image"]}</image:loc></image:image>'
               if p.get('image') else '')
        urls.append(f'''  <url>
    <loc>{SITE}/blog/{p["slug"]}/</loc>
    <lastmod>{p["date"]}</lastmod>{img}
  </url>''')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
            + '\n'.join(urls) + '\n</urlset>\n')


def main():
    posts = json.load(open(os.path.join(ROOT, '_blog', 'posts.json'), encoding='utf-8'))
    posts.sort(key=lambda p: p['date'], reverse=True)
    blog = os.path.join(ROOT, 'blog')
    with open(os.path.join(blog, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_page(posts))
    for p in posts:
        os.makedirs(os.path.join(blog, p['slug']), exist_ok=True)
        with open(os.path.join(blog, p['slug'], 'index.html'), 'w', encoding='utf-8') as f:
            f.write(post_page(p))
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(sitemap(posts))
    print(f'Built blog index and {len(posts)} posts')


if __name__ == '__main__':
    main()
