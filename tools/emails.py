"""Génère les modèles d'e-mails (emails/*.html) : HTML compatible messageries (tableaux, styles en ligne).
Champs à remplacer : {{nom}}, {{email}}, etc. (voir emails/LISEZMOI.md)."""
import os,json,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
SJ=json.load(open(R+'site.json')) if os.path.exists(R+'site.json') else {}
SITE=SJ.get('url','https://ossatureconseil.github.io/imads/')
CT=R+'content/' if os.path.isdir(R+'content') else R+'../content/'
RG=json.load(open(CT+'reglages.json'))
TEL=RG.get('telephone','');TEL2=RG.get('telephone_2','');MAIL=RG.get('email','')
OUT=R+'emails/'
os.makedirs(OUT,exist_ok=True)
SRV=R+'serveur/modeles/'
V='#1c7118';V2='#155a12';ENC='#0e2a17';GR='#4a5a4e';PAP='#f5f6f2';TR='#d6dcd3'
F="Arial,Helvetica,sans-serif"
def e(s):return html.escape(s,quote=False)
def shell(title,preheader,body):
    return f'''<!doctype html>
<html lang="fr" xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<meta name="robots" content="noindex">
<title>{e(title)}</title>
<style>
@media only screen and (max-width:620px){{.w{{width:100%!important}}.p{{padding-left:20px!important;padding-right:20px!important}}.lab{{display:block!important;width:100%!important;padding-bottom:0!important}}.val{{display:block!important;width:100%!important;border-top:0!important;padding-top:2px!important}}}}
a{{color:{V}}}
</style>
</head>
<body style="margin:0;padding:0;background:#e9ece5">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">{e(preheader)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#e9ece5">
<tr><td align="center" style="padding:24px 12px">
<table role="presentation" class="w" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;background:#ffffff;border-top:4px solid {V}">
{body}
</table>
</td></tr>
</table>
</body>
</html>
'''
def logo(right=''):
    return f'''<tr><td class="p" style="padding:28px 32px 8px 32px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td><a href="{SITE}"><img src="{SITE}img/email/logo-imads.png" width="140" height="52" alt="IMADS, Institut Malien des Administrateurs et Dirigeants Sociaux" style="display:block;border:0;width:140px;height:auto"></a></td>
{f'<td align="right" style="font-family:{F};font-size:12px;line-height:1.4;color:{GR}">{right}</td>' if right else ''}
</tr></table></td></tr>'''
def p(t,size=15,color=ENC,pad='0 0 10px 0',bold=False):
    return f'<p style="margin:0;padding:{pad};font-family:{F};font-size:{size}px;line-height:1.6;color:{color}{";font-weight:bold" if bold else ""}">{t}</p>'
def table(rows,title=None):
    r=''.join(f'''<tr><td class="lab" width="150" valign="top" style="width:150px;padding:10px 12px 10px 0;border-top:1px solid {TR};font-family:{F};font-size:13px;color:{GR}">{e(k)}</td><td class="val" valign="top" style="padding:10px 0;border-top:1px solid {TR};font-family:{F};font-size:14px;line-height:1.5;color:{ENC}">{v}</td></tr>''' for k,v in rows)
    head=f'<tr><td colspan="2" style="padding:12px 0 8px 0;font-family:{F};font-size:13px;font-weight:bold;color:{V2}">{e(title)}</td></tr>' if title else ''
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{head}{r}</table>'
def button(t,href,bg=V,fg='#ffffff',bd=V):
    return f'''<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="display:inline-table;margin:0 8px 8px 0"><tr><td bgcolor="{bg}" style="background:{bg};border:1px solid {bd}"><a href="{href}" style="display:inline-block;padding:13px 22px;font-family:{F};font-size:15px;font-weight:bold;color:{fg};text-decoration:none">{e(t)}</a></td></tr></table>'''
CONTACT=f'''<tr><td class="p" style="padding:0 32px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{PAP}"><tr><td style="padding:18px 20px">
{p('<b>Une question ?</b>',14,pad='0 0 4px 0')}
{p(f'Appelez l’institut au {e(TEL)}{" ou au "+e(TEL2) if TEL2 else ""}.',14,pad='0 0 4px 0')}
{p(f'Écrivez à <a href="mailto:{MAIL}" style="color:{V}">{MAIL}</a>, ou répondez simplement à ce message.',14,pad='0')}
</td></tr></table></td></tr>'''
def foot(extra):
    return f'''<tr><td class="p" style="padding:24px 32px 28px 32px">
{p(f'<b style="color:{ENC}">IMADS</b>, Institut Malien des Administrateurs et Dirigeants Sociaux · {e(RG.get("adresse","Bamako, Mali"))}',12,GR,'0 0 4px 0')}
{p(extra,12,GR,'0')}
</td></tr>'''
def visitor(fn,subject,pre,title,intro,rows,suite,cta=None):
    body=logo()+f'''<tr><td class="p" style="padding:20px 32px 8px 32px">
<h1 style="margin:0 0 16px 0;font-family:{F};font-size:24px;line-height:1.3;color:{ENC}">{e(title)}</h1>
{p('Bonjour {{nom}},')}
{p(intro,pad='0')}
</td></tr>'''
    if rows:
        body+=f'<tr><td class="p" style="padding:20px 32px 0 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid {TR}"><tr><td style="padding:4px 20px 8px 20px">{table(rows,"Récapitulatif de votre demande")}</td></tr></table></td></tr>'
    body+=f'''<tr><td class="p" style="padding:24px 32px">
<h2 style="margin:0 0 8px 0;font-family:{F};font-size:16px;color:{ENC}">La suite</h2>
{p(suite,pad='0 0 14px 0')}
{button(cta[0],SITE+cta[1]) if cta else ''}
</td></tr>'''+CONTACT+foot(f'Vous recevez ce message parce que vous avez rempli un formulaire sur le site de l’IMADS. Vos informations servent uniquement à répondre à votre demande (<a href="{SITE}confidentialite/" style="color:{V}">confidentialité</a>).')
    open(OUT+fn,'w').write(shell(subject,pre,body))
    return fn,subject
made=[]
made.append(visitor('accuse-inscription.html','Votre demande d’inscription est bien reçue','Récapitulatif de votre demande d’inscription à l’IMADS.','Votre demande d’inscription est bien reçue',
 'Merci de votre intérêt pour les formations de l’IMADS. Nous avons bien reçu votre demande d’inscription ; en voici le récapitulatif.',
 [('Formation','{{formation}}'),('Objet','{{objet}}'),('Nom','{{nom}}'),('Fonction','{{fonction}}'),('Organisation','{{organisation}}'),('Participants','{{participants}}'),('E-mail','{{email}}'),('Téléphone','{{telephone}}'),('Message','{{message}}')],
 'L’institut vous recontactera pour confirmer les modalités de votre inscription. Si vous souhaitez compléter votre demande, répondez simplement à ce message.',('Voir les formations','formations/')))
made.append(visitor('accuse-contact.html','Nous avons bien reçu votre message','Votre message à l’IMADS nous est bien parvenu.','Nous avons bien reçu votre message',
 'Merci d’avoir écrit à l’IMADS. Votre message nous est bien parvenu ; en voici une copie.',
 [('Nom','{{nom}}'),('Organisation','{{organisation}}'),('E-mail','{{email}}'),('Téléphone','{{telephone}}'),('Message','{{message}}')],
 'L’institut vous répondra dans les meilleurs délais.'))
made.append(visitor('accuse-sur-mesure.html','Votre demande de formation sur mesure est bien reçue','Récapitulatif de votre demande de formation sur mesure.','Votre demande de formation sur mesure est bien reçue',
 'Merci de votre confiance. Nous avons bien reçu la description de votre besoin ; en voici le récapitulatif.',
 [('Organisation','{{organisation}}'),('Secteur','{{secteur}}'),('Thèmes','{{themes}}'),('Participants','{{participants}}'),('Période','{{periode}}'),('Nom','{{nom}}'),('E-mail','{{email}}'),('Précisions','{{message}}')],
 'L’institut vous recontactera pour construire avec vous la proposition.'))
made.append(visitor('accuse-administrateur.html','Votre recherche d’administrateur est bien reçue','Récapitulatif de votre recherche d’administrateur.','Votre recherche d’administrateur est bien reçue',
 'Nous avons bien reçu votre demande de recherche d’administrateur ; en voici le récapitulatif.',
 [('Organisation','{{organisation}}'),('Échéance','{{echeance}}'),('Compétences','{{competences}}'),('Nom','{{nom}}'),('Fonction','{{fonction}}'),('E-mail','{{email}}'),('Téléphone','{{telephone}}'),('Précisions','{{message}}')],
 'L’institut étudiera votre besoin et reviendra vers vous.'))
# abonnement
body=logo()+f'''<tr><td class="p" style="padding:20px 32px 8px 32px">
<h1 style="margin:0 0 16px 0;font-family:{F};font-size:24px;line-height:1.3;color:{ENC}">Votre abonnement est enregistré</h1>
{p('Bonjour,')}
{p('Vous recevrez désormais un e-mail à chaque nouvelle actualité publiée par l’IMADS : formations, sessions, événements et Notes de l’IMADS.',pad='0')}
</td></tr>
<tr><td class="p" style="padding:24px 32px">
<h2 style="margin:0 0 8px 0;font-family:{F};font-size:16px;color:{ENC}">La suite</h2>
{p('En attendant la prochaine, vous pouvez lire les actualités déjà publiées sur le site.',pad='0 0 14px 0')}
{button('Lire les actualités',SITE+'actualites/')}
</td></tr>'''+CONTACT+foot('Vous recevez ce message parce que vous vous êtes abonné aux actualités de l’IMADS. Chaque alerte contient un lien pour vous désabonner en un clic : <a href="{{lien_desabonnement}}" style="color:'+V+'">se désabonner</a>.')
open(OUT+'confirmation-abonnement.html','w').write(shell('Votre abonnement aux actualités de l’IMADS','Vous serez prévenu de chaque nouvelle actualité de l’IMADS.',body))
made.append(('confirmation-abonnement.html','Votre abonnement aux actualités de l’IMADS'))
# alerte
body=logo('Les actualités<br>de l’IMADS')+f'''<tr><td class="p" style="padding:18px 32px 0 32px">
{p('Nouvelle actualité · {{categorie}} · {{date}}',13,V2,'0 0 12px 0',True)}
<a href="{{{{lien}}}}"><img src="{{{{image}}}}" width="536" alt="" style="display:block;width:100%;max-width:536px;height:auto;border:0"></a>
<h1 style="margin:22px 0 12px 0;font-family:{F};font-size:24px;line-height:1.3;color:{ENC}">{{{{titre}}}}</h1>
{p('{{resume}}',pad='0 0 18px 0')}
{button('Lire l’actualité','{{lien}}')}
</td></tr>
<tr><td class="p" style="padding:24px 32px 0 32px">{p(f'<a href="{SITE}actualites/" style="color:{V};font-weight:bold">Toutes les actualités</a>',14,pad='0')}</td></tr>
<tr><td class="p" style="padding:20px 32px 0 32px"><div style="border-top:1px solid {TR};font-size:0;line-height:0">&nbsp;</div></td></tr>'''+foot(f'{e(TEL)} · <a href="mailto:{MAIL}" style="color:{V}">{MAIL}</a><br>Vous recevez cet e-mail parce que vous êtes abonné aux actualités de l’IMADS. <a href="{{{{lien_desabonnement}}}}" style="color:{V}">Se désabonner</a> en un clic.')
open(OUT+'alerte-actualite.html','w').write(shell('Nouvelle actualité : {{titre}}','{{resume}}',body))
made.append(('alerte-actualite.html','Nouvelle actualité : {{titre}}'))
# notification IMADS
body=logo('Message envoyé par le site<br>de l’IMADS')+f'''<tr><td class="p" style="padding:24px 32px 8px 32px">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="background:#e3ecdf;padding:5px 10px;font-family:{F};font-size:12px;font-weight:bold;color:{V2}">Nouvelle demande · {{{{formulaire}}}}</td></tr></table>
<h1 style="margin:14px 0 6px 0;font-family:{F};font-size:22px;line-height:1.3;color:{ENC}">{{{{nom}}}} a envoyé une demande</h1>
{p('Reçue le {{date_reception}}',14,GR,'0')}
</td></tr>
<tr><td class="p" style="padding:12px 32px 0 32px">{{{{tous_les_champs}}}}</td></tr>
<tr><td class="p" style="padding:22px 32px 22px 32px">{button('Répondre','mailto:{{email}}')}{button('Appeler','tel:{{telephone}}','#ffffff',ENC,TR)}</td></tr>
<tr><td class="p" style="padding:0 32px 26px 32px">{p('Répondre à ce message écrit directement à la personne. Pensez à traiter la demande dans le suivi de l’institut.',12,GR,'0')}</td></tr>'''
open(OUT+'notification-imads.html','w').write(shell('[Site IMADS] {{formulaire}}','Nouvelle demande reçue depuis le site.',body))
made.append(('notification-imads.html','[Site IMADS] {{formulaire}}'))
import shutil
if os.path.isdir(R+'serveur'):
    os.makedirs(SRV,exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.html'): shutil.copy(OUT+f,SRV+f)
print(len(made),'modèles')
