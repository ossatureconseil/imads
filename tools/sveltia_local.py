"""Fait charger à l'espace de gestion ses polices depuis le site (admin/fonts/) au lieu d'un CDN.
À relancer après chaque mise à jour de Sveltia CMS :  python3 tools/sveltia_local.py"""
import glob, re
MAP = {
    r'https://unpkg\.com/@sveltia/cms@[\d.]+/locales': 'locales',
    r'https://cdn\.jsdelivr\.net/fontsource/fonts/material-symbols-outlined:vf@[\d.]+/latin-wght-normal\.woff2': 'fonts/material-symbols-outlined-latin-wght-normal.woff2',
    r'https://cdn\.jsdelivr\.net/fontsource/fonts/source-sans-3:vf@[\d.]+/latin-wght-(normal|italic)\.woff2': 'fonts/hanken-grotesk-latin-wght-normal.woff2',
    r'https://cdn\.jsdelivr\.net/fontsource/fonts/noto-mono@[\d.]+/latin-400-normal\.woff2': 'fonts/noto-mono-latin-400-normal.woff2',
}
n = 0
for f in glob.glob('admin/sveltia-cms.*js') + glob.glob('admin/chunks/**/*.js', recursive=True):
    s = open(f, encoding='utf-8').read(); t = s
    for a, b in MAP.items():
        t = re.sub(a, b, t)
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); n += 1
print(n, 'fichier(s) modifié(s)')
