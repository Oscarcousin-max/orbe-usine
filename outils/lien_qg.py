"""Relie l'usine au QG, sans aucune IA payante.

  python outils/lien_qg.py commandes 6    → les meilleurs contacts du QG sans maquette deviennent la commande de l'usine
  python outils/lien_qg.py livrer         → contrôle chaque maquette, puis la range dans le QG (prête, ou à refaire et pourquoi)
  python outils/lien_qg.py contacts 40    → cherche si les nouvelles entreprises ont un site et un numéro public

À lancer dans GitHub Actions (« id-token: write »). Les journaux sont publics : on n'y écrit que des nombres.
"""
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent)]
from liste_privee import jeton

ADRESSE = "https://lzdtmdpyizcmgbvckexy.supabase.co/functions/v1/nouvelles-entreprises"
DOCS, DATA = ICI.parent / "docs", ICI.parent / "data"
SUIVI = Path("/tmp/commandes_qg.json")
BASE_SITE = "https://oscarcousin-max.github.io/orbe-usine/"

# Métier du QG → métier exact de rendu.SECTEURS (les autres passent par usine.secteur_de).
SECTEURS = {
    "parfumerie et beauté": "librairies, boutiques cadeaux, créateurs", "fleuriste et animalerie": "fleuristes créateurs",
    "jeux et jouets": "librairies, boutiques cadeaux, créateurs", "sport": "boutiques de mode et maroquinerie",
    "salle de sport": "studios de yoga, pilates et coachs sportifs", "auto-école": "services à domicile sur devis",
    "boutique spécialisée": "librairies, boutiques cadeaux, créateurs", "boutique": "librairies, boutiques cadeaux, créateurs",
    "commerce de bouche": "pâtissiers, chocolatiers, épiceries fines", "friperie et occasion": "boutiques de mode et maroquinerie",
    "photographe": "traiteurs et photographes", "réparation": "réparateurs de téléphone et informatique",
    "spa et bien-être": "spas, massages et bien-être", "céramiste": "artisans d'art",
}

# Photos : des gestes et des produits, jamais des devantures (on y lit l'enseigne d'un autre commerce).
PHOTOS = [
    (r"fleur", ["flower bouquet", "florist arranging flowers", "fresh flowers", "peonies bouquet", "wedding flowers"]),
    (r"jeu|jouet", ["board game table", "playing cards hands", "miniature figurines", "wooden toys", "dice game"]),
    (r"parfum|beaute|institut|esthe", ["perfume bottle", "skincare products", "facial treatment", "cosmetics flat lay", "soap bars"]),
    (r"ongle", ["manicure hands", "nail polish", "nail salon hands", "nail art"]),
    (r"surf|sport", ["surfboard beach", "surfer wave", "surf wax board", "ocean waves"]),
    (r"mode|friperie|couture|maroquin", ["clothes rack", "folded sweaters", "leather bag", "fabric texture", "fashion details"]),
    (r"bijou", ["gold ring", "necklace detail", "jewelry hands", "earrings"]),
    (r"cavis|vin", ["wine bottles", "wine tasting glass", "red wine pouring", "wine cork"]),
    (r"boulang", ["bakery bread", "croissants", "sourdough", "baker hands dough"]),
    (r"boucher", ["raw steak board", "butcher hands", "charcuterie board"]),
    (r"cordonn", ["shoemaker hands", "leather shoes repair", "shoe polish brush", "leather craft tools"]),
    (r"toilett", ["dog grooming", "groomed dog", "dog bath grooming salon"]),
    (r"auto ecole", ["driving steering wheel", "car road trip", "car keys hand", "city driving"]),
    (r"primeur", ["fresh vegetables", "fruits market", "tomatoes crate"]),
    (r"epicerie|bouche", ["olive oil bottle", "cheese board", "spices jars", "jam jars"]),
    (r"pressing", ["ironing shirt", "clean shirts hangers", "folded laundry"]),
]


def joli(s):
    """« 5 RUE EDMOND FAULAT » → « 5 rue Edmond Faulat », « Ambares-Et-Lagrave » → « Ambares-et-Lagrave »."""
    petits = {"rue", "avenue", "cours", "place", "allee", "allée", "boulevard", "route", "chemin", "quai", "impasse", "de", "du", "des", "la", "le", "les", "et", "sur", "en", "l", "d"}
    s = str(s or "")
    if s.isupper():
        s = s.lower()
    mots = re.split(r"([\s\-'’]+)", s)
    out = [m.lower() if i and m.lower() in petits else m[:1].upper() + m[1:] for i, m in enumerate(mots)]
    return "".join(out).strip()


def metier_clair(p):
    """Le métier Sirene regroupe plusieurs commerces (« fleuriste et animalerie ») : on garde celui que dit le nom."""
    n = simple(p["nom"])
    if "fleuriste" in simple(p["secteur"]):
        return "animalerie" if re.search(r"anim|chien|chat|aqua", n) else "fleuriste, bouquets et plantes"
    if "surf" in n:
        return "boutique de surf"
    return p["secteur"]


def simple(s):
    s = unicodedata.normalize("NFD", html.unescape(str(s or "")).lower().replace("œ", "oe"))
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).strip()


def appeler(quoi, corps=None, n=None):
    url = ADRESSE + "?quoi=" + quoi + ("&n=%d" % n if n else "")
    data = json.dumps(corps, ensure_ascii=False).encode() if corps is not None else None
    for essai in range(4):
        try:
            req = urllib.request.Request(url, data=data, method="PUT" if data else "GET",
                                         headers={"Authorization": "Bearer " + jeton(), "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code < 500 or essai == 3:
                sys.exit("QG : refus %s" % e.code)
        except (urllib.error.URLError, OSError) as e:
            if essai == 3:
                sys.exit("QG injoignable : %s" % e)
        time.sleep(5 * (essai + 1))


def secteur(p):
    import usine
    return SECTEURS.get(str(p["secteur"]).lower()) or usine.secteur_de({"secteur": p["secteur"], "nom": p["nom"]})


def dernieres():
    """La maquette commandée la plus récente de chaque commerce (les plus récentes sont en tête de la liste)."""
    d = {}
    for x in json.loads((DOCS / "usine.json").read_text("utf-8")).get("items", []):
        if x.get("source") == "commande":
            d.setdefault(simple(x.get("nom")), x.get("site_url", ""))
    return d


def page_de(url):
    return DOCS / url.replace(BASE_SITE, "").strip("/") / "index.html" if url else None


def ratee(p):
    page = page_de(dernieres().get(simple(p["nom"]), ""))
    return bool(page and page.exists() and controler(page, dict(p, secteur=secteur(p) or "", telephone=p.get("telephone") or "")))


def commandes(n, refaire=False):
    fichier = DATA / "commande.json"
    if fichier.exists():
        print("Une commande attend déjà : le QG passe son tour.")
        return
    voulus = appeler("refaire" if refaire else "maquettes", n=n)
    if not refaire and len(voulus) < n:  # la place restante sert à réparer : dernière maquette refusée au contrôle
        voulus += [p for p in appeler("refaire", n=60) if ratee(p)][:n - len(voulus)]
    if not voulus:
        print("Tous les bons contacts du QG ont déjà leur maquette.")
        return
    clients, suivi = [], []
    for p in voulus:
        s = secteur(p)
        if not s:
            continue
        cherche = simple(p["secteur"] + " " + p["nom"])
        clients.append({"nom": p["nom"], "ville": joli(p.get("ville")), "adresse": joli(p.get("adresse")), "photos": next((l for m, l in PHOTOS if re.search(m, cherche)), None), "telephone": p.get("telephone") or "",
                        "secteur": s, "specialites": metier_clair(p), "maquettes": 1, "note": "Contact du QG"})
        suivi.append({"id": p["id"], "nom": p["nom"], "telephone": p.get("telephone") or "", "secteur": s})
    fichier.write_text(json.dumps({"nombre": 0, "clients": clients}, ensure_ascii=False), "utf-8")
    SUIVI.write_text(json.dumps(suivi, ensure_ascii=False), "utf-8")
    print("Commandes du QG : %d maquettes" % len(clients))


def controler(page, p):
    """Les défauts qui rendent une maquette invendable. Liste vide = prête à présenter."""
    t = page.read_text("utf-8", "ignore")
    for autre in ("offre", "contact"):  # sites de trois pages (structures.py) : on contrôle tout
        if (page.parent / autre / "index.html").exists():
            t += (page.parent / autre / "index.html").read_text("utf-8", "ignore")
    visible = simple(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S | re.I)))
    d = []
    if simple(p["nom"]) not in visible:
        d.append("nom absent")
    if "batiment" not in p["secteur"] and re.search(r"plomberie|artisan du batiment|chauffage|electricite et de renovation", visible):
        d.append("textes de plombier")
    chiffres = re.sub(r"\D", "", p["telephone"])
    if chiffres and chiffres not in re.sub(r"\D", "", t):
        d.append("téléphone absent")
    if len(re.findall(r"<img\b", t, re.I)) + len(re.findall(r"background(?:-image)?:\s*url", t, re.I)) < 2:
        d.append("presque pas de photos")
    if re.search(r"lorem ipsum|undefined|\{\{|\bNone\b", re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S | re.I)):
        d.append("texte cassé")
    if "fleur" in p["secteur"] and re.search(r"\banima|compagnons", visible):
        d.append("parle d'animaux chez un fleuriste")
    if re.search(r"producteurs locaux|fait maison|labellis|depuis (19|20)\d\d|\d+ ans d experience", visible):
        d.append("fait inventé")
    return d


def livrer():
    if not SUIVI.exists():
        print("Pas de commande du QG à livrer.")
        return
    par_nom = dernieres()
    envoi, rejets = [], {}
    for p in json.loads(SUIVI.read_text("utf-8")):
        url = par_nom.get(simple(p["nom"]), "")
        page = page_de(url)
        if not page or not page.exists():
            continue
        d = controler(page, p)
        if d:  # pas livrée : le contact reste sans maquette et l'usine réessaie au passage suivant
            rejets[", ".join(d)] = rejets.get(", ".join(d), 0) + 1
            continue
        envoi.append({"id": p["id"], "url": url, "note": "Prête"})
    if envoi:
        appeler("maquettes", envoi)
    print("Maquettes livrées au QG : %d prêtes, %d refusées %s" % (len(envoi), sum(rejets.values()), rejets or ""))


def contacts(n):
    import verif
    voulus, envoi, compte = appeler("chercher", n=n), [], {}
    debut = time.time()
    for e in voulus:
        if time.time() - debut > 40 * 60:
            break
        try:
            r = verif.verifier({"nom": e["nom"], "ville": (e.get("commune") or "").title(), "adresse": "%s %s" % (e.get("adresse") or "", e.get("cp") or "")})
        except Exception:
            continue
        if r["statut"] == "inconnu":
            continue  # les moteurs n'ont pas répondu : on réessaiera demain
        if r["statut"] == "a_un_site":
            l = {"statut": "ecarte", "site": r["site"], "constat": "A déjà un site"}
        elif r["statut"] == "ferme":
            l = {"statut": "ecarte", "constat": "Fermé"}
        elif r["telephone"]:
            l = {"statut": "a_verifier", "telephone": r["telephone"], "constat": "Aucun site trouvé. Numéro vu dans les résultats de recherche, à confirmer."}
        else:
            l = {"statut": "introuvable", "constat": "Aucun site ni numéro trouvé"}
        compte[l["statut"]] = compte.get(l["statut"], 0) + 1
        envoi.append(dict(l, siret=e["siret"]))
        time.sleep(4)
    if envoi:
        appeler("trouve", envoi)
    print("Cherchées : %d · %s" % (len(envoi), ", ".join("%s %d" % c for c in compte.items()) or "aucun résultat"))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"commandes": lambda: commandes(int(a[1]), "refaire" in a), "livrer": livrer, "contacts": lambda: contacts(int(a[1]))}[a[0]]()
