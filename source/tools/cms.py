import json,yaml
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
CT=R+'content/' if os.path.isdir(R+'content') else R+'../content/'
AD=R+'admin/' if os.path.isdir(R+'admin') else R+'../admin/'
fields=json.load(open(R+'tools/fields.json'))
SJ=json.load(open(R+'site.json')) if os.path.exists(R+'site.json') else {}
REPO=SJ.get('repo','ossatureconseil/imads');SURL=SJ.get('url','https://ossatureconseil.github.io/imads/');AUTH=SJ.get('auth','https://cms-auth.ossature-conseil.workers.dev')
ICONS=['award','gavel','landmark','users','shield-check','scale','trending-up','calendar-days','handshake','phone','badge-check','map-pin','medal']
FORMS=[f['id'] for f in json.load(open(CT+'formations.json'))['formations']]
def S(n,l,h=None,req=False,w='string',**k):
    d={'name':n,'label':l,'widget':w}
    if h:d['hint']=h
    d['required']=req
    d.update(k);return d
def IMG(n,l,h=None,req=False):return S(n,l,h,req,'image',choose_url=False)
ICL={'award':'Médaille','gavel':'Marteau de justice','landmark':'Institution','users':'Groupe de personnes','shield-check':'Bouclier','scale':'Balance','trending-up':'Courbe en hausse','calendar-days':'Calendrier','handshake':'Poignée de main','phone':'Téléphone','badge-check':'Validé','map-pin':'Lieu','medal':'Récompense','newspaper':'Journal','graduation-cap':'Diplôme','signature':'Signature','shield-alert':'Bouclier d’alerte','chart-column':'Graphique','building-2':'Bâtiment','user-check':'Personne validée','circle-check':'Coche'}
ICO=[{'label':ICL[k],'value':k} for k in ICONS+['shield-alert','chart-column','building-2','user-check','circle-check']]
ICO_N=ICO+[{'label':ICL[k],'value':k} for k in ['newspaper','graduation-cap','signature']]
CAD=S('position','Partie de la photo à garder visible',"Utile si la photo est mal coupée sur téléphone. Sinon, laissez « Automatique ».",w='select',default='auto',options=[{'label':'Automatique (recommandé)','value':'auto'},{'label':'Le haut (visages)','value':'haut'},{'label':'Le centre','value':'centre'},{'label':'Le bas','value':'bas'},{'label':'La gauche','value':'gauche'},{'label':'La droite','value':'droite'}])
CADH={'name':'cadrage','label':'Réglage précédent','widget':'hidden'}
ADR=lambda n='id':S(n,'Adresse de la page',"Créée automatiquement à partir du titre, environ deux minutes après l'enregistrement. Rien à saisir.",readonly=True)
_PG=[('accueil','Accueil'),('formations','Formations'),('agenda','Agenda'),('actualites','Actualités'),('a-propos',"L'institut"),('expertises',"Domaines d'expertise"),('diagnostic','Diagnostic'),('inscription','Inscription'),('sur-mesure','Formations sur mesure'),('contact','Contact'),('trouver-un-administrateur','Trouver un administrateur'),('mediatheque','Médiathèque')]
PAGE_OPTS=[{'label':l,'value':'#'+k} for k,l in _PG]+[{'label':'Formation : '+f['titre'],'value':'#formation-'+f['id']} for f in json.load(open(CT+'formations.json'))['formations'] if f.get('id')]+[{'label':'Page : '+q['titre'],'value':'#p-'+q['slug']} for q in (json.load(open(CT+'pages-libres.json')).get('pages') or []) if q.get('slug') and q.get('titre')]
def LINK(label='Lien du bouton',aide="Le bouton mènera vers cette page."):return [S('lien',label+' : page du site',aide,w='select',options=PAGE_OPTS),S('lien_externe',"Ou adresse d'un autre site","Par exemple https://www.exemple.com. Laissez vide si vous avez choisi une page ci-dessus.")]
def LS(n,l,h=None,**k):return S(n,l,h,False,'list',**k)
FORM_SEL=dict(widget='relation',collection='catalogue',file='formations',value_field='formations.*.id',search_fields=['formations.*.titre'],display_fields=['formations.*.titre'])
def page_file(pg,label,file):
    fl=[]
    for k,l,w in fields[pg]:
        if w=='list':fl.append(LS(k,l))
        else:fl.append(S(k,l,w=('text' if w=='text' else 'string')))
    if pg=='accueil':fl.insert(5,LS('bannieres','Bannière : photos (3 conseillées)',"Elles défilent en fondu. Photos horizontales, avec des personnes, au moins 1600 px de large.",max=3,fields=[IMG('photo','Photo',req=True),CAD,CADH]))
    return {'name':pg,'label':label,'file':file,'fields':fl}
BD=json.load(open(CT+'bandeaux.json'))
NAMES={'formations':'Formations','agenda':'Agenda','actualites':'Actualités','a-propos':"L'institut",'expertises':"Domaines d'expertise",'diagnostic':'Diagnostic','inscription':'Inscription','sur-mesure':'Formations sur mesure','contact':'Contact','trouver-un-administrateur':'Trouver un administrateur','mediatheque':'Médiathèque','mentions-legales':'Mentions légales','confidentialite':'Confidentialité'}
bandeaux={'name':'bandeaux','label':'Haut des pages (titre, texte, photo)','file':'content/bandeaux.json','description':"Le bandeau vert en haut de chaque page.",'fields':[{'name':k,'label':'Page « %s »'%NAMES[k],'widget':'object','required':False,'summary':'{{fields.titre}}','collapsed':True,'fields':[S('titre','Titre'),S('sous_titre','Texte sous le titre',w='text'),IMG('photo','Photo de fond'),CAD,CADH]} for k in BD]}
BLOCS=[
 {'name':'texte','label':'Texte','widget':'object','fields':[S('titre','Titre'),S('texte','Texte',w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text'])]},
 {'name':'texte_photo','label':'Texte et photo','widget':'object','fields':[S('titre','Titre'),S('texte','Texte',w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text']),IMG('photo','Photo'),S('legende','Légende de la photo'),S('photo_a_gauche','Photo à gauche',w='boolean',default=False),S('bouton','Texte du bouton'),*LINK()]},
 {'name':'chiffres','label':'Chiffres clés','widget':'object','fields':[S('titre','Titre'),LS('elements','Chiffres',max=4,fields=[S('valeur','Chiffre',req=True),S('libelle','Ce qu\'il représente')])]},
 {'name':'cartes','label':'Cartes','widget':'object','fields':[S('titre','Titre'),S('texte','Texte d\'introduction',w='text'),LS('elements','Cartes',fields=[S('titre','Titre',req=True),S('texte','Texte',w='text'),*LINK('Lien (facultatif)',"La carte mènera vers cette page.")])]},
 {'name':'questions','label':'Questions fréquentes','widget':'object','fields':[S('titre','Titre'),LS('elements','Questions',fields=[S('question','Question',req=True),S('reponse','Réponse',w='markdown',buttons=['bold','italic','link','bulleted-list'],editor_components=[],modes=['rich_text'])])]},
 {'name':'citation','label':'Citation','widget':'object','fields':[S('texte','Citation',req=True,w='text'),S('auteur','Auteur')]},
 {'name':'photo','label':'Grande photo','widget':'object','fields':[IMG('photo','Photo',req=True),S('legende','Légende')]},
 {'name':'appel','label':'Bandeau d\'appel (bouton)','widget':'object','fields':[S('titre','Titre',req=True),S('texte','Texte'),S('bouton','Texte du bouton'),*LINK()]}]
cfg={
 'backend':{'name':'github','repo':REPO,'branch':'main','base_url':AUTH,'auth_scope':'public_repo','commit_messages':{'create':'Ajout : {{slug}}','update':'Mise à jour : {{slug}}','delete':'Suppression : {{slug}}','uploadMedia':'Photo ajoutée : {{path}}','deleteMedia':'Photo supprimée : {{path}}'}},
 'app_title':'IMADS · Gestion du site','logo':{'src':'../img/logo.svg'},
 'site_url':SURL,'display_url':SURL,
 'publish_mode':{'type':'editorial_workflow','stages':['draft','pending_publish'],'direct_publish':True},
 'media_folder':'img/uploads','public_folder':'img/uploads',
 'media_libraries':{'default':{'config':{'max_file_size':15000000,'slugify_filename':True,'transformations':{'raster_image':{'format':'webp','quality':82,'width':2000}}}}},
 'slug':{'encoding':'ascii','clean_accents':True},
 'collections':[
  {'name':'catalogue','label':'Formations et sessions','icon':'school','files':[
    {'name':'sessions','label':'Sessions (dates)','file':'content/sessions.json','description':"Ajoutez une session : elle s'affiche sur l'accueil, l'agenda et la fiche formation. Le site met en avant la plus proche, puis la retire d'elle-même une fois passée.",'fields':[LS('sessions','Sessions',summary='{{fields.date | date("DD/MM/YYYY")}} · {{fields.formation}}',label_singular='session',add_to_top=True,fields=[S('formation','Formation',"Une formation tout juste ajoutée au catalogue apparaît dans cette liste environ deux minutes plus tard.",req=True,**FORM_SEL),S('date','Date de début',req=True,w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('titre','Titre affiché',"Laissez vide pour reprendre le nom de la formation."),S('accroche','Phrase courte'),S('lieu','Lieu'),S('longue','Formation longue (plusieurs semaines)',"Si coché, la session s'affiche « en cours » après son ouverture.",w='boolean',default=False),S('fin','Date de fin (formations longues)',w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD')])]},
    {'name':'formations','label':'Formations (catalogue)','file':'content/formations.json','fields':[LS('formations','Formations',summary='{{fields.titre}}',thumbnail='photo',label_singular='formation',fields=[S('titre','Nom de la formation',req=True,pattern=['^[\\s\\S]{0,110}$','110 caractères au maximum']),S('resume','Résumé (une phrase)',req=True,w='text'),S('certifiante','Formation certifiante',w='boolean',default=False),S('icone','Pictogramme',w='select',options=ICO,default='award'),IMG('photo','Photo'),CAD,CADH,S('publics','Publics',w='select',multiple=True,options=[{'label':'Administrateurs','value':'adm'},{'label':'Dirigeants','value':'dir'},{'label':'Banque et assurance','value':'fin'}]),LS('introduction','Présentation (paragraphes)',field=S('paragraphe','Paragraphe',w='text')),LS('public_cible','À qui s\'adresse la formation'),S('titre_competences','Titre de la liste de compétences',"Par défaut : « Ce que vous saurez faire »."),LS('competences','Compétences développées'),LS('infos','Informations pratiques',fields=[S('icone','Pictogramme',w='select',options=ICO),S('libelle','Intitulé'),S('valeur','Valeur')]),S('formations_liees','Formations liées',w='relation',multiple=True,collection='catalogue',file='formations',value_field='formations.*.id',search_fields=['formations.*.titre'],display_fields=['formations.*.titre']),ADR()])]}]},
  {'name':'actualites','label':'Actualités et Notes','icon':'newspaper','files':[
    {'name':'liste','label':'Toutes les actualités','file':'content/actualites.json','description':"Une actualité datée dans le futur ne s'affiche qu'à partir de cette date.",'fields':[LS('actualites','Actualités',summary='{{fields.date | date("DD/MM/YYYY")}} · {{fields.titre}}',thumbnail='photo',label_singular='actualité',add_to_top=True,fields=[S('titre','Titre',req=True,pattern=['^[\\s\\S]{0,140}$','140 caractères au maximum']),S('categorie','Catégorie',req=True,w='select',options=['Formations',"Notes de l'IMADS",'Événements']),S('date','Date de publication',req=True,w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('masquer_apres','Retirer de l\'accueil après le',"Utile pour une annonce de date.",w='datetime',time_format=False,date_format='DD/MM/YYYY',format='YYYY-MM-DD'),S('chapeau','Résumé affiché sous le titre',req=True,w='text'),IMG('photo','Photo du haut de page'),CAD,CADH,S('citation','Citation mise en avant',w='text'),LS('points_cles','Points clés'),LS('texte','Texte de l\'article (paragraphes)',field=S('paragraphe','Paragraphe',w='text')),S('formation','Formation liée',**FORM_SEL),LS('galerie','Photos de l\'article',field=IMG('photo','Photo')),S('icone','Pictogramme',w='select',options=ICO_N),S('mise_en_forme','Mise en forme',w='select',options=[{'label':'Standard','value':''},{'label':'Annonce du Certificat','value':'cert'},{'label':'Annonce de distinction','value':'award'}]),ADR()])]}]},
  {'name':'pages','label':'Textes des pages','icon':'description','files':[page_file('accueil','Accueil','content/pages/accueil.json'),page_file('a-propos',"L'institut",'content/pages/a-propos.json'),page_file('commun','Encadrés communs à plusieurs pages','content/pages/commun.json'),bandeaux]},
  {'name':'pages-libres','label':'Nouvelles pages','icon':'note_add','files':[
    {'name':'liste','label':'Pages créées par l\'IMADS','file':'content/pages-libres.json','description':"Créez une page en empilant des blocs. Elle est ajoutée au pied de page, et au menu si vous le demandez.",'fields':[LS('pages','Pages',summary='{{fields.titre}}',thumbnail='photo',label_singular='page',fields=[S('titre','Titre de la page',req=True,pattern=['^[\\s\\S]{0,90}$','90 caractères au maximum']),S('sous_titre','Texte sous le titre',w='text'),IMG('photo','Photo du haut de page'),CAD,CADH,S('menu','Afficher dans le menu principal',"2 pages au maximum.",w='boolean',default=False),S('menu_libelle','Nom court dans le menu'),LS('blocs','Contenu de la page',"Ajoutez, déplacez ou supprimez des blocs.",types=BLOCS,typeKey='type'),ADR('slug')])]}]},
  {'name':'institut','label':"L'institut",'icon':'apartment','files':[
    {'name':'expertises','label':"Domaines d'expertise",'file':'content/expertises.json','fields':[LS('expertises','Domaines',summary='{{fields.titre}}',label_singular='domaine',fields=[S('titre','Titre',req=True),S('resume','Résumé',w='text'),S('description','Description',w='text'),S('icone','Pictogramme',w='select',options=ICO),S('formation','Formation associée',**FORM_SEL),LS('points','Points clés',fields=[S('titre','Titre'),S('texte','Texte',w='text')]),LS('questions','Questions du diagnostic'),ADR()])]},
    {'name':'mediatheque','label':'Médiathèque (photos)','file':'content/mediatheque.json','fields':[LS('photos','Photos',summary='{{fields.legende}}',thumbnail='photo',label_singular='photo',add_to_top=True,fields=[IMG('photo','Photo',req=True),S('legende','Légende',req=True)])]},
    {'name':'partenaires','label':'Partenaires','file':'content/partenaires.json','fields':[LS('partenaires','Partenaires',summary='{{fields.nom}}',thumbnail='logo',label_singular='partenaire',fields=[S('nom','Nom',req=True),IMG('logo','Logo'),S('texte','Texte',w='text'),S('lien','Site internet du partenaire (facultatif)',"Par exemple https://www.exemple.com")])]},
    {'name':'evenements','label':'Événements (agenda)','file':'content/evenements.json','fields':[LS('evenements','Événements',summary='{{fields.periode}} · {{fields.titre}}',label_singular='événement',add_to_top=True,fields=[S('periode','Date ou période',"Ex. « Septembre 2026 »",req=True),S('titre','Titre',req=True),S('texte','Texte',w='text'),S('actualite','Actualité liée',"Le titre de l'événement mènera vers cette actualité.",w='relation',collection='actualites',file='liste',value_field='actualites.*.id',search_fields=['actualites.*.titre'],display_fields=['actualites.*.titre']),*LINK('Ou lien',"Le titre de l'événement mènera vers cette page."),S('icone','Pictogramme',w='select',options=ICO)])]}]},
  {'name':'reglages','label':'Coordonnées','icon':'call','files':[
    {'name':'coordonnees','label':'Coordonnées et pied de page','file':'content/reglages.json','fields':[S('telephone','Téléphone principal',req=True),S('telephone_2','Second téléphone'),S('email','Adresse e-mail',req=True),S('adresse','Adresse'),S('linkedin','Page LinkedIn',"Adresse de la page, par exemple https://www.linkedin.com/company/…"),S('presentation','Présentation dans le pied de page',w='text'),{'name':'formulaire_adresse','widget':'hidden'},{'name':'formulaire_cle','widget':'hidden'},{'name':'mesure_audience','widget':'hidden'}]}]}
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
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<meta name="theme-color" content="#ffffff">
<link rel="preload" href="fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="theme.css?v=7">
<script src="tableau.js?v=7"></script>
<script>try{const p=JSON.parse(localStorage.getItem("sveltia-cms.prefs")||"{}");if(!p.locale||p.locale==="auto"){p.locale="fr";localStorage.setItem("sveltia-cms.prefs",JSON.stringify(p))}}catch(e){}</script>
<script>(()=>{const h=document.documentElement,f=()=>{if(h.dataset.theme!=="light")h.dataset.theme="light"};f();new MutationObserver(f).observe(h,{attributes:true,attributeFilter:["data-theme"]})})()</script>
</head>
<body>
<script src="sveltia-cms.js"></script>
</body>
</html>
''')
print('ok')
