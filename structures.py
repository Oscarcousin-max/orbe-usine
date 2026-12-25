"""Six architectures de site vraiment différentes (26 déc. 2026).

Avant, toutes les maquettes partageaient la même page (v2.html) : seules les couleurs et l'image d'accueil changeaient,
et Oscar les trouvait toutes pareilles. Ici, chaque architecture a sa composition, ses polices, ses couleurs et son rythme,
et chaque site a trois pages : l'accueil, l'offre et le contact.

fabriquer(D, structure, palette) renvoie {"index.html": …, "offre/index.html": …, "contact/index.html": …}.
D vient de rendu.donnees() : textes vérifiés, coordonnées, photos. Rien n'est inventé ici.
"""
import re

import rendu

esc = rendu.esc
NOMS = ["affiche", "journal", "vitrine", "colonne", "comptoir", "rideau"]

# Les polices sont propres à chaque architecture : on ne les partage pas.
POLICES = {
    "affiche": ("family=Archivo:wdth,wght@125,800;100,400;100,600", "'Archivo',sans-serif", "'Archivo',sans-serif"),
    "journal": ("family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400", "'Newsreader',Georgia,serif", "'Newsreader',Georgia,serif"),
    "vitrine": ("family=Outfit:wght@300;400;500;600", "'Outfit',sans-serif", "'Outfit',sans-serif"),
    "colonne": ("family=Marcellus&family=Mulish:wght@400;600", "'Marcellus',Georgia,serif", "'Mulish',sans-serif"),
    "comptoir": ("family=Young+Serif&family=Karla:wght@400;500;700", "'Young Serif',Georgia,serif", "'Karla',sans-serif"),
    "rideau": ("family=Bellota+Text:wght@300;400&family=Manrope:wght@400;600", "'Bellota Text',sans-serif", "'Manrope',sans-serif"),
}
# fond, encre, doux, bloc, encre du bloc, accent, encre de l'accent, trait. Trois ambiances par architecture.
PALETTES = {
    "affiche": [("#E8432E", "#1A0F0C", "#4A1C13", "#1A0F0C", "#FFEDE6", "#1A0F0C", "#FFEDE6", "#B93220"),
                ("#F4C93A", "#1D1A0E", "#54491A", "#1D1A0E", "#FFF3C4", "#1D1A0E", "#FFF3C4", "#CFA41C"),
                ("#BFD8E8", "#0F2230", "#35505F", "#0F2230", "#E6F2F9", "#0F2230", "#E6F2F9", "#93B7CC")],
    "journal": [("#FFFFFF", "#111111", "#555555", "#F1F1EF", "#111111", "#A3182B", "#FFFFFF", "#111111"),
                ("#EEF1EA", "#17211A", "#4F5C51", "#DFE5D9", "#17211A", "#245C3A", "#FFFFFF", "#17211A"),
                ("#F3EEF4", "#231A2B", "#63566D", "#E5DCE8", "#231A2B", "#6A2C82", "#FFFFFF", "#231A2B")],
    "vitrine": [("#E9EDF0", "#16202A", "#51606D", "#FFFFFF", "#16202A", "#2F5DE0", "#FFFFFF", "#D3DAE0"),
                ("#F3E7E9", "#33151D", "#7A525C", "#FFFFFF", "#33151D", "#C22F56", "#FFFFFF", "#E3CDD2"),
                ("#E4EDE3", "#16281B", "#4D6352", "#FFFFFF", "#16281B", "#2C7A47", "#FFFFFF", "#CBDACB")],
    "colonne": [("#FAFAF7", "#20302B", "#5A6963", "#20433A", "#EAF3EE", "#20433A", "#EAF3EE", "#D5DCD6"),
                ("#F8F9FB", "#1B2440", "#59617A", "#26356B", "#E9EDFB", "#26356B", "#E9EDFB", "#D6DAE6"),
                ("#FBF8F8", "#3A1A22", "#77575E", "#6B2437", "#FBE9ED", "#6B2437", "#FBE9ED", "#E5D6D9")],
    "comptoir": [("#FFF4D6", "#2B2412", "#6A5D38", "#2F6B52", "#F2FFF6", "#D4502A", "#FFFFFF", "#E5D29B"),
                 ("#E3F1F4", "#12303A", "#476470", "#F26B4E", "#2A0E06", "#12303A", "#E9F8FC", "#B7D5DC"),
                 ("#FBE3DC", "#3A1B14", "#7B4F45", "#3E3A8C", "#ECEBFF", "#3E3A8C", "#FFFFFF", "#EDC3B7")],
    "rideau": [("#0E0F10", "#F3F1EC", "#B9B6AE", "#1B1D1F", "#F3F1EC", "#F3F1EC", "#0E0F10", "#3A3C3F"),
               ("#10180F", "#F0F3EA", "#B4BCAC", "#1C271A", "#F0F3EA", "#D6E6A5", "#10180F", "#3A4A37"),
               ("#171019", "#F6EFF5", "#C0B2BF", "#251A28", "#F6EFF5", "#F2B8C6", "#171019", "#48384C")],
}
BASE = """*{box-sizing:border-box}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fond);color:var(--encre);font-family:var(--texte);font-size:18px;line-height:1.6}
h1,h2,h3{font-family:var(--titre);margin:0;font-weight:400;line-height:1.08;text-wrap:balance}p{margin:0 0 1em}p:last-child{margin-bottom:0}
img{display:block;width:100%;height:100%;object-fit:cover}a{color:inherit}ul,ol{margin:0;padding:0;list-style:none}
a:focus-visible{outline:3px solid currentColor;outline-offset:3px}.d{color:var(--doux)}
.b{display:inline-flex;align-items:center;min-height:50px;padding:0 24px;background:var(--accent);color:var(--sur);text-decoration:none;font-weight:600}
.b.c{background:none;color:inherit;box-shadow:inset 0 0 0 1.5px currentColor}.bs{display:flex;flex-wrap:wrap;gap:12px}
dl{margin:0;display:grid;gap:16px}dt{font-weight:600}dd{margin:0}table{border-collapse:collapse}td{padding:3px 20px 3px 0}
iframe{border:0;width:100%;height:100%;min-height:340px;display:block}
.mention{font-size:15px;padding:26px 0;display:flex;flex-wrap:wrap;gap:6px 26px}.mention p{margin:0}
.orbe{position:fixed;right:14px;bottom:14px;z-index:20;background:#111;color:#fff;font:500 14px/1 system-ui,sans-serif;padding:11px 14px;border-radius:8px;text-decoration:none}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none!important;transition:none!important}}
"""


def _img(D, i, petit=True, tot=False):
    ph = D["photos"][i % len(D["photos"])]
    return rendu._photo(ph, petit=petit, alt=D["alt"], eager=tot)


def _nav(D, r, actif):
    """Les trois pages du site. r = chemin vers la racine du site."""
    l = [("", "Accueil", r or "./"), ("offre", D["lab_offre"], r + "offre/"), ("contact", "Contact", r + "contact/")]
    return "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if k == actif else "", esc(t)) for k, t, h in l)


def _offres(D):
    return [(D["t"]["o%d_t" % i], D["t"]["o%d_d" % i]) for i in (1, 2, 3)]


def _etapes(D):
    return [(D["t"]["e%d_t" % i], D["t"]["e%d_d" % i]) for i in (1, 2, 3)]


def _corps_nom(D, large, mini, maxi):
    """Taille du nom selon sa longueur : il remplit la ligne sans jamais la dépasser."""
    mot = max((len(m) for m in re.split(r"[\s-]+", D["nom"])), default=8)
    return "clamp(%dpx,%.2fvw,%dpx)" % (mini, large / max(5, mot), maxi)


# ---------- 1. affiche : un aplat de couleur, un nom immense, la photo dessous ----------
def affiche(D):
    css = """.w{padding:0 4vw}header{display:flex;flex-wrap:wrap;gap:6px 28px;padding:20px 4vw;font-weight:600}header a{text-decoration:none}header a:hover,header a[aria-current]{text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:2px}header .t{margin-left:auto}
h1,h2,.geant{font-stretch:125%;font-weight:800;letter-spacing:-.035em;line-height:.88;text-transform:uppercase}
h1{font-size:{NOM};padding:2vh 4vw 0;overflow-wrap:anywhere;line-height:1.02}.page h1,.liste h2,.deux h2{line-height:1}.grande{height:72vh;margin-top:-.06em}
.dit{font-size:clamp(28px,4.6vw,76px);line-height:1.04;letter-spacing:-.03em;font-weight:600;padding:11vh 4vw;max-width:20ch;max-width:min(92vw,24ch)}
.liste{border-top:3px solid var(--encre)}.liste li{display:grid;grid-template-columns:1.2fr 1fr;gap:20px 5vw;padding:32px 4vw;border-bottom:3px solid var(--encre);align-items:end}.liste h2{font-size:clamp(30px,5.4vw,92px)}
.deux{display:grid;grid-template-columns:5fr 7fr;min-height:70vh}.deux>div:first-child{background:var(--bloc);color:var(--surbloc);padding:8vh 4vw;display:flex;flex-direction:column;justify-content:space-between;gap:40px;font-size:20px}
.geant{display:block;font-size:clamp(38px,9.2vw,190px);text-decoration:none;padding:9vh 4vw;white-space:nowrap}
.page{padding:6vh 4vw 9vh}.page h1{padding:0;font-size:clamp(40px,9vw,170px)}.et{display:grid;grid-template-columns:repeat(3,1fr);gap:4vw;padding:0 4vw 10vh}.et b{display:block;font-size:24px;margin-bottom:8px}
.ct{display:grid;grid-template-columns:1fr 1fr;gap:5vw;padding:0 4vw 10vh}.mention{padding-inline:4vw}
@media (max-width:760px){.liste li,.deux,.et,.ct{grid-template-columns:1fr}.grande{height:56vh}header .t{margin:0}}""".replace("{NOM}", _corps_nom(D, 102, 36, 300))
    tete = lambda r, a: '<header>%s%s</header>' % (_nav(D, r, a), ('<a class="t" href="%s">%s</a>' % (D["lien"], esc(D["joindre"]))))
    pied = '<a class="geant" href="%s">%s</a>' % (D["lien"], esc(D["joindre"]))
    liste = '<ul class="liste">%s</ul>' % "".join("<li><h2>%s</h2><p>%s</p></li>" % (esc(a), esc(b)) for a, b in _offres(D))
    return css, {
        "": tete("", "") + '<main><h1>%s</h1><div class="grande">%s</div><p class="dit">%s</p>%s<section class="deux"><div><h2 style="font-size:clamp(28px,3.4vw,54px)">%s</h2><div><p>%s</p><p>%s</p></div></div><div>%s</div></section>%s</main>' % (
            esc(D["nom"]), _img(D, 0, False, True), esc(D["t"]["sous_titre"]), liste, esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"]), esc(D["t"]["esprit_2"]), _img(D, 1), pied),
        "offre": tete("../", "offre") + '<main><div class="page"><h1>%s</h1></div>%s<div class="grande">%s</div><p class="dit">%s</p><div class="et">%s</div>%s</main>' % (
            esc(D["t"]["offre_titre"]), liste, _img(D, 2, False), esc(D["t"]["exp_titre"]), "".join("<div><b>%s</b><p>%s</p></div>" % (esc(a), esc(b)) for a, b in _etapes(D)), pied),
        "contact": tete("../", "contact") + '<main><div class="page"><h1>%s</h1></div><div class="ct"><div>%s<div class="bs" style="margin-top:30px">%s</div></div><div>%s</div></div>%s</main>' % (
            esc(D["t"]["contact_titre"]), D["coord"], D["gestes"], D["carte"] or _img(D, 3), pied),
    }


# ---------- 2. journal : une une de presse, des filets, des colonnes ----------
def journal(D):
    css = """.w{max-width:1240px;margin:0 auto;padding:0 28px}.une{text-align:center;padding:26px 0 14px}.une a{font-size:{NOM};line-height:1;letter-spacing:-.03em;text-decoration:none;font-weight:600}
.barre{display:flex;justify-content:space-between;flex-wrap:wrap;gap:4px 24px;border-top:3px double var(--encre);border-bottom:1px solid var(--encre);padding:9px 0;font-size:17px}.barre nav{display:flex;gap:24px}.barre a{text-decoration:none}.barre a:hover,.barre a[aria-current]{text-decoration:underline;text-underline-offset:4px}
.cols{display:grid;grid-template-columns:1fr 2.3fr 1fr;padding:28px 0 40px}.cols>*{padding:0 26px;border-left:1px solid var(--encre)}.cols>*:first-child{border:0;padding-left:0}.cols>*:last-child{padding-right:0}
.cols h1{font-size:clamp(38px,5.2vw,74px);line-height:1;letter-spacing:-.025em;margin-bottom:18px}.cols h2{font-size:27px;font-weight:600;margin-bottom:8px}.cols figure{margin:0 0 20px;aspect-ratio:3/2}
.petit{border-top:1px solid var(--encre);padding-top:20px;margin-top:20px}.texte{columns:2;column-gap:36px;font-size:19px}.texte p:first-child:first-letter{font-size:3.5em;float:left;line-height:.8;padding:7px 9px 0 0;color:var(--accent);font-weight:600}
.cit{border-block:1px solid var(--encre);padding:44px 0;text-align:center;font-style:italic;font-size:clamp(28px,4vw,52px);line-height:1.15;letter-spacing:-.02em}
.bas{display:grid;grid-template-columns:2fr 1fr;gap:40px;padding:40px 0}.bas figure{margin:0;aspect-ratio:16/9}.enc{background:var(--bloc);padding:26px}.enc h2{font-size:27px;margin-bottom:14px}
.art{display:grid;grid-template-columns:1fr 1fr;gap:40px;padding:34px 0;border-bottom:1px solid var(--encre)}.art:nth-child(even) figure{order:2}.art figure{margin:0;aspect-ratio:4/3}.art h2{font-size:clamp(30px,3.6vw,50px);margin-bottom:14px}
.p1{font-size:clamp(40px,6vw,84px);letter-spacing:-.03em;padding:44px 0 26px;border-bottom:1px solid var(--encre)}.mention{border-top:3px double var(--encre)}
@media (max-width:820px){.cols,.bas,.art{grid-template-columns:1fr}.cols>*{border:0;padding:0 0 26px}.cols>*:nth-child(2){order:-1}.texte{columns:1}.art:nth-child(even) figure{order:0}}""".replace("{NOM}", _corps_nom(D, 92, 42, 150))
    o, e = _offres(D), _etapes(D)
    tete = lambda r, a: '<div class="w"><header><div class="une"><a href="%s">%s</a></div><div class="barre"><span>%s</span><nav>%s</nav><a href="%s">%s</a></div></header>' % (r or "./", esc(D["nom"]), esc(D["lieu"]), _nav(D, r, a), D["lien"], esc(D["joindre"]))
    p = lambda t, d: '<h2>%s</h2><p class="d">%s</p>' % (esc(t), esc(d))
    return css, {
        "": tete("", "") + '<main><section class="cols"><div>%s<div class="petit">%s</div></div><div><figure>%s</figure><h1>%s</h1><p>%s</p></div><div>%s<div class="petit"><h2>Nous trouver</h2><p class="d">%s</p><p><a href="contact/">Horaires et plan</a></p></div></div></section><p class="cit">%s</p><section class="bas"><div><h2 style="font-size:clamp(28px,3.4vw,46px);margin-bottom:20px">%s</h2><div class="texte"><p>%s</p><p>%s</p></div></div><aside class="enc"><h2>%s</h2><p>%s</p><a class="b" href="%s">%s</a></aside></section></main>' % (
            p(*o[0]), p(*o[1]), _img(D, 0, False, True), esc(D["t"]["accroche"]), esc(D["t"]["sous_titre"]), p(*o[2]), esc(D["adresse"]), esc(D["t"]["citation"]), esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"]), esc(D["t"]["esprit_2"]), esc(e[0][0]), esc(e[0][1]), D["lien"], esc(D["verbe"])),
        "offre": tete("../", "offre") + '<main><h1 class="p1">%s</h1>%s<section class="bas"><figure>%s</figure><div>%s</div></section></main>' % (
            esc(D["t"]["offre_titre"]), "".join('<article class="art"><figure>%s</figure><div><h2>%s</h2><p>%s</p></div></article>' % (_img(D, i + 1), esc(a), esc(b)) for i, (a, b) in enumerate(o)), _img(D, 4), "".join('<div class="petit">%s</div>' % p(a, b) for a, b in e)),
        "contact": tete("../", "contact") + '<main><h1 class="p1">%s</h1><section class="bas"><div>%s</div><aside class="enc">%s<div class="bs" style="margin-top:24px">%s</div></aside></section></main>' % (
            esc(D["t"]["contact_titre"]), D["carte"] or '<figure>%s</figure>' % _img(D, 3), D["coord"], D["gestes"]),
    }


# ---------- 3. vitrine : tout le commerce d'un coup d'œil, en tuiles ----------
def vitrine(D):
    css = """body{font-weight:400}.w{max-width:1440px;margin:0 auto;padding:14px}.g{display:grid;grid-template-columns:repeat(12,1fr);grid-auto-rows:minmax(110px,auto);gap:14px}
.k{border-radius:26px;overflow:hidden;background:var(--bloc);padding:26px;display:flex;flex-direction:column;justify-content:space-between;gap:18px;text-decoration:none;min-width:0}.k.i{padding:0}.k.a{background:var(--accent);color:var(--sur)}.k h2{font-size:26px;font-weight:500;letter-spacing:-.02em}.k p{font-size:17px}
.nom{grid-column:span 5;grid-row:span 3;justify-content:flex-end!important}.nom h1{font-size:{NOM};font-weight:500;letter-spacing:-.045em;overflow-wrap:anywhere}.nom p{font-size:20px}
.g1{grid-column:span 7;grid-row:span 5}.nv{grid-column:span 5;grid-row:span 2;flex-direction:row;flex-wrap:wrap;align-items:flex-end}.nv nav{display:flex;flex-direction:column;gap:6px;font-size:22px}.nv a{text-decoration:none}.nv a:hover,.nv a[aria-current]{text-decoration:underline;text-underline-offset:5px}
.s4{grid-column:span 4}.s3{grid-column:span 3}.s5{grid-column:span 5}.s6{grid-column:span 6}.s7{grid-column:span 7}.s8{grid-column:span 8}.s12{grid-column:1/-1}.h2{grid-row:span 2}.h3{grid-row:span 3}.h4{grid-row:span 4}
.num{font-size:clamp(24px,2.7vw,40px);font-weight:500;letter-spacing:-.03em;white-space:nowrap}.gros{font-size:clamp(28px,3.4vw,50px)!important;font-weight:400!important;letter-spacing:-.035em!important;line-height:1.1}.b{border-radius:25px}.k iframe{min-height:420px}.mention{padding-inline:16px}
@media (max-width:900px){.g>*{grid-column:1/-1!important;grid-row:auto!important}.k.i{height:62vw}.k h2{font-size:24px}}""".replace("{NOM}", _corps_nom(D, 38, 40, 104))
    o, e = _offres(D), _etapes(D)
    nom = lambda r, a, t, s: '<div class="k nom"><h1>%s</h1><p>%s</p></div>' % (esc(t), esc(s))
    menu = lambda r, a: '<header class="k a nv"><nav>%s</nav></header>' % _nav(D, r, a)
    tel = '<a class="k a s4 h2" href="%s"><h2>%s</h2><span class="num">%s</span></a>' % (D["lien"], esc(D["verbe"]), esc(D["joindre"]))
    ph = lambda i, c, g=False: '<div class="k i %s">%s</div>' % (c, _img(D, i, not g, g))
    tx = lambda c, t, d: '<div class="k %s"><h2>%s</h2><p class="d">%s</p></div>' % (c, esc(t), esc(d))
    return css, {
        "": '<div class="w"><main class="g">%s%s%s%s%s%s%s%s%s%s</main>' % (
            nom("", "", D["nom"], D["t"]["accroche"]), ph(0, "g1", True), menu("", ""), tx("s4 h2", *o[0]), ph(1, "s4 h4"), tx("s4 h2", *o[1]), tel, tx("s4 h2", *o[2]),
            '<div class="k s8 h3"><h2 class="gros">%s</h2><p class="d">%s</p></div>' % (esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"])), '<a class="k s4 h3" href="contact/"><h2>Venir</h2><p class="d">%s</p></a>' % esc(D["adresse"])),
        "offre": '<div class="w"><main class="g">%s%s%s%s%s%s</main>' % (
            nom("../", "offre", D["t"]["offre_titre"], D["nom"]), ph(2, "g1", True), menu("../", "offre"),
            "".join(('%s%s' if i % 2 == 0 else '%s%s') % ((tx("s5 h3", a, b), ph(i + 3, "s7 h3")) if i % 2 == 0 else (ph(i + 3, "s7 h3"), tx("s5 h3", a, b))) for i, (a, b) in enumerate(o)),
            "".join(tx("s4 h2", a, b) for a, b in e), '<a class="k a s12" href="%s"><span class="num">%s</span></a>' % (D["lien"], esc(D["joindre"]))),
        "contact": '<div class="w"><main class="g">%s%s%s%s%s</main>' % (
            nom("../", "contact", D["t"]["contact_titre"], D["nom"]), '<div class="k i g1">%s</div>' % (D["carte"] or _img(D, 3)), menu("../", "contact"), '<div class="k s8 h3">%s</div>' % D["coord"], '<div class="k s4 h3"><h2>%s</h2><div class="bs">%s</div></div>' % (esc(D["verbe"]), D["gestes"])),
    }


# ---------- 4. colonne : une colonne fixe qui tient le commerce, les images qui défilent à côté ----------
def colonne(D):
    css = """.s{display:grid;grid-template-columns:minmax(300px,34vw) 1fr}header{background:var(--bloc);color:var(--surbloc);position:sticky;top:0;height:100vh;height:100dvh;padding:40px 3vw;display:flex;flex-direction:column;justify-content:space-between;gap:24px}
header .n{font-size:{NOM};font-family:var(--titre);line-height:1.02;text-decoration:none;letter-spacing:-.01em;overflow-wrap:anywhere}header nav{display:flex;flex-direction:column;gap:4px;font-size:21px}header nav a{text-decoration:none;padding:5px 0;border-bottom:1px solid transparent;align-self:flex-start}header nav a:hover,header nav a[aria-current]{border-color:currentColor}header p{margin:0}header .tl{font-size:24px;text-decoration:none}
.pl{height:100vh;height:100dvh}.tx{padding:15vh 7vw}.tx h1,.tx h2{font-size:clamp(32px,3.9vw,62px);margin-bottom:28px}.tx p{font-size:20px;max-width:56ch}
.pr{display:grid;grid-template-columns:1fr 1fr}.pr figure{margin:0;height:74vh}.pr div{padding:7vw 5vw;align-self:center}.pr h2{font-size:32px;margin-bottom:12px}.pr:nth-of-type(even) figure{order:2}
.et{padding:0 7vw 15vh;display:grid;gap:26px}.et li{border-top:1px solid var(--trait);padding-top:22px;display:grid;grid-template-columns:1fr 1.6fr;gap:26px}.et h3{font-size:25px}.mention{padding-inline:7vw;border-top:1px solid var(--trait)}
@media (max-width:860px){.s,.pr,.et li{grid-template-columns:1fr}header{position:static;height:auto;padding:28px 24px}.pl{height:70vh}.pr figure{height:62vw}.pr:nth-of-type(even) figure{order:0}.tx{padding:64px 24px}.pr div{padding:30px 24px 48px}.et{padding:0 24px 64px}.mention{padding-inline:24px}}""".replace("{NOM}", _corps_nom(D, 27, 38, 78))
    o = _offres(D)
    tete = lambda r, a: '<div class="s"><header><a class="n" href="%s">%s</a><nav>%s</nav><div><p>%s</p><a class="tl" href="%s">%s</a></div></header><main>' % (r or "./", esc(D["nom"]), _nav(D, r, a), esc(D["adresse"]), D["lien"], esc(D["joindre"]))
    pr = lambda i, t, d: '<section class="pr"><figure>%s</figure><div><h2>%s</h2><p class="d">%s</p></div></section>' % (_img(D, i), esc(t), esc(d))
    return css, {
        "": tete("", "") + '<div class="pl">%s</div><section class="tx"><h1>%s</h1><p>%s</p></section>%s<section class="tx"><h2>%s</h2><p>%s</p><p class="d">%s</p></section><div class="pl">%s</div>' % (
            _img(D, 0, False, True), esc(D["t"]["accroche"]), esc(D["t"]["sous_titre"]), "".join(pr(i + 1, a, b) for i, (a, b) in enumerate(o[:2])), esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"]), esc(D["t"]["esprit_2"]), _img(D, 3, False)) + D["fin"] + "</main></div>",
        "offre": tete("../", "offre") + '<section class="tx"><h1>%s</h1></section>%s<section class="tx"><h2>%s</h2></section><ol class="et">%s</ol>' % (
            esc(D["t"]["offre_titre"]), "".join(pr(i + 2, a, b) for i, (a, b) in enumerate(o)), esc(D["t"]["exp_titre"]), "".join("<li><h3>%s</h3><p>%s</p></li>" % (esc(a), esc(b)) for a, b in _etapes(D))) + D["fin"] + "</main></div>",
        "contact": tete("../", "contact") + '<section class="tx"><h1>%s</h1>%s<div class="bs" style="margin-top:32px">%s</div></section><div class="pl">%s</div>' % (esc(D["t"]["contact_titre"]), D["coord"], D["gestes"], D["carte"] or _img(D, 1, False)) + D["fin"] + "</main></div>",
    }


# ---------- 5. comptoir : la boutique de quartier, formes rondes, étiquettes, pratique d'abord ----------
def comptoir(D):
    css = """.w{max-width:1200px;margin:0 auto;padding:0 26px}.haut{background:var(--accent);color:var(--sur);font-size:17px}.haut .w{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 24px;padding-block:10px}
header .w{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 30px;padding-block:20px}header .n{font-family:var(--titre);font-size:27px;text-decoration:none}nav{display:flex;gap:8px}nav a{text-decoration:none;padding:9px 16px;border-radius:30px;font-weight:500}nav a:hover,nav a[aria-current]{background:var(--trait)}
.ac{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;padding-block:34px 90px}.ac h1{font-size:{NOM};margin-bottom:20px;overflow-wrap:anywhere}.ac p{font-size:21px;max-width:34ch}.rond{aspect-ratio:1;border-radius:50% 50% 24px 50%;overflow:hidden}
.b{border-radius:26px}.bande{background:var(--bloc);color:var(--surbloc);border-radius:44px 44px 0 0;padding:76px 0 90px}.bande h2{font-size:clamp(32px,4.2vw,58px);margin-bottom:38px;max-width:16ch}
.tk{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}.tk li{background:var(--fond);color:var(--encre);border-radius:22px;padding:20px 22px 28px;position:relative}.tk li>div{height:210px;border-radius:14px;overflow:hidden;margin-bottom:20px}.tk h3{font-size:25px;margin-bottom:8px}
.mot{display:grid;grid-template-columns:3fr 4fr;gap:60px;align-items:center;padding-block:96px}.mot h2{font-size:clamp(30px,3.6vw,48px);margin-bottom:18px}.arche{aspect-ratio:4/5;border-radius:300px 300px 24px 24px;overflow:hidden}
.pas{counter-reset:p;display:grid;grid-template-columns:repeat(3,1fr);gap:30px;padding-bottom:90px}.pas h3{font-size:23px;margin-bottom:6px}.pas li{border-top:6px dotted var(--accent);padding-top:22px}
.ct{display:grid;grid-template-columns:1fr 1fr;gap:44px;padding:30px 0 90px}.ct>div:last-child{border-radius:28px;overflow:hidden;min-height:420px}.p1{font-size:clamp(38px,5.6vw,76px);padding-block:36px 40px;text-wrap:balance}.mention{max-width:1200px;margin:0 auto;padding-inline:26px}
@media (max-width:820px){.ac,.tk,.mot,.pas,.ct{grid-template-columns:1fr}.ac{gap:30px;padding-bottom:60px}nav a{padding:9px 11px}.bande{border-radius:30px 30px 0 0}}""".replace("{NOM}", _corps_nom(D, 42, 42, 98))
    tete = lambda r, a: '<div class="haut"><div class="w"><span>%s</span><a href="%s">%s</a></div></div><header><div class="w"><a class="n" href="%s">%s</a><nav>%s</nav></div></header>' % (esc(D["adresse"]), D["lien"], esc(D["joindre"]), r or "./", esc(D["nom"]), _nav(D, r, a))
    tk = lambda d: '<ul class="tk">%s</ul>' % "".join("<li><div>%s</div><h3>%s</h3><p>%s</p></li>" % (_img(D, i + d), esc(a), esc(b)) for i, (a, b) in enumerate(_offres(D)))
    pas = '<ol class="pas w">%s</ol>' % "".join("<li><h3>%s</h3><p class=\"d\">%s</p></li>" % (esc(a), esc(b)) for a, b in _etapes(D))
    return css, {
        "": tete("", "") + '<main><section class="ac w"><div><h1>%s</h1><p>%s</p><div class="bs" style="margin-top:28px"><a class="b" href="%s">%s</a><a class="b c" href="offre/">%s</a></div></div><div class="rond">%s</div></section><section class="bande"><div class="w"><h2>%s</h2>%s</div></section><section class="mot w"><div class="arche">%s</div><div><h2>%s</h2><p>%s</p><p class="d">%s</p></div></section></main>' % (
            esc(D["nom"]), esc(D["t"]["sous_titre"]), D["lien"], esc(D["verbe"]), esc(D["lab_offre"]), _img(D, 0, False, True), esc(D["t"]["offre_titre"]), tk(1), _img(D, 4), esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"]), esc(D["t"]["esprit_2"])),
        "offre": tete("../", "offre") + '<main><h1 class="p1 w">%s</h1><section class="bande" style="border-radius:44px;margin:0 14px 80px"><div class="w">%s</div></section>%s</main>' % (esc(D["t"]["offre_titre"]), tk(2), pas),
        "contact": tete("../", "contact") + '<main class="w"><h1 class="p1" style="padding-inline:0">%s</h1><div class="ct"><div>%s<div class="bs" style="margin-top:28px">%s</div></div><div>%s</div></div></main>' % (esc(D["t"]["contact_titre"]), D["coord"], D["gestes"], D["carte"] or _img(D, 3)),
    }


# ---------- 6. rideau : des images plein écran qui se recouvrent, peu de mots ----------
def rideau(D):
    css = """header{position:fixed;inset:0 0 auto;z-index:10;display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 28px;padding:20px 34px;color:#fff;background:linear-gradient(#000A,#0000)}header a{text-decoration:none}header nav{display:flex;gap:26px}header a:hover,header a[aria-current]{text-decoration:underline;text-underline-offset:6px}
.sc{position:sticky;top:0;height:100vh;height:100dvh;overflow:hidden;background:var(--fond)}.sc img{position:absolute;inset:0}.sc:after{content:"";position:absolute;inset:0;background:linear-gradient(#0000 45%,#000C)}.sc>div{position:absolute;z-index:1;left:34px;right:34px;bottom:6vh;color:#fff;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:14px 60px}.sc p{max-width:40ch;font-size:19px;margin:0}
.sc h1{font-size:{NOM};font-weight:300;letter-spacing:-.04em;line-height:.95;overflow-wrap:anywhere}.sc h2{font-size:clamp(38px,6.6vw,112px);font-weight:300;letter-spacing:-.035em;max-width:11ch}
.nt{position:relative;background:var(--fond);padding:20vh 34px;display:grid;grid-template-columns:repeat(12,1fr);gap:24px}.nt h2,.nt h1{grid-column:1/8;font-size:clamp(34px,5vw,82px);font-weight:300;letter-spacing:-.03em}.nt div{grid-column:8/-1;font-size:19px}.et{grid-column:1/-1!important;display:grid;grid-template-columns:repeat(3,1fr);gap:34px;padding-top:8vh}.et b{display:block;font-family:var(--titre);font-weight:400;font-size:28px;margin-bottom:10px}
.pc{height:90vh;position:relative}.mention{position:relative;background:var(--fond);padding-inline:34px;color:var(--doux)}.b{border-radius:0}
@media (max-width:820px){header{padding:16px 20px;font-size:16px}header nav{gap:16px}.sc>div{left:20px;right:20px}.nt{display:block;padding:90px 20px}.nt>*+*{margin-top:28px}.et{grid-template-columns:1fr}.mention{padding-inline:20px}}""".replace("{NOM}", _corps_nom(D, 78, 46, 210))
    o = _offres(D)
    tete = lambda r, a: '<header><a href="%s">%s</a><nav>%s</nav></header>' % (r or "./", esc(D["nom"]) if a else esc(D["lieu"]), _nav(D, r, a))
    sc = lambda i, t, p, h="h2", tot=False: '<section class="sc">%s<div><%s>%s</%s><p>%s</p></div></section>' % (_img(D, i, False, tot), h, esc(t), h, esc(p))
    return css, {
        "": tete("", "") + '<main>%s%s%s<section class="nt"><h2>%s</h2><div><p>%s</p><p class="d">%s</p><div class="bs" style="margin-top:30px"><a class="b" href="%s">%s</a></div></div></section></main>' % (
            sc(0, D["nom"], D["t"]["accroche"], "h1", True), sc(1, *o[0]), sc(2, *o[1]), esc(D["t"]["esprit_titre"]), esc(D["t"]["esprit_1"]), esc(D["t"]["esprit_2"]), D["lien"], esc(D["joindre"])),
        "offre": tete("../", "offre") + '<main>%s%s%s<section class="nt"><h2>%s</h2><div class="et">%s</div></section></main>' % (
            sc(3, D["t"]["offre_titre"], D["t"]["sous_titre"], "h1", True).replace("<h1>", '<h1 style="font-size:clamp(38px,6.6vw,112px)">'), sc(4, *o[2]), sc(1, *o[0]), esc(D["t"]["exp_titre"]), "".join("<div><b>%s</b><p class=\"d\">%s</p></div>" % (esc(a), esc(b)) for a, b in _etapes(D))),
        "contact": tete("../", "contact") + '<main><section class="nt"><h1>%s</h1><div>%s<div class="bs" style="margin-top:30px">%s</div></div></section><div class="pc">%s</div></main>' % (esc(D["t"]["contact_titre"]), D["coord"], D["gestes"], D["carte"] or _img(D, 2, False)),
    }


def fabriquer(D, structure, palette=0):
    """Les trois pages d'un site. D["photos"] doit contenir au moins une photo."""
    D = dict(D)
    D["fin"] = '<footer class="mention">%s</footer>' % D["mentions"]
    css, corps = globals()[structure](D)
    gf, titre, texte = POLICES[structure]
    fond, encre, doux, bloc, surbloc, accent, sur, trait = PALETTES[structure][palette % 3]
    vars_ = ":root{--titre:%s;--texte:%s;--fond:%s;--encre:%s;--doux:%s;--bloc:%s;--surbloc:%s;--accent:%s;--sur:%s;--trait:%s}" % (titre, texte, fond, encre, doux, bloc, surbloc, accent, sur, trait)
    pages = {}
    for cle, html in corps.items():
        t = D["nom"] if not cle else "%s, %s" % (D["lab_offre"] if cle == "offre" else "Contact", D["nom"])
        fin = "" if 'class="mention"' in html else D["fin"]
        # les architectures qui ouvrent un conteneur .w autour de l'en-tête le ferment ici
        ouvert = html.count("<div") + html.count("<main") - html.count("</div") - html.count("</main")
        pages[(cle + "/" if cle else "") + "index.html"] = (
            '<!doctype html>\n<html lang="fr"><head>%s<title>%s</title><link rel="stylesheet" href="https://fonts.googleapis.com/css2?%s&display=swap"><style>%s\n%s%s</style></head>\n'
            '<body data-structure="%s">%s%s%s\n<a class="orbe" href="mailto:contact@orbe33.com">Maquette proposée par ORBE</a></body></html>\n'
            % (D["tete"], esc(t), gf, vars_, BASE, css, structure, html, fin, "</div>" * max(0, ouvert)))
    return pages
