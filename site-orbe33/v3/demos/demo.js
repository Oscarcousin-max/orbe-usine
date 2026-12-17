(function(){
  var $=function(s,r){return (r||document).querySelector(s)};
  var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var vh=function(){return innerHeight};

  /* menu mobile */
  var hd=$('.hd'),mb=$('.mb');
  if(mb&&hd){mb.addEventListener('click',function(){var o=hd.classList.toggle('open');mb.setAttribute('aria-expanded',o?'true':'false')});$$('.hd nav a').forEach(function(a){a.addEventListener('click',function(){hd.classList.remove('open')})})}

  /* apparition au défilement */
  var rv=$$('.rv,.rvl');
  if('IntersectionObserver' in window&&!reduce){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vu');io.unobserve(e.target)}})},{threshold:.15});
    rv.forEach(function(el){io.observe(el)});
  }else rv.forEach(function(el){el.classList.add('vu')});

  /* en-tête qui change au défilement + parallaxe douce */
  var par=$$('[data-par]');
  function tick(){
    if(hd)hd.classList.toggle('scrolled',scrollY>60);
    if(reduce)return;
    par.forEach(function(el){
      var r=el.parentElement.getBoundingClientRect();
      if(r.bottom<-100||r.top>vh()+100)return;
      var p=(r.top+r.height/2-vh()/2)/vh();
      el.style.transform='translate3d(0,'+(p*-parseFloat(el.dataset.par)*100).toFixed(1)+'px,0) scale(1.08)';
    });
  }
  var raf=0;addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(function(){raf=0;tick()})},{passive:true});tick();

  /* visionneuse d'images */
  var lb=null;
  $$('[data-lb]').forEach(function(im){
    im.style.cursor='zoom-in';
    im.addEventListener('click',function(){
      if(!lb){lb=document.createElement('div');lb.className='lb';lb.innerHTML='<button type="button" aria-label="Fermer">×</button><img alt="">';document.body.appendChild(lb);lb.addEventListener('click',function(){lb.classList.remove('on')})}
      $('img',lb).src=im.currentSrc||im.src;$('img',lb).alt=im.alt;lb.classList.add('on');
    });
  });
  addEventListener('keydown',function(e){if(e.key==='Escape'&&lb)lb.classList.remove('on')});

  /* filtres de catalogue */
  var fb=$$('[data-filter]');
  fb.forEach(function(b){b.addEventListener('click',function(){
    fb.forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});
    var f=b.dataset.filter;
    $$('[data-cat]').forEach(function(c){var show=f==='all'||c.dataset.cat===f;c.classList.toggle('hide',!show)});
  })});

  /* panier (exemple) */
  var cn=$('#cart-n'),toast=null,n=0;
  $$('[data-add]').forEach(function(b){b.addEventListener('click',function(){
    n++;if(cn){cn.textContent=n;cn.classList.remove('pop');void cn.offsetWidth;cn.classList.add('pop')}
    if(!toast){toast=document.createElement('div');toast.className='toast';toast.setAttribute('role','status');document.body.appendChild(toast)}
    toast.textContent=(b.dataset.add||'Article')+' ajouté au panier (exemple)';toast.classList.add('on');clearTimeout(toast._t);toast._t=setTimeout(function(){toast.classList.remove('on')},2200);
  })});

  /* sélecteur de prix (tailles, formules) */
  $$('[data-price-group]').forEach(function(g){
    var out=$(g.dataset.out);var inputs=$$('input',g);
    function up(){var c=inputs.filter(function(i){return i.checked})[0];if(c&&out){out.textContent=c.dataset.price;if(c.dataset.note&&$(g.dataset.note))$(g.dataset.note).textContent=c.dataset.note}}
    inputs.forEach(function(i){i.addEventListener('change',up)});up();
  });

  /* formulaires d'exemple : rien n'est envoyé */
  $$('form[data-demo]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();var o=$('.sent',f);if(o){o.hidden=false;o.textContent='Exemple de site : rien n\u2019est envoy\u00e9. Votre vrai formulaire arrivera dans votre bo\u00eete mail.'}})});

  /* réservation : estimation du séjour */
  var res=$('#resa');
  if(res){
    var a=$('#d-in',res),b=$('#d-out',res),r=$('#room',res),g=$('#est');
    var today=new Date(),iso=function(d){return d.toISOString().slice(0,10)};
    var t1=new Date(today.getTime()+7*864e5),t2=new Date(today.getTime()+9*864e5);
    a.min=b.min=iso(today);a.value=iso(t1);b.value=iso(t2);
    function est(){
      var d1=new Date(a.value),d2=new Date(b.value);var nuits=Math.round((d2-d1)/864e5);
      if(!(nuits>0)){g.textContent='Choisissez une date de d\u00e9part apr\u00e8s l\u2019arriv\u00e9e.';return}
      var p=+r.selectedOptions[0].dataset.p;
      g.innerHTML=nuits+' nuit'+(nuits>1?'s':'')+' \u00d7 '+p+' \u20ac = <strong>'+(nuits*p)+' \u20ac</strong> <small>(estimation, exemple)</small>';
    }
    [a,b,r].forEach(function(x){x.addEventListener('input',est)});est();
  }
})();
