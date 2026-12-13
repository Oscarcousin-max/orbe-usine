/* Réservation, devis, galerie et menu. Démonstration : les demandes restent dans ce navigateur. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var CLE = 'monnier-rdv-' + document.body.dataset.v;
  function lire() { try { return JSON.parse(localStorage.getItem(CLE)) || []; } catch (e) { return window._m || []; } }
  function ecrire(l) { window._m = l; try { localStorage.setItem(CLE, JSON.stringify(l)); } catch (e) {} }
  function el(tag, attrs, txt) { var n = document.createElement(tag); for (var k in attrs || {}) n.setAttribute(k, attrs[k]); if (txt != null) n.textContent = txt; return n; }

  /* menu et photos en grand */
  var bm = $('.burger'), nav = $('#nav');
  if (bm) bm.addEventListener('click', function () { var o = document.body.classList.toggle('menu'); bm.setAttribute('aria-expanded', o); bm.textContent = o ? 'Fermer' : 'Menu'; });
  if (nav) nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') document.body.classList.remove('menu'); });
  var lb = el('dialog', { 'class': 'lb', 'aria-label': 'Photo en grand' }); document.body.appendChild(lb);
  $$('[data-zoom]').forEach(function (f) {
    f.tabIndex = 0;
    function ouvrir() { lb.innerHTML = ''; var i = el('img', { src: f.dataset.zoom, alt: f.dataset.legende || '' }); var b = el('button', { type: 'button' }, 'Fermer'); b.onclick = function () { lb.close(); }; lb.append(i, el('p', {}, f.dataset.legende || ''), b); lb.showModal(); }
    f.addEventListener('click', ouvrir); f.addEventListener('keydown', function (e) { if (e.key === 'Enter') ouvrir(); });
  });
  lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  $$('[data-filtre]').forEach(function (b) {
    b.addEventListener('click', function () {
      $$('[data-filtre]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
      $$('[data-cat]').forEach(function (c) { c.hidden = b.dataset.filtre !== 'tout' && c.dataset.cat !== b.dataset.filtre; });
    });
  });
  $$('[data-defile]').forEach(function (b) { b.addEventListener('click', function () { var p = $('.piste'); p.scrollBy({ left: +b.dataset.defile * p.clientWidth * 0.8, behavior: 'smooth' }); }); });

  /* ---------- réservation ---------- */
  var J = ['dimanche', 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'];
  var M = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
  var HEURES = ['08:30', '10:30', '14:00', '16:30'];
  var MOTIFS = [['domicile', 'Visite chez vous', '1 h, prise de mesures'], ['atelier', 'Rendez-vous à l’atelier', '45 min, choix des essences'], ['appel', 'Appel de 20 minutes', 'Pour présenter votre projet']];
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function date(s) { var p = s.split('-'); return new Date(+p[0], p[1] - 1, +p[2]); }
  function long(s) { var d = date(s); return J[d.getDay()] + ' ' + (d.getDate() === 1 ? '1er' : d.getDate()) + ' ' + M[d.getMonth()]; }
  function jours() { var out = [], d = new Date(); d.setHours(0, 0, 0, 0); while (out.length < 30) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0 && !(d.getMonth() === 11 && d.getDate() === 25) && !(d.getMonth() === 0 && d.getDate() === 1)) out.push(iso(d)); } return out; }
  function libres(j) {
    var pris = lire().map(function (r) { return r.jour + r.heure; });
    var sam = date(j).getDay() === 6;
    return HEURES.filter(function (h) { return (!sam || h < '12') && pris.indexOf(j + h) < 0; });
  }

  var zone = $('#resa');
  if (zone) {
    var mode = zone.dataset.mode, etat = { motif: 'domicile', jour: null, heure: null }, page = 0, tousJours = jours();
    var choix = el('div', { 'class': 'choix' }), quand = el('div', { 'class': 'quand q-' + mode }), heures = el('div', { 'class': 'heures' }), form = el('form', { 'class': 'coord', novalidate: '' });
    form.innerHTML = '<p class="recap" aria-live="polite"></p><label>Votre nom<input name="nom" autocomplete="name" required></label><label>Téléphone<input name="tel" type="tel" autocomplete="tel" required></label><label>E-mail<input name="mail" type="email" autocomplete="email" required></label><label>Code postal des travaux<input name="cp" inputmode="numeric" autocomplete="postal-code" required></label><label class="large">Votre projet<textarea name="projet" rows="4"></textarea></label><p class="erreur large" role="alert"></p><button class="btn plein large" type="submit">Réserver ce créneau</button><p class="petit large">Démonstration : la demande reste dans ce navigateur. À la mise en ligne, elle arrive par e-mail à l’atelier.</p>';
    MOTIFS.forEach(function (m) {
      var b = el('button', { type: 'button', 'aria-pressed': m[0] === etat.motif }); b.append(el('strong', {}, m[1]), el('span', {}, m[2]));
      b.onclick = function () { etat.motif = m[0]; $$('button', choix).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); recap(); if (mode === 'etapes') aller(2); if (mode === 'questions') suite(2); };
      choix.appendChild(b);
    });
    function recap() {
      var p = $('.recap', form), m = MOTIFS.filter(function (x) { return x[0] === etat.motif; })[0];
      p.textContent = etat.jour && etat.heure ? m[1] + ', ' + long(etat.jour) + ' à ' + etat.heure : 'Choisissez un jour et une heure.';
    }
    function choisir(j, h) {
      etat.jour = j; etat.heure = h || null; dessiner(); recap();
      if (h && mode === 'etapes') aller(3); if (h && mode === 'questions') suite(3);
    }
    function boutonHeure(j, h) { var b = el('button', { type: 'button', 'aria-pressed': etat.jour === j && etat.heure === h }, h); b.onclick = function () { choisir(j, h); }; return b; }
    function pageur(total, titre) {
      var bar = el('div', { 'class': 'pageur' });
      var a = el('button', { type: 'button', 'aria-label': 'Jours précédents' }, 'Précédent'), z = el('button', { type: 'button', 'aria-label': 'Jours suivants' }, 'Suivant');
      a.disabled = page <= 0; z.disabled = page >= total - 1;
      a.onclick = function () { page--; dessiner(); }; z.onclick = function () { page++; dessiner(); };
      bar.append(a, el('strong', {}, titre), z); return bar;
    }
    function dessiner() {
      quand.innerHTML = ''; heures.innerHTML = '';
      if (mode === 'mois') {
        var mois = []; tousJours.forEach(function (j) { var k = j.slice(0, 7); if (mois.indexOf(k) < 0) mois.push(k); });
        var k = mois[page], y = +k.slice(0, 4), m = +k.slice(5) - 1;
        quand.appendChild(pageur(mois.length, M[m] + ' ' + y));
        var g = el('div', { 'class': 'grille' });
        ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim'].forEach(function (x) { g.appendChild(el('span', {}, x)); });
        for (var v = (new Date(y, m, 1).getDay() + 6) % 7; v > 0; v--) g.appendChild(el('i'));
        var n = new Date(y, m + 1, 0).getDate();
        for (var d = 1; d <= n; d++) (function (s, d) {
          var b = el('button', { type: 'button', 'aria-pressed': etat.jour === s, 'aria-label': long(s) }, d);
          if (tousJours.indexOf(s) < 0 || !libres(s).length) b.disabled = true;
          b.onclick = function () { choisir(s); }; g.appendChild(b);
        })(iso(new Date(y, m, d)), d);
        quand.appendChild(g);
      } else if (mode === 'semaine') {
        var lot = tousJours.slice(page * 6, page * 6 + 6);
        quand.appendChild(pageur(5, 'Du ' + long(lot[0]) + ' au ' + long(lot[lot.length - 1])));
        var c = el('div', { 'class': 'colonnes' });
        lot.forEach(function (j) { var col = el('div'); col.appendChild(el('strong', {}, long(j))); libres(j).forEach(function (h) { col.appendChild(boutonHeure(j, h)); }); c.appendChild(col); });
        quand.appendChild(c);
      } else if (mode === 'liste') {
        var ul = el('ol', { 'class': 'prochains' });
        tousJours.slice(page * 6, page * 6 + 6).forEach(function (j) { var li = el('li'); li.appendChild(el('strong', {}, long(j))); var w = el('span'); libres(j).forEach(function (h) { w.appendChild(boutonHeure(j, h)); }); li.appendChild(w); ul.appendChild(li); });
        quand.append(ul, pageur(5, 'Prochains créneaux'));
      } else {
        var r = el('div', { 'class': 'ruban' });
        tousJours.slice(0, 18).forEach(function (j) {
          var d = date(j), b = el('button', { type: 'button', 'aria-pressed': etat.jour === j, 'aria-label': long(j) });
          b.append(el('span', {}, J[d.getDay()].slice(0, 3)), el('strong', {}, d.getDate()), el('span', {}, M[d.getMonth()].length > 4 ? M[d.getMonth()].slice(0, 3) + '.' : M[d.getMonth()]));
          b.onclick = function () { choisir(j); }; r.appendChild(b);
        });
        quand.appendChild(r);
      }
      if (etat.jour && mode !== 'semaine' && mode !== 'liste') { heures.appendChild(el('p', {}, 'Le ' + long(etat.jour) + ' :')); libres(etat.jour).forEach(function (h) { heures.appendChild(boutonHeure(etat.jour, h)); }); }
    }
    function bloc(titre, contenu, n) { var f = el('section', { 'class': 'etape', 'data-n': n }); f.appendChild(el('h3', {}, titre)); contenu.forEach(function (c) { f.appendChild(c); }); return f; }
    zone.append(bloc('Quel rendez-vous ?', [choix], 1), bloc('Quel moment ?', [quand, heures], 2), bloc('Vos coordonnées', [form], 3));
    var rail;
    function aller(n) {
      $$('.etape', zone).forEach(function (s) { s.hidden = +s.dataset.n !== n; });
      $$('button', rail).forEach(function (b, i) { b.setAttribute('aria-current', i === n - 1 ? 'step' : 'false'); });
    }
    function suite(n) { var s = $('.etape[data-n="' + n + '"]', zone); if (s && s.hidden) { s.hidden = false; s.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }
    if (mode === 'etapes') {
      rail = el('div', { 'class': 'fil' });
      ['1. Rendez-vous', '2. Créneau', '3. Coordonnées'].forEach(function (t, i) { var b = el('button', { type: 'button' }, t); b.onclick = function () { aller(i + 1); }; rail.appendChild(b); });
      zone.prepend(rail); aller(1);
    }
    if (mode === 'questions') { $$('.etape', zone).forEach(function (s) { s.hidden = +s.dataset.n > 1; }); }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var f = new FormData(form), err = $('.erreur', form), v = {};
      f.forEach(function (x, k) { v[k] = x.trim(); });
      var msg = !etat.jour || !etat.heure ? 'Choisissez d’abord un jour et une heure.' : !v.nom ? 'Indiquez votre nom.' : v.tel.replace(/\D/g, '').length < 10 ? 'Indiquez un téléphone à 10 chiffres.' : !/^\S+@\S+\.\S+$/.test(v.mail) ? 'Vérifiez l’adresse e-mail.' : !/^\d{5}$/.test(v.cp) ? 'Le code postal compte 5 chiffres.' : '';
      err.textContent = msg; if (msg) return;
      v.motif = MOTIFS.filter(function (x) { return x[0] === etat.motif; })[0][1]; v.jour = etat.jour; v.heure = etat.heure; v.ref = 'RDV-' + Math.random().toString(36).slice(2, 7).toUpperCase();
      var l = lire(); l.push(v); ecrire(l); confirmer(v);
    });
    function ics(v) {
      var d = v.jour.replace(/-/g, ''), h = v.heure.replace(':', '') + '00';
      var fin = ('0' + (+v.heure.slice(0, 2) + 1)).slice(-2) + v.heure.slice(3) + '00';
      return ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ORBE//Monnier//FR', 'BEGIN:VEVENT', 'UID:' + v.ref + '@monnier', 'DTSTAMP:' + d + 'T000000', 'DTSTART:' + d + 'T' + h, 'DTEND:' + d + 'T' + fin, 'SUMMARY:' + v.motif + ' - Menuiserie Monnier', 'LOCATION:138 rue du Palais Gallien\\, Bordeaux', 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    }
    function confirmer(v) {
      zone.innerHTML = '';
      var c = el('div', { 'class': 'confirme', tabindex: '-1' });
      c.append(el('h3', {}, 'C’est noté, ' + v.nom + '.'), el('p', {}, v.motif + ', ' + long(v.jour) + ' à ' + v.heure + '.'), el('p', {}, 'Référence ' + v.ref));
      var a = el('a', { 'class': 'btn plein', download: 'rendez-vous.ics', href: 'data:text/calendar;charset=utf-8,' + encodeURIComponent(ics(v)) }, 'Ajouter à mon agenda');
      var x = el('button', { 'class': 'btn', type: 'button' }, 'Annuler ce rendez-vous');
      x.onclick = function () { ecrire(lire().filter(function (r) { return r.ref !== v.ref; })); location.reload(); };
      var p = el('p'); p.append(a, x); c.append(p, el('a', { href: 'agenda.html' }, 'Voir ce que reçoit l’atelier'));
      zone.appendChild(c); c.focus();
    }
    dessiner(); recap();
  }

  /* ---------- côté artisan ---------- */
  var ag = $('#agenda');
  if (ag) (function rendre() {
    ag.innerHTML = '';
    var l = lire().sort(function (a, b) { return (a.jour + a.heure).localeCompare(b.jour + b.heure); });
    if (!l.length) { var p = el('p', {}, 'Aucun rendez-vous pour le moment. '); p.appendChild(el('a', { href: 'reservation.html' }, 'Faire un essai de réservation')); ag.appendChild(p); return; }
    l.forEach(function (r) {
      var a = el('article'); a.append(el('h3', {}, long(r.jour) + ' à ' + r.heure), el('p', {}, r.motif + ' · ' + r.nom + ' · ' + r.cp), el('p', {}, r.tel + ' · ' + r.mail), el('p', {}, r.projet || 'Projet non précisé'));
      var x = el('button', { 'class': 'btn', type: 'button' }, 'Annuler'); x.onclick = function () { ecrire(lire().filter(function (y) { return y.ref !== r.ref; })); rendre(); }; a.appendChild(x); ag.appendChild(a);
    });
  })();

  /* ---------- préparation de devis ---------- */
  var dv = $('#devis');
  if (dv) {
    var res = $('#resume');
    function maj() {
      var f = new FormData(dv);
      res.textContent = f.get('type') + ' en ' + f.get('essence').toLowerCase() + ', finition ' + f.get('finition').toLowerCase() + ', environ ' + f.get('taille') + ' m de long. Démarrage souhaité : ' + f.get('delai').toLowerCase() + '.';
      $('#tv').textContent = f.get('taille') + ' m';
    }
    dv.addEventListener('input', maj); maj();
    dv.addEventListener('submit', function (e) { e.preventDefault(); try { sessionStorage.setItem('projet', res.textContent); } catch (x) {} location.href = 'reservation.html'; });
  }
  var t = $('textarea[name=projet]'); if (t) { try { t.value = sessionStorage.getItem('projet') || ''; } catch (e) {} }
})();
