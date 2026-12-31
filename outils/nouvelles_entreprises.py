"""Trouve les entreprises qui viennent de se créer (Gironde et Nouvelle-Aquitaine) et les range dans la base privée d'ORBE.

Source : fichiers officiels Sirene de l'INSEE (data.gouv.fr, Licence Ouverte), publiés le 1er de chaque mois.
- Les entreprises en « diffusion partielle » sont retirées : la loi interdit de s'en servir pour prospecter.
- L'adresse d'un entrepreneur individuel n'est pas gardée (c'est souvent son domicile).
- Ce dépôt est public, ses journaux aussi : ce script n'affiche que des nombres, jamais un nom.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import Counter

import duckdb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liste_privee import jeton

ADRESSE = "https://lzdtmdpyizcmgbvckexy.supabase.co/functions/v1/nouvelles-entreprises"
DEPTS = os.environ.get("DEPTS", "33,16,17,19,23,24,40,47,64,79,86,87").split(",")  # Gironde, puis Nouvelle-Aquitaine
JOURS = int(os.environ.get("JOURS", "60"))

# Codes NAF 2008 visés : (début du code, métier, priorité). Jamais : bâtiment, coiffure, restaurants.
METIERS = [
    ("55.10", "hôtel", 3), ("55.20", "chambres d'hôtes et gîtes", 3),
    ("47.71", "boutique de mode", 3), ("47.72", "chaussures et maroquinerie", 3), ("47.77", "bijouterie", 3),
    ("47.76", "fleuriste et animalerie", 3), ("47.59", "déco et maison", 3), ("47.78", "boutique spécialisée", 3),
    ("47.75", "parfumerie et beauté", 3), ("47.65", "jeux et jouets", 3), ("47.64", "sport", 3),
    ("47.79", "friperie et occasion", 3), ("47.2", "commerce de bouche", 2), ("47.4", "téléphonie et informatique", 2),
    ("45.20", "garage", 2), ("45.11", "vente de voitures", 2), ("93.13", "salle de sport", 3), ("96.04", "spa et bien-être", 3),
    ("85.51", "coach sportif, yoga, pilates", 3), ("85.53", "auto-école", 3), ("85.52", "école de musique ou d'art", 2),
    ("74.20", "photographe", 2), ("74.10", "designer et décorateur", 2), ("71.11", "architecte", 2),
    ("75.00", "vétérinaire", 2), ("68.31", "agence immobilière", 2), ("79.1", "agence de voyage", 2),
    ("93.29", "loisirs", 2), ("95.2", "réparation", 2), ("77.", "location", 1), ("88.91", "crèche", 2),
    ("96.02B", "institut de beauté", 2), ("96.09", "services à la personne", 2), ("86.90F", "bien-être et thérapies", 2),
    ("85.59", "formation", 2), ("82.30", "événementiel", 2), ("81.2", "nettoyage", 1), ("70.22", "conseil", 1), ("69.10", "avocat ou juridique", 3), ("88.10", "aide à domicile", 1),
    ("32.12", "bijoutier créateur", 3), ("23.41", "céramiste", 3), ("13.", "créateur textile", 2), ("14.", "créateur de vêtements", 2),
]


# Depuis le 5 janvier 2027, l'INSEE écrit les codes NAF 2025 à la place des codes NAF 2008.
# data/naf25.json : code NAF 2025 → code NAF 2008 le plus fréquent, tiré du dernier fichier qui portait les deux.
TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "naf25.json")
try:
    with open(TABLE, encoding="utf-8") as _f:
        NAF25 = json.load(_f)
except FileNotFoundError:
    NAF25 = {}


def metier(naf):
    # Les codes propres à la NAF 2025 finissent par G, H, J, K, L ou Y : on repasse par l'ancien code.
    naf = naf or ""
    if naf[-1:] in "GHJKLY":
        naf = NAF25.get(naf, "")
    return next(((m, p) for d, m, p in METIERS if naf.startswith(d)), None) if naf else None


def envoyer(lot):
    for essai in range(4):
        try:
            req = urllib.request.Request(ADRESSE, data=json.dumps(lot, ensure_ascii=False).encode(), method="PUT",
                                         headers={"Authorization": "Bearer " + jeton(), "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code < 500 or essai == 3:
                sys.exit("Base privée : refus %s" % e.code)
        except (urllib.error.URLError, OSError) as e:
            if essai == 3:
                sys.exit("Base privée injoignable : %s" % e)
        time.sleep(5 * (essai + 1))


def main():
    db = duckdb.connect()
    etab, ul = "read_parquet('etablissements.parquet')", "read_parquet('unites.parquet')"
    colonnes = {r[0] for r in db.execute("describe select * from " + etab).fetchall()}
    nomen = db.execute("select nomenclatureActivitePrincipaleEtablissement n, count(*) c from %s where dateCreationEtablissement > '2026-01-01' group by 1 order by 2 desc limit 1" % etab).fetchone()[0]
    print("Nomenclature :", nomen, "· colonnes NAF 2025 :", any("NAF25" in c for c in colonnes))
    if nomen != "NAFRev2" and not NAF25:
        sys.exit("Les codes sont passés en NAF 2025 et data/naf25.json manque.")
    if nomen == "NAFRev2" and "activitePrincipaleNAF25Etablissement" in colonnes and os.environ.get("TABLE_NAF"):
        # Affiche la table de passage pour nos métiers (des codes, aucun nom d'entreprise).
        paires = db.execute("""select activitePrincipaleNAF25Etablissement n25, activitePrincipaleEtablissement n08, count(*) c from %s
            where etatAdministratifEtablissement = 'A' and activitePrincipaleNAF25Etablissement is not null and activitePrincipaleEtablissement is not null
            group by 1, 2 qualify row_number() over (partition by n25 order by c desc) = 1""" % etab).fetchall()
        print("TABLE_NAF " + json.dumps({a: b for a, b, _ in paires if any(b.startswith(d) for d, _, _ in METIERS)}, sort_keys=True))
    # Date réelle du fichier : dernier jour où l'INSEE y a traité une fiche (des créations y sont déclarées d'avance).
    fin = db.execute("select max(try_cast(dateDernierTraitementEtablissement as timestamp))::date from %s where try_cast(dateDernierTraitementEtablissement as timestamp) <= now()" % etab).fetchone()[0]
    print("Fichier arrêté au :", fin)
    base = """from {e} e join {u} u using (siren)
      where left(e.codeCommuneEtablissement, 2) in ({d}) and e.etablissementSiege and e.etatAdministratifEtablissement = 'A'
        and try_cast(u.dateCreationUniteLegale as date) > date '{fin}' - {j} and try_cast(u.dateCreationUniteLegale as date) <= date '{fin}'""".format(e=etab, u=ul, d=",".join("'%s'" % x for x in DEPTS), fin=fin, j=JOURS)
    total, partielles = db.execute("select count(*), count(*) filter (where e.statutDiffusionEtablissement <> 'O' or u.statutDiffusionUniteLegale <> 'O') " + base).fetchone()
    print("Créations en %d jours : %d, soit %.0f par jour ; %d refusent la prospection" % (JOURS, total, total / JOURS, partielles))
    lignes = db.execute("""select e.siret, e.activitePrincipaleEtablissement, cast(u.categorieJuridiqueUniteLegale as varchar),
        coalesce(nullif(e.enseigne1Etablissement,''), nullif(e.denominationUsuelleEtablissement,''), nullif(u.denominationUsuelle1UniteLegale,''), nullif(u.denominationUniteLegale,''),
                 trim(concat_ws(' ', u.prenomUsuelUniteLegale, coalesce(u.nomUsageUniteLegale, u.nomUniteLegale)))),
        (coalesce(e.enseigne1Etablissement, e.denominationUsuelleEtablissement, u.denominationUsuelle1UniteLegale, u.denominationUniteLegale) is not null),
        e.libelleCommuneEtablissement, cast(e.codePostalEtablissement as varchar),
        trim(concat_ws(' ', e.numeroVoieEtablissement, e.typeVoieEtablissement, e.libelleVoieEtablissement)),
        cast(try_cast(u.dateCreationUniteLegale as date) as varchar) """ + base +
        " and e.statutDiffusionEtablissement = 'O' and u.statutDiffusionUniteLegale = 'O'").fetchall()
    garde, compte, par_dept = [], Counter(), Counter()
    for siret, naf, cj, nom, enseigne, commune, cp, adresse, cree in lignes:
        m = metier(naf or "")
        if not m or not nom or (cj or "")[:2] in ("92", "65") or (cj or "")[:1] in ("7", "8"):
            continue
        ei = cj == "1000"
        # Un vrai nom commercial se retrouve sur internet ; un simple nom de personne beaucoup moins.
        prio = m[1] + (1 if enseigne else 0)
        if not siret or ((cp or "")[:2] != "33" and not enseigne):
            continue  # hors Gironde, on ne garde que celles qui ont un nom commercial
        par_dept[(cp or "?")[:2]] += 1
        garde.append({"siret": siret, "nom": nom.strip(), "forme": "entreprise individuelle" if ei else "société", "naf": naf, "metier": m[0],
                      "priorite": prio, "commune": commune, "cp": cp, "adresse": None if ei else adresse, "date_creation": cree})
        compte[m[0]] += 1
    print("Dans nos métiers : %d (dont %d avec un nom commercial)" % (len(garde), sum(1 for g in garde if g["priorite"] > (metier(g["naf"])[1]))))
    print(", ".join("%s %d" % c for c in compte.most_common()))
    print("Par département :", ", ".join("%s %d" % c for c in par_dept.most_common()))
    nouvelles = 0
    for i in range(0, len(garde), 500):
        nouvelles += envoyer(garde[i:i + 500])["nouvelles"]
    print("Ajoutées dans la base privée : %d" % nouvelles)


if __name__ == "__main__":
    main()
