"""Usine : 10 versions d'un site multi-pages pour la Menuiserie Monnier (13/12/2026).

Faits utilisés (annuaire officiel) : Menuiserie Monnier, Pierre Monnier, 138 rue du Palais Gallien 33000 Bordeaux,
SIRET 989 098 959 00012, depuis juillet 2025, menuiserie bois et PVC. Rien d'autre n'est affirmé : pas d'avis,
pas de prix, pas de téléphone (inconnu). Photos d'illustration créditées, à remplacer par les siennes.
"""
import html, json, pathlib, shutil

ICI = pathlib.Path(__file__).resolve().parent
DOCS = ICI.parent / "docs" / "monnier"
CREDITS = {p["f"]: p for p in json.loads((DOCS / "photos" / "liste.json").read_text())}
e = lambda s: html.escape(str(s), quote=True)

NOM = "Menuiserie Monnier"
ADRESSE = "138 rue du Palais Gallien, 33000 Bordeaux"

# ---------------------------------------------------------------- contenus communs
METIERS = [
    ("cuisines", "Cuisines sur mesure", "cuisine", "Des façades en bois ajustées aux murs tels qu’ils sont, même quand rien n’est droit.",
     ["Façades et plans de travail en bois", "Meubles hauts jusqu’au plafond", "Intégration de l’électroménager"]),
    ("dressings", "Dressings et placards", "dressing", "Sous une pente, dans une niche ou sur tout un mur : chaque centimètre sert.",
     ["Portes battantes ou coulissantes", "Tiroirs, penderies, étagères réglables", "Placards sous escalier"]),
    ("bibliotheques", "Bibliothèques et agencement", "biblio", "Des rayonnages dessinés pour vos livres et vos objets, du salon au bureau.",
     ["Bibliothèques toute hauteur", "Meubles télé et bas de mur", "Bureaux intégrés"]),
    ("portes", "Portes et fenêtres", "porte", "Bois ou PVC, à l’identique dans l’ancien ou en remplacement complet.",
     ["Portes d’entrée et portes intérieures", "Fenêtres bois et PVC", "Volets"]),
    ("sols", "Parquets et escaliers", "parquet", "Poser, réparer, remettre d’aplomb ce qui grince depuis des années.",
     ["Pose de parquet, droit ou à chevrons", "Reprise de lames abîmées", "Marches et garde-corps"]),
]
ETAPES = [
    ("Vous réservez", "Choisissez un créneau en ligne : chez vous, à l’atelier ou au téléphone."),
    ("Nous mesurons", "Visite sur place, prise de cotes et discussion sur l’usage, les essences et les finitions."),
    ("Vous recevez le devis", "Un devis détaillé, ligne par ligne, avec un dessin du projet."),
    ("Nous fabriquons", "Chaque élément est préparé à l’atelier avant d’arriver chez vous."),
    ("Nous posons", "Pose ajustée, chantier nettoyé, puis un tour ensemble pour les retouches."),
]
ESSENCES = [("Chêne", "Solide et stable, il prend bien l’huile comme la teinte. Un choix classique pour les meubles comme pour les sols."),
            ("Noyer", "Brun profond et veinage marqué, pour une pièce qu’on remarque."),
            ("Hêtre", "Grain fin et régulier, agréable au toucher, idéal en intérieur."),
            ("Pin maritime", "Le bois des Landes voisines : clair, chaleureux, économique."),
            ("Multiplis bouleau", "Chants apparents, très stable : parfait pour les rangements contemporains.")]
FAQ = [("La visite est-elle payante ?", "À confirmer avec l’atelier : la réponse sera affichée ici."),
       ("Quelles communes couvrez-vous ?", "Bordeaux et sa métropole. La zone exacte sera précisée ici."),
       ("Travaillez-vous le PVC ?", "Oui : menuiserie bois et PVC."),
       ("Puis-je apporter un plan ou des photos ?", "Oui, c’est même conseillé. Ils font gagner du temps à la visite.")]
REALISATIONS = [  # photos d'illustration : à remplacer par les chantiers de Pierre
    ("cuisine-1", "cuisines", "Cuisine et îlot en bois"), ("cuisine-2", "cuisines", "Cuisine sombre et noyer"),
    ("cuisine2-1", "cuisines", "Grand îlot en chêne"), ("cuisine-5", "cuisines", "Linéaire bois et pierre"),
    ("dressing-2", "dressings", "Dressing d’angle"), ("dressing-3", "dressings", "Armoire toute hauteur"),
    ("dressing-4", "dressings", "Rangement de chambre"), ("biblio-2", "bibliotheques", "Bibliothèque sur mesure"),
    ("biblio-3", "bibliotheques", "Salon-bibliothèque"), ("salon-5", "bibliotheques", "Meuble bas et étagères"),
    ("escalier-5", "sols", "Escalier tournant"), ("parquet-1", "sols", "Parquet à chevrons"),
    ("porte-2", "portes", "Porte d’entrée en bois"), ("fenetre-2", "portes", "Fenêtre et volets"),
]
PAGES = [("index", "Accueil"), ("agencement", "Agencement"), ("menuiseries", "Portes et fenêtres"), ("renovation", "Parquets et escaliers"),
         ("realisations", "Réalisations"), ("atelier", "L’atelier"), ("methode", "Méthode"), ("devis", "Préparer un devis"),
         ("reservation", "Réserver"), ("contact", "Contact"), ("mentions", "Mentions légales"), ("agenda", "Côté artisan")]
MENU = [p for p in PAGES if p[0] not in ("index", "reservation", "mentions", "agenda")]


def img(f, alt="", zoom=False, cls="", eager=False):
    z = ' data-zoom="../photos/%s.jpg" data-legende="%s"' % (f, e(alt)) if zoom else ""
    return '<img%s src="../photos/%s.jpg" alt="%s"%s%s>' % (' class="%s"' % cls if cls else "", f, e(alt), "" if eager else ' loading="lazy"', z)


def btn(t, href, plein=True):
    return '<a class="btn%s" href="%s">%s</a>' % (" plein" if plein else "", href, e(t))


def actions():
    return '<p class="actions">%s%s</p>' % (btn("Réserver une visite", "reservation.html"), btn("Voir les réalisations", "realisations.html", False))


# ---------------------------------------------------------------- blocs, avec plusieurs mises en page chacun
def metiers(mode, ids=None):
    l = [m for m in METIERS if not ids or m[0] in ids]
    cible = {"cuisines": "agencement", "dressings": "agencement", "bibliotheques": "agencement", "portes": "menuiseries", "sols": "renovation"}
    items = ""
    for i, (k, t, ph, txt, pts) in enumerate(l):
        pho = img(ph + ("-2" if ph in ("biblio", "parquet", "porte", "dressing") else "-1"), t)
        points = "<ul>%s</ul>" % "".join("<li>%s</li>" % e(x) for x in pts)
        lien = '<a class="suite" href="%s.html">%s</a>' % (cible[k], "Voir le détail")
        if mode == "index":
            items += '<li><a href="%s.html"><span>%s</span><small>%s</small>%s</a></li>' % (cible[k], e(t), e(txt), pho)
        elif mode == "tableau":
            items += '<li><h3>%s</h3><p>%s</p>%s%s</li>' % (e(t), e(txt), points, lien)
        else:
            items += '<article>%s<div><h3>%s</h3><p>%s</p>%s%s</div></article>' % (pho, e(t), e(txt), points, lien)
    tag = "ul" if mode in ("index", "tableau") else "div"
    return '<%s class="m-%s">%s</%s>' % (tag, mode, items, tag)


def galerie(mode, ids=None, n=14):
    l = [r for r in REALISATIONS if not ids or r[1] in ids][:n]
    figs = "".join('<figure data-cat="%s">%s<figcaption>%s</figcaption></figure>' % (c, img(f, t, zoom=True), e(t)) for f, c, t in l)
    avant = ""
    if not ids and n >= 14:
        avant = '<div class="filtres">%s</div>' % "".join('<button type="button" data-filtre="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "tout" else "false", t)
                 for k, t in (("tout", "Tout"), ("cuisines", "Cuisines"), ("dressings", "Dressings"), ("bibliotheques", "Bibliothèques"), ("sols", "Sols et escaliers"), ("portes", "Portes et fenêtres")))
    if mode == "piste":
        return '%s<div class="g-piste piste">%s</div><p class="fleches"><button type="button" data-defile="-1">Précédent</button><button type="button" data-defile="1">Suivant</button></p>' % (avant, figs)
    return '%s<div class="g-%s">%s</div><p class="note">Photos d’illustration, à remplacer par les chantiers de l’atelier.</p>' % (avant, mode, figs)


def etapes(mode):
    return '<ol class="e-%s">%s</ol>' % (mode, "".join('<li><h3>%s</h3><p>%s</p></li>' % (e(a), e(b)) for a, b in ETAPES))


def essences():
    return '<div class="essences">%s</div>' % "".join('<details%s><summary>%s</summary><p>%s</p></details>' % (" open" if i == 0 else "", e(a), e(b)) for i, (a, b) in enumerate(ESSENCES))


def faq():
    return '<div class="essences">%s</div>' % "".join('<details><summary>%s</summary><p>%s</p></details>' % (e(a), e(b)) for a, b in FAQ)


def sec(titre, corps, cls="", intro=""):
    h = '<div class="tete"><h2>%s</h2>%s</div>' % (e(titre), "<p>%s</p>" % e(intro) if intro else "") if titre else ""
    return '<section class="sec %s"><div class="w">%s%s</div></section>' % (cls, h, corps)


def appel(titre="Un projet en bois ?"):
    return '<section class="appel"><div class="w"><h2>%s</h2><p>Choisissez un créneau en ligne, sans appeler.</p>%s</div></section>' % (e(titre), btn("Réserver une visite", "reservation.html"))


# ---------------------------------------------------------------- les 10 accueils
def h_atelier(t):
    return ('<section class="h-plein">%s<div class="w"><h1>Le bois, ajusté à votre maison.</h1><p>Menuiserie sur mesure à Bordeaux : cuisines, rangements, portes, fenêtres et parquets.</p>%s</div></section>' % (img(t["hero"], "Intérieur en bois sur mesure", eager=True), actions())
            + sec("Ce que fait l’atelier", metiers("alterne"))
            + sec("Quelques ouvrages", galerie("mosaique", n=7), "fonce")
            + sec("De la visite à la pose", etapes("ligne")) + appel())


def h_rail(t):
    return ('<section class="h-moitie"><div><h1>Menuisier à Bordeaux, rue du Palais Gallien.</h1><p>Sur mesure, en bois et en PVC, pour les appartements anciens comme pour les maisons.</p>%s</div>%s</section>' % (actions(), img(t["hero"], "Ouvrage en bois", eager=True))
            + sec("Cinq savoir-faire", metiers("index"))
            + sec("À l’atelier", '<div class="duo">%s<div><p class="gros">Un seul interlocuteur, de la première mesure à la dernière vis.</p>%s</div></div>' % (img("portrait-1", "Traçage d’une pièce"), btn("Découvrir l’atelier", "atelier.html", False)))
            + sec("Vu de près", galerie("grille", n=6)) + appel())


def h_plan(t):
    cadre = '<div class="cadre"><span class="cote haut">au millimètre</span><span class="cote gauche">toute hauteur</span>%s</div>' % img(t["hero"], "Dressing sur mesure", eager=True)
    return ('<section class="h-plan w"><div><h1>Dessiné à vos cotes.</h1><p>Menuiserie Monnier conçoit, fabrique et pose à Bordeaux. Vous validez le dessin avant la première découpe.</p>%s</div>%s</section>' % (actions(), cadre)
            + sec("Nomenclature des ouvrages", metiers("tableau"))
            + sec("Déroulé d’un chantier", etapes("table"))
            + sec("Choisir son essence", '<div class="duo">%s%s</div>' % (essences(), img("outils-1", "Outils au mur"))) + appel("Envoyez-nous vos cotes."))


def h_revue(t):
    return ('<section class="h-revue w"><h1>La maison se fait aussi à la main.</h1><figure>%s<figcaption>Photo d’illustration</figcaption></figure><div class="colonnes3"><p>Rue du Palais Gallien, à deux pas du centre de Bordeaux, Pierre Monnier a ouvert son atelier de menuiserie en 2025.</p><p>Cuisines, dressings, bibliothèques, portes, fenêtres, parquets : le travail part toujours des murs tels qu’ils sont.</p><p>La prise de rendez-vous se fait en ligne, à l’heure qui vous arrange, même le soir.</p></div>%s</section>' % (img(t["hero"], "Atelier de menuiserie", eager=True), actions())
            + sec("Au sommaire", metiers("colonnes"))
            + sec("En images", galerie("revue", n=5))
            + sec("Comment ça se passe", etapes("colonnes")) + appel("Prenez date."))


def h_musee(t):
    return ('<section class="h-musee"><h1>Pierre Monnier, menuisier.</h1><p>Ouvrages en bois sur mesure. Bordeaux.</p>%s</section>' % actions()
            + '<section class="exposition">%s</section>' % galerie("piste", n=9)
            + sec("Cinq disciplines", metiers("index"))
            + sec("", '<div class="duo large">%s<div><h2>Chaque pièce est unique parce que chaque mur l’est.</h2><p>À Bordeaux, les murs de pierre sont rarement droits et les plafonds rarement de niveau. Le sur-mesure commence là.</p>%s</div></div>' % (img("rabot-5", "Établi à la lumière"), btn("La méthode", "methode.html", False))) + appel())


def h_foret(t):
    return ('<section class="h-arche w"><h1>Des menuiseries faites pour durer.</h1><p>Sur mesure, à Bordeaux, en bois et en PVC.</p>%s<div class="trio">%s%s%s</div></section>' % (actions(), img("rabot-1", "Rabot", cls="petit"), img(t["hero"], "Escalier en bois", cls="grand", eager=True), img("parquet-1", "Parquet à chevrons", cls="petit"))
            + sec("Nos ouvrages", metiers("cartes"))
            + sec("Les bois que l’on travaille", '<div class="duo">%s%s</div>' % (img("scierie-4", "Bois empilé"), essences()), "clair")
            + sec("Votre projet en cinq temps", etapes("frise")) + appel())


def h_bento(t):
    tuile = lambda cls, c, href=None: ('<a class="%s" href="%s">%s</a>' % (cls, href, c)) if href else '<div class="%s">%s</div>' % (cls, c)
    b = (tuile("t-titre", "<h1>Votre intérieur, sur mesure.</h1><p>Menuiserie Monnier, Bordeaux.</p>%s" % actions())
         + tuile("t-photo", img(t["hero"], "Cuisine en bois", eager=True))
         + tuile("t-v", img("dressing-1", "Dressing") + "<span>Dressings</span>", "agencement.html")
         + tuile("t-s", img("porte-2", "Porte en bois") + "<span>Portes et fenêtres</span>", "menuiseries.html")
         + tuile("t-s", img("escalier-1", "Escalier") + "<span>Escaliers et parquets</span>", "renovation.html")
         + tuile("t-c", "<strong>Réserver en ligne</strong><p>Chez vous, à l’atelier ou au téléphone.</p>", "reservation.html")
         + tuile("t-c clair", "<strong>Préparer un devis</strong><p>Décrivez votre projet en une minute.</p>", "devis.html"))
    return ('<section class="h-bento w">%s</section>' % b + sec("Dernières idées", galerie("bento", n=8)) + sec("La méthode", etapes("cartes")) + appel())


def h_grand(t):
    bandes = "".join('<a class="bande" href="%s.html"><h2>%s</h2><p>%s</p>%s</a>' % (p, e(a), e(b), img(f, a)) for p, a, b, f in (
        ("agencement", "Agencer", "Cuisines, dressings, bibliothèques.", "cuisine-2"), ("menuiseries", "Fermer", "Portes, fenêtres, volets. Bois ou PVC.", "porte-3"), ("renovation", "Rénover", "Parquets, escaliers, reprises.", "parquet-3")))
    return ('<section class="h-grand"><div class="w"><h1>Menuisier.<br>Bordeaux.</h1><div class="ligne"><p>Pierre Monnier fabrique et pose sur mesure. Réservez votre visite en ligne.</p>%s</div></div>%s</section>' % (actions(), img(t["hero"], "Menuisier au travail", eager=True))
            + '<section class="bandes">%s</section>' % bandes
            + sec("Cinq étapes, pas de surprise", etapes("gros")) + sec("Sur le terrain", galerie("grille", n=8)) + appel("On mesure quand ?"))


def h_pierre(t):
    rangs = "".join('<div class="rang">%s<div><h2>%s</h2><p>%s</p>%s</div></div>' % (img(f, a), e(a), e(b), btn("En savoir plus", p + ".html", False)) for f, a, b, p in (
        ("biblio-3", "Dans l’ancien bordelais", "Moulures, hauts plafonds, murs de pierre : l’agencement s’adapte au bâti au lieu de le cacher.", "agencement"),
        ("fenetre-2", "Fenêtres et portes", "Remplacement à l’identique ou en PVC, avec les dimensions de l’existant.", "menuiseries"),
        ("escalier-2", "Escaliers et parquets", "Ce qui craque, ce qui bouge, ce qui est usé : on répare avant de remplacer.", "renovation")))
    return ('<section class="h-scinde"><div><h1>La menuiserie des maisons bordelaises.</h1><p>Menuiserie Monnier, 138 rue du Palais Gallien.</p>%s</div>%s</section>' % (actions(), img(t["hero"], "Porte de maison en bois", eager=True))
            + '<section class="rangs w">%s</section>' % rangs + sec("Avant le premier coup de scie", etapes("frise"), "clair") + sec("Questions fréquentes", faq()) + appel())


def h_japon(t):
    return ('<section class="h-ma w"><p class="vertical" aria-hidden="true">menuiserie monnier</p><div class="texte"><h1>Peu de bruit,<br>des joints justes.</h1><p>Menuiserie sur mesure à Bordeaux.</p>%s</div><figure class="f1">%s</figure><figure class="f2">%s</figure></section>' % (actions(), img(t["hero"], "Table en bois massif", eager=True), img("rabot-3", "Scie et copeaux"))
            + sec("Ouvrages", metiers("alterne"))
            + sec("Matières", '<div class="duo">%s%s</div>' % (essences(), img("outils-2", "Ciseaux à bois")))
            + sec("Le temps d’un projet", etapes("ligne")) + appel("Parlons-en."))


# mode de réservation, mise en page des listes, des galeries, des étapes, de l'en-tête de page
VERSIONS = [
    dict(n=1, nom="Atelier", desc="Grande photo sombre, serif, mosaïque, calendrier au mois", fn=h_atelier, hero="cuisine-2", entete="dessus", resa="mois", m="alterne", g="mosaique", e="ligne", tete="photo",
         fonts="Fraunces:opsz,wght@9..144,400;9..144,600&family=Source+Sans+3:wght@400;600"),
    dict(n=2, nom="Établi", desc="Menu vertical à gauche, liste qui montre la photo, semaine en colonnes", fn=h_rail, hero="salon-5", entete="rail", resa="semaine", m="index", g="grille", e="table", tete="titre",
         fonts="Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Instrument+Sans:wght@400;600"),
    dict(n=3, nom="Plan", desc="Dessin d’architecte, cotes, réservation en 3 étapes", fn=h_plan, hero="dressing-2", entete="barre", resa="etapes", m="tableau", g="grille", e="table", tete="cadre",
         fonts="Archivo:wdth,wght@62..125,400;62..125,700"),
    dict(n=4, nom="Revue", desc="Magazine, grand titre centré, colonnes, liste des prochains créneaux", fn=h_revue, hero="atelier-4", entete="revue", resa="liste", m="colonnes", g="revue", e="colonnes", tete="titre",
         fonts="Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Libre+Franklin:wght@400;600"),
    dict(n=5, nom="Galerie", desc="Blanc de musée, photos qui défilent de côté, frise de dates", fn=h_musee, hero="biblio-2", entete="voile", resa="cartes", m="index", g="piste", e="ligne", tete="titre",
         fonts="Jost:wght@300;400;500"),
    dict(n=6, nom="Forêt", desc="Vert sapin et laiton, arches, calendrier", fn=h_foret, hero="escalier-5", entete="centre", resa="mois", m="cartes", g="arches", e="frise", tete="arche",
         fonts="Marcellus&family=Figtree:wght@400;600"),
    dict(n=7, nom="Mosaïque", desc="Tuiles, menu flottant en bas, réservation en 3 étapes", fn=h_bento, hero="cuisine-1", entete="dock", resa="etapes", m="cartes", g="bento", e="cartes", tete="cadre",
         fonts="Manrope:wght@400;600;800"),
    dict(n=8, nom="Chantier", desc="Très grands titres, bandes pleine largeur, semaine en colonnes", fn=h_grand, hero="pose-2", entete="barre", resa="semaine", m="alterne", g="grille", e="gros", tete="bloc",
         fonts="Familjen+Grotesk:wght@400;600;700&family=Big+Shoulders+Display:wght@700;900"),
    dict(n=9, nom="Pierre blonde", desc="Maison bordelaise, écran coupé en deux, questions fréquentes", fn=h_pierre, hero="porte-2", entete="double", resa="liste", m="alterne", g="mosaique", e="frise", tete="photo",
         fonts="Libre+Caslon+Display&family=Libre+Caslon+Text:ital,wght@0,400;0,700;1,400&family=Public+Sans:wght@400;600"),
    dict(n=10, nom="Silence", desc="Épuré, texte vertical, réservation question par question", fn=h_japon, hero="table-5", entete="cote", resa="questions", m="alterne", g="revue", e="ligne", tete="titre",
         fonts="Shippori+Mincho:wght@400;600&family=Zen+Kaku+Gothic+New:wght@400;500"),
]


# ---------------------------------------------------------------- pages intérieures
def tete(v, titre, texte, photo):
    m = v["tete"] if photo else "titre"
    pic = img(photo, titre, eager=True) if m != "titre" else ""
    return '<section class="tp tp-%s">%s<div class="w"><h1>%s</h1><p>%s</p></div></section>' % (m, pic, e(titre), e(texte))


def page(v, k):
    g, mm, ee = v["g"], v["m"], v["e"]
    if k == "index":
        return v["fn"](v)
    if k == "agencement":
        return (tete(v, "Agencement sur mesure", "Cuisines, dressings, bibliothèques : dessinés pour vos murs.", "biblio-3")
                + sec("", metiers("alterne" if mm in ("index", "tableau") else mm, ["cuisines", "dressings", "bibliotheques"]))
                + sec("Exemples", galerie(g, ["cuisines", "dressings", "bibliotheques"], 9)) + sec("Les essences", essences()) + appel())
    if k == "menuiseries":
        return (tete(v, "Portes et fenêtres", "Menuiseries bois et PVC, pour l’ancien comme pour le neuf.", "porte-3")
                + sec("", metiers("alterne", ["portes"]))
                + sec("Bois ou PVC ?", '<div class="duo"><div><h3>Le bois</h3><p>Il se répare, se repeint et respecte l’aspect des façades anciennes. En secteur protégé, il est souvent demandé : nous vérifions avec vous avant de commander.</p></div><div><h3>Le PVC</h3><p>Peu d’entretien, bonne isolation et budget maîtrisé. Adapté aux façades sur cour et aux constructions récentes.</p></div></div>')
                + sec("Exemples", galerie(g, ["portes"])) + appel("Une fenêtre qui ferme mal ?"))
    if k == "renovation":
        return (tete(v, "Parquets et escaliers", "Poser, réparer, redonner vie.", "parquet-5")
                + sec("", metiers("alterne", ["sols"])) + sec("Exemples", galerie(g, ["sols"])) + sec("Un chantier de rénovation", etapes(ee)) + appel())
    if k == "realisations":
        return tete(v, "Réalisations", "Cliquez sur une photo pour la voir en grand.", "cuisine2-1") + sec("", galerie(g)) + appel("La vôtre ensuite ?")
    if k == "atelier":
        return (tete(v, "L’atelier", "Une entreprise individuelle installée à Bordeaux depuis 2025.", "outils-1")
                + sec("", '<div class="duo">%s<div><h2>Pierre Monnier</h2><p>Menuisier à Bordeaux, il suit chaque projet lui-même : la visite, le dessin, la fabrication et la pose.</p><p class="note">Texte à compléter avec Pierre : son parcours, sa formation, ce qu’il aime fabriquer.</p></div></div>' % img("portrait-3", "Menuisier à l’établi"))
                + sec("Les bois", essences()) + sec("Gestes", '<div class="g-grille">%s</div>' % "".join("<figure>%s</figure>" % img(f, a, True) for f, a in (("rabot-1", "Rabot"), ("portrait-1", "Traçage"), ("atelier-4", "Copeaux"), ("outils-2", "Ciseaux à bois")))) + appel("Passez à l’atelier."))
    if k == "methode":
        return tete(v, "La méthode", "Cinq étapes, dans cet ordre.", "rabot-5") + sec("", etapes(ee)) + sec("Questions fréquentes", faq()) + appel()
    if k == "devis":
        opt = lambda l: "".join("<option>%s</option>" % e(x) for x in l)
        f = ('<div class="duo"><form id="devis" class="coord"><label class="large">Type de projet<select name="type">%s</select></label><label>Essence<select name="essence">%s</select></label><label>Finition<select name="finition">%s</select></label>'
             '<label class="large">Longueur approximative : <b id="tv"></b><input type="range" name="taille" min="1" max="12" value="3"></label><label class="large">Démarrage souhaité<select name="delai">%s</select></label><button class="btn plein large" type="submit">Continuer vers la réservation</button></form>'
             '<aside><h3>Votre demande</h3><p id="resume" aria-live="polite"></p><p class="note">Aucun prix automatique : le devis est établi après la visite.</p></aside></div>') % (
            opt(["Cuisine", "Dressing", "Bibliothèque", "Portes ou fenêtres", "Parquet", "Escalier"]), opt(["Chêne", "Noyer", "Hêtre", "Pin maritime", "Multiplis bouleau", "PVC", "À définir ensemble"]), opt(["Huile", "Vernis mat", "Peinture", "À définir ensemble"]), opt(["Dès que possible", "Dans 1 à 3 mois", "Dans plus de 3 mois"]))
        return tete(v, "Préparer un devis", "Une minute pour cadrer le projet.", "outils-2") + sec("", f)
    if k == "reservation":
        return tete(v, "Réserver une visite", "Choisissez le type de rendez-vous, le jour et l’heure.", None) + sec("", '<div id="resa" data-mode="%s"></div>' % v["resa"], "resa-sec")
    if k == "contact":
        carte = '<iframe class="carte" title="Plan : %s" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=-0.5866%%2C44.8435%%2C-0.5766%%2C44.8495&amp;layer=mapnik&amp;marker=44.8464%%2C-0.5816"></iframe>' % e(ADRESSE)
        return (tete(v, "Contact", ADRESSE, "porte-2")
                + sec("", '<div class="duo"><div><h3>Adresse</h3><p>%s</p><p><a href="https://www.google.com/maps/search/?api=1&amp;query=138+rue+du+Palais+Gallien+Bordeaux" target="_blank" rel="noopener">Ouvrir l’itinéraire</a></p><h3>Téléphone et e-mail</h3><p class="note">À ajouter avec l’accord de Pierre.</p><h3>Horaires</h3><p>Sur rendez-vous.</p>%s</div>%s</div>' % (e(ADRESSE), actions(), carte)))
    if k == "mentions":
        cr = "".join('<li><a href="%s" rel="noopener" target="_blank">%s</a> (%s)</li>' % (e(c["lien"]), e(c["auteur"]), e(c["source"].split(",")[0])) for c in CREDITS.values())
        return (tete(v, "Mentions légales", "Éditeur, hébergeur et crédits.", "bois-3")
                + sec("", '<div class="legal"><h3>Éditeur</h3><p>Pierre Monnier, entrepreneur individuel (Menuiserie Monnier)<br>%s<br>SIREN 989 098 959 · SIRET 989 098 959 00012 · APE 43.32A</p><h3>Hébergement</h3><p>Maquette hébergée par GitHub Pages (GitHub, Inc.).</p><h3>Données</h3><p>Dans cette démonstration, rien n’est envoyé : les demandes restent dans votre navigateur. La carte vient d’OpenStreetMap et les polices de Google Fonts.</p><h3>Photos d’illustration</h3><ul class="credits">%s</ul></div>' % (e(ADRESSE), cr)))
    if k == "agenda":
        return tete(v, "Côté artisan", "Ce que l’atelier verra arriver à chaque réservation.", "outils-4") + sec("", '<div id="agenda"></div>')


def document(v, k, titre, corps):
    lien = lambda p, t: '<a href="%s.html"%s>%s</a>' % (p, ' aria-current="page"' if p == k else "", e(t))
    nav = '<nav id="nav" aria-label="Menu">%s</nav>' % "".join(lien(p, t) for p, t in MENU)
    entete = ('<header class="top e-%s%s"><a class="marque" href="index.html">%s</a><button class="burger" type="button" aria-expanded="false" aria-controls="nav">Menu</button>%s<a class="btn plein rdv" href="reservation.html">Réserver</a></header>'
              % (v["entete"], " accueil" if k == "index" else "", "Menuiserie <span>Monnier</span>", nav))
    ld = json.dumps({"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": NOM, "address": {"@type": "PostalAddress", "streetAddress": "138 rue du Palais Gallien", "postalCode": "33000", "addressLocality": "Bordeaux"}}, ensure_ascii=False)
    pied = ('<footer><div class="w"><div><strong>%s</strong><p>%s<br>SIRET 989 098 959 00012</p></div><div>%s</div><div>%s%s%s<p class="petit">Proposition ORBE : textes à valider avec l’atelier, photos d’illustration.</p></div></div></footer>'
            % (NOM, ADRESSE, "".join(lien(p, t) for p, t in MENU), lien("reservation", "Réserver une visite"), lien("mentions", "Mentions légales"), lien("agenda", "Côté artisan")))
    return ('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">'
            '<title>%s</title><meta name="description" content="Menuiserie sur mesure à Bordeaux : cuisines, dressings, portes, fenêtres, parquets. Réservation en ligne.">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=%s&display=swap" rel="stylesheet">'
            '<link rel="stylesheet" href="style.css"><script type="application/ld+json">%s</script></head><body class="v%d p-%s" data-v="%d">'
            '<a class="saut" href="#contenu">Aller au contenu</a>%s<main id="contenu">%s</main>%s<script src="../app.js" defer></script></body></html>'
            ) % (e(titre + " | " + NOM + " à Bordeaux"), v["fonts"], ld, v["n"], k, v["n"], entete, corps, pied)


def construire():
    css = (ICI / "base.css").read_text()
    themes = (ICI / "themes.css").read_text().split("/*@@")
    themes = {int(b.split("*/")[0]): b.split("*/", 1)[1] for b in themes[1:]}
    for v in VERSIONS:
        d = DOCS / ("v%02d" % v["n"]); d.mkdir(parents=True, exist_ok=True)
        (d / "style.css").write_text(css + themes[v["n"]])
        for k, t in PAGES:
            (d / (k + ".html")).write_text(document(v, k, t, page(v, k)))
        print("prêt : v%02d %s (%d pages)" % (v["n"], v["nom"], len(PAGES)))
    shutil.copy(ICI / "app.js", DOCS / "app.js")
    cartes = "".join('<a href="v%02d/index.html"><img src="photos/%s.jpg" alt=""><strong>%d. %s</strong><span>%s</span></a>' % (v["n"], v["hero"], v["n"], e(v["nom"]), e(v["desc"])) for v in VERSIONS)
    (DOCS / "index.html").write_text('<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Monnier : 10 versions</title><style>body{margin:0;font:16px/1.5 system-ui,sans-serif;background:#f4f3f0;color:#1c1b19;padding:32px 20px}main{max-width:1100px;margin:auto}h1{font-weight:600}div{display:grid;gap:20px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}a{color:inherit;text-decoration:none;background:#fff;display:flex;flex-direction:column;padding-bottom:14px}img{width:100%%;aspect-ratio:3/2;object-fit:cover;margin-bottom:12px}strong,span{padding:0 14px}span{color:#66625b;font-size:14px}</style></head><body><main><h1>Menuiserie Monnier : 10 versions</h1><p>Chacune a 12 pages, dont la réservation en ligne (démonstration).</p><div>%s</div></main></body></html>' % cartes)


if __name__ == "__main__":
    construire()
