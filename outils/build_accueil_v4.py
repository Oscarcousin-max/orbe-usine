#!/usr/bin/env python3
"""Génère site-orbe33/index.html (accueil v4) à partir de l'ancien accueil (titre, JSON-LD, FAQ réutilisés)."""
import re, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent.parent / "site-orbe33"
old = subprocess.run(["git","show","main:site-orbe33/index.html"],cwd=root,capture_output=True,text=True).stdout
EMAIL = "contact@orbe33.com"
jsonld = "".join(re.findall(r'<script type="application/ld\+json">.*?</script>', old, re.S)).replace("societe.orbe@gmail.com", EMAIL)
# adresse postale exacte retirée du balisage de l'accueil : ville seulement (l'adresse légale reste dans les mentions légales)
jsonld = jsonld.replace('"streetAddress":"9 rue Sauvageon",', '')
faq = re.search(r'<div class="faq">.*?</div></div></section>', old, re.S).group(0)
faq = faq[:faq.rfind('</div></div></section>')] + '</div>'
logo = '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="19" fill="none" stroke="#14110F" stroke-width="3"/><ellipse cx="32" cy="32" rx="29" ry="9" fill="none" stroke="#2146D9" stroke-width="2.4" transform="rotate(-22 32 32)"/><circle cx="39" cy="25" r="6" fill="#2146D9"/></svg>'

def site(slug, nom, genre, url):
    return f'''<a class="site" href="demos/{slug}/index.html">
<div class="frame"><div class="bar"><i></i><i></i><i></i><b>{url}</b></div><div class="pic"><img src="assets/v4/{slug}-d.webp" width="1200" height="708" loading="lazy" alt="Page d'accueil du site {nom}"></div></div>
<div class="meta"><div><b>{nom}</b><br><span>{genre}</span></div><span class="go">Visiter ce site →</span></div></a>'''

html = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Création de site internet à Bordeaux, dès 149 € · ORBE</title>
<meta name="description" content="ORBE crée le site internet de votre commerce à Bordeaux et en Gironde : site vitrine dès 149 €, site complet 349 €, payé une fois. Maquette gratuite sous 48 h.">
<link rel="canonical" href="https://orbe33.com/">
<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">
<meta property="og:title" content="Création de site internet à Bordeaux, dès 149 € · ORBE"><meta property="og:description" content="Site vitrine dès 149 €, site complet 349 €, payé une fois. Maquette gratuite sous 48 h.">
<meta property="og:image" content="https://orbe33.com/og-orbe.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F4EFE6">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/instrument-sans-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/v4.css">
{jsonld}
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
<header class="top" id="top"><div class="wrap">
<a class="logo" href="/" aria-label="ORBE, accueil">{logo}ORBE</a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false"><span></span></button>
<nav class="nav" aria-label="Navigation principale">
<a href="sites-internet.html">Sites internet</a><a href="referencement.html">Référencement</a><a href="nos-sites.html">Nos sites</a><a href="tarifs.html">Tarifs</a><a href="contact.html">Contact</a>
<a class="btn" href="#contact">Recevoir ma maquette</a>
</nav>
</div></header>
<main id="main">

<section class="hero" aria-label="Accueil"><div class="wrap">
<div>
<p class="eyebrow">Création de sites internet · Bordeaux et Gironde</p>
<h1>Un vrai site pour votre commerce. <em>Dès 149 €.</em></h1>
<p class="lead">Un site à votre nom, clair sur téléphone et lisible par Google, en une page ou en plusieurs. Un seul paiement, parmi les prix les plus bas du marché.</p>
<div class="actions"><a class="btn" href="#contact">Recevoir ma maquette gratuite</a><a class="btn ghost" href="#sites">Voir nos sites</a></div>
<ul class="facts"><li><b>Maquette</b> à votre nom sous 48 h</li><li><b>En ligne</b> en 7 jours</li><li><b>Domaine</b> à votre nom</li></ul>
</div>
<div class="duo">
<div class="frame big"><div class="bar"><i></i><i></i><i></i><b>atelier-aubepine.fr</b></div><div class="pic"><img src="assets/v4/deco-d.webp" width="1200" height="708" fetchpriority="high" alt="Site d'une boutique de décoration réalisé par ORBE"></div></div>
<div class="phone"><div class="pic"><img src="assets/v4/fleur-m.webp" width="520" height="1032" alt="Site d'un fleuriste sur téléphone"></div></div>
</div>
</div></section>

<section class="sec alt" id="formules" aria-labelledby="t-form"><div class="wrap">
<div class="head"><h2 id="t-form">Des prix simples, <em>payés une fois.</em></h2></div>
<div class="plans">
<article class="plan"><p class="n">Site vitrine</p><p class="pr">149 €<small>une fois</small></p><p class="d">Une page, claire, à votre nom : qui vous êtes, ce que vous faites, comment vous joindre.</p>
<ul><li>Pensée pour le téléphone</li><li>Textes écrits pour Google</li><li>En ligne en 7 jours</li></ul><a class="btn ghost" href="sites-internet.html">Voir le site vitrine</a></article>
<article class="plan fort"><p class="n">Site complet</p><p class="pr">349 €<small>une fois</small></p><p class="d">Plusieurs pages, comme nos exemples : accueil, prestations, galerie, contact.</p>
<ul><li>Environ dix pages</li><li>Votre identité, vos photos</li><li>Maquette gratuite avant de payer</li></ul><a class="btn" href="sites-internet.html">Voir le site complet</a></article>
<article class="plan"><p class="n">Référencement</p><p class="pr">95 €<small>une fois</small></p><p class="d">Pour monter dans Google et sur Maps.</p>
<ul><li>Fiche Google et PagesJaunes à jour</li><li>Annuaires alignés</li><li>Audit de départ offert</li></ul><a class="btn ghost" href="referencement.html">Voir le référencement</a></article>
</div>
<div class="extras">
<div class="extra"><h3>En option : réservation en ligne, devis automatique</h3><p>Vos clients réservent ou demandent un devis sans vous appeler. Sur devis.</p></div>
<div class="extra"><h3>Logiciel : l'outil qui vous manque</h3><p>Prise de rendez-vous, devis, commandes : nous construisons ce qui vous fait gagner du temps. Sur devis.</p></div>
</div>
</div></section>

<section class="sec" id="sites" aria-labelledby="t-sites"><div class="wrap">
<div class="head"><h2 id="t-sites">Voilà à quoi ressemble <em>un site ORBE.</em></h2>
<p class="intro">Des sites complets de plusieurs pages, faits par ORBE pour des commerces imaginaires. Cliquez, ce sont de vrais sites. Le vôtre aura sa propre identité.</p></div>
<div class="sites">
{site("deco","Atelier Aubépine","Boutique de décoration","atelier-aubepine.fr")}
{site("fleur","Pétale &amp; Sauge","Fleuriste","petale-et-sauge.fr")}
{site("hotel","Maison Valérian","Hôtel particulier","maison-valerian.fr")}
{site("lanterne","Maison Lanterne","Chambres d'hôtes","maison-lanterne.fr")}
</div>
<p class="more"><a class="lnk" href="nos-sites.html">Voir toute la galerie →</a></p>
</div></section>

<section class="sec alt" aria-labelledby="t-etapes"><div class="wrap">
<div class="head"><h2 id="t-etapes">Comment ça se passe. <em>Trois étapes.</em></h2></div>
<ol class="steps">
<li><h3>Vous nous écrivez</h3><p>Votre nom, votre commerce, votre ville. Deux minutes, sans engagement.</p></li>
<li><h3>Vous recevez une maquette</h3><p>Une maquette à votre nom sous 48 h, avec un devis écrit.</p></li>
<li><h3>Votre site est en ligne</h3><p>Si la maquette vous plaît, le site est en ligne en 7 jours.</p></li>
</ol>
</div></section>

<section class="band" aria-labelledby="t-test"><div class="wrap">
<div><h2 id="t-test">Testez votre site <em>en 10 secondes.</em></h2><p>Entrez l'adresse de votre site : vous voyez ce qui va bien, ce qui manque pour être bien placé sur Google, et ce qu'on peut corriger.</p></div>
<div><form class="urlform" action="audit.html" method="get"><input name="url" placeholder="www.moncommerce.fr" aria-label="Adresse de votre site" inputmode="url" required><button class="btn light" type="submit">Lancer le test</button></form>
<small>Gratuit, sans inscription. Pas de site ? On vous en fait une maquette.</small></div>
</div></section>

<section class="sec" aria-labelledby="t-faq"><div class="wrap">
<div class="head"><h2 id="t-faq">Questions fréquentes.</h2></div>
{faq}
</div></section>

<section class="sec alt contact" id="contact" aria-labelledby="t-contact"><div class="wrap">
<div><h2 id="t-contact">Votre site, <em>dès 149 €.</em></h2>
<p class="intro">Dites-nous qui vous êtes : sous 48 h, vous recevez une maquette à votre nom et un devis écrit, sans engagement.</p>
<ul class="coords"><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="tel:+33672616609">06 72 61 66 09</a></li><li>Bordeaux et Gironde</li></ul></div>
<form name="devis" method="POST" data-netlify="true" netlify-honeypot="bot-field" novalidate>
<input type="hidden" name="form-name" value="devis">
<p class="hp"><label>Ne pas remplir <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<h3>Recevoir ma maquette gratuite</h3>
<div><label for="f-nom">Votre nom</label><input id="f-nom" name="nom" required autocomplete="name"></div>
<div><label for="f-tel">Téléphone</label><input id="f-tel" name="telephone" type="tel" required autocomplete="tel"></div>
<div><label for="f-com">Votre commerce et sa ville</label><input id="f-com" name="commerce" required></div>
<div><label for="f-site">Votre site actuel, s'il existe (facultatif)</label><input id="f-site" name="site" inputmode="url"></div>
<div><label for="f-msg">Un mot sur ce que vous cherchez (facultatif)</label><textarea id="f-msg" name="message"></textarea></div>
<button class="btn" type="submit">Recevoir ma maquette gratuite</button>
<p class="ok" role="status"></p>
<small>Vos informations servent uniquement à vous répondre. <a href="/confidentialite">Confidentialité</a></small>
</form>
</div></section>

</main>
<footer class="foot"><div class="wrap">
<div class="row"><div><a class="logo" href="/" aria-label="ORBE, accueil">{logo}ORBE</a><p style="margin-top:14px">Sites internet pour commerces · Bordeaux et Gironde<br><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="tel:+33672616609">06 72 61 66 09</a></p></div>
<nav aria-label="Pied de page"><a href="sites-internet.html">Sites internet</a><a href="referencement.html">Référencement</a><a href="nos-sites.html">Nos sites</a><a href="tarifs.html">Tarifs</a><a href="audit.html">Tester mon site</a></nav></div>
<div class="legal"><span>© 2026 ORBE</span><nav aria-label="Informations légales" style="display:flex;gap:24px;flex-wrap:wrap"><a href="/mentions-legales">Mentions légales</a><a href="/confidentialite">Confidentialité</a><a href="/conditions-generales">CGV</a></nav></div>
</div></footer>
<script src="assets/orbe.js"></script>
<script src="/orbe-extra.js" defer></script>
</body>
</html>
'''
(root/"index.html").write_text(html, encoding="utf-8")
print("index.html écrit", len(html), "octets")
