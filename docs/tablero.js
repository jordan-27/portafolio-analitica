// Utilidades compartidas por los tableros
const $=i=>document.getElementById(i),NS='http://www.w3.org/2000/svg',suma=a=>a.reduce((x,y)=>x+y,0);
const f0=new Intl.NumberFormat('es-CO',{maximumFractionDigits:0,useGrouping:'always'}),f1=new Intl.NumberFormat('es-CO',{minimumFractionDigits:1,maximumFractionDigits:1,useGrouping:'always'});
const angosto=matchMedia('(max-width:600px)');
function nodo(t,at={},txt){const e=document.createElementNS(NS,t);for(const k in at)e.setAttribute(k,at[k]);if(txt!=null)e.textContent=txt;return e}
function escala(mx){const p=10**Math.floor(Math.log10(mx)),paso=[.2,.5,1,2].map(k=>k*p).find(k=>mx/k<=5)||2*p;return{paso,max:Math.ceil(mx/paso-1e-9)*paso}}
const tip=$('tip');
function mostrar(x,y,l){tip.replaceChildren(...l.map((t,i)=>{const e=document.createElement(i?'div':'b');e.textContent=t;return e}));tip.hidden=false;
 const r=tip.getBoundingClientRect();tip.style.left=Math.max(6,Math.min(x+14,innerWidth-r.width-6))+'px';tip.style.top=(y+r.height+20>innerHeight?y-r.height-12:y+14)+'px'}
function info(e,l,teclado){e.addEventListener('pointermove',v=>mostrar(v.clientX,v.clientY,l()));e.addEventListener('pointerleave',()=>tip.hidden=true);
 if(teclado){e.setAttribute('tabindex',0);e.setAttribute('role','img');e.setAttribute('aria-label',l().join('. '));e.addEventListener('focus',()=>{const r=e.getBoundingClientRect();mostrar(r.right,r.top,l())});e.addEventListener('blur',()=>tip.hidden=true)}}
addEventListener('scroll',()=>tip.hidden=true,{passive:true});
function tabla(id,cab,filas){const t=document.createElement('table'),h=t.createTHead().insertRow();cab.forEach(c=>{const e=document.createElement('th');e.scope='col';e.textContent=c;h.append(e)});
 const b=t.createTBody();filas.forEach(f=>{const r=b.insertRow();f.forEach(c=>r.insertCell().textContent=c)});$(id).replaceChildren(t)}
function leyenda(id,l){$(id).replaceChildren(...l.map(([c,t])=>{const s=document.createElement('span'),i=document.createElement('i');i.style.background=c;s.append(i,t);return s}))}
