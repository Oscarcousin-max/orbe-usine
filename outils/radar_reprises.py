"""Radar des reprises : chaque jour, les commerces de Nouvelle-Aquitaine qui viennent de changer de propriétaire.

Source : BODACC, le bulletin officiel (API gratuite de la DILA, Licence Ouverte), famille « ventes et cessions ».
Pourquoi : un repreneur a déjà une boutique, des clients et souvent un numéro public, et il refait tout à son image.
Chaque acheteur est ensuite vérifié dans l'annuaire officiel (recherche-entreprises.api.gouv.fr) :
- entreprise fermée ou en « diffusion partielle » : retirée, la loi interdit de s'en servir pour prospecter ;
- l'adresse d'un entrepreneur individuel n'est pas gardée ;
- on ne garde que nos métiers (liste METIERS), jamais bâtiment, coiffure ou restaurants.
Ce dépôt est public, ses journaux aussi : on n'affiche que des nombres, jamais un nom.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lien_qg import appeler
from nouvelles_entreprises import DEPTS, envoyer, metier

BODACC = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records"
ANNUAIRE = "https://recherche-entreprises.api.gouv.fr/search"
JOURS = int(os.environ.get("JOURS", "10"))
compte_annonces, vendeurs = Counter(), set()


def lire(url):
    for essai in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ORBE radar (contact@orbe33.com)", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or essai == 4:
                raise
        except (urllib.error.URLError, OSError):
            if essai == 4:
                raise
        time.sleep(3 * (essai + 1))


def annonces():
    depuis = (date.today() - timedelta(days=JOURS)).isoformat()
    ou = "familleavis='vente' and dateparution>=date'%s' and numerodepartement in (%s)" % (depuis, ",".join("'%s'" % d for d in DEPTS))
    total, decalage = None, 0
    while total is None or decalage < min(total, 5000):
        r = lire(BODACC + "?" + urllib.parse.urlencode({"where": ou, "limit": 100, "offset": decalage, "order_by": "dateparution desc"}))
        total = r["total_count"]
        if not r["results"]:
            break
        yield from r["results"]
        decalage += 100


def numeros(v):
    """Tous les numéros SIREN écrits dans un champ (texte, liste ou JSON imbriqué)."""
    t = v if isinstance(v, str) else json.dumps(v or "", ensure_ascii=False)
    return {re.sub(r"\D", "", x) for x in re.findall(r"(?<!\d)\d{3}[ .\u00a0]?\d{3}[ .\u00a0]?\d{3}(?!\d)", t)}


def sirens(a):
    """L'acheteur seulement. « registre » cite aussi le vendeur : on retire les anciens propriétaires et exploitants."""
    anciens = numeros(a.get("listeprecedentproprietaire")) | numeros(a.get("listeprecedentexploitant"))
    tous = numeros(a.get("registre"))
    compte_annonces["avec ancien propriétaire connu" if anciens else "vendeur non précisé"] += 1
    acheteurs = numeros(a.get("listepersonnes")) & tous or tous
    vendeurs.update(anciens)
    return acheteurs - anciens


def fiche(siren):
    for x in lire(ANNUAIRE + "?" + urllib.parse.urlencode({"q": siren, "per_page": 1})).get("results", []):
        if x.get("siren") == siren:
            return x


def main():
    vus, compte, garde = {}, Counter(), []
    for a in annonces():
        compte["annonces"] += 1
        for s in sirens(a):
            vus.setdefault(s, a.get("dateparution"))
    compte["acheteurs"] = len(vus)
    par_metier, par_dept = Counter(), Counter()
    for siren, parution in vus.items():
        time.sleep(0.2)  # l'annuaire accepte 7 demandes par seconde
        try:
            f = fiche(siren)
        except Exception:
            compte["annuaire muet"] += 1
            continue
        if not f:
            compte["introuvables"] += 1
            continue
        e = f.get("siege") or {}
        if f.get("etat_administratif") != "A" or e.get("etat_administratif") not in (None, "A"):
            compte["fermées"] += 1
            continue
        if f.get("statut_diffusion") not in (None, "O") or e.get("statut_diffusion_etablissement") not in (None, "O"):
            compte["refusent la prospection"] += 1
            continue
        cp, naf = str(e.get("code_postal") or ""), e.get("activite_principale") or f.get("activite_principale") or ""
        if cp[:2] not in DEPTS:
            compte["siège ailleurs"] += 1
            continue
        m = metier(naf)
        if not m:
            compte["autre métier"] += 1
            continue
        ei = str(f.get("nature_juridique")) == "1000"
        enseigne = next((x for x in (e.get("liste_enseignes") or []) if x), None) or e.get("nom_commercial")
        nom = enseigne or f.get("nom_raison_sociale") or f.get("nom_complet")
        if not nom or not e.get("siret"):
            continue
        rue = " ".join(str(e[k]) for k in ("numero_voie", "type_voie", "libelle_voie") if e.get(k))
        garde.append({"siret": e["siret"], "nom": nom.strip(), "forme": "entreprise individuelle" if ei else "société", "naf": naf, "metier": m[0],
                      "priorite": m[1] + 3, "commune": e.get("libelle_commune"), "cp": cp, "adresse": None if ei else rue or None,
                      "date_creation": f.get("date_creation") or parution, "origine": "reprise"})
        par_metier[m[0]] += 1
        par_dept[cp[:2]] += 1
    print("BODACC, %d jours :" % JOURS, ", ".join("%s %d" % c for c in compte.items()))
    print("Annonces :", dict(compte_annonces))
    print("Dans nos métiers : %d · %s" % (len(garde), ", ".join("%s %d" % c for c in par_metier.most_common())))
    print("Par département :", ", ".join("%s %d" % c for c in par_dept.most_common()))
    ajoutees = sum(envoyer(garde[i:i + 500])["nouvelles"] for i in range(0, len(garde), 500))
    print("Ajoutées dans la base privée : %d" % ajoutees)
    # Un vendeur n'est pas un prospect : s'il est dans la liste des reprises, il est écarté (rien n'est supprimé).
    ecartes = sum(appeler("vendeurs", lot)["ok"] for lot in (sorted(vendeurs - set(vus))[i:i + 100] for i in range(0, len(vendeurs - set(vus)), 100)))
    print("Vendeurs écartés : %d" % ecartes)
    if vus and compte["annuaire muet"] > len(vus) / 2:
        sys.exit("L'annuaire officiel ne répond pas : à relancer.")


if __name__ == "__main__":
    main()
