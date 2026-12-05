/* Contenus : chargés depuis content/*.json (modifiables dans l'espace d'administration) */
const MOIS=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
const frD=d=>{if(!d)return'';const[y,m,j]=d.slice(0,10).split('-');return `${+j===1?'1er':+j} ${MOIS[+m-1]} ${y}`};
const imgKey=p=>{if(!p)return'';const m=String(p).match(/^\/?(?:imads\/)?img\/((?:c-|ita-|h\d)[\w-]*)\.webp$/);return m?m[1]:String(p).replace(/^\/(?=img\/)/,'')};
const RG=C.reglages||{};
const NB=x=>(x||'').replace(/ /g,'\u00a0');const CONTACT={tel:NB(RG.telephone),telHref:(RG.telephone||'').replace(/[^\d+]/g,''),tel2:NB(RG.telephone_2),tel2Href:(RG.telephone_2||'').replace(/[^\d+]/g,''),mail:RG.email||'',addr:RG.adresse||'',li:RG.linkedin||''};
const TODAY=(/^\d{4}-\d{2}-\d{2}$/.test(new URLSearchParams(location.search).get('date')||'')?new URLSearchParams(location.search).get('date'):new Date().toISOString().slice(0,10));
const FORM=(C.formations?.formations||[]).filter(f=>f&&f.id).map(f=>({id:f.id,ic:f.icone||'award',t:f.titre||'',s:f.resume||'',star:f.certifiante?1:0,intro:(f.introduction||[]).filter(Boolean),pub:(f.public_cible||[]).filter(Boolean),thT:f.titre_competences||'',th:(f.competences||[]).filter(Boolean),info:(f.infos||[]).map(i=>[i.icone||'badge-check',i.libelle||'',i.valeur||'']),img:imgKey(f.photo)||'c-seminaire',pos:f.cadrage||'50% 40%',x:(f.formations_liees||[]).filter(Boolean),cat:(f.publics||[]).join(' ')||'adm'}));
const SESSIONS=(C.sessions?.sessions||[]).filter(x=>x&&x.formation&&x.date).map(x=>{const f=FORM.find(f=>f.id===x.formation)||{};return{f:x.formation,d:String(x.date).slice(0,10),l:frD(x.date),long:x.longue?1:0,fin:x.fin?String(x.fin).slice(0,10):'',t:x.titre||f.t||'',x:x.accroche||'',lieu:x.lieu||''}});
const EVENTS=(C.evenements?.evenements||[]).map(e=>({d:e.periode||'',t:e.titre||'',x:e.texte||'',h:e.lien||'#actualites',ic:e.icone||'calendar-days'}));
const nextOf=fid=>SESSIONS.filter(s=>s.f===fid&&s.d>=TODAY).sort((a,b)=>a.d<b.d?-1:1)[0];
const lastOf=fid=>SESSIONS.filter(s=>s.f===fid&&s.d<TODAY).sort((a,b)=>a.d>b.d?-1:1)[0];
const runOf=fid=>nextOf(fid)?undefined:SESSIONS.filter(s=>s.f===fid&&s.long&&s.d<TODAY&&(!s.fin||TODAY<=s.fin)).sort((a,b)=>a.d>b.d?-1:1)[0];
const RUNNING=SESSIONS.filter(s=>runOf(s.f)===s);
const UPCOMING=SESSIONS.filter(s=>s.d>=TODAY).sort((a,b)=>a.d<b.d?-1:1);
const PAST=SESSIONS.filter(s=>s.d<TODAY&&!RUNNING.includes(s)).sort((a,b)=>a.d>b.d?-1:1);
const ctaLab=fid=>nextOf(fid)?"S'inscrire":runOf(fid)?'Se pré-inscrire pour la prochaine promotion':'Être informé des prochaines dates';
const EXP=(C.expertises?.expertises||[]).filter(e=>e&&e.id).map(e=>({id:e.id,ic:e.icone||'landmark',t:e.titre||'',s:e.resume||'',d:e.description||'',f:e.formation||'',k:(e.points||[]).map(p=>[p.titre||'',p.texte||'']),q:(e.questions||[]).filter(Boolean)}));
const NEWS_ALL=(C.actualites?.actualites||[]).filter(n=>n&&n.id&&n.date).map(n=>({id:n.id,pub:String(n.date).slice(0,10),exp:n.masquer_apres?String(n.masquer_apres).slice(0,10):'',ic:n.icone||'newspaper',v:n.mise_en_forme||'',q:n.citation||'',k:(n.points_cles||[]).filter(Boolean),c:n.categorie||'Événements',d:frD(n.date),t:n.titre||'',p:n.chapeau||'',f:n.formation||'',b:(n.texte||[]).filter(Boolean),img:imgKey(n.photo),pos:n.cadrage||'50% 40%',gal:((g)=>g.length?g:undefined)((n.galerie||[]).map(imgKey).filter(Boolean))})).sort((a,b)=>a.pub>b.pub?-1:1);
const NEWS=NEWS_ALL.filter(n=>n.pub<=TODAY);
const GAL=(C.mediatheque?.photos||[]).filter(g=>g&&g.photo).map(g=>[imgKey(g.photo),g.legende||'']);
const PARTS=(C.partenaires?.partenaires||[]).filter(p=>p&&p.nom);
const PL=(C['pages-libres']?.pages||[]).filter(p=>p&&p.slug&&p.titre);
const MISSIONS=["Développer les compétences essentielles pour une gestion d'entreprise performante","Former aux meilleures pratiques de gouvernance pour garantir un pilotage efficace","Préparer les administrateurs et dirigeants à conduire leurs entreprises vers l'excellence","Former aux normes éthiques et déontologiques des secteurs sensibles, comme les banques et les assurances","Former à la gestion des risques et à la conformité réglementaire","Mettre à disposition des administrateurs qualifiés, fiables et compétents","Renforcer les capacités des dirigeants des entreprises publiques et privées","Promouvoir les principes de bonne gouvernance au sein des organisations"];
const NAV=[['formations','Formations'],['agenda','Agenda'],['actualites','Actualités'],['a-propos','L\'institut'],['contact','Contact']];

const AUD=[['adm','Administrateurs',"Exercer ou préparer un mandat d'administrateur."],['dir','Dirigeants','Diriger, piloter et répondre de ses décisions.'],['fin','Banque et assurance','Exigences propres aux secteurs sensibles.']];