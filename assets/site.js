(function(){
  var root=document.body.getAttribute('data-root')||'';
  // burger
  var b=document.querySelector('.burger'), m=document.getElementById('menu');
  if(b&&m){b.addEventListener('click',function(){var o=document.body.classList.toggle('menu-open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu');});}
  // filters on All posts
  document.querySelectorAll('.chip').forEach(function(c){c.addEventListener('click',function(){
    document.querySelectorAll('.chip').forEach(function(x){x.classList.remove('on')});c.classList.add('on');
    var f=c.getAttribute('data-filter');
    document.querySelectorAll('#all-posts .card').forEach(function(card){card.style.display=(f==='all'||card.getAttribute('data-tag')===f)?'':'none';});
  });});
  // search
  var box=document.querySelector('.search'); if(!box) return;
  var input=box.querySelector('input'), out=box.querySelector('.results'), data=null, sel=-1;
  function load(){ if(data) return Promise.resolve(data); return fetch(root+'assets/search.json').then(function(r){return r.json()}).then(function(j){data=j;return j}); }
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function norm(s){return String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
  function mark(text,terms){var t=esc(text);terms.forEach(function(w){if(w.length<2)return;t=t.replace(new RegExp('('+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig'),'<mark>$1</mark>')});return t}
  function snippet(x,terms){var n=norm(x),i=-1;terms.some(function(w){i=n.indexOf(w);return i>=0});if(i<0)return '';var s=Math.max(0,i-60);if(s>0){var sp=x.indexOf(' ',s);if(sp>0&&sp<i)s=sp+1}var e=x.indexOf(' ',i+100);if(e<0)e=x.length;return (s>0?'… ':'')+x.slice(s,e)+(e<x.length?' …':'')}
  function run(){
    var q=norm(input.value.trim()); sel=-1;
    if(q.length<2){out.hidden=true;out.innerHTML='';return}
    load().then(function(d){
      var terms=q.split(/\s+/).filter(Boolean);
      var res=d.map(function(it){
        var T=norm(it.t),C=norm(it.c),G=norm(it.g),E=norm(it.e),X=norm(it.x),A=norm(it.a),score=0;
        for(var i=0;i<terms.length;i++){var w=terms[i],hit=0;
          if(T.indexOf(w)>=0)hit+=10; if(C.indexOf(w)>=0)hit+=8; if(G.indexOf(w)>=0)hit+=4; if(A.indexOf(w)>=0)hit+=4; if(E.indexOf(w)>=0)hit+=3; if(X.indexOf(w)>=0)hit+=1;
          if(!hit) return null; score+=hit;}
        return {it:it,score:score};
      }).filter(Boolean).sort(function(a,b){return b.score-a.score}).slice(0,6);
      if(!res.length){out.innerHTML='<p class="none">No results for “'+esc(input.value)+'”. Try a town like <em>Taghazout</em> or a word like <em>surf</em>.</p>';out.hidden=false;return}
      out.innerHTML=res.map(function(r){var it=r.it,sn=snippet(it.x,terms)||it.e;
        return '<a class="res" href="'+root+it.u+'"><span class="rt">'+mark(it.t,terms)+'</span><span class="rm">'+esc(it.g)+(it.d?' · '+esc(it.d):'')+'</span><span class="rs">'+mark(sn,terms)+'</span></a>'}).join('');
      out.hidden=false;
    });
  }
  var timer; input.addEventListener('input',function(){clearTimeout(timer);timer=setTimeout(run,120)});
  input.addEventListener('focus',function(){load();if(input.value.trim().length>1)run()});
  input.addEventListener('keydown',function(e){var a=out.querySelectorAll('.res');if(!a.length)return;
    if(e.key==='ArrowDown'){sel=Math.min(sel+1,a.length-1);e.preventDefault()}else if(e.key==='ArrowUp'){sel=Math.max(sel-1,0);e.preventDefault()}else if(e.key==='Enter'){if(sel<0)sel=0;location.href=a[sel].href;return}else if(e.key==='Escape'){out.hidden=true;return}else return;
    a.forEach(function(x,i){x.classList.toggle('act',i===sel)});a[sel].scrollIntoView({block:'nearest'})});
  document.addEventListener('click',function(e){if(!box.contains(e.target))out.hidden=true});
})();
(function(){var v=document.querySelector('.hero-art video');if(!v)return;
 if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){v.pause();return}
 var p=v.play();if(p&&p.catch)p.catch(function(){});})();
(function(){document.querySelectorAll('#menu nav a').forEach(function(a){a.addEventListener('click',function(){document.body.classList.remove('menu-open')})});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'&&document.body.classList.contains('menu-open')){document.querySelector('.burger').click()}});})();
