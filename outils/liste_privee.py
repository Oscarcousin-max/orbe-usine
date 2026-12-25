"""Listes de prospects de l'usine : elles vivent dans la base privée Supabase d'ORBE, plus dans ce dépôt public.

  python outils/liste_privee.py lire usine      → recopie la liste privée dans docs/usine.json (fichier ignoré par git)
  python outils/liste_privee.py ecrire usine    → renvoie docs/usine.json dans la base privée

Marche seulement dans GitHub Actions : GitHub signe un jeton à chaque passage, aucune clé à ranger nulle part.
Le workflow doit avoir « permissions: id-token: write ».
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ADRESSE = "https://lzdtmdpyizcmgbvckexy.supabase.co/functions/v1/usine-listes"
AUDIENCE = "orbe-usine-listes"
DOCS = Path(__file__).resolve().parent.parent / "docs"


def jeton():
    url, cle = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"), os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not (url and cle):
        sys.exit("À lancer dans GitHub Actions, avec « id-token: write ».")
    req = urllib.request.Request(url + "&audience=" + AUDIENCE, headers={"Authorization": "bearer " + cle})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["value"]


def appeler(nom, corps=None):
    for essai in range(4):
        try:
            req = urllib.request.Request(ADRESSE + "?nom=" + nom, data=corps, method="PUT" if corps else "GET",
                                         headers={"Authorization": "Bearer " + jeton(), "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or essai == 3:
                return e.code, e.read()
        except (urllib.error.URLError, OSError) as e:
            if essai == 3:
                sys.exit("Base privée injoignable : %s" % e)
        time.sleep(5 * (essai + 1))


def main():
    action, noms = sys.argv[1], sys.argv[2:]
    for nom in noms:
        fichier = DOCS / (nom + ".json")
        if action == "lire":
            code, corps = appeler(nom)
            if code != 200:
                sys.exit("Lecture de la liste « %s » refusée (%s)" % (nom, code))
            fichier.write_bytes(corps)
            print("Liste « %s » : %d fiches lues" % (nom, len(json.loads(corps)["items"])))
        elif action == "ecrire":
            if not fichier.exists():
                print("Liste « %s » : rien à renvoyer" % nom)
                continue
            code, corps = appeler(nom, fichier.read_bytes())
            if code != 200:
                sys.exit("Écriture de la liste « %s » refusée (%s) %s" % (nom, code, corps.decode("utf-8", "ignore")[:200]))
            print("Liste « %s » : %d fiches enregistrées" % (nom, json.loads(corps)["items"]))
        else:
            sys.exit(__doc__)


if __name__ == "__main__":
    main()
