"""Génère une page HTML par adresse du site (titre, description, image de partage),
la page 404, le plan du site (sitemap.xml) et robots.txt.

À lancer à la racine du site publié :  python3 tools/pages.py
Réglages dans site.json : base (chemin du site), url (adresse complète), indexer (true au lancement).
Le modèle de page est tools/template.html (produit par build.py).
"""
import json, os, re, html, datetime

ROOT = os.getcwd()
CFG = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8'))
BASE, URL, INDEX = CFG['base'], CFG['url'].rstrip('/') + '/', bool(CFG.get('indexer'))
TPL = open(os.path.join(ROOT, 'tools', 'template.html'), encoding='utf-8').read()


def slug(t):
    import unicodedata
    t = re.sub(r"[’'`]", '', str(t or ''))
    for x, y in (('œ', 'oe'), ('Œ', 'Oe'), ('æ', 'ae'), ('Æ', 'Ae'), ('ß', 'ss')):
        t = t.replace(x, y)
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60].rstrip('-')


def fill_ids():
    """Donne une adresse aux éléments ajoutés sans adresse (calculée à partir du titre)."""
    for name, key, fld in [('formations', 'formations', 'id'), ('actualites', 'actualites', 'id'),
                           ('expertises', 'expertises', 'id'), ('pages-libres', 'pages', 'slug')]:
        f = os.path.join(ROOT, 'content', name + '.json')
        if not os.path.exists(f):
            continue
        d = json.load(open(f, encoding='utf-8'))
        items, changed = d.get(key) or [], False
        seen = {i.get(fld) for i in items if isinstance(i, dict) and i.get(fld)}
        for i in items:
            if isinstance(i, dict) and not i.get(fld) and i.get('titre'):
                b = slug(i['titre']) or 'page'
                v, n = b, 2
                while v in seen:
                    v, n = f'{b}-{n}', n + 1
                i[fld], changed = v, True
                seen.add(v)
        if changed:
            open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')


fill_ids()


def refresh_content(tpl):
    """Intègre dans la page le contenu actuel de content/ (affichage immédiat, sans attendre le réseau)."""
    import hashlib
    m = re.search(r'const CN=(\[.*?\]);', tpl)
    if not m:
        return tpl
    C = {}
    for n in json.loads(m.group(1)):
        f = os.path.join(ROOT, 'content', n + '.json')
        if os.path.exists(f):
            v = json.load(open(f, encoding='utf-8'))
            if n.startswith('pages/'):
                C.setdefault('pages', {})[n[6:]] = v
            else:
                C[n] = v
    c0 = json.dumps(C, ensure_ascii=False).replace('</', '<\\/')
    h0 = hashlib.sha1(c0.encode()).hexdigest()[:12]
    i = tpl.index('const C0=') + len('const C0=')
    j = tpl.index(';const CN=', i)
    tpl = tpl[:i] + c0 + tpl[j:]
    return re.sub(r'const H0="[^"]*"', 'const H0="%s"' % h0, tpl, count=1)


TPL = refresh_content(TPL)


def J(name, default=None):
    p = os.path.join(ROOT, 'content', name + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


ban = J('bandeaux', {}) or {}
acc = (J('pages/accueil', {}) or {})
SITE = "IMADS"
HOME_T = "IMADS | Former les administrateurs et dirigeants sociaux"
HOME_D = ("L'IMADS forme les administrateurs et dirigeants sociaux au Mali : Certificat d'Administrateur "
          "de société avec l'IHEM et formations en gouvernance.")


def clip(t, n=158):
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', str(t or ''))).strip()
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0] + '…'


def photo(p):
    if not p:
        return None
    p = str(p).lstrip('/')
    if '/' not in p:
        p = 'img/' + p + '.webp'
    return p if os.path.exists(os.path.join(ROOT, p)) else None


pages = [('accueil', HOME_T, HOME_D, photo('img/h1.webp'))]
for k, v in ban.items():
    pages.append((k, f"{v.get('titre') or k} | {SITE}", clip(v.get('sous_titre')), photo(v.get('photo'))))
for f in [x for x in (J('formations', {}) or {}).get('formations', []) if isinstance(x, dict) and x.get('id') and x.get('titre')]:
    pages.append(('formation-' + f['id'], f"{f['titre']} | {SITE}", clip(f.get('resume') or (f.get('introduction') or [''])[0]), photo(f.get('photo'))))
for a in [x for x in (J('actualites', {}) or {}).get('actualites', []) if isinstance(x, dict) and x.get('id') and x.get('titre') and x.get('date') and str(x['date'])[:10] <= datetime.date.today().isoformat()]:
    pages.append(('actualite-' + a['id'], f"{a['titre']} | {SITE}", clip(a.get('chapeau')), photo(a.get('photo'))))
for e in [x for x in (J('expertises', {}) or {}).get('expertises', []) if isinstance(x, dict) and x.get('id') and x.get('titre')]:
    pages.append(('expertise-' + e['id'], f"Expertise : {e['titre']} | {SITE}", clip(' '.join(x for x in [e.get('resume'), e.get('description')] if x) or e.get('texte')), photo('img/c-table.webp')))
for q in (J('pages-libres', {}) or {}).get('pages', []):
    if q.get('slug'):
        pages.append(('p-' + q['slug'], f"{q.get('titre') or q['slug']} | {SITE}", clip(q.get('sous_titre')), photo(q.get('photo'))))

# images de partage en JPEG 1200 x 630 (les réseaux sociaux lisent mal le WebP)
try:
    from PIL import Image
    os.makedirs(os.path.join(ROOT, 'img', 'partage'), exist_ok=True)

    def og(src):
        if not src:
            return None
        name = os.path.splitext(os.path.basename(src))[0] + '.jpg'
        out = os.path.join(ROOT, 'img', 'partage', name)
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(os.path.join(ROOT, src)):
            im = Image.open(os.path.join(ROOT, src)).convert('RGB')
            w, h = im.size
            r = 1200 / 630
            if w / h > r:
                nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = int(w / r); top = int((h - nh) * 0.35); im = im.crop((0, top, w, top + nh))
            im.resize((1200, 630), Image.LANCZOS).save(out, quality=82, optimize=True, progressive=True)
        return 'img/partage/' + name
except ImportError:
    def og(src):
        return src


def path_of(k):
    return '' if k == 'accueil' else k + '/'


def head(k, t, d, img, robots=None):
    e = html.escape
    u = URL + path_of(k)
    o = og(img) or og(photo('img/h1.webp'))
    tags = [f'<base href="{BASE}">', f'<meta name="base" content="{BASE}">',
            f'<link rel="canonical" href="{u}">',
            f'<meta property="og:url" content="{u}">', f'<meta property="og:site_name" content="IMADS">',
            f'<meta property="og:locale" content="fr_FR">',
            f'<meta name="twitter:card" content="summary_large_image">']
    if o:
        tags += [f'<meta property="og:image" content="{URL + o}">', '<meta property="og:image:width" content="1200">',
                 '<meta property="og:image:height" content="630">']
    if k == 'accueil':
        b = [x for x in (acc.get('bannieres') or []) if x and x.get('photo')]
        key = os.path.splitext(os.path.basename(b[0]['photo']))[0] if b else 'h1'
        if os.path.exists(os.path.join(ROOT, 'img', key + '-m.webp')):
            tags += [f'<link rel="preload" as="image" href="img/{key}-m.webp" media="(max-width:700px)" fetchpriority="high">',
                     f'<link rel="preload" as="image" imagesrcset="img/{key}-1200.webp 1200w, img/{key}.webp 2000w" imagesizes="100vw" media="(min-width:701px)" fetchpriority="high">']
    if robots or not INDEX:
        tags.append(f'<meta name="robots" content="{robots or "noindex, nofollow"}">')
    s = TPL
    s = re.sub(r'<title>.*?</title>', f'<title>{e(t, quote=False)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(d)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(t)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(d)}">', s, count=1)
    s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + '\n'.join(tags), 1)
    return s


def renvoi(k, t, d, img, robots=None):
    """Page légère : garde le titre et l'image de partage, puis ouvre la même page du site unique (index.html à la racine)."""
    s = head(k, t, d, img, robots)
    meta = s[s.index('<meta charset='):s.index('<link rel="icon"')]
    cible = BASE + ('' if k == 'accueil' else '#' + k)
    return ('<!DOCTYPE html>\n<html lang="fr">\n<head>\n' + meta
            + f'<script>location.replace("{cible}")</script>\n'
            + f'<noscript><meta http-equiv="refresh" content="0;url={cible}"></noscript>\n</head>\n'
            + f'<body><p><a href="{cible}">{html.escape(t)}</a></p></body>\n</html>\n')


written = []
# La racine (index.html) est le site unique : elle n'est pas générée ici.
for k, t, d, img in pages:
    if k == 'accueil':
        written.append(k)
        continue
    out = os.path.join(ROOT, path_of(k), 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(renvoi(k, t, d or HOME_D, img))
    written.append(k)
# retire les pages d'éléments supprimés ou pas encore publiés (seules les pages générées ici sont concernées)
import shutil
keep = {path_of(k).strip('/') for k in written}
for d in os.listdir(ROOT):
    f = os.path.join(ROOT, d, 'index.html')
    if d not in keep and os.path.isfile(f) and '<meta name="base"' in open(f, encoding='utf-8').read(4000):
        shutil.rmtree(os.path.join(ROOT, d))
open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(
    renvoi('accueil', 'Page introuvable | IMADS', HOME_D, None, robots='noindex'))

today = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f'<url><loc>{URL + path_of(k)}</loc><lastmod>{today}</lastmod></url>' for k in written]
sm.append('</urlset>')
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(
    ('User-agent: *\nAllow: /\nDisallow: ' + BASE + 'admin/\n' if INDEX else 'User-agent: *\nDisallow: /\n')
    + f'Sitemap: {URL}sitemap.xml\n')
# flux des actualités publiées (alertes e-mail automatiques des abonnés, lecteurs de flux)
import email.utils
MOISF = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
def rfc(d):
    y, m, j = map(int, str(d)[:10].split('-'))
    return email.utils.format_datetime(datetime.datetime(y, m, j, 8, 0, tzinfo=datetime.timezone.utc))
ACT = sorted([x for x in (J('actualites', {}) or {}).get('actualites', []) if isinstance(x, dict) and x.get('id') and x.get('titre') and x.get('date') and str(x['date'])[:10] <= today], key=lambda x: str(x['date']), reverse=True)
X = lambda t: html.escape(str(t or ''), quote=True)
items = []
for a in ACT[:20]:
    link = URL + 'actualite-' + a['id'] + '/'
    im = og(a.get('photo')) if a.get('photo') else None
    y, m, j = map(int, str(a['date'])[:10].split('-'))
    items.append('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><pubDate>%s</pubDate><category>%s</category><description>%s</description>%s<imads:date>%s</imads:date></item>' % (
        X(a['titre']), link, link, rfc(a['date']), X(a.get('categorie')), X(a.get('chapeau')),
        ('<enclosure url="%s" type="image/jpeg" length="%d"/><media:content url="%s" medium="image" type="image/jpeg"/>' % (URL + im, os.path.getsize(os.path.join(ROOT, im)), URL + im)) if im and os.path.exists(os.path.join(ROOT, im)) else '',
        f'{j} {MOISF[m - 1]} {y}'))
open(os.path.join(ROOT, 'flux.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:imads="%s">\n<channel><title>Actualités de l’IMADS</title><link>%s</link><description>Formations, sessions, événements et Notes de l’IMADS.</description><language>fr</language><atom:link href="%sflux.xml" rel="self" type="application/rss+xml"/>\n%s\n</channel></rss>\n' % (URL, URL + 'actualites/', URL, '\n'.join(items)))

print(len(written), 'pages,', 'indexation ' + ('ouverte' if INDEX else 'fermée'))
