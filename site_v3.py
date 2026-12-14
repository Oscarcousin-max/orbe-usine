"""Usine v3 (08/12/2026) : de vrais sites de plusieurs pages, chacun dans un style très différent.

Lit data/commande-v3.json (liste "clients", remplie par Claude ou par Oscar à partir des fiches Google publiques :
nom, type, ville, adresse, téléphone, note, avis, vraies photos, vrais avis), fabrique docs/v3/<slug>/ avec
4 à 5 pages, ajoute les fiches dans docs/usine.json (onglet Clients du QG), puis efface la commande.

Règles (skill maquette-commerce) : vraies photos et vrais avis uniquement, rien d'inventé (horaires, prix, carte :
marqués « à compléter »), mobile d'abord, appeler / itinéraire visibles tout de suite, FAQ et JSON-LD pour Google
et les IA, et surtout : deux clients voisins n'ont jamais le même style.
"""
import hashlib, html, json, re, sys, unicodedata, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).parent
DOCS = ICI / "docs"
COMMANDE = ICI / "data" / "commande-v3.json"
BASE_SITE = "https://oscarcousin-max.github.io/orbe-usine/"
PHOTO = "https://lh3.googleusercontent.com/gps-cs-s/"

e = lambda s: html.escape(str(s or ""), quote=True)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48] or "site"


def img(pid, w=1600, h=1067):
    return pid if pid.startswith("http") else "%s%s=w%d-h%d-k-no" % (PHOTO, pid, w, h)


# ---------------------------------------------------------------------------------------------------------------
# Métiers : libellés, pages et textes qui ne disent que des choses vraies.
METIERS = {
    "restaurant": dict(label="Restaurant", ld="Restaurant", cta="Réserver une table", pages=[("carte", "La carte"), ("galerie", "En images"), ("avis", "Avis"), ("reserver", "Réserver")],
                       offre_titre="La carte", offre_intro="Une cuisine que nos clients décrivent mieux que nous : lisez leurs avis.", resa="table"),
    "brunch": dict(label="Brunch & café", ld="Restaurant", cta="Réserver", pages=[("carte", "La carte"), ("galerie", "En images"), ("avis", "Avis"), ("reserver", "Réserver")],
                   offre_titre="Le brunch", offre_intro="Le détail du brunch et des boissons s'affiche ici.", resa="table"),
    "bar-vins": dict(label="Bar à vins", ld="BarOrPub", cta="Réserver", pages=[("carte", "Vins & assiettes"), ("galerie", "En images"), ("avis", "Avis"), ("reserver", "Réserver")],
                     offre_titre="Vins & assiettes", offre_intro="La sélection de vins et d'assiettes du moment s'affiche ici.", resa="table"),
    "ferme-auberge": dict(label="Ferme-auberge", ld="Restaurant", cta="Réserver", pages=[("carte", "Menus de la ferme"), ("galerie", "La ferme"), ("avis", "Avis"), ("reserver", "Réserver")],
                          offre_titre="Menus de la ferme", offre_intro="Des produits locaux, cuisinés sur place. Les menus du moment s'affichent ici.", resa="table"),
    "hotel-restaurant": dict(label="Hôtel-restaurant", ld="Hotel", cta="Réserver", pages=[("chambres", "Chambres"), ("carte", "Restaurant"), ("avis", "Avis"), ("reserver", "Réserver")],
                             offre_titre="Le restaurant", offre_intro="Le menu du jour et la carte s'affichent ici.", resa="sejour"),
    "gite": dict(label="Gîte de charme", ld="LodgingBusiness", cta="Réserver en direct", pages=[("chambres", "Le gîte"), ("galerie", "Galerie"), ("avis", "Avis"), ("reserver", "Réserver")],
                 offre_titre="Le gîte", offre_intro="", resa="sejour"),
    "chambres": dict(label="Chambres d'hôtes", ld="BedAndBreakfast", cta="Réserver en direct", pages=[("chambres", "Les chambres"), ("galerie", "Galerie"), ("avis", "Avis"), ("reserver", "Réserver")],
                     offre_titre="Les chambres", offre_intro="", resa="sejour"),
    "epicerie": dict(label="Épicerie fine & cave", ld="Store", cta="Nous rendre visite", pages=[("produits", "Produits"), ("galerie", "La boutique"), ("avis", "Avis"), ("contact", "Venir")],
                     offre_titre="Nos produits", offre_intro="Spécialités régionales et belles bouteilles : la sélection du moment s'affiche ici.", resa=None),
    # 13/12/2026 : boutique en ligne (catalogue, panier qui marche, retrait en boutique ou livraison).
    "boutique": dict(label="Boutique & idées cadeaux", ld="Store", cta="Voir la boutique", pages=[("boutique", "Boutique en ligne"), ("panier", "Panier"), ("avis", "Avis"), ("contact", "Retrait & livraison")],
                     offre_titre="La boutique en ligne", offre_intro="Commandez en ligne, retirez en boutique ou faites-vous livrer.", resa=None),
    "garage": dict(label="Garage automobile", ld="AutoRepair", cta="Prendre rendez-vous", pages=[("prestations", "Prestations"), ("avis", "Avis"), ("reserver", "Rendez-vous")],
                   offre_titre="Prestations", offre_intro="Entretien, réparation, diagnostic : appelez pour un devis.", resa="rdv"),
}

# ---------------------------------------------------------------------------------------------------------------
# Six directions artistiques. Chacune change TOUT : polices, couleurs, en-tête, accueil, sections, pied de page.
STYLES = {
 "editorial": dict(fonts="family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Libre+Franklin:wght@400;500;600",
     t="'Cormorant Garamond',Georgia,serif", b="'Libre Franklin',system-ui,sans-serif",
     pal=[("#F6F1E9", "#221E1A", "#8B5E34", "#E9E0D2"), ("#F4F2EE", "#1C2321", "#5B7F6E", "#E4E8E3"), ("#F7F3EF", "#2A1F22", "#9A3B3B", "#EDE2DD")]),
 "nuit": dict(fonts="family=Playfair+Display:ital,wght@0,500;0,700;1,500&family=Inter:wght@400;500;600",
     t="'Playfair Display',Georgia,serif", b="'Inter',system-ui,sans-serif",
     pal=[("#121212", "#F3EEE7", "#D98E5F", "#1E1C1A"), ("#0F1514", "#EEF2EE", "#8FBFA6", "#1A2220"), ("#16110F", "#F5ECE6", "#C9705A", "#231B18")]),
 "marche": dict(fonts="family=Oswald:wght@500;600&family=Source+Sans+3:wght@400;600",
     t="'Oswald',Impact,sans-serif", b="'Source Sans 3',system-ui,sans-serif",
     pal=[("#FFFDF8", "#1B1B1B", "#1F4D3A", "#F2EBDD"), ("#FFFCF7", "#1A1A1A", "#7A1F2B", "#F3E6E2"), ("#FDFBF6", "#161616", "#1E3A5F", "#E6ECF3")]),
 "carnet": dict(fonts="family=DM+Serif+Display:ital@0;1&family=Karla:wght@400;600",
     t="'DM Serif Display',Georgia,serif", b="'Karla',system-ui,sans-serif",
     pal=[("#EFE6D8", "#2B2520", "#B5542F", "#F8F2E8"), ("#E9EDE4", "#22291F", "#5D7A3A", "#F5F7F1"), ("#EDE5E1", "#2A2224", "#8A4B62", "#F8F3F1")]),
 "mosaique": dict(fonts="family=Manrope:wght@400;600;800",
     t="'Manrope',system-ui,sans-serif", b="'Manrope',system-ui,sans-serif",
     pal=[("#FFFFFF", "#111418", "#E0533D", "#F3F4F6"), ("#FFFFFF", "#0F172A", "#2563EB", "#EEF2F7"), ("#FFFFFF", "#141414", "#0F8A6B", "#EEF5F2")]),
 "riviera": dict(fonts="family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,400&family=Work+Sans:wght@400;500",
     t="'Fraunces',Georgia,serif", b="'Work Sans',system-ui,sans-serif",
     pal=[("#F3F6F7", "#17303A", "#D2694A", "#E2ECEF"), ("#F7F4EC", "#2E2A1F", "#3D7EA6", "#ECE6D6"), ("#F5F2F0", "#29263A", "#B0846A", "#E7E2EE")]),
}
ORDRE_STYLES = ["nuit", "editorial", "mosaique", "carnet", "marche", "riviera"]

# ---------------------------------------------------------------------------------------------------------------
CSS_BASE = """*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}
body{background:var(--bg);color:var(--ink);font:16px/1.65 %(b)s;-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%%}a{color:inherit}h1,h2,h3{font-family:%(t)s;line-height:1.08;font-weight:600}
.w{max-width:1180px;margin:auto;padding:0 22px}.sec{padding:clamp(56px,9vw,110px) 0}
.k{font-size:12px;letter-spacing:.16em;text-transform:uppercase;opacity:.7}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;text-decoration:none;font-weight:600;font-size:15px;border:1px solid currentColor;transition:.2s}
.btn.p{background:var(--acc);border-color:var(--acc);color:#fff}.btn:hover{transform:translateY(-1px)}
.acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:26px}
.sticky{position:fixed;left:12px;right:12px;bottom:12px;z-index:30;display:none}.sticky a{width:100%%;justify-content:center}
@media(max-width:760px){.sticky{display:flex}footer{padding-bottom:90px!important}}
.ph{display:flex;align-items:center;justify-content:center;background:var(--soft);color:var(--ink);opacity:.6;font-size:13px;min-height:180px;border:1px dashed currentColor}
.todo{border:1px dashed var(--acc);padding:22px;font-size:15px}.todo b{color:var(--acc)}
.q{font-family:%(t)s;font-size:clamp(22px,3vw,32px);line-height:1.3}.q+cite{display:block;margin-top:12px;font-style:normal;font-size:14px;opacity:.7}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%%,240px),1fr))}
.gal{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(min(100%%,260px),1fr))}.gal img{width:100%%;aspect-ratio:4/3;object-fit:cover}
details{border-bottom:1px solid color-mix(in srgb,var(--ink) 15%%,transparent);padding:18px 0}summary{cursor:pointer;font-weight:600}details p{margin-top:8px;opacity:.85}
form.resa{display:grid;gap:12px;max-width:560px}form.resa label{display:grid;gap:4px;font-size:14px}
form.resa input,form.resa select,form.resa textarea{font:inherit;font-size:16px;padding:12px;border:1px solid color-mix(in srgb,var(--ink) 25%%,transparent);background:var(--bg);color:var(--ink);min-height:48px}
.row2{display:grid;gap:12px;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}form.resa input,form.resa select{width:100%%;min-width:0}@media(max-width:520px){.row2{grid-template-columns:1fr}header.h .tel{display:none!important}}.ok{display:none;padding:16px;background:var(--soft)}
.map{width:100%%;height:320px;border:0;filter:grayscale(.35)}
.info{display:grid;gap:28px;grid-template-columns:repeat(auto-fit,minmax(min(100%%,280px),1fr))}.info dt{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--acc);margin-top:16px}
.navm{display:none!important}@media(max-width:860px){.navl{display:none!important}.navm{display:inline-flex!important}.navl.open{display:flex!important;position:fixed;inset:0;z-index:40;flex-direction:column;justify-content:center;align-items:center;gap:22px;background:var(--bg);color:var(--ink);font-size:24px}}
.close{display:none}.navl.open .close{display:block;position:absolute;top:18px;right:22px;font-size:15px;background:none;border:0;color:inherit}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

CSS_STYLE = {
 "editorial": """
header.h{border-bottom:1px solid color-mix(in srgb,var(--ink) 14%,transparent);background:var(--bg)}
header.h .w{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding-top:18px;padding-bottom:18px}
.logo{font-family:var(--t);font-size:26px;text-decoration:none;text-align:center;grid-column:2}
.navl{display:flex;gap:26px;justify-content:center;grid-column:1/-1;grid-row:2;padding-top:12px;font-size:13px;letter-spacing:.12em;text-transform:uppercase}.navl a{text-decoration:none}
.tel{grid-column:3;grid-row:1;justify-self:end;font-size:14px;text-decoration:none}.navm{grid-column:1;grid-row:1;background:none;border:0;font:inherit;color:inherit}
.hero{padding:clamp(40px,7vw,90px) 0 0}.hero h1{font-size:clamp(46px,9vw,112px);font-weight:500;letter-spacing:-.01em;max-width:11ch}
.hero .lead{display:grid;gap:30px;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);align-items:end}
.hero .lead p{font-size:18px;max-width:40ch}.hero figure{margin-top:46px}.hero figure img{width:100%;aspect-ratio:21/9;object-fit:cover}
.hero figcaption{font-size:13px;opacity:.65;margin-top:8px}
@media(max-width:760px){.hero .lead{grid-template-columns:1fr}.hero figure img{aspect-ratio:4/3}header.h .w{grid-template-columns:auto 1fr auto}.logo{grid-column:2}}
.duo{display:grid;gap:clamp(28px,6vw,80px);grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}.duo img{width:100%;aspect-ratio:4/5;object-fit:cover}
@media(max-width:760px){.duo{grid-template-columns:1fr}}
.tease a{display:block;text-decoration:none;border-top:1px solid var(--ink);padding:22px 0}.tease h3{font-size:34px;font-weight:500}.tease p{opacity:.7}
.band{background:var(--soft)}footer{padding:48px 0;border-top:1px solid color-mix(in srgb,var(--ink) 14%,transparent);font-size:13px}
""",
 "nuit": """
header.h{position:absolute;inset:0 0 auto;z-index:20;color:#fff}header.h .w{display:flex;justify-content:space-between;align-items:center;padding-top:22px;padding-bottom:22px}
.page header.h{position:relative;background:var(--soft);color:var(--ink)}
.logo{font-family:var(--t);font-size:22px;text-decoration:none;font-style:italic}.navl{display:flex;gap:28px;font-size:14px}.navl a{text-decoration:none;opacity:.85}
.tel{font-size:14px;text-decoration:none;border:1px solid currentColor;padding:8px 14px}.navm{background:none;border:1px solid currentColor;color:inherit;padding:8px 12px;font:inherit}
.hero{position:relative;min-height:100svh;display:flex;align-items:flex-end;color:#fff;overflow:hidden}
.hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.04);animation:z 14s ease-out forwards}@keyframes z{to{transform:scale(1)}}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.25),rgba(0,0,0,.15) 40%,rgba(0,0,0,.82))}
.hero .w{position:relative;z-index:2;padding-bottom:clamp(40px,8vw,90px);width:100%}.hero h1{font-size:clamp(44px,8vw,104px);font-weight:500;max-width:12ch}
.hero p{max-width:44ch;font-size:18px;opacity:.9;margin-top:14px}.hero .btn{color:#fff}
.duo{display:grid;gap:clamp(28px,6vw,90px);grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);align-items:center}.duo img{width:100%;aspect-ratio:3/4;object-fit:cover}
@media(max-width:760px){.duo{grid-template-columns:1fr}}
.tease{display:grid;gap:2px;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}.tease a{position:relative;display:block;aspect-ratio:3/4;overflow:hidden;color:#fff;text-decoration:none}
.tease img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .6s}.tease a:hover img{transform:scale(1.05)}
.tease span{position:absolute;left:20px;bottom:20px;font-family:var(--t);font-size:30px;z-index:2}.tease a:after{content:"";position:absolute;inset:0;background:linear-gradient(transparent 50%,rgba(0,0,0,.7))}
.band{background:var(--soft)}footer{padding:56px 0;background:var(--soft);font-size:13px;opacity:.85}
""",
 "marche": """
header.h{background:var(--acc);color:#fff}header.h .w{display:flex;justify-content:space-between;align-items:center;padding-top:14px;padding-bottom:14px}
.logo{font-family:var(--t);font-size:24px;text-transform:uppercase;letter-spacing:.04em;text-decoration:none}.navl{display:flex;gap:22px;font-weight:600;font-size:15px;text-transform:uppercase}.navl a{text-decoration:none}
.tel{font-weight:600;text-decoration:none;background:#fff;color:var(--acc);padding:8px 14px}.navm{background:#fff;color:var(--acc);border:0;padding:8px 12px;font:inherit;font-weight:600}
.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);min-height:86svh}
.hero .txt{background:var(--acc);color:#fff;display:flex;flex-direction:column;justify-content:center;padding:clamp(28px,6vw,80px)}
.hero h1{font-size:clamp(40px,5.6vw,84px);text-transform:uppercase;line-height:.98;letter-spacing:.01em;overflow-wrap:break-word}.hero p{font-size:19px;margin-top:18px;max-width:34ch}
.hero .btn{color:#fff}.hero .btn.p{background:#fff;color:var(--acc);border-color:#fff}.hero .pic img{width:100%;height:100%;object-fit:cover}
@media(max-width:760px){.hero{grid-template-columns:1fr}.hero .pic{order:-1}.hero .pic img{aspect-ratio:4/3;height:auto}}
.strip{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}.strip img{flex:0 0 min(78vw,380px);aspect-ratio:1;object-fit:cover;scroll-snap-align:start}
.duo{display:grid;gap:40px;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}@media(max-width:760px){.duo{grid-template-columns:1fr}}
h2{text-transform:uppercase;font-size:clamp(34px,5vw,56px)}
.tease{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}.tease a{display:block;background:var(--soft);padding:26px;text-decoration:none;border-left:6px solid var(--acc)}
.tease span{font-family:var(--t);font-size:26px;text-transform:uppercase}.band{background:var(--soft)}footer{padding:48px 0;background:var(--ink);color:var(--bg);font-size:13px}
""",
 "carnet": """
header.h .w{display:flex;justify-content:space-between;align-items:center;padding-top:20px;padding-bottom:20px}
.logo{font-family:var(--t);font-size:26px;text-decoration:none}.navl{display:flex;gap:24px;font-size:15px}.navl a{text-decoration:none;border-bottom:1px solid transparent}.navl a:hover{border-color:currentColor}
.tel{text-decoration:none;font-weight:600}.navm{background:none;border:0;font:inherit;color:inherit;text-decoration:underline}
.hero .w{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:center;padding-top:30px;padding-bottom:60px}
.hero h1{font-size:clamp(44px,7vw,92px);font-weight:400}.hero h1 em{color:var(--acc)}.hero p{font-size:18px;margin-top:16px;max-width:38ch}
.pile{position:relative;aspect-ratio:1;max-width:520px;width:100%;justify-self:center}.pile img{position:absolute;width:62%;aspect-ratio:4/5;object-fit:cover;background:#fff;padding:10px 10px 34px;box-shadow:0 12px 30px rgba(0,0,0,.18)}
.pile img:nth-child(1){left:2%;top:8%;transform:rotate(-6deg)}.pile img:nth-child(2){right:2%;top:0;transform:rotate(5deg)}.pile img:nth-child(3){left:20%;bottom:0;transform:rotate(-1deg)}
@media(max-width:760px){.hero .w{grid-template-columns:1fr}}
.duo{display:grid;gap:50px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}.duo img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:50% 50% 6px 6px}
@media(max-width:760px){.duo{grid-template-columns:1fr}}
.tease{display:grid;gap:22px;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}.tease a{text-decoration:none;text-align:center}.tease img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:999px;margin-bottom:12px}
.tease span{font-family:var(--t);font-size:26px}.band{background:var(--soft)}footer{padding:48px 0;font-size:13px;text-align:center}
""",
 "mosaique": """
header.h{position:sticky;top:12px;z-index:20}header.h .w{display:flex;justify-content:space-between;align-items:center;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border:1px solid color-mix(in srgb,var(--ink) 10%,transparent);border-radius:999px;padding:10px 12px 10px 22px;max-width:1100px}
.logo{font-weight:800;font-size:18px;text-decoration:none;letter-spacing:-.02em}.navl{display:flex;gap:20px;font-size:14px;font-weight:600}.navl a{text-decoration:none}
.tel{background:var(--ink);color:var(--bg);border-radius:999px;padding:10px 16px;text-decoration:none;font-size:14px;font-weight:600}.navm{background:var(--soft);border:0;border-radius:999px;padding:10px 14px;font:inherit;font-weight:600}
.btn{border-radius:999px}
.hero{padding:34px 0 0}.mos{display:grid;gap:10px;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:minmax(150px,22vw)}
.mos img{width:100%;height:100%;object-fit:cover;border-radius:22px}.mos .c{grid-column:span 2;grid-row:span 2;background:var(--soft);border-radius:22px;padding:clamp(22px,4vw,48px);display:flex;flex-direction:column;justify-content:flex-end}
.mos .c h1{font-size:clamp(40px,6vw,84px);font-weight:800;letter-spacing:-.035em;line-height:.98}.mos .c p{margin-top:14px;font-size:17px;max-width:40ch}
.mos img:nth-of-type(1){grid-column:span 2}.mos img:nth-of-type(3){display:block}
@media(max-width:760px){.mos{grid-template-columns:1fr 1fr;grid-template-rows:auto;grid-auto-rows:150px}.mos .c{grid-column:1/-1;grid-row:1}}
h2{font-weight:800;letter-spacing:-.03em;font-size:clamp(32px,4.5vw,52px)}
.duo{display:grid;gap:40px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}.duo img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:22px}@media(max-width:760px){.duo{grid-template-columns:1fr}}
.tease{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}.tease a{background:var(--soft);border-radius:22px;padding:24px;text-decoration:none;min-height:170px;display:flex;flex-direction:column;justify-content:space-between}
.tease span{font-weight:800;font-size:24px}.tease a:after{content:"→";font-size:22px}.gal img{border-radius:18px}.band{background:var(--soft);border-radius:28px;margin:0 12px}
footer{padding:48px 0;font-size:13px}
""",
 "riviera": """
header.h .w{display:flex;justify-content:space-between;align-items:center;padding-top:20px;padding-bottom:20px}
.logo{font-family:var(--t);font-size:24px;text-decoration:none}.navl{display:flex;gap:24px;font-size:15px}.navl a{text-decoration:none}
.tel{text-decoration:none;font-size:14px;background:var(--acc);color:#fff;padding:9px 16px;border-radius:999px}.navm{background:none;border:1px solid currentColor;border-radius:999px;padding:8px 14px;font:inherit}
.btn{border-radius:999px}
.hero .w{text-align:center;padding-top:20px;padding-bottom:30px}.hero h1{font-size:clamp(44px,8vw,100px);font-weight:500;margin:12px auto 0;max-width:13ch}.hero h1 i{color:var(--acc)}
.hero p{max-width:46ch;margin:16px auto 0;font-size:18px}.hero .acts{justify-content:center}
.arch{max-width:980px;margin:34px auto 0;padding:0 22px}.arch img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:999px 999px 18px 18px}
@media(max-width:760px){.arch img{aspect-ratio:4/5}}
.duo{display:grid;gap:50px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:center}.duo img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:999px 999px 14px 14px}@media(max-width:760px){.duo{grid-template-columns:1fr}}
.tease{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}.tease a{display:block;text-decoration:none}.tease img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:999px 999px 14px 14px;margin-bottom:12px}
.tease span{font-family:var(--t);font-size:26px}.gal img{border-radius:14px}.band{background:var(--soft)}footer{padding:48px 0;background:var(--ink);color:var(--bg);font-size:13px}
""",
}


# ---------------------------------------------------------------------------------------------------------------
def faits(c):
    m = METIERS.get(c.get("type"), METIERS["restaurant"])
    tel = str(c.get("telephone") or "").strip()
    chiffres = re.sub(r"\D", "", tel)
    tel_href = "tel:+33" + chiffres[1:] if len(chiffres) == 10 else "tel:" + chiffres
    q = c.get("adresse") or "%s %s" % (c["nom"], c.get("ville", ""))
    return m, tel, tel_href, "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q), q


def entete(c, st, pages, actuelle, tel, tel_href):
    liens = '<a href="index.html">Accueil</a>' + "".join('<a href="%s.html"%s>%s</a>' % (p, ' aria-current="page"' if p == actuelle else "", e(l)) for p, l in pages)
    nav = '<nav class="navl" id="nav"><button class="close" type="button" onclick="this.parentNode.classList.remove(\'open\')">Fermer</button>%s</nav>' % liens
    menu = '<button class="navm" type="button" onclick="document.getElementById(\'nav\').classList.add(\'open\')">Menu</button>'
    tel_a = '<a class="tel" href="%s">%s</a>' % (tel_href, e(tel))
    logo = '<a class="logo" href="index.html">%s</a>' % e(c["nom"])
    if st == "editorial":
        inner = menu + logo + tel_a + nav
    else:
        inner = logo + nav + '<div style="display:flex;gap:8px;align-items:center">' + tel_a + menu + "</div>"
    return '<header class="h"><div class="w">%s</div></header>' % inner


def note_txt(c):
    return ("Noté %s/5 par %s clients sur Google" % (c["note"], "{:,}".format(int(c["avis"])).replace(",", " "))) if int(c.get("avis") or 0) >= 5 else ""


def hero(c, st, m, photos, tel_href, maps):
    nom, ville = e(c["nom"]), e(c.get("ville"))
    nt = note_txt(c)
    soustitre = "%s à %s.%s" % (m["label"], c.get("ville", ""), (" " + nt + ".") if nt else "")
    cles = [p for p, _ in m["pages"]]
    cible = "boutique.html" if "boutique" in cles else ("reserver.html" if "reserver" in cles else "contact.html")
    acts = '<div class="acts"><a class="btn p" href="%s">%s</a><a class="btn" href="%s">Appeler</a><a class="btn" href="%s" target="_blank" rel="noopener">Itinéraire</a></div>' % (cible, e(m["cta"]), tel_href, e(maps))
    p0 = '<img src="%s" alt="%s, %s" fetchpriority="high">' % (img(photos[0]), nom, ville) if photos else '<div class="ph">Votre photo ici</div>'
    if st == "editorial":
        return ('<section class="hero"><div class="w"><p class="k">%s · %s</p><div class="lead"><h1>%s</h1><div><p>%s</p>%s</div></div>'
                '<figure>%s<figcaption>%s, %s</figcaption></figure></div></section>') % (e(m["label"]), ville, nom, e(soustitre), acts, p0, nom, ville)
    if st == "nuit":
        return '<section class="hero">%s<div class="w"><p class="k">%s · %s</p><h1>%s</h1><p>%s</p>%s</div></section>' % (p0, e(m["label"]), ville, nom, e(soustitre), acts)
    if st == "marche":
        return '<section class="hero"><div class="txt"><p class="k">%s · %s</p><h1>%s</h1><p>%s</p>%s</div><div class="pic">%s</div></section>' % (e(m["label"]), ville, nom, e(soustitre), acts, p0)
    if st == "carnet":
        pile = "".join('<img src="%s" alt="%s">' % (img(p, 900, 1100), nom) for p in (photos[:3] or []))
        mots = c["nom"].split()
        titre = e(" ".join(mots[:-1])) + (" <em>%s</em>" % e(mots[-1]) if len(mots) > 1 else e(mots[0]))
        return '<section class="hero"><div class="w"><div><p class="k">%s · %s</p><h1>%s</h1><p>%s</p>%s</div><div class="pile">%s</div></div></section>' % (e(m["label"]), ville, titre, e(soustitre), acts, pile or p0)
    if st == "mosaique":
        ims = "".join('<img src="%s" alt="%s">' % (img(p, 1000, 800), nom) for p in photos[:3])
        return '<section class="hero"><div class="w"><div class="mos"><div class="c"><p class="k">%s · %s</p><h1>%s</h1><p>%s</p>%s</div>%s</div></div></section>' % (e(m["label"]), ville, nom, e(soustitre), acts, ims)
    mots = c["nom"].split()
    titre = e(" ".join(mots[:-1])) + (" <i>%s</i>" % e(mots[-1]) if len(mots) > 1 else e(mots[0]))
    return '<section class="hero"><div class="w"><p class="k">%s · %s</p><h1>%s</h1><p>%s</p>%s</div><div class="arch">%s</div></section>' % (e(m["label"]), ville, titre, e(soustitre), acts, p0)


def bloc_avis(c, grand=False):
    av = c.get("avis_clients") or []
    if not av:
        return '<div class="todo"><b>Vos avis Google ici.</b> Ils s\'affichent automatiquement dès la mise en ligne%s.</div>' % (
            (" (%s/5 sur %s avis aujourd'hui)" % (c["note"], c["avis"])) if c.get("avis") else "")
    items = av if grand else av[:1]
    return "".join('<blockquote style="margin-bottom:34px"><p class="q">« %s »</p><cite>%s, avis Google</cite></blockquote>' % (e(t), e(a)) for a, t in items)


def accueil(c, st, m, photos, pages):
    nom, ville = e(c["nom"]), e(c.get("ville"))
    ph = photos[1:] or photos
    duo_img = '<img src="%s" alt="%s" loading="lazy">' % (img(ph[0], 1000, 1250), nom) if ph else '<div class="ph">Votre photo ici</div>'
    nt = note_txt(c)
    intro = ("%s est une adresse de %s. %s." % (c["nom"], c.get("ville", ""), nt)) if nt else ("%s vous accueille à %s." % (c["nom"], c.get("ville", "")))
    s_duo = '<section class="sec"><div class="w duo">%s<div><p class="k">Bienvenue</p><h2 style="font-size:clamp(32px,4.5vw,52px);margin:10px 0 18px">%s</h2><p style="font-size:18px">%s</p><div style="margin-top:30px">%s</div></div></div></section>' % (
        duo_img, nom, e(intro), bloc_avis(c))
    tuiles = []
    for i, (p, l) in enumerate(pages):
        if p == "reserver" or p == "contact":
            continue
        im = ('<img src="%s" alt="%s" loading="lazy">' % (img(photos[(i + 2) % len(photos)], 800, 1000), e(l))) if photos else ""
        tuiles.append('<a href="%s.html">%s<span>%s</span>%s</a>' % (p, im if st in ("nuit", "carnet", "riviera") else "", e(l),
                      ("<p>%s</p>" % ("Découvrir" if st != "mosaique" else "")) if st in ("editorial",) else ""))
    s_tease = '<section class="sec band"><div class="w"><h2 style="margin-bottom:28px">À découvrir</h2><div class="tease">%s</div></div></section>' % "".join(tuiles)
    if st == "marche" and photos:
        s_tease += '<section class="sec"><div class="w"><div class="strip">%s</div></div></section>' % "".join('<img src="%s" alt="%s" loading="lazy">' % (img(p, 800, 800), nom) for p in photos)
    return s_duo + s_tease


def page_offre(c, m, photos, cle):
    nom = e(c["nom"])
    if cle == "chambres":
        cartes = "".join('<figure><img src="%s" alt="%s" loading="lazy" style="width:100%%;aspect-ratio:4/3;object-fit:cover"><figcaption style="margin-top:10px"><b>%s</b><br><span style="opacity:.7">Capacité, équipements et tarif : à compléter</span></figcaption></figure>' % (
            img(p, 1000, 750), nom, "Hébergement %d" % (i + 1) if c.get("type") != "gite" else ("Le gîte" if i == 0 else "Espace %d" % (i + 1))) for i, p in enumerate(photos[:4]))
        intro = "Réservez en direct auprès de nous : même séjour, sans passer par une plateforme."
        return '<section class="sec"><div class="w"><p class="k">%s</p><h1 style="font-size:clamp(40px,6vw,72px);margin:10px 0 18px">%s</h1><p style="max-width:52ch;font-size:18px;margin-bottom:34px">%s</p><div class="grid">%s</div></div></section>' % (
            e(m["label"]), e(dict(m["pages"]).get("chambres", "Les chambres")), e(intro), cartes)
    if cle == "prestations":
        serv = ["Entretien et révision", "Réparation mécanique", "Diagnostic électronique", "Freins, pneus, vidange"]
        cartes = "".join('<div style="background:var(--soft);padding:24px"><h3 style="font-size:24px">%s</h3><p style="opacity:.7;margin-top:6px">Devis sur demande</p></div>' % e(s) for s in serv)
        return '<section class="sec"><div class="w"><h1 style="font-size:clamp(40px,6vw,72px);margin-bottom:24px">Prestations</h1><div class="grid">%s</div><p style="margin-top:22px;opacity:.7">Liste à valider avec le garage.</p></div></section>' % cartes
    titre = m["offre_titre"]
    ims = "".join('<img src="%s" alt="%s" loading="lazy">' % (img(p, 900, 675), nom) for p in photos[:3])
    return ('<section class="sec"><div class="w"><h1 style="font-size:clamp(40px,6vw,72px);margin-bottom:14px">%s</h1><p style="max-width:52ch;font-size:18px;margin-bottom:30px">%s</p>'
            '<div class="todo" style="margin-bottom:34px"><b>Votre carte ici.</b> Entrées, plats, desserts, formules du midi et prix : vous nous l\'envoyez en photo, elle est en ligne le jour même et vous la changez quand vous voulez.</div>'
            '<div class="gal">%s</div></div></section>') % (e(titre), e(m["offre_intro"]), ims)


# 14/12/2026 : finitions communes aux six styles (apparition douce au défilement, boutons qui réagissent au clic,
# titres mieux composés). Tout reste visible sans JavaScript et rien ne bouge si le visiteur réduit les animations.
CSS_PLUS = """
h1,h2,h3,.q{text-wrap:balance}p,figcaption{text-wrap:pretty}
.btn{transition:transform .16s cubic-bezier(.23,1,.32,1),opacity .16s}.btn:active{transform:scale(.97)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:2px solid var(--acc);outline-offset:3px}
.gal img{transition:filter .25s ease}@media(hover:hover){.gal img:hover{filter:brightness(1.07)}}
.av{opacity:0;transform:translateY(18px);transition:opacity .6s ease,transform .6s cubic-bezier(.23,1,.32,1)}.av.vu{opacity:1;transform:none}
"""

JS_APPARITION = """<script>
(function(){if(!window.IntersectionObserver||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var o=new IntersectionObserver(function(l){l.forEach(function(x){if(x.isIntersecting){x.target.classList.add('vu');o.unobserve(x.target)}})},{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('main .sec').forEach(function(s){if(s.getBoundingClientRect().top>innerHeight){s.classList.add('av');o.observe(s)}})})();
</script>"""

CSS_SHOP = """
.filtres{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 26px}.filtres button{font:inherit;font-size:14px;padding:9px 16px;border:1px solid currentColor;background:none;color:inherit;border-radius:999px;cursor:pointer}
.filtres button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.prods{display:grid;gap:26px 18px;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr))}.prod img{width:100%;aspect-ratio:4/5;object-fit:cover;background:var(--soft)}
.prod h3{font-size:19px;margin:12px 0 2px}.prod .px{opacity:.7;font-size:14px}.prod button{margin-top:10px;width:100%;justify-content:center;cursor:pointer;font:inherit;font-weight:600}
.bandeau{background:var(--ink);color:var(--bg);text-align:center;font-size:14px;padding:9px 16px}
.fab{position:fixed;right:16px;bottom:84px;z-index:40;background:var(--acc);color:#fff;text-decoration:none;border-radius:999px;padding:13px 18px;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.2)}
.ligne{display:grid;grid-template-columns:72px 1fr auto;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 14%,transparent)}.ligne img{width:72px;height:72px;object-fit:cover}
.ligne button{font:inherit;border:1px solid currentColor;background:none;color:inherit;width:32px;height:32px;cursor:pointer}
.choix{display:grid;gap:10px;margin:22px 0}.choix label{display:flex;gap:10px;align-items:flex-start;padding:14px;border:1px solid color-mix(in srgb,var(--ink) 20%,transparent);cursor:pointer}
"""

JS_PANIER = """<script>
(function(){var K='panier-'+location.pathname.split('/').slice(-2,-1)[0];
function lire(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(e){return window.__p||[]}}
function ecrire(p){window.__p=p;try{localStorage.setItem(K,JSON.stringify(p))}catch(e){}maj()}
function maj(){var n=lire().reduce(function(a,x){return a+x.q},0);document.querySelectorAll('.nb').forEach(function(el){el.textContent=n})}
window.ajouter=function(b){var d=b.dataset,p=lire(),x=p.find(function(y){return y.id===d.id});if(x)x.q++;else p.push({id:d.id,nom:d.nom,prix:parseFloat(d.prix)||0,img:d.img,q:1});ecrire(p);b.textContent='Ajouté ✓';setTimeout(function(){b.textContent='Ajouter au panier'},1200)};
window.filtrer=function(b){document.querySelectorAll('.filtres button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});document.querySelectorAll('.prod').forEach(function(el){el.style.display=(b.dataset.cat==='*'||el.dataset.cat===b.dataset.cat)?'':'none'})};
window.qte=function(id,d){var p=lire();p.forEach(function(x){if(x.id===id)x.q+=d});ecrire(p.filter(function(x){return x.q>0}));dessiner()};
function eur(v){return v.toFixed(2).replace('.',',')+' €'}
window.dessiner=function(){var z=document.getElementById('lignes');if(!z)return;var p=lire(),t=0,sans=false;
if(!p.length){z.innerHTML='<p style="padding:20px 0">Votre panier est vide. <a href="boutique.html">Voir la boutique</a></p>';document.getElementById('tot').textContent='—';return}
z.innerHTML=p.map(function(x){if(x.prix)t+=x.prix*x.q;else sans=true;return '<div class="ligne"><img src="'+x.img+'" alt=""><div><b>'+x.nom+'</b><br><span style="opacity:.7">'+(x.prix?eur(x.prix):'Prix à compléter')+'</span></div><div><button data-id="'+x.id+'" onclick="qte(this.dataset.id,-1)">−</button> '+x.q+' <button data-id="'+x.id+'" onclick="qte(this.dataset.id,1)">+</button></div></div>'}).join('');
document.getElementById('tot').textContent=sans?(t?eur(t)+' + articles à compléter':'à compléter'):eur(t)};
window.payer=function(f){f.style.display='none';f.nextElementSibling.style.display='block';ecrire([]);return false};
maj();dessiner()})();
</script>"""


def page_boutique(c, photos):
    prods = list(c.get("produits") or [])
    if not prods:
        prods = [{"nom": "Article %d" % (i + 1)} for i in range(min(len(photos), 8) or 6)]
    cats = []
    for x in prods:
        if x.get("categorie") and x["categorie"] not in cats:
            cats.append(x["categorie"])
    filt = ('<div class="filtres"><button aria-pressed="true" data-cat="*" onclick="filtrer(this)">Tout</button>%s</div>' % "".join(
        '<button aria-pressed="false" data-cat="%s" onclick="filtrer(this)">%s</button>' % (e(k), e(k)) for k in cats)) if cats else ""
    cartes = []
    for i, x in enumerate(prods):
        ph = img(photos[i % len(photos)], 800, 1000) if photos else ""
        prix = x.get("prix")
        cartes.append('<article class="prod" data-cat="%s">%s<h3>%s</h3><p class="px">%s</p><button class="btn p" data-id="p%d" data-nom="%s" data-prix="%s" data-img="%s" onclick="ajouter(this)">Ajouter au panier</button></article>' % (
            e(x.get("categorie", "")), ('<img src="%s" alt="%s" loading="lazy">' % (ph, e(x["nom"]))) if ph else '<div class="ph" style="aspect-ratio:4/5">Photo</div>',
            e(x["nom"]), e(("%s €" % prix) if prix else "Prix à compléter"), i, e(x["nom"]), e(prix or ""), e(ph)))
    return ('<section class="sec"><div class="w"><p class="k">Commande en ligne · %s</p><h1 style="font-size:clamp(40px,6vw,72px);margin:10px 0 14px">La boutique en ligne</h1>'
            '<p style="max-width:56ch;font-size:18px;margin-bottom:22px">Choisissez en ligne, payez en sécurité, puis retirez votre commande en boutique ou recevez-la chez vous.</p>'
            '<div class="todo" style="margin-bottom:28px"><b>Vos produits ici.</b> Noms, prix et photos : vous nous les envoyez, ils sont en ligne le jour même et vous les modifiez quand vous voulez.</div>'
            '%s<div class="prods">%s</div></div></section><a class="fab" href="panier.html">Panier (<span class="nb">0</span>)</a>') % (e(c.get("ville")), filt, "".join(cartes))


def page_panier(c):
    return ('<section class="sec"><div class="w info"><div><h1 style="font-size:clamp(38px,5.5vw,64px);margin-bottom:18px">Votre panier</h1><div id="lignes"></div>'
            '<p style="margin-top:16px;font-size:18px">Total : <b id="tot">—</b></p></div><div>'
            '<form onsubmit="return payer(this)"><div class="choix"><label><input type="radio" name="mode" checked> <span><b>Retrait en boutique</b><br><span style="opacity:.7">Gratuit · %s</span></span></label>'
            '<label><input type="radio" name="mode"> <span><b>Livraison à domicile</b><br><span style="opacity:.7">Tarif à compléter</span></span></label></div>'
            '<div class="row2"><label>Nom<input required autocomplete="name"></label><label>Téléphone<input type="tel" required autocomplete="tel"></label></div>'
            '<button class="btn p" type="submit" style="margin-top:14px;width:100%%;justify-content:center">Payer par carte / Apple Pay</button></form>'
            '<p class="ok">Merci ! (démonstration : sur le vrai site, le paiement est encaissé en sécurité et la commande arrive directement chez %s.)</p></div></div></section>') % (
        e(c.get("adresse") or c.get("ville")), e(c["nom"]))


def page_galerie(c, photos):
    ims = "".join('<img src="%s" alt="%s" loading="lazy">' % (img(p, 1200, 900), e(c["nom"])) for p in photos)
    return '<section class="sec"><div class="w"><h1 style="font-size:clamp(40px,6vw,72px);margin-bottom:26px">En images</h1><div class="gal">%s</div><p style="margin-top:16px;font-size:13px;opacity:.6">Photos de la fiche Google publique.</p></div></section>' % ims


def page_avis(c):
    nt = note_txt(c)
    tete = '<p class="q" style="font-size:clamp(46px,8vw,96px)">%s<span style="font-size:.4em">/5</span></p><p>%s</p>' % (e(c.get("note") or "—"), e(nt)) if c.get("avis") else ""
    return '<section class="sec"><div class="w"><h1 style="font-size:clamp(40px,6vw,72px);margin-bottom:20px">Ils en parlent</h1>%s<div style="margin-top:40px">%s</div></div></section>' % (tete, bloc_avis(c, True))


def page_reserver(c, m, tel, tel_href, maps, q):
    if m["resa"] == "sejour":
        champs = '<div class="row2"><label>Arrivée<input type="date" required></label><label>Départ<input type="date" required></label></div><label>Voyageurs<select><option>1</option><option selected>2</option><option>3</option><option>4</option><option>5 et plus</option></select></label>'
        titre, pitch = "Réserver en direct", "Réservez directement auprès de nous : nous vous répondons rapidement, sans frais de plateforme."
    elif m["resa"] == "rdv":
        champs = '<div class="row2"><label>Date souhaitée<input type="date" required></label><label>Véhicule<input placeholder="Marque, modèle"></label></div><label>Besoin<textarea rows="3" placeholder="Révision, bruit, voyant…"></textarea></label>'
        titre, pitch = "Prendre rendez-vous", "Décrivez votre besoin, nous vous rappelons pour fixer le rendez-vous."
    else:
        champs = '<div class="row2"><label>Date<input type="date" required></label><label>Heure<select><option>12:00</option><option>12:30</option><option>13:00</option><option>19:30</option><option>20:00</option><option>20:30</option></select></label></div><label>Couverts<select><option>2</option><option>3</option><option>4</option><option>5</option><option>6 et plus</option></select></label>'
        titre, pitch = "Réserver une table", "Votre demande arrive directement par SMS et par e-mail."
    form = ('<form class="resa" onsubmit="event.preventDefault();this.style.display=\'none\';this.nextElementSibling.style.display=\'block\'">%s'
            '<div class="row2"><label>Nom<input required autocomplete="name"></label><label>Téléphone<input type="tel" required autocomplete="tel"></label></div>'
            '<button class="btn p" type="submit">Envoyer la demande</button></form><p class="ok">Merci ! (démonstration : sur le vrai site, la demande arrive directement chez %s.)</p>') % (champs, e(c["nom"]))
    return ('<section class="sec"><div class="w info"><div><h1 style="font-size:clamp(38px,5.5vw,64px);margin-bottom:14px">%s</h1><p style="margin-bottom:26px;font-size:17px">%s</p>%s</div>'
            '<div><dl><dt>Téléphone</dt><dd><a href="%s">%s</a></dd><dt>Adresse</dt><dd>%s</dd><dt>Horaires</dt><dd>À compléter (comme sur la fiche Google)</dd></dl>'
            '<iframe class="map" loading="lazy" title="Carte" style="margin-top:20px" src="https://maps.google.com/maps?q=%s&output=embed"></iframe></div></div></section>') % (
        e(titre), e(pitch), form, tel_href, e(tel), e(c.get("adresse") or c.get("ville")), urllib.parse.quote(q))


def faq(c, m, tel):
    v, n, lab = c.get("ville", ""), c["nom"], m["label"].lower()
    q = [("Où se trouve %s ?" % n, "%s se trouve %s." % (n, ("au " + c["adresse"]) if c.get("adresse") else "à " + v)),
         (("Comment commander chez %s ?" % n, "En ligne sur la page Boutique (retrait en boutique ou livraison), ou par téléphone au %s." % tel) if m.get("ld") == "Store" and "boutique" in dict(m["pages"]) else
          ("Comment réserver chez %s ?" % n, "Par téléphone au %s, ou avec le formulaire de la page Réserver." % tel)),
         ("%s est-il bien noté ?" % n, ("Oui : %s/5 sur %s avis Google." % (c["note"], c["avis"])) if c.get("avis") else "Les avis Google s'affichent sur la page Avis."),
         ("Quels sont les horaires de %s ?" % n, "Horaires à compléter (identiques à la fiche Google)."),
         ("Un bon %s à %s ?" % (lab, v), "%s, %s à %s, joignable au %s." % (n, lab, v, tel))]
    return q


def page(c, st, pal, m, cle, corps, titre_page, desc, pages, tel, tel_href, maps, q):
    S = STYLES[st]
    bg, ink, acc, soft = pal
    ld = {"@context": "https://schema.org", "@type": m["ld"], "name": c["nom"], "telephone": tel, "address": c.get("adresse") or c.get("ville"),
          "image": [img(p) for p in (c.get("photos") or [])[:3]], "url": BASE_SITE + "v3/" + slug(c["nom"]) + "/"}
    if int(c.get("avis") or 0) >= 5:
        ld["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": str(c["note"]).replace(",", "."), "reviewCount": int(c["avis"])}
    fq = faq(c, m, tel)
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in fq]}
    faq_html = "" if cle != "index" else '<section class="sec"><div class="w"><h2 style="margin-bottom:18px">Questions fréquentes</h2>%s</div></section>' % "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (e(a), e(b)) for a, b in fq)
    infos = "" if cle in ("reserver", "contact") else (
        '<section class="sec band"><div class="w info"><div><h2 style="margin-bottom:6px">Nous trouver</h2><dl><dt>Adresse</dt><dd>%s</dd><dt>Téléphone</dt><dd><a href="%s">%s</a></dd><dt>Horaires</dt><dd>À compléter</dd></dl></div>'
        '<iframe class="map" loading="lazy" title="Carte" src="https://maps.google.com/maps?q=%s&output=embed"></iframe></div></section>') % (e(c.get("adresse") or c.get("ville")), tel_href, e(tel), urllib.parse.quote(q))
    pied = '<footer><div class="w" style="display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap"><span>© %s · %s</span><span>Mentions légales à compléter · Maquette préparée par ORBE (orbe33.com) avec les photos et avis publics de la fiche Google</span></div></footer>' % (e(c["nom"]), e(c.get("ville")))
    sticky = '<div class="sticky"><a class="btn p" href="%s">Appeler %s</a></div>' % (tel_href, e(tel))
    css = (":root{--bg:%s;--ink:%s;--acc:%s;--soft:%s;--t:%s}" % (bg, ink, acc, soft, S["t"])) + CSS_BASE % {"t": S["t"], "b": S["b"]} + CSS_STYLE[st] + CSS_PLUS
    shop = m.get("ld") == "Store" and any(k == "boutique" for k, _ in pages)
    if shop:
        css += CSS_SHOP
        corps = '<div class="bandeau">Commandez en ligne · retrait gratuit en boutique ou livraison</div>' + corps + JS_PANIER
    if c.get("_illus"):
        pied = pied.replace("avec les photos et avis publics de la fiche Google", "photos d'illustration (Unsplash / Pexels) en attendant les vôtres")
    return ('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s"><meta name="robots" content="noindex">'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet">'
            '<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script><style>%s</style></head>'
            '<body class="%s">%s<main>%s%s%s</main>%s%s%s</body></html>') % (
        e(titre_page), e(desc), S["fonts"], json.dumps(ld, ensure_ascii=False), json.dumps(ld_faq, ensure_ascii=False), css,
        "accueil" if cle == "index" else "page", entete(c, st, pages, cle, tel, tel_href), corps, infos, faq_html, pied, sticky, JS_APPARITION)


def fabriquer(c, rang):
    m, tel, tel_href, maps, q = faits(c)
    st = c.get("style") if c.get("style") in STYLES else ORDRE_STYLES[rang % len(ORDRE_STYLES)]
    pal = STYLES[st]["pal"][(rang // len(ORDRE_STYLES) + int(hashlib.sha1(c["nom"].encode()).hexdigest(), 16)) % 3]
    photos = list(c.get("photos") or [])
    if not photos and c.get("photos_requetes"):
        try:
            import photos as banque
            photos = [p["src"] for p in banque.photos_pour(c.get("type", ""), c["nom"], n=8, recherches=c["photos_requetes"])]
            c["_illus"] = bool(photos)
        except Exception as err:
            print("  photos d'illustration indisponibles :", err)
    pages = list(m["pages"])
    s = slug(c["nom"])
    d = DOCS / "v3" / s
    d.mkdir(parents=True, exist_ok=True)
    titre = "%s — %s à %s" % (c["nom"], m["label"], c.get("ville", ""))
    desc = "%s, %s à %s. %s Téléphone : %s." % (c["nom"], m["label"].lower(), c.get("ville", ""), (note_txt(c) + ".") if note_txt(c) else "", tel)
    rendu = {"index": hero(c, st, m, photos, tel_href, maps) + accueil(c, st, m, photos, pages)}
    for cle, lab in pages:
        if cle in ("carte", "chambres", "prestations", "produits"):
            rendu[cle] = page_offre(c, m, photos[1:] + photos[:1], cle)
        elif cle == "boutique":
            rendu[cle] = page_boutique(c, photos)
        elif cle == "panier":
            rendu[cle] = page_panier(c)
        elif cle == "galerie":
            rendu[cle] = page_galerie(c, photos)
        elif cle == "avis":
            rendu[cle] = page_avis(c)
        elif cle in ("reserver", "contact"):
            rendu[cle] = page_reserver(c, m, tel, tel_href, maps, q)
    for cle, corps in rendu.items():
        tp = titre if cle == "index" else "%s — %s" % (dict(pages).get(cle, cle), c["nom"])
        (d / ("%s.html" % cle)).write_text(page(c, st, pal, m, cle, corps, tp, desc, pages, tel, tel_href, maps, q), "utf-8")
    return s, st, len(rendu)


def main():
    if not COMMANDE.exists():
        print("Pas de commande v3.")
        return
    cmd = json.loads(COMMANDE.read_text("utf-8"))
    clients = [c for c in cmd.get("clients", []) if c.get("nom")]
    liste_f = DOCS / "usine.json"
    liste = json.loads(liste_f.read_text("utf-8")) if liste_f.exists() else {"items": []}
    maintenant = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    nouveaux = []
    for i, c in enumerate(clients):
        s, st, n = fabriquer(c, i)
        url = BASE_SITE + "v3/" + s + "/"
        m = METIERS.get(c.get("type"), METIERS["restaurant"])
        print("prêt : %s — style %s, %d pages — %s" % (c["nom"], st, n, url))
        nouveaux.append({"id": "v3-" + maintenant[:10].replace("-", "") + "-" + s, "source": "commande-v3", "nom": c["nom"], "type": m["label"],
                         "quartier": c.get("ville", ""), "adresse": c.get("adresse", ""), "canal": "Téléphone", "contact": c.get("telephone", ""),
                         "telephone": c.get("telephone", ""), "verif": "fiche Google vérifiée : " + c.get("web", ""),
                         "preuve": "%s/5 sur %s avis Google · %s" % (c.get("note"), c.get("avis"), c.get("web", "")),
                         "preuve_url": "https://www.google.com/search?q=" + urllib.parse.quote(c["nom"] + " " + c.get("ville", "")),
                         "objet": "", "message": "", "site_url": url, "par": "usine v3 · style %s · %d pages" % (st, n), "cree_le": maintenant})
    ids = {x["id"] for x in nouveaux}
    # Un site refait (même lien) garde sa fiche dans le QG : pas de doublon dans la liste d'appels.
    connus = {x.get("site_url") for x in liste.get("items", [])}
    ajouts = [x for x in nouveaux if x["site_url"] not in connus]
    liste["items"] = (ajouts + [x for x in liste.get("items", []) if x.get("id") not in ids])[:450]
    liste_f.write_text(json.dumps(liste, ensure_ascii=False, indent=1), "utf-8")
    (DOCS / "v3" / "index.json").write_text(json.dumps([{"nom": x["nom"], "url": x["site_url"], "par": x["par"]} for x in nouveaux], ensure_ascii=False, indent=1), "utf-8")
    COMMANDE.unlink()
    print("%d sites v3" % len(nouveaux))


if __name__ == "__main__":
    main()
