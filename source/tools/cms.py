import json,yaml
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
CT=R+'content/' if os.path.isdir(R+'content') else R+'../content/'
AD=R+'admin/' if os.path.isdir(R+'admin') else R+'../admin/'
fields=json.load(open(R+'tools/fields.json'))
ICONS=['award','gavel','landmark','users','shield-check','scale','trending-up','calendar-days','handshake','phone','badge-check','map-pin','medal']
FORMS=[f['id'] for f in json.load(open(CT+'formations.json'))['formations']]
def S(n,l,h=None,req=False,w='string',**k):
    d={'name':n,'label':l,'widget':w}
    if h:d['hint']=h
    d['required']=req
    d.update(k);return d
def IMG(n,l,h=None,req=False):return S(n,l,h,req,'image',choose_url=False)
CAD=S('cadrage','Cadrage de la photo',"Point de la photo à garder visible : « 50% 30% » = centré, plutôt vers le haut. Laissez vide si vous ne savez pas.")
def LS(n,l,h=None,**k):return S(n,l,h,False,'list',**k)
FORM_SEL=dict(widget='relation',collection='catalogue',file='formations',value_field='formations.*.id',search_fields=['formations.*.titre'],display_fields=['formations.*.titre'])
def page_file(pg,label,file):
    fl=[]
    for k,l,w in fields[pg]:
        if w=='list':fl.append(LS(k,l,"Un élément par ligne. Laissez vide pour garder la liste actuelle."))
        else:fl.append(S(k,l,"Laissez vide pour garder le texte d'origine.",w=('text' if w=='text' else 'string')))
    if pg=='accueil':fl.insert(5,LS('bannieres','Bannière : photos (3 conseillées)',"Elles défilent en fondu. Photos horizontales, avec des personnes, au moins 1600 px de large.",max=3,fields=[IMG('photo','Photo',req=True),CAD]))
    return {'name':pg,'label':label,'file':file,'fields':fl}
BD=json.load(open(CT+'bandeaux.json'))
NAMES={'formations':'Formations','agenda':'Agenda','actualites':'Actualités','a-propos':"L'institut",'expertises':"Domaines d'expertise",'diagnostic':'Diagnostic','inscription':'Inscription','sur-mesure':'Formations sur mesure','contact':'Contact','trouver-un-administrateur':'Trouver un administrateur','mediatheque':'Médiathèque','mentions-legales':'Mentions légales','confidentialite':'Confidentialité'}
bandeaux={'name':'bandeaux','label':'Haut des pages (titre, texte, photo)','file':'content/bandeaux.json','description':"Le bandeau vert en haut de chaque page.",'fields':[{'name':k,'label':'Page « %s »'%NAMES[k],'widget':'object','collapsed':True,'fields':[S('titre','Titre'),S('sous_titre','Texte sous le titre',w='text'),IMG('photo','Photo de fond'),CAD]} for k in BD]}
BLOCS=[
 {'name':'texte','label':'Texte','widget':'object','fields':[S('titre','Titre'),S('texte','Texte',"Gras : **mot**. Lien : [texte](adresse). Liste : une ligne par élément, commençant par « - ».",w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text'])]},
 {'name':'texte_photo','label':'Texte et photo','widget':'object','fields':[S('titre','Titre'),S('texte','Texte',w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text']),IMG('photo','Photo'),S('legende','Légende de la photo'),S('photo_a_gauche','Photo à gauche',w='boolean',default=False),S('bouton','Texte du bouton'),S('lien','Lien du bouton',"Page du site (ex. #contact) ou adresse complète.")]},
 {'name':'chiffres','label':'Chiffres clés','widget':'object','fields':[S('titre','Titre'),LS('elements','Chiffres',max=4,fields=[S('valeur','Chiffre',req=True),S('libelle','Ce qu\'il représente')])]},
 {'name':'cartes','label':'Cartes','widget':'object','fields':[S('titre','Titre'),S('texte','Texte d\'introduction',w='text'),LS('elements','Cartes',fields=[S('titre','Titre',req=True),S('texte','Texte',w='text'),S('lien','Lien (facultatif)')])]},
 {'name':'questions','label':'Questions fréquentes','widget':'object','fields':[S('titre','Titre'),LS('elements','Questions',fields=[S('question','Question',req=True),S('reponse','Réponse',w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text'])])]},
 {'name':'citation','label':'Citation','widget':'object','fields':[S('texte','Citation',req=True,w='text'),S('auteur','Auteur')]},
 {'name':'photo','label':'Grande photo','widget':'object','fields':[IMG('photo','Photo',req=True),S('legende','Légende')]},
 {'name':'appel','label':'Bandeau d\'appel (bouton)','widget':'object','fields':[S('titre','Titre',req=True),S('texte','Texte'),S('bouton','Texte du bouton'),S('lien','Lien du bouton')]}]
cfg={
 'backend':{'name':'github','repo':'ossatureconseil/imads','branch':'main','base_url':'https://cms-auth.ossature-conseil.workers.dev','auth_scope':'public_repo','commit_messages':{'create':'Ajout : {{slug}}','update':'Mise à jour : {{slug}}','delete':'Suppression : {{slug}}','uploadMedia':'Photo ajoutée : {{path}}','deleteMedia':'Photo supprimée : {{path}}'}},
 'app_title':'IMADS · Gestion du site','logo':{'src':'../img/logo.svg'},
 'site_url':'https://ossatureconseil.github.io/imads/','display_url':'https://ossatureconseil.github.io/imads/',
 'publish_mode':{'type':'editorial_workflow','stages':['draft','pending_publish'],'direct_publish':True},
 'media_folder':'img/uploads','public_folder':'img/uploads',
 'media_libraries':{'default':{'config':{'max_file_size':15000000,'slugify_filename':True,'transformations':{'raster_image':{'format':'webp','quality':82,'width':2000}}}}},
 'slug':{'encoding':'ascii','clean_accents':True},
 'collections':[
  {'name':'catalogue','label':'Formations et sessions','icon':'school','files':[
    {'name':'sessions','label':'Sessions (dates)','file':'content/sessions.json','description':"Ajoutez une session : elle s'affiche sur l'accueil, l'agenda et la fiche formation. Le site met en avant la plus proche, puis la retire d'elle-même une fois passée.",'fields':[LS('sessions','Sessions',summary='{{fields.date | date("DD/MM/YYYY")}} · {{fields.formation}}',label_singular='session',add_to_top=True,fields=[S('formation','Formation',req=True,**FORM_SEL),S('date','Date de début',req=True,w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('titre','Titre affiché',"Laissez vide pour reprendre le nom de la formation."),S('accroche','Phrase courte'),S('lieu','Lieu'),S('longue','Formation longue (plusieurs semaines)',"Si coché, la session s'affiche « en cours » après son ouverture.",w='boolean',default=False),S('fin','Date de fin (formations longues)',w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD')])]},
    {'name':'formations','label':'Formations (catalogue)','file':'content/formations.json','fields':[LS('formations','Formations',summary='{{fields.titre}}',thumbnail='photo',label_singular='formation',fields=[S('titre','Nom de la formation',req=True),S('id','Adresse de la page',"Mots en minuscules séparés par des tirets, sans accents. Ne la changez plus une fois publiée.",req=True,pattern=['^[a-z0-9-]+$','Minuscules, chiffres et tirets uniquement']),S('resume','Résumé (une phrase)',req=True,w='text'),S('certifiante','Formation certifiante',w='boolean',default=False),S('icone','Pictogramme',w='select',options=ICONS,default='award'),IMG('photo','Photo'),CAD,S('publics','Publics',w='select',multiple=True,options=[{'label':'Administrateurs','value':'adm'},{'label':'Dirigeants','value':'dir'},{'label':'Banque et assurance','value':'fin'}]),LS('introduction','Présentation (paragraphes)',field=S('paragraphe','Paragraphe',w='text')),LS('public_cible','À qui s\'adresse la formation'),S('titre_competences','Titre de la liste de compétences',"Par défaut : « Ce que vous saurez faire »."),LS('competences','Compétences développées'),LS('infos','Informations pratiques',fields=[S('icone','Pictogramme',w='select',options=ICONS),S('libelle','Intitulé'),S('valeur','Valeur')]),S('formations_liees','Formations liées',w='relation',multiple=True,collection='catalogue',file='formations',value_field='formations.*.id',search_fields=['formations.*.titre'],display_fields=['formations.*.titre'])])]}]},
  {'name':'actualites','label':'Actualités et Notes','icon':'newspaper','files':[
    {'name':'liste','label':'Toutes les actualités','file':'content/actualites.json','description':"Une actualité datée dans le futur ne s'affiche qu'à partir de cette date.",'fields':[LS('actualites','Actualités',summary='{{fields.date | date("DD/MM/YYYY")}} · {{fields.titre}}',thumbnail='photo',label_singular='actualité',add_to_top=True,fields=[S('titre','Titre',req=True),S('id','Adresse de la page',"Minuscules et tirets, sans accents. Ne la changez plus une fois publiée.",req=True,pattern=['^[a-z0-9-]+$','Minuscules, chiffres et tirets uniquement']),S('categorie','Catégorie',req=True,w='select',options=['Formations',"Notes de l'IMADS",'Événements']),S('date','Date de publication',req=True,w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('masquer_apres','Retirer de l\'accueil après le',"Utile pour une annonce de date.",w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('chapeau','Chapeau (résumé)',req=True,w='text'),IMG('photo','Photo du haut de page'),CAD,S('citation','Citation mise en avant',w='text'),LS('points_cles','Points clés'),LS('texte','Texte de l\'article (paragraphes)',field=S('paragraphe','Paragraphe',w='text')),S('formation','Formation liée',**FORM_SEL),LS('galerie','Photos de l\'article',field=IMG('photo','Photo')),S('icone','Pictogramme',w='string'),S('mise_en_forme','Mise en forme',w='select',options=[{'label':'Standard','value':''},{'label':'Annonce du Certificat','value':'cert'}])])]}]},
  {'name':'pages','label':'Textes des pages','icon':'description','files':[page_file('accueil','Accueil','content/pages/accueil.json'),page_file('a-propos',"L'institut",'content/pages/a-propos.json'),page_file('commun','Encadrés communs à plusieurs pages','content/pages/commun.json'),bandeaux]},
  {'name':'pages-libres','label':'Nouvelles pages','icon':'note_add','files':[
    {'name':'liste','label':'Pages créées par l\'IMADS','file':'content/pages-libres.json','description':"Créez une page en empilant des blocs. Elle est ajoutée au pied de page, et au menu si vous le demandez.",'fields':[LS('pages','Pages',summary='{{fields.titre}}',thumbnail='photo',label_singular='page',fields=[S('titre','Titre de la page',req=True),S('slug','Adresse de la page',"Minuscules et tirets, ex. « nos-intervenants ». La page sera à l'adresse …/#p-nos-intervenants.",req=True,pattern=['^[a-z0-9-]+$','Minuscules, chiffres et tirets uniquement']),S('sous_titre','Texte sous le titre',w='text'),IMG('photo','Photo du haut de page'),CAD,S('menu','Afficher dans le menu principal',"2 pages au maximum.",w='boolean',default=False),S('menu_libelle','Nom court dans le menu'),LS('blocs','Contenu de la page',"Ajoutez, déplacez ou supprimez des blocs.",types=BLOCS,typeKey='type')])]}]},
  {'name':'institut','label':"L'institut",'icon':'apartment','files':[
    {'name':'expertises','label':"Domaines d'expertise",'file':'content/expertises.json','fields':[LS('expertises','Domaines',summary='{{fields.titre}}',label_singular='domaine',fields=[S('titre','Titre',req=True),S('id','Adresse de la page',req=True,pattern=['^[a-z0-9-]+$','Minuscules, chiffres et tirets uniquement']),S('resume','Résumé',w='text'),S('description','Description',w='text'),S('icone','Pictogramme',w='select',options=ICONS),S('formation','Formation associée',**FORM_SEL),LS('points','Points clés',fields=[S('titre','Titre'),S('texte','Texte',w='text')]),LS('questions','Questions du diagnostic')])]},
    {'name':'mediatheque','label':'Médiathèque (photos)','file':'content/mediatheque.json','fields':[LS('photos','Photos',summary='{{fields.legende}}',thumbnail='photo',label_singular='photo',fields=[IMG('photo','Photo',req=True),S('legende','Légende',req=True)])]},
    {'name':'partenaires','label':'Partenaires','file':'content/partenaires.json','fields':[LS('partenaires','Partenaires',summary='{{fields.nom}}',thumbnail='logo',label_singular='partenaire',fields=[S('nom','Nom',req=True),IMG('logo','Logo'),S('texte','Texte',w='text'),S('lien','Lien (facultatif)')])]},
    {'name':'evenements','label':'Événements (agenda)','file':'content/evenements.json','fields':[LS('evenements','Événements',summary='{{fields.periode}} · {{fields.titre}}',label_singular='événement',fields=[S('periode','Date ou période',"Ex. « Septembre 2026 »",req=True),S('titre','Titre',req=True),S('texte','Texte',w='text'),S('lien','Lien',"Ex. #actualite-prix-excellence-ita"),S('icone','Pictogramme',w='select',options=ICONS)])]}]},
  {'name':'reglages','label':'Coordonnées','icon':'call','files':[
    {'name':'coordonnees','label':'Coordonnées et pied de page','file':'content/reglages.json','fields':[S('telephone','Téléphone principal',req=True),S('telephone_2','Second téléphone'),S('email','Adresse e-mail',req=True),S('adresse','Adresse'),S('linkedin','Page LinkedIn'),S('presentation','Présentation dans le pied de page',w='text'),S('formulaire_adresse','Réception des formulaires : adresse du service',"Adresse fournie par le service de formulaires (par exemple https://formspree.io/f/… ou https://api.web3forms.com/submit). Laissez vide : les visiteurs envoient alors leur demande depuis leur propre messagerie, vers l'adresse e-mail ci-dessus."),S('formulaire_cle','Réception des formulaires : clé publique',"Uniquement si le service la demande (Web3Forms). Ce n'est pas un mot de passe."),S('mesure_audience','Mesure d\'audience : adresse GoatCounter',"Par exemple https://imads.goatcounter.com/count. Laissez vide pour ne rien mesurer.")]}]}
 ]}
COL={c['name']:c for c in cfg['collections']}
def FILE(c,n):return [f for f in COL[c]['files'] if f['name']==n][0]
_s=FILE('catalogue','sessions');_e=FILE('institut','evenements')
_s['label']='Sessions de formation';_e['label']='Événements'
COL['catalogue'].update(label='Formations',icon='school');COL['catalogue']['files']=[FILE('catalogue','formations')]
COL['catalogue']['files'][0]['label']='Catalogue des formations'
COL['institut']['files']=[f for f in COL['institut']['files'] if f['name']!='evenements']
COL['reglages'].update(label='Réglages',icon='settings')
COL['pages'].update(label='Textes des pages',icon='article')
agenda={'name':'agenda','label':'Agenda','icon':'calendar_month','description':"Les sessions s'affichent sur l'accueil, dans l'agenda et sur la fiche de chaque formation.",'files':[_s,_e]}
cfg['collections']=[agenda,COL['actualites'],COL['catalogue'],{'name':'d1','divider':True},COL['pages'],COL['pages-libres'],COL['institut'],{'name':'d2','divider':True},COL['reglages']]
cfg['editor']={'preview':False}
cfg['logo']={'src':'../img/logo.svg','show_in_header':True}
for c in cfg['collections']:
    for f in c.get('files',[]):
        d=f.pop('description',None)
        if d:
            f0=f['fields'][0]
            if f0['widget'] in ('list','object') and 'hint' not in f0: f0['hint']=d
            else: c.setdefault('description',d)
yaml.safe_dump(cfg,open(AD+'config.yml','w'),allow_unicode=True,sort_keys=False,width=200)
open(AD+'index.html','w').write('''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>IMADS · Gestion du site</title>
<link rel="icon" href="../img/logo.svg">
<meta name="theme-color" content="#0e2a17">
<link rel="preload" href="fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>
/* habillage IMADS de l'espace de gestion */
@font-face{font-family:"Hanken Grotesk";font-weight:100 900;font-display:swap;src:url(fonts/hanken-grotesk-latin-wght-normal.woff2) format("woff2")}
:root,:root[data-theme]{--sui-base-hue:118!important;--sui-font-family-default:"Hanken Grotesk",system-ui,sans-serif!important}
:root[data-theme=light]{--sui-primary-accent-color:#1c7118!important;--sui-primary-accent-color-text:#17601a!important;--sui-primary-accent-color-light:#2a8a25!important}
:root[data-theme=light] body{background:#f5f6f2}
button:has(>img.logo){width:auto!important;padding:0 10px!important}
button>img.logo{width:auto!important;height:26px!important;max-width:120px!important}
</style>
</head>
<body>
<script src="sveltia-cms.js"></script>
</body>
</html>
''')
print('ok')
