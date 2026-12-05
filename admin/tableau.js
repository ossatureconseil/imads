/* Page d'accueil de l'espace de gestion IMADS */
(()=>{
let REPO='ossatureconseil/imads';const SITE='../';fetch(SITE+'site.json',{cache:'no-store'}).then(r=>r.ok?r.json():{}).then(j=>{if(j&&j.repo)REPO=j.repo}).catch(()=>{});
const E=v=>String(v??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const I=n=>`<span class="material-symbols-outlined" aria-hidden="true">${n}</span>`;
const today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const fr=s=>{if(!s)return'';const d=new Date(String(s).slice(0,10)+'T12:00:00');if(isNaN(d))return'';return d.toLocaleDateString('fr-FR',{day:'numeric',month:'long',year:'numeric'})};
const frc=s=>{const d=new Date(String(s).slice(0,10)+'T12:00:00');if(isNaN(d))return{j:'',m:''};return{j:d.getDate(),m:d.toLocaleDateString('fr-FR',{month:'short'}).replace('.','')}};
const ago=s=>{const m=Math.round((Date.now()-new Date(s))/60000);if(m<2)return"à l'instant";if(m<60)return`il y a ${m} min`;const h=Math.round(m/60);if(h<24)return`il y a ${h} h`;const j=Math.round(h/24);return j<2?'hier':j<31?`il y a ${j} jours`:fr(s)};
const J=async(u,o)=>{const r=await fetch(u,Object.assign({cache:'no-store'},o));if(!r.ok)throw new Error(r.status);return r.json()};
const JG=async u=>{const k='tb:'+u;try{const c=JSON.parse(sessionStorage.getItem(k)||'null');if(c&&Date.now()-c.t<120000)return c.v}catch(e){}const v=await J(u);try{sessionStorage.setItem(k,JSON.stringify({t:Date.now(),v}))}catch(e){}return v};

const ADD=[
 {k:'session',t:'Ajouter une session',s:'Une date de formation dans l’agenda',i:'calendar_add_on',h:'#/collections/agenda/entries/sessions',b:'session'},
 {k:'actu',t:'Publier une actualité',s:'Une nouvelle, une note ou un compte rendu',i:'post_add',h:'#/collections/actualites/entries/liste',b:'actualité'},
 {k:'evt',t:'Annoncer un événement',s:'Une conférence, une remise de prix…',i:'campaign',h:'#/collections/agenda/entries/evenements',b:'événement'},
 {k:'page',t:'Créer une page',s:'Une page nouvelle, construite par blocs',i:'note_add',h:'#/collections/pages-libres/entries/liste',b:'page'},
 {k:'form',t:'Ajouter une formation',s:'Une nouvelle formation au catalogue',i:'school',h:'#/collections/catalogue/entries/formations',b:'formation'},
 {k:'photo',t:'Ajouter des photos',s:'À la médiathèque du site',i:'add_photo_alternate',h:'#/collections/institut/entries/mediatheque',b:'photo'}];
const GROUPS=[
 {t:'Pages du site',s:'Les textes et photos de chaque page',items:[
  {t:'Page d’accueil',s:'Bannière, sections et boutons',i:'home',h:'#/collections/pages/entries/accueil'},
  {t:'Page « L’institut »',s:'Mission, valeurs, histoire',i:'apartment',h:'#/collections/pages/entries/a-propos'},
  {t:'Haut de chaque page',s:'Titre, texte et photo du bandeau',i:'view_day',h:'#/collections/pages/entries/bandeaux'},
  {t:'Encadrés communs',s:'Blocs repris sur plusieurs pages',i:'dashboard',h:'#/collections/pages/entries/commun'},
  {t:'Pages créées par l’IMADS',s:'Vos pages supplémentaires',i:'note_add',h:'#/collections/pages-libres/entries/liste',n:['pages-libres','pages']}]},
 {t:'Fiches',s:'Formations, dates, actualités et contenus',items:[
  {t:'Formations',s:'Le catalogue',i:'school',h:'#/collections/catalogue/entries/formations',n:['formations','formations']},
  {t:'Sessions',s:'Les dates de formation',i:'event',h:'#/collections/agenda/entries/sessions',n:['sessions','sessions']},
  {t:'Événements',s:'Conférences, remises de prix',i:'campaign',h:'#/collections/agenda/entries/evenements',n:['evenements','evenements']},
  {t:'Actualités et Notes',s:'Articles et annonces',i:'newspaper',h:'#/collections/actualites/entries/liste',n:['actualites','actualites']},
  {t:'Domaines d’expertise',s:'Les six domaines',i:'category',h:'#/collections/institut/entries/expertises',n:['expertises','expertises']},
  {t:'Partenaires',s:'Logos et présentations',i:'handshake',h:'#/collections/institut/entries/partenaires',n:['partenaires','partenaires']},
  {t:'Médiathèque',s:'Photos des événements',i:'photo_library',h:'#/collections/institut/entries/mediatheque',n:['mediatheque','photos']}]},
 {t:'Réglages',s:'Informations générales et fichiers',items:[
  {t:'Coordonnées et pied de page',s:'Téléphones, e-mail, adresse',i:'call',h:'#/collections/reglages/entries/coordonnees'},
  {t:'Photos et fichiers',s:'Toutes les images envoyées',i:'perm_media',h:'#/assets'},
  {t:'Brouillons à publier',s:'Modifications en attente',i:'edit_note',h:'#/workflow'}]}];
const MSG=[[/sessions/,'Agenda : sessions'],[/evenements/,'Agenda : événements'],[/actualites|liste/,'Actualités'],[/formations/,'Catalogue des formations'],[/accueil/,'Textes de la page d’accueil du site'],[/a-propos/,'Textes de « L’institut »'],[/commun/,'Encadrés communs'],[/bandeaux/,'Haut des pages'],[/coordonnees|reglages/,'Coordonnées'],[/mediatheque/,'Médiathèque'],[/partenaires/,'Partenaires'],[/expertises/,'Domaines d’expertise'],[/Photo ajoutée/,'Photo ajoutée'],[/Photo supprimée/,'Photo supprimée']];
const label=m=>{for(const[r,l]of MSG)if(r.test(m))return l;return m.replace(/^(Mise à jour|Ajout|Suppression) : /,'')};
const verb=m=>/^Ajout/.test(m)?'Ajout':/^Suppression/.test(m)?'Suppression':/^Photo/.test(m)?'Photos':'Modification';

const TB=()=>document.querySelector('.bottom-navigation [role=toolbar]')||document.querySelector('[role=toolbar][aria-label=Globale],[role=toolbar][aria-label=Global]');
let root,shown=false,skip1=false;const start=location.hash;
const user=()=>{try{const u=JSON.parse(localStorage.getItem('sveltia-cms.user')||'null');return u&&u.name||''}catch(e){return''}};

function go(h,b){hide();location.hash=h;if(!b)return;const t0=Date.now();const iv=setInterval(()=>{const btn=[...document.querySelectorAll('.content-editor button')].find(x=>{const t=x.textContent.replace(/[\u2066-\u2069]/g,'').replace(/\s+/g,' ').trim().toLowerCase();return t==='add ajouter '+b||t==='ajouter '+b||t==='add add '+b||t==='add '+b});if(btn){clearInterval(iv);setTimeout(()=>btn.click(),150)}else if(Date.now()-t0>8000)clearInterval(iv)},200)}

function build(){
 root=document.createElement('div');root.id='tb';root.hidden=true;root.setAttribute('role','region');root.setAttribute('aria-label','Accueil de l’espace de gestion');
 const n=user().split(' ')[0];const d=new Date().toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
 root.innerHTML=`<div class="tb-in">
 <header class="tb-hd"><div><p class="tb-date">${E(d.charAt(0).toUpperCase()+d.slice(1))}</p><h1 tabindex="-1">${n?'Bonjour '+E(n):'Bonjour'}</h1><p class="tb-lead">Voici l’état du site de l’IMADS et les actions les plus courantes.</p></div>
 <div class="tb-hda"><a class="tb-btn ghost" href="${SITE}" target="_blank" rel="noopener">${I('open_in_new')}Voir le site</a>
 <div class="tb-dd"><button class="tb-btn pri" type="button" aria-expanded="false" aria-haspopup="true" id="tb-plus">${I('add')}Ajouter</button>
 <div class="tb-menu" role="menu" hidden>${ADD.map(a=>`<button type="button" role="menuitem" data-k="${a.k}">${I(a.i)}${E(a.t)}</button>`).join('')}</div></div></div></header>
 <section class="tb-kpis" aria-label="Indicateurs">
  <a class="tb-kpi" href="#" data-kpi="visites"><span class="tb-kl">${I('visibility')}Visites du site</span><strong>…</strong><span class="tb-ks"></span></a>
  <a class="tb-kpi" href="#" data-kpi="demandes"><span class="tb-kl">${I('mark_email_unread')}Demandes reçues</span><strong>…</strong><span class="tb-ks"></span></a>
  <a class="tb-kpi" href="#/collections/agenda/entries/sessions" data-kpi="sessions"><span class="tb-kl">${I('event_upcoming')}Sessions à venir</span><strong>…</strong><span class="tb-ks"></span></a>
  <a class="tb-kpi" href="#/collections/actualites/entries/liste" data-kpi="actus"><span class="tb-kl">${I('newspaper')}Actualités en ligne</span><strong>…</strong><span class="tb-ks"></span></a>
  <a class="tb-kpi" href="#/workflow" data-kpi="brouillons"><span class="tb-kl">${I('edit_note')}Brouillons à publier</span><strong>…</strong><span class="tb-ks"></span></a>
 </section>
 <div class="tb-groups">${GROUPS.map(g=>`<section class="tb-card tb-group"><h2>${E(g.t)}</h2><p class="tb-gs">${E(g.s)}</p><div class="tb-gl">${g.items.map(e=>`<a href="${e.h}" class="tb-e">${I(e.i)}<span><b>${E(e.t)}</b><small>${E(e.s)}</small></span>${e.n?`<em class="tb-n" data-n="${e.n.join(':')}"></em>`:''}${I('chevron_right')}</a>`).join('')}</div></section>`).join('')}</div>
 <div class="tb-grid">
  <section class="tb-card tb-actions"><h2>Que voulez-vous faire ?</h2>
   <div class="tb-add">${ADD.map(a=>`<button type="button" class="tb-a" data-k="${a.k}"><span class="tb-ai">${I(a.i)}</span><span><b>${E(a.t)}</b><small>${E(a.s)}</small></span></button>`).join('')}</div>
  </section>
  <div class="tb-side">
   <section class="tb-card"><div class="tb-ch"><h2>Prochaines sessions</h2><a href="#/collections/agenda/entries/sessions">Tout voir</a></div><ul class="tb-list" id="tb-sess"><li class="tb-empty">Chargement…</li></ul></section>
   <section class="tb-card"><div class="tb-ch"><h2>Dernières modifications</h2><a href="#/workflow">Brouillons</a></div><ul class="tb-list" id="tb-hist"><li class="tb-empty">Chargement…</li></ul></section>
   <section class="tb-card tb-help">${I('support_agent')}<div><b>Besoin d’aide ?</b><p>Ossature Advisory vous accompagne : <a href="mailto:s.sangare@ossatureadvisory.com">s.sangare@ossatureadvisory.com</a></p></div></section>
  </div>
 </div></div>`;
 document.body.appendChild(root);
 const plus=root.querySelector('#tb-plus'),menu=root.querySelector('.tb-menu');
 plus.onclick=e=>{e.stopPropagation();const o=menu.hidden;menu.hidden=!o;plus.setAttribute('aria-expanded',String(o));if(o)menu.querySelector('button').focus()};
 document.addEventListener('click',()=>{menu.hidden=true;plus.setAttribute('aria-expanded','false')});
 root.addEventListener('keydown',e=>{if(e.key==='Escape'&&!menu.hidden){menu.hidden=true;plus.focus()}});
 root.addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b){const a=ADD.find(x=>x.k===b.dataset.k);go(a.h,a.b);return}
  const l=e.target.closest('a[href^="#/"]');if(l){e.preventDefault();go(l.getAttribute('href'))}
  const k=e.target.closest('a[data-kpi="visites"],a[data-kpi="demandes"]');if(k){e.preventDefault();if(k.dataset.url)window.open(k.dataset.url,'_blank','noopener')}});
}
const setK=(k,v,s,off)=>{const el=root.querySelector(`[data-kpi="${k}"]`);el.querySelector('strong').textContent=v;el.querySelector('.tb-ks').textContent=s||'';el.classList.toggle('off',!!off)};

async function load(){
 const T=today();
 root.querySelectorAll('.tb-n').forEach(el=>{const[f,k]=el.dataset.n.split(':');J(SITE+'content/'+f+'.json').then(d=>{const n=(d[k]||[]).filter(Boolean).length;el.textContent=n}).catch(()=>{})});
 J(SITE+'content/sessions.json').then(async d=>{
  let F={};try{(await J(SITE+'content/formations.json')).formations.forEach(f=>F[f.id]=f.titre)}catch(e){}
  const up=(d.sessions||[]).filter(s=>s&&s.date&&String(s.date).slice(0,10)>=T).sort((a,b)=>a.date>b.date?1:-1);
  setK('sessions',up.length,up[0]?'Prochaine : '+fr(up[0].date):'Aucune session prévue');
  root.querySelector('#tb-sess').innerHTML=up.length?up.slice(0,4).map(s=>{const c=frc(s.date);return`<li><span class="tb-cal"><b>${c.j}</b>${E(c.m)}</span><span><b>${E(s.titre||F[s.formation]||s.formation)}</b>${s.lieu?`<small>${E(s.lieu)}</small>`:''}</span></li>`}).join(''):`<li class="tb-empty">Aucune session à venir. <button type="button" class="tb-link" data-k="session">Ajouter une session</button></li>`;
 }).catch(()=>setK('sessions','—','Indisponible'));
 J(SITE+'content/actualites.json').then(d=>{const on=(d.actualites||[]).filter(n=>n&&n.date&&String(n.date).slice(0,10)<=T).sort((a,b)=>a.date>b.date?-1:1);setK('actus',on.length,on[0]?'Dernière : '+fr(on[0].date):'')}).catch(()=>setK('actus','—','Indisponible'));
 let RG={};try{RG=await J(SITE+'content/reglages.json')}catch(e){}
 const gc=(RG.mesure_audience||'').match(/^https:\/\/([a-z0-9-]+)\.goatcounter\.com/);
 const mail=RG.email||'';
 if(gc){const b=`https://${gc[1]}.goatcounter.com`;root.querySelector('[data-kpi="visites"]').dataset.url=b;root.querySelector('[data-kpi="demandes"]').dataset.url=b;
  J(b+'/counter/TOTAL.json').then(r=>setK('visites',r.count,'Depuis la mise en route · détails')).catch(()=>setK('visites','—','Compteur public à autoriser',1));
  J(b+'/counter/demande-envoyee.json').then(r=>setK('demandes',r.count,'Formulaires envoyés depuis le site')).catch(()=>setK('demandes','0','Aucune demande comptée pour l’instant'));
 }else{setK('visites','—','Mesure à activer par Ossature',1);setK('demandes','—',mail?'Elles arrivent par e-mail à '+mail:'Mesure à activer par Ossature',1)}
 JG(`https://api.github.com/repos/${REPO}/pulls?state=open&per_page=50`).then(p=>{const c=p.filter(x=>/^cms\//.test(x.head?.ref||'')).length;setK('brouillons',c,c?'En attente de publication':'Tout est publié')}).catch(()=>setK('brouillons','—','Indisponible'));
 JG(`https://api.github.com/repos/${REPO}/commits?per_page=30`).then(cs=>{
  const L=cs.map(c=>({m:(c.commit.message||'').split('\n')[0],d:c.commit.author.date})).filter(c=>/^(Mise à jour|Ajout|Suppression) : |^Photo (ajoutée|supprimée)/.test(c.m)).filter((c,i,A)=>!i||label(c.m)+verb(c.m)!==label(A[i-1].m)+verb(A[i-1].m)).slice(0,5);
  root.querySelector('#tb-hist').innerHTML=L.length?L.map(c=>`<li><span class="tb-dot">${I(verb(c.m)==='Ajout'?'add':verb(c.m)==='Suppression'?'remove':verb(c.m)==='Photos'?'image':'edit')}</span><span><b>${E(label(c.m))}</b><small>${E(verb(c.m))} · ${E(ago(c.d))}</small></span></li>`).join(''):'<li class="tb-empty">Aucune modification récente.</li>';
 }).catch(()=>{root.querySelector('#tb-hist').innerHTML='<li class="tb-empty">Historique indisponible pour le moment.</li>'});
}
function place(){const tb=TB();if(!tb||!root)return;const r=tb.getBoundingClientRect();if(r.top>innerHeight/2){root.style.top='0';root.style.bottom=(innerHeight-r.top)+'px'}else{root.style.top=r.bottom+'px';root.style.bottom='0'}}
const INERT=on=>document.querySelectorAll('.page-root,.primary-sidebar,.main-inner').forEach(x=>{if(!root||!root.contains(x))x.inert=on});
function show(){if(!root)build();place();root.hidden=false;document.documentElement.classList.add('tb-on');INERT(true);load();root.scrollTop=0;mark(true);setTimeout(()=>root.querySelector('h1')?.focus({preventScroll:true}),50)}
function hide(){if(root){root.hidden=true;document.documentElement.classList.remove('tb-on');INERT(false);mark(false)}}
function mark(on){const b=document.getElementById('tb-home');if(b)b.classList.toggle('on',on)}
addEventListener('resize',place);
const isList=h=>/^#\/collections\/[^/]+\/?$/.test(h)||/^#\/collections\/?$/.test(h)||h===''||h==='#'||h==='#/';
addEventListener('hashchange',()=>{if(isList(location.hash)){show();return}if(skip1&&/^#\/collections\/agenda\/?$/.test(location.hash)){skip1=false;return}skip1=false;if(root&&!root.hidden)hide()});
setInterval(()=>{document.querySelectorAll('[role=menuitem]').forEach(x=>{if(/^Raccourcis clavier/.test(x.textContent.trim()))x.style.display='none'});document.querySelectorAll('[role=status].sui,.sui.infobar,[class*=infobar]').forEach(x=>{if(/disponible sur mobile|available in English|Change Language|available on mobile/i.test(x.textContent))x.style.display='none'});const tb=TB();if(!tb){if(root&&!root.hidden)hide();return}
 if(!document.getElementById('tb-home')){const g=tb.querySelector('.buttons');if(g){const b=document.createElement('button');b.id='tb-home';b.type='button';b.className='tb-home';b.title='Accueil';b.setAttribute('aria-label','Accueil');b.innerHTML=I('home')+'<span>Accueil</span>';b.onclick=()=>show();const logo=g.querySelector('button:has(>img.logo)');(logo||g.firstChild)?.after(b);mark(root&&!root.hidden)}}
 if(!document.getElementById('tb-addbtn')){const cr=tb.querySelector('[aria-label^="Créer"]');if(cr){const a=document.createElement('button');a.id='tb-addbtn';a.type='button';a.className='tb-addbtn';a.innerHTML=I('add')+'<span>Ajouter</span>';a.onclick=e=>{e.stopPropagation();show();setTimeout(()=>root.querySelector('#tb-plus').click(),60)};cr.before(a)}}
 if(!shown){shown=true;if(isList(start)){skip1=true;show()}}else if(root&&root.hidden&&isList(location.hash))show();},300);
})();
