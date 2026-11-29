(function(){
'use strict';
var D=document,R=D.documentElement,root=R.dataset.root||'',W=window.WU||[],CATS=window.CATS||{};
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function $(s,c){return (c||D).querySelector(s)}
function $$(s,c){return Array.prototype.slice.call((c||D).querySelectorAll(s))}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function typing(e){var t=e.target;return t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.isContentEditable)}
var ICON={
 copy:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>',
 ok:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
 dl:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>',
 find:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'
};

/* ---- toast + copie ---- */
var toastEl,toastT;
function toast(m){
 if(!toastEl){toastEl=D.createElement('div');toastEl.className='toast';toastEl.setAttribute('role','status');D.body.appendChild(toastEl)}
 toastEl.textContent=m;toastEl.classList.add('show');clearTimeout(toastT);toastT=setTimeout(function(){toastEl.classList.remove('show')},1500);
}
function copy(text){
 function fb(){try{var t=D.createElement('textarea');t.value=text;t.style.cssText='position:fixed;opacity:0';D.body.appendChild(t);t.select();var ok=D.execCommand('copy');t.remove();return ok}catch(e){return false}}
 if(navigator.clipboard&&navigator.clipboard.writeText){return navigator.clipboard.writeText(text).then(function(){return true},fb)}
 return Promise.resolve(fb());
}

/* ---- thème ---- */
var tb=$('[data-theme-toggle]');
function setTheme(n){R.dataset.theme=n;try{localStorage.setItem('z3n-theme',n)}catch(e){}D.dispatchEvent(new Event('themechange'))}
if(tb)tb.addEventListener('click',function(){
 var n=R.dataset.theme==='dark'?'light':'dark',r=tb.getBoundingClientRect();
 R.style.setProperty('--tx',(r.left+r.width/2)+'px');R.style.setProperty('--ty',(r.top+r.height/2)+'px');
 if(D.startViewTransition&&!reduce){R.classList.add('vt-theme');var t=D.startViewTransition(function(){setTheme(n)});t.finished.finally(function(){R.classList.remove('vt-theme')})}
 else setTheme(n);
});

/* ---- apparitions au scroll + compteurs ---- */
var rv=$$('[data-rv]');
if('IntersectionObserver' in window){
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -4% 0px'});
 rv.forEach(function(el){io.observe(el)});
}else rv.forEach(function(el){el.classList.add('in')});
$$('[data-count]').forEach(function(el){
 var to=+el.dataset.count,pre=el.dataset.pre||'',t0=null,dur=1400;
 if(reduce){el.textContent=pre+to.toLocaleString('fr-FR');return}
 el.textContent=pre+'0';
 function step(t){if(t0===null)t0=t;var p=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-p,4);el.textContent=pre+Math.round(to*e).toLocaleString('fr-FR');if(p<1)requestAnimationFrame(step)}
 setTimeout(function(){requestAnimationFrame(step)},350);
});

/* ---- palette de commandes (toutes pages) ---- */
var pal,palIn,palL,palSel=0,palRes=[];
function score(e,toks){var h=(e.s+' '+e.c+' '+(e.ph||'')).toLowerCase(),sc=0;for(var i=0;i<toks.length;i++){var k=h.indexOf(toks[i]);if(k<0)return -1;sc+=k===0?0:(e.c===toks[i]?1:2+k/100)}return sc}
function hl(s,toks){var out=esc(s);toks.forEach(function(t){if(!t)return;var re=new RegExp('('+t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')(?![^<]*>)','ig');out=out.replace(re,'<mark>$1</mark>')});return out}
function palRender(){
 var q=palIn.value.trim().toLowerCase(),toks=q?q.split(/\s+/):[];
 palRes=W.map(function(e){return {e:e,sc:score(e,toks)}}).filter(function(x){return x.sc>=0});
 if(toks.length)palRes.sort(function(a,b){return a.sc-b.sc});
 palRes=palRes.slice(0,40).map(function(x){return x.e});
 if(palSel>=palRes.length)palSel=Math.max(0,palRes.length-1);
 palL.innerHTML=palRes.length?palRes.map(function(e,i){
  return '<a class="hu'+(i===palSel?' sel':'')+'" style="--h:'+(CATS[e.c]||0)+'" data-i="'+i+'" href="'+root+encodeURI(e.p||(e.c+'/'+e.s))+'.html"><span class="t">'+hl(e.s,toks)+'</span><span class="g">'+esc(e.c)+(e.ph?' · '+esc(e.ph):'')+'</span></a>'}).join('')
  :'<div class="none">Aucun writeup pour « '+esc(q)+' »</div>';
 var s=$('.sel',palL);if(s)s.scrollIntoView({block:'nearest'});
}
function palOpen(){
 if(!pal){
  pal=D.createElement('div');pal.className='pal';pal.setAttribute('role','dialog');pal.setAttribute('aria-modal','true');pal.setAttribute('aria-label','Rechercher un writeup');
  pal.innerHTML='<div class="pal-box"><div class="pal-in">'+ICON.find+'<input type="text" placeholder="Chercher un challenge, une catégorie, un auteur…" autocomplete="off" spellcheck="false" aria-label="Recherche"><kbd>esc</kbd></div><div class="pal-l"></div><div class="pal-f"><span><kbd>↑</kbd> <kbd>↓</kbd> naviguer</span><span><kbd>↵</kbd> ouvrir</span><span>'+W.length+' writeups</span></div></div>';
  D.body.appendChild(pal);palIn=$('input',pal);palL=$('.pal-l',pal);
  palIn.addEventListener('input',function(){palSel=0;palRender()});
  pal.addEventListener('mousedown',function(e){if(e.target===pal)palClose()});
  palL.addEventListener('mousemove',function(e){var a=e.target.closest('a');if(a&&+a.dataset.i!==palSel){palSel=+a.dataset.i;$$('a',palL).forEach(function(x,i){x.classList.toggle('sel',i===palSel)})}});
  palIn.addEventListener('keydown',function(e){
   if(e.key==='ArrowDown'){e.preventDefault();palSel=Math.min(palRes.length-1,palSel+1);palRender()}
   else if(e.key==='ArrowUp'){e.preventDefault();palSel=Math.max(0,palSel-1);palRender()}
   else if(e.key==='Enter'){var a=$('.sel',palL);if(a)location.href=a.href}
  });
 }
 pal.classList.add('open');palIn.value='';palSel=0;palRender();palIn.focus();
}
function palClose(){if(pal)pal.classList.remove('open')}
$$('[data-find]').forEach(function(b){b.addEventListener('click',palOpen)});
var inlineSearch=$('#q');
D.addEventListener('keydown',function(e){
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();pal&&pal.classList.contains('open')?palClose():palOpen();return}
 if(e.key==='Escape'){if(pal&&pal.classList.contains('open')){palClose();return}R.classList.remove('nav-open')}
 if(e.key==='/'&&!typing(e)&&!e.ctrlKey&&!e.metaKey){e.preventDefault();if(inlineSearch){inlineSearch.focus();inlineSearch.select()}else palOpen()}
});

/* ---- index : recherche + filtres ---- */
if(inlineSearch){
 var cards=$$('.card'),secs=$$('.sec'),chips=$$('[data-cat]'),dist=$('.dist'),cnt=$('.cnt'),empty=$('.empty'),cat='';
 function apply(push){
  var toks=inlineSearch.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
  cards.forEach(function(c){
   var ok=(!cat||c.dataset.c===cat);
   if(ok&&toks.length){var h=c.dataset.s+' '+c.dataset.c;for(var i=0;i<toks.length;i++)if(h.indexOf(toks[i])<0){ok=false;break}}
   c.hidden=!ok;if(ok)n++;
  });
  secs.forEach(function(s){s.hidden=!$('.card:not([hidden])',s)});
  $$('.phase').forEach(function(s){s.hidden=!$('.card:not([hidden])',s)});
  chips.forEach(function(b){var on=b.dataset.cat===cat;b.classList.toggle('on',on);if(b.hasAttribute('aria-pressed'))b.setAttribute('aria-pressed',on)});
  if(dist)dist.classList.toggle('has-on',!!cat);
  cnt.textContent=n===cards.length?n+' writeups':n+' / '+cards.length;
  empty.hidden=n>0;
  if(push){try{history.replaceState(null,'',cat?'#'+cat:location.pathname+location.search)}catch(e){}}
 }
 function setCat(c,scroll){cat=(c&&CATS.hasOwnProperty(c))?c:'';apply(true);
  if(scroll){var t=$('.tools');if(t&&t.getBoundingClientRect().top>80)t.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}}
 chips.forEach(function(b){b.addEventListener('click',function(){setCat(b.dataset.cat===cat?'':b.dataset.cat,b.parentNode===dist)})});
 inlineSearch.addEventListener('input',function(){apply(false)});
 inlineSearch.addEventListener('keydown',function(e){
  if(e.key==='Escape'){if(inlineSearch.value){inlineSearch.value='';apply(false)}else inlineSearch.blur()}
  if(e.key==='Enter'){var f=$('.card:not([hidden])');if(f)location.href=f.href}
 });
 var dice=$('[data-random]');
 if(dice)dice.addEventListener('click',function(){var v=cards.filter(function(c){return !c.hidden});if(!v.length)v=cards;location.href=v[Math.floor(Math.random()*v.length)].href});
 var h0=decodeURIComponent(location.hash.slice(1));
 if(h0&&CATS.hasOwnProperty(h0)){cat=h0}
 apply(false);
 window.addEventListener('hashchange',function(){var h=decodeURIComponent(location.hash.slice(1));if(h!==cat){cat=CATS.hasOwnProperty(h)?h:'';apply(false)}});
 /* halo qui suit le pointeur sur les cartes */
 D.addEventListener('pointermove',function(e){var c=e.target.closest&&e.target.closest('.card');if(!c)return;var r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')},{passive:true});
}

/* ---- hero : champ d'octets vivant ---- */
var cv=$('#fx');
if(cv&&cv.getContext){(function(){
 var ctx=cv.getContext('2d'),HEX='0123456789abcdef',CW=27,CH=21,w=0,h=0,cols=0,rows=0,cells=[],px=-9999,py=-9999,run=false,last=0,fx='28,24,20',L=.5,names=Object.keys(CATS);
 function b(){return HEX[Math.random()*16|0]+HEX[Math.random()*16|0]}
 function vars(){var cs=getComputedStyle(R);fx=cs.getPropertyValue('--fx').trim()||fx;L=parseFloat(cs.getPropertyValue('--cl'))||.5}
 function size(){
  var r=cv.getBoundingClientRect(),dpr=Math.min(window.devicePixelRatio||1,2);w=r.width;h=r.height;
  cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);
  cols=Math.ceil(w/CW)+1;rows=Math.ceil(h/CH)+1;cells=[];
  for(var i=0;i<cols*rows;i++)cells.push({t:b(),f:0,hue:-1,life:0});
 }
 function plant(){
  if(!names.length)return;var n=names[Math.random()*names.length|0],word=(n+'  ').toUpperCase(),len=Math.ceil(n.length/2);
  var minC=Math.floor(cols*.3),c0=minC+(Math.random()*Math.max(1,cols-minC-len)|0),r0=Math.random()*rows|0;
  for(var k=0;k<len;k++){var c=cells[r0*cols+c0+k];if(!c)continue;c.t=word.substr(k*2,2);c.hue=CATS[n];c.life=70+k*4;c.f=1}
 }
 function draw(){
  ctx.clearRect(0,0,w,h);ctx.font='500 12px "IBM Plex Mono",ui-monospace,monospace';ctx.textBaseline='top';
  for(var r=0;r<rows;r++)for(var c=0;c<cols;c++){
   var cell=cells[r*cols+c],x=c*CW,y=r*CH+4,dx=x+9-px,dy=y+6-py,d=dx*dx+dy*dy,prox=d<26000?1-d/26000:0;
   if(cell.hue>=0){ctx.fillStyle='oklch('+L+' .17 '+cell.hue+' / '+Math.min(1,cell.life/22)+')'}
   else{var a=.085+cell.f*.4+prox*.6;ctx.fillStyle='rgba('+fx+','+Math.min(.92,a).toFixed(3)+')'}
   ctx.fillText(cell.t,x,y);
  }
 }
 function step(){
  var n=Math.max(4,cells.length*.012|0);
  for(var i=0;i<n;i++){var c=cells[Math.random()*cells.length|0];if(c.hue<0){c.t=b();c.f=1}}
  for(var j=0;j<cells.length;j++){var k=cells[j];if(k.f>0)k.f=Math.max(0,k.f-.07);if(k.hue>=0&&--k.life<=0){k.hue=-1;k.t=b();k.f=.8}}
  if(Math.random()<.085)plant();
  /* le pointeur réécrit les octets qu'il survole */
  if(px>-999){var pc=Math.round((px-9)/CW),pr=Math.round((py-6)/CH),t=cells[pr*cols+pc];if(t&&t.hue<0&&pc>=0&&pc<cols){t.t=b();t.f=1}}
 }
 function loop(t){if(!run)return;if(t-last>62){last=t;step();draw()}requestAnimationFrame(loop)}
 function start(){if(run||reduce)return;run=true;requestAnimationFrame(loop)}
 function stop(){run=false}
 vars();size();for(var i=0;i<3;i++)plant();draw();
 var hero=cv.parentNode;
 hero.addEventListener('pointermove',function(e){var r=cv.getBoundingClientRect();px=e.clientX-r.left;py=e.clientY-r.top},{passive:true});
 hero.addEventListener('pointerleave',function(){px=py=-9999});
 var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(function(){size();draw()},120)});
 D.addEventListener('themechange',function(){vars();draw()});
 D.addEventListener('visibilitychange',function(){D.hidden?stop():start()});
 if('IntersectionObserver' in window)new IntersectionObserver(function(es){es[0].isIntersecting?start():stop()}).observe(cv);else start();
 if(D.fonts&&D.fonts.ready)D.fonts.ready.then(draw);
})()}

/* ---- page writeup ---- */
var md=$('.md');
if(md){
 /* blocs de code : en-tête, langage, bouton copier */
 $$('pre',md).forEach(function(pre){
  var code=$('code',pre),m=code&&/language-([\w+-]+)/.exec(code.className),lang=m?m[1]:'texte';
  var box=D.createElement('div');box.className='cb';
  var hd=D.createElement('div');hd.className='cb-h';
  var file=pre.dataset.file,href=pre.dataset.href;
  hd.innerHTML='<span'+(file?' class="fn"':'')+'>'+esc(file||lang)+'</span><span class="sp"></span>'+(href?'<a href="'+esc(href)+'" download>'+ICON.dl+'<span>télécharger</span></a>':'')+'<button type="button" aria-label="Copier le bloc de code">'+ICON.copy+'<span>copier</span></button>';
  pre.parentNode.insertBefore(box,pre);box.appendChild(hd);box.appendChild(pre);
  var btn=$('button',hd);
  btn.addEventListener('click',function(){copy((code||pre).textContent.replace(/\n$/,'')).then(function(ok){
   btn.classList.add('ok');btn.innerHTML=(ok?ICON.ok:ICON.copy)+'<span>'+(ok?'copié':'échec')+'</span>';
   setTimeout(function(){btn.classList.remove('ok');btn.innerHTML=ICON.copy+'<span>copier</span>'},1400)})});
  if(m&&window.hljs){try{window.hljs.highlightElement(code)}catch(e){}}
 });
 /* flags en ligne : mis en avant, clic = copie */
 $$('code',md).forEach(function(c){
  if(c.parentNode.tagName==='PRE')return;
  if(/^[A-Za-z0-9_]{2,12}\{[^{}\s]+\}$/.test(c.textContent)){c.classList.add('flag');if(/\{REDACTED\}$/.test(c.textContent)){c.classList.add('red');c.title='Flag masqué';return}c.title='Cliquer pour copier';c.tabIndex=0;c.setAttribute('role','button');
   var go=function(){copy(c.textContent).then(function(ok){toast(ok?'Flag copié':'Copie impossible')})};
   c.addEventListener('click',go);c.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}})}
 });
 /* sommaire + scrollspy */
 var toc=$('.toc'),heads=$$('h2,h3',md).filter(function(h){return h!==md.firstElementChild});
 if(toc&&heads.length>=2){
  var links=heads.map(function(h,i){h.id=h.id||'s'+(i+1);var a=D.createElement('a');a.href='#'+h.id;a.textContent=h.textContent;if(h.tagName==='H3')a.className='l3';toc.appendChild(a);return a});
  var spy=function(){var y=window.scrollY+120,k=-1;for(var i=0;i<heads.length;i++){if(heads[i].getBoundingClientRect().top+window.scrollY<=y)k=i;else break}
   if(window.innerHeight+window.scrollY>=D.documentElement.scrollHeight-4)k=heads.length-1;
   links.forEach(function(a,i){a.classList.toggle('on',i===k)})};
  spy();window.addEventListener('scroll',function(){requestAnimationFrame(spy)},{passive:true});
 }else if(toc){toc.style.visibility='hidden'}
 /* progression de lecture + retour en haut */
 var prog=$('.prog'),up=$('.up'),tick=false;
 function onScroll(){tick=false;var max=D.documentElement.scrollHeight-window.innerHeight,p=max>0?Math.min(1,window.scrollY/max):0;
  if(prog)prog.style.transform='scaleX('+p+')';if(up)up.classList.toggle('show',window.scrollY>700)}
 window.addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});onScroll();
 if(up)up.addEventListener('click',function(){window.scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
 /* tiroir de navigation (mobile) */
 var mb=$('[data-menu]'),sc=$('.scrim');
 if(mb)mb.addEventListener('click',function(){R.classList.toggle('nav-open')});
 if(sc)sc.addEventListener('click',function(){R.classList.remove('nav-open')});
 var on=$('.side a.on');if(on&&on.scrollIntoView){var sd=$('.side');if(sd)sd.scrollTop=Math.max(0,on.offsetTop-sd.clientHeight/2)}
 /* j / k : writeup suivant / précédent */
 D.addEventListener('keydown',function(e){
  if(typing(e)||e.ctrlKey||e.metaKey||e.altKey||(pal&&pal.classList.contains('open')))return;
  var a=e.key==='j'?$('.pn .nx'):e.key==='k'?$('.pn .pv'):null;if(a)location.href=a.href;
 });
}
})();
