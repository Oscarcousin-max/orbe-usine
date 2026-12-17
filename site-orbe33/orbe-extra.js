/* ORBE : bandeau de consentement + mesure d'audience (désactivée tant qu'aucun identifiant n'est renseigné) */
(function(){
  var CLARITY_ID=""; /* Microsoft Clarity : coller l'identifiant du projet ici pour activer la mesure */
  var KEY="orbe-consent";
  function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function set(v){try{localStorage.setItem(KEY,v)}catch(e){}}
  function clarity(){if(!CLARITY_ID||window.clarity)return;
    (function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script",CLARITY_ID);}
  if(!CLARITY_ID)return; /* aucun traceur : pas de bandeau nécessaire */
  var v=get();
  if(v==="oui"){clarity();return}
  if(v==="non")return;
  var b=document.createElement("div");b.setAttribute("role","dialog");b.setAttribute("aria-label","Cookies");
  b.style.cssText="position:fixed;left:12px;right:12px;bottom:max(12px,env(safe-area-inset-bottom));max-width:560px;margin-inline:auto;z-index:100;background:#fff;color:#111418;border:1px solid #DCE0E3;border-radius:16px;padding:16px 18px;box-shadow:0 10px 40px rgba(17,20,24,.18);font:15px/1.5 system-ui,sans-serif";
  b.innerHTML='<p style="margin:0 0 12px">Nous mesurons l\'audience du site pour l\'améliorer, uniquement avec votre accord. <a href="/confidentialite" style="color:#2146D9">En savoir plus</a></p><div style="display:flex;gap:10px"><button type="button" data-v="non" style="flex:1;min-height:46px;border-radius:12px;border:1.5px solid #C3CAD0;background:#fff;font:600 15px system-ui;cursor:pointer">Refuser</button><button type="button" data-v="oui" style="flex:1;min-height:46px;border-radius:12px;border:0;background:#2146D9;color:#fff;font:600 15px system-ui;cursor:pointer">Accepter</button></div>';
  b.addEventListener("click",function(e){var x=e.target.getAttribute&&e.target.getAttribute("data-v");if(!x)return;set(x);b.remove();if(x==="oui")clarity()});
  document.body.appendChild(b);
})();
