(function(){
if(window.__fx)return;window.__fx=1;
var rm=matchMedia('(prefers-reduced-motion:reduce)').matches;
if(rm||!('IntersectionObserver' in window))return;
var D=document,H=innerHeight;
/* progress bar */
var bar=D.createElement('div');bar.id='fxbar';bar.setAttribute('aria-hidden','true');D.body.appendChild(bar);
var tk=0;function prog(){tk=0;var m=D.documentElement.scrollHeight-innerHeight;bar.style.transform='scaleX('+(m>0?Math.min(1,scrollY/m):0)+')'}
addEventListener('scroll',function(){if(!tk)tk=requestAnimationFrame(prog)},{passive:true});prog();
/* reveals */
var sel='main>*,main section>*,.block,.step,.note,figure,.lede,.colhead,.chip,.needs>*';
var els=[].slice.call(D.querySelectorAll(sel)).filter(function(e){
 if(e.closest('svg')||e.closest('header')||e.closest('footer')||e.closest('nav')||e.closest('.xmap'))return false;
 if(e.querySelector&&e.parentElement&&e.parentElement.closest&&e.parentElement.closest('.fx-pre'))return false;
 return e.getBoundingClientRect().top>H*.92;});
var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){var t=x.target;io.unobserve(t);requestAnimationFrame(function(){t.classList.add('fx-in');t.classList.remove('fx-pre');setTimeout(function(){t.classList.remove('fx-in');t.style.removeProperty('--fx-d')},1700)})}})},{rootMargin:'0px 0px -8% 0px',threshold:.05});
els.forEach(function(e,i){var s=e.previousElementSibling&&e.previousElementSibling.classList.contains('fx-pre')?((i%5)*.06):0;e.style.setProperty('--fx-d',s+'s');e.classList.add('fx-pre');io.observe(e)});
setTimeout(function(){els.forEach(function(e){if(e.classList.contains('fx-pre')&&e.getBoundingClientRect().top<H*3){}})},0);
/* safety: if nothing ever fires, show everything */
setTimeout(function(){if(!scrollY&&!els.some(function(e){return e.classList.contains('fx-in')})&&D.visibilityState==='hidden'){els.forEach(function(e){e.classList.remove('fx-pre')})}},6000);
/* SVG schemes */
var svgs=[].slice.call(D.querySelectorAll('svg')).filter(function(s){
 if(s.closest('header,footer,nav,button,a.logo,.logo,.lockup'))return false;
 var c=(s.getAttribute('class')||'');if(/\b(ico|emb|mk|lg)\b/.test(c))return false;
 var b=s.getBoundingClientRect();return b.width>120&&b.height>60&&s.querySelectorAll('*').length>3;});
function prep(s){return [].slice.call(s.querySelectorAll('path,line,polyline,circle,ellipse,rect,polygon,text,g')).filter(function(e){
 if(e.closest('defs,clipPath,mask,marker,symbol'))return false;
 if(e.tagName==='g'&&e.querySelector('path,line,polyline,circle,ellipse,rect,polygon,text'))return false;
 return true}).slice(0,420)}
function play(s){
 var items=prep(s),n=items.length||1,step=Math.min(.05,1.5/n),i=0;
 items.forEach(function(e){
  var tg=e.tagName,d=i++*step*1000,cs=getComputedStyle(e),stroked=cs.stroke&&cs.stroke!=='none',filled=cs.fill&&cs.fill!=='none'&&cs.fill!=='rgba(0, 0, 0, 0)';
  var a;
  try{
  if(/^(path|line|polyline)$/.test(tg)&&stroked&&!filled&&e.getTotalLength){
   var L=e.getTotalLength();if(L>1){
    a=e.animate([{opacity:1,strokeDasharray:L+' '+L,strokeDashoffset:L},{opacity:1,strokeDasharray:L+' '+L,strokeDashoffset:0}],{duration:700,delay:d,easing:'cubic-bezier(.3,.6,.2,1)',fill:'both'});
    a.onfinish=function(){try{a.cancel()}catch(_){}};return}}
  var k=[{opacity:0},{opacity:1}];
  if(/^(circle|ellipse|rect|polygon)$/.test(tg)&&!e.getAttribute('transform')){e.style.transformBox='fill-box';e.style.transformOrigin='center';k=[{opacity:0,transform:'scale(.6)'},{opacity:1,transform:'scale(1)'}]}
  else if(tg==='text'){k=[{opacity:0,transform:'translateY(5px)'},{opacity:1,transform:'translateY(0)'}];if(e.getAttribute('transform'))k=[{opacity:0},{opacity:1}]}
  a=e.animate(k,{duration:520,delay:d,easing:'cubic-bezier(.2,.8,.3,1)',fill:'both'});a.onfinish=function(){try{a.cancel()}catch(_){}};
  }catch(_){}});
 setTimeout(function(){s.removeAttribute('data-fx-h')},60);
}
var so=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){so.unobserve(x.target);play(x.target)}})},{threshold:.25});
svgs.forEach(function(s){s.setAttribute('data-fx-h','1');so.observe(s)});
/* hover-hold for any svg group with title? none. */
/* 3D tilt on pointer devices */
if(matchMedia('(hover:hover) and (pointer:fine)').matches){
 [].slice.call(D.querySelectorAll('.block,.step,.chip,.note')).forEach(function(c){
  if(c.closest('svg')||c.offsetWidth>780||c.offsetWidth<120)return;
  c.classList.add('fx-tilt');
  c.addEventListener('pointermove',function(ev){var r=c.getBoundingClientRect(),x=(ev.clientX-r.left)/r.width-.5,y=(ev.clientY-r.top)/r.height-.5;c.classList.add('fx-on');c.style.transform='perspective(900px) rotateX('+(-y*5).toFixed(2)+'deg) rotateY('+(x*6).toFixed(2)+'deg) translateZ(0)'});
  c.addEventListener('pointerleave',function(){c.classList.remove('fx-on');c.style.transform=''});
 });
}
})();

/* reveal: every .rv block appears when it comes into view (some pages had no script of their own) */
(function(){var els=[].slice.call(document.querySelectorAll('.rv:not(.in)'));if(!els.length)return;
if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:0,rootMargin:'0px 0px -6% 0px'});
els.forEach(function(e){io.observe(e)});
/* never leave content hidden: anything still hidden after printing or a jump is shown */
addEventListener('beforeprint',function(){els.forEach(function(e){e.classList.add('in')})});})();
/* safety net: anything already on screen or above it is shown, even if an observer missed it */
(function(){var t=0;function sweep(){t=0;document.querySelectorAll('.rv:not(.in),.fx-pre').forEach(function(e){if(e.getBoundingClientRect().top<innerHeight){e.classList.add('in','fx-in');e.classList.remove('fx-pre')}})}
addEventListener('scroll',function(){if(!t)t=setTimeout(sweep,250)},{passive:true});addEventListener('load',function(){setTimeout(sweep,1200)})})();
