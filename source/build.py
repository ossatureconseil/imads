import json,os
R=os.path.dirname(os.path.abspath(__file__))+'/'
CT=R+'content/' if os.path.isdir(R+'content') else R+'../content/'
s=open(R+'src/shell.html').read()
names=['reglages','sessions','evenements','formations','actualites','expertises','mediatheque','partenaires','pages-libres','bandeaux','pages/accueil','pages/a-propos','pages/commun']
C={}
for n in names:
    f=CT+n+'.json'
    if os.path.exists(f):
        v=json.load(open(f))
        if n.startswith('pages/'):C.setdefault('pages',{})[n[6:]]=v
        else:C[n]=v
c0=json.dumps(C,ensure_ascii=False).replace('</','<\\/')
import hashlib
h0=hashlib.sha1(c0.encode()).hexdigest()[:12]
loader="""const C0=%s;const CN=%s;const H0="%s";
const NORM=C=>JSON.stringify(Object.keys(C).sort().map(k=>[k,k==='pages'?Object.keys(C.pages||{}).sort().map(p=>[p,C.pages[p]]):C[k]]));
const fetchC=()=>{const C={pages:{}};return Promise.all(CN.map(n=>fetch('content/'+n+'.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(v=>{if(n.startsWith('pages/'))C.pages[n.slice(6)]=v;else C[n]=v}))).then(()=>C)};
/* le contenu intégré s'affiche tout de suite ; s'il a changé depuis (espace de gestion), la page se met à jour une fois */
function loadC(){if(!/^https?:/.test(location.protocol)||/[?&]statique\\b/.test(location.search))return Promise.resolve(C0);let cur=C0;try{const s=JSON.parse(sessionStorage.getItem('imads-contenu')||'null');if(s&&s.base===H0)cur=s.C}catch(e){}
const chk=()=>fetchC().then(F=>{if(NORM(F)!==NORM(cur)){let n=0;try{n=+sessionStorage.getItem('imads-rl')||0;if(n>=2)return;sessionStorage.setItem('imads-rl',String(n+1));sessionStorage.setItem('imads-contenu',JSON.stringify({base:H0,C:F}))}catch(e){return}location.reload()}}).catch(()=>{});
setTimeout(chk,300);return Promise.resolve(cur)}
loadC().then(C=>{
""" % (c0,json.dumps(names),h0)
js=open(R+'src/icons.js').read()+'\n'+loader+open(R+'src/data.js').read()+'\n'+open(R+'src/app.js').read()+'\n});'
s=s.replace('/*CSS*/',open(R+'src/style.css').read()).replace('/*JS*/',js)
open(R+'index.html','w').write(s);print(len(s)//1024,'KB')
