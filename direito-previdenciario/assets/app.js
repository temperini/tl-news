(function(){
  var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  var grid=$('#grid'),q=$('#q'),empty=$('#empty'),cat='all',saved=[];
  try{saved=JSON.parse(localStorage.getItem('tl-saved')||'[]')}catch(e){}
  function persist(){try{localStorage.setItem('tl-saved',JSON.stringify(saved))}catch(e){}}
  function toast(t){var el=$('#toast');el.textContent=t;el.classList.add('on');clearTimeout(toast.t);toast.t=setTimeout(function(){el.classList.remove('on')},2200)}
  function badge(){var b=$('#savedCount');if(!b)return;b.hidden=!saved.length;b.textContent=saved.length}
  function paint(){$$('.save').forEach(function(b){b.setAttribute('aria-pressed',saved.indexOf(b.dataset.id)>-1)});badge()}
  $$('.card').forEach(function(c,i){c.style.setProperty('--n',i)});

  /* tema */
  var tb=$('#theme');if(tb)tb.addEventListener('click',function(){
    var r=document.documentElement,dark=r.dataset.theme!=='light';r.dataset.theme=dark?'light':'dark';
    try{localStorage.setItem('tl-theme',r.dataset.theme)}catch(e){}});

  /* filtro e busca */
  function apply(){
    if(!grid)return;var t=q.value.trim().toLowerCase(),n=0;
    $$('.card',grid).forEach(function(c){
      var ok=(cat==='all'||(cat==='saved'?saved.indexOf(c.dataset.id)>-1:c.dataset.cat===cat))&&(!t||c.dataset.text.indexOf(t)>-1);
      c.classList.toggle('hide',!ok);if(ok)n++});
    $$('.day',grid).forEach(function(d){d.hidden=!$$('.card:not(.hide)',d).length});
    if(empty)empty.hidden=n>0}
  var fl=$('#filters');if(fl)fl.addEventListener('click',function(ev){
    var b=ev.target.closest('.chip');if(!b||!b.dataset.f)return;cat=b.dataset.f;
    $$('.chip',fl).forEach(function(x){x.setAttribute('aria-pressed',x===b)});apply()});
  if(q)q.addEventListener('input',apply);
  var sn=$('[data-nav="salvas"]');if(sn)sn.addEventListener('click',function(ev){
    ev.preventDefault();if(!fl){location.href=document.documentElement.dataset.base+'index.html';return}
    var b=$('[data-f="saved"]',fl);if(b)b.click();window.scrollTo({top:0,behavior:'smooth'})});

  /* salvar */
  document.addEventListener('click',function(ev){
    var s=ev.target.closest('.save');if(!s)return;ev.stopPropagation();
    var id=s.dataset.id,i=saved.indexOf(id);i>-1?saved.splice(i,1):saved.push(id);persist();paint();
    toast(i>-1?'Removida das salvas':'Notícia salva');if(cat==='saved')apply()});

  /* ficha */
  var fi=$('#ficha'),sc=$('#scrim'),body=$('#fBody'),cur=null,last=null;
  function open(card){
    cur=card;last=document.activeElement;body.innerHTML='';
    var tpl=$('.ficha-tpl',card);body.appendChild(tpl.content.cloneNode(true));
    $$('.photo',body).forEach(function(p){p.setAttribute('referrerpolicy','no-referrer');p.onerror=function(){p.remove()}});
    var f=$('.f-media',body);if(f)f.style.setProperty('--c',getComputedStyle(card).getPropertyValue('--c'));
    $('#fLink').href=$('.src-link',card).href;syncSave();
    fi.hidden=false;sc.hidden=false;document.body.style.overflow='hidden';fi.focus();history.replaceState(null,'','#'+card.dataset.id)}
  function close(){fi.hidden=true;sc.hidden=true;document.body.style.overflow='';if(last)last.focus();
    if(location.hash)history.replaceState(null,'',location.pathname+location.search)}
  function syncSave(){var on=cur&&saved.indexOf(cur.dataset.id)>-1;$('#fSave').textContent=on?'Remover das salvas':'Salvar'}
  document.addEventListener('click',function(ev){var b=ev.target.closest('.open');if(b)open(b.closest('.card'))});
  $('#fClose').addEventListener('click',close);sc.addEventListener('click',close);
  document.addEventListener('keydown',function(ev){if(ev.key==='Escape'&&!fi.hidden)close()});
  $('#fSave').addEventListener('click',function(){var b=$('.save',cur);if(b)b.click();syncSave()});
  $('#fCopy').addEventListener('click',function(){
    var t=$('h2',body).textContent+'\n'+$('.lead',body).textContent+'\n'+$('#fLink').href;
    (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast('Resumo copiado')},function(){toast('Não foi possível copiar')})});
  var h=location.hash.slice(1);if(h){var c=$('.card[data-id="'+h+'"]');if(c)open(c)}

  /* contadores */
  $$('[data-n]').forEach(function(el){var end=+el.dataset.n,v=0;if(!end)return;el.textContent='0';
    var t=setInterval(function(){v++;el.textContent=v;if(v>=end)clearInterval(t)},90)});
  paint();
})();
