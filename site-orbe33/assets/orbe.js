(function(){
  var $=function(s,r){return (r||document).querySelector(s)};
  var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var top=$('#top');
  /* en-tête : fond après le haut de page, menu mobile */
  if(top){
    var burger=$('.burger',top);
    if(burger)burger.addEventListener('click',function(){var o=top.classList.toggle('ouvert');burger.setAttribute('aria-expanded',o?'true':'false')});
    $$('.nav a',top).forEach(function(a){a.addEventListener('click',function(){top.classList.remove('ouvert')})});
  }
  /* apparition */
  var rv=$$('.rv');
  if('IntersectionObserver' in window&&!reduce){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vu');io.unobserve(e.target)}})},{threshold:.15});
    rv.forEach(function(f){io.observe(f)});
  }else{rv.forEach(function(f){f.classList.add('vu')})}
  /* formulaire */
  $$('form[data-netlify]').forEach(function(f){
    var ok=$('.ok',f);
    f.addEventListener('submit',function(e){
      e.preventDefault();var bad=false;
      $$('[required]',f).forEach(function(i){var v=i.value.trim();var good=v&&(i.type!=='tel'||v.replace(/\D/g,'').length>=9);i.setAttribute('aria-invalid',good?'false':'true');i.style.borderColor=good?'':'#B3261E';if(!good)bad=true});
      if(bad)return;
      fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()})
        .then(function(r){if(!r.ok)throw 0;ok.textContent='Merci, on vous répond sous 48 h.';ok.style.color='';ok.style.display='block';f.reset()})
        .catch(function(){ok.textContent='Envoi impossible. Appelez-nous au 06 72 61 66 09.';ok.style.color='#B3261E';ok.style.display='block'});
    });
  });
})();
