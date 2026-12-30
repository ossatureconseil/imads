"""Ancienne page de gestion (/admin/) fermée le 30/12/2026.
Le site n'est plus piloté par cet outil : l'adresse renvoie à l'accueil.
L'ancien programme reste dans source/tools/cms.py."""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
AD = R + 'admin/'
with open(AD + 'index.html', 'w', encoding='utf-8') as f:
    f.write('''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>IMADS</title>
<script>location.replace("/imads/")</script>
<noscript><meta http-equiv="refresh" content="0;url=/imads/"></noscript>
</head>
<body><p><a href="/imads/">Aller à l'accueil de l'IMADS</a></p></body>
</html>
''')
with open(AD + 'config.yml', 'w', encoding='utf-8') as f:
    f.write('# Outil fermé.\n')