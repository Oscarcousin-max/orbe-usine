"""Relecture des maquettes par l'IA locale (Qwen dans LM Studio), sur le Mac d'Oscar.

Avant : LM Studio ouvert, modèle Qwen3.5 9B chargé, serveur local démarré (onglet Developer).
Lancer : python3 outils/relecture_qwen.py        (les 3 dernières maquettes)
         python3 outils/relecture_qwen.py 10     (les 10 dernières)
Résultat : rapports-qwen/AAAA-MM-JJ.md (reste sur le Mac, jamais envoyé sur GitHub).
Ne modifie aucune maquette : Claude Code ou Codex lit le rapport, vérifie, puis corrige.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"
SORTIE = RACINE / "rapports-qwen"
SERVEUR = os.environ.get("QWEN_URL", "http://localhost:1234/v1").rstrip("/")

CONSIGNE = """Tu relis la page web d'un commerce français avant qu'on la montre à son patron.
Tu reçois la FICHE (les seules informations vraies) et le TEXTE de la page.
Signale seulement de vrais problèmes, de trois types :
- faute : orthographe, grammaire, accord ou ponctuation ;
- invente : date, chiffre, prix, récompense, avis ou service affirmé qui n'est pas dans la FICHE ;
- creux : phrase vide qui irait à n'importe quel commerce.
Recopie l'extrait exact de la page. Huit problèmes au plus, les plus graves d'abord. Aucun problème : liste vide."""

SCHEMA = {"type": "json_schema", "json_schema": {"name": "relecture", "strict": True, "schema": {
    "type": "object", "required": ["problemes"], "additionalProperties": False,
    "properties": {"problemes": {"type": "array", "maxItems": 8, "items": {
        "type": "object", "required": ["type", "extrait", "correction"], "additionalProperties": False,
        "properties": {"type": {"type": "string", "enum": ["faute", "invente", "creux"]},
                       "extrait": {"type": "string"}, "correction": {"type": "string"}}}}}}}}


class Texte(HTMLParser):
    """Garde le texte visible de la page."""
    CACHE = {"script", "style", "svg", "noscript", "template", "head"}

    def __init__(self):
        super().__init__()
        self.niveau, self.morceaux = 0, []

    def handle_starttag(self, balise, attrs):
        if balise in self.CACHE:
            self.niveau += 1

    def handle_endtag(self, balise):
        if balise in self.CACHE and self.niveau:
            self.niveau -= 1

    def handle_data(self, d):
        d = " ".join(d.split())
        if d and not self.niveau:
            self.morceaux.append(d)


def texte_de(page):
    t = Texte()
    t.feed(page.read_text("utf-8", "ignore"))
    return re.sub(r"\s+", " ", " ".join(t.morceaux))


def appeler(chemin, corps=None, delai=600):
    req = urllib.request.Request(SERVEUR + chemin, data=json.dumps(corps).encode() if corps else None,
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"})
    with urllib.request.urlopen(req, timeout=delai) as r:
        return json.loads(r.read().decode("utf-8"))


def modele():
    try:
        noms = [m["id"] for m in appeler("/models", delai=10).get("data", [])]
    except (urllib.error.URLError, OSError):
        sys.exit("LM Studio ne répond pas sur %s. Ouvre-le, charge Qwen3.5 9B et démarre le serveur (onglet Developer)." % SERVEUR)
    noms = [n for n in noms if "embed" not in n.lower()]
    if not noms:
        sys.exit("LM Studio répond, mais aucun modèle n'est installé.")
    return next((n for n in noms if "qwen" in n.lower()), noms[0])


def relire(nom_modele, fiche, texte):
    vrai = {k: fiche.get(k) for k in ("nom", "type", "adresse", "quartier", "telephone", "gerant", "creation") if fiche.get(k)}
    rep = appeler("/chat/completions", {
        "model": nom_modele, "temperature": 0.1, "max_tokens": 4000, "response_format": SCHEMA,
        "messages": [{"role": "system", "content": CONSIGNE},
                     {"role": "user", "content": "FICHE : %s\n\nTEXTE : %s" % (json.dumps(vrai, ensure_ascii=False), texte[:24000])}]})
    brut = re.sub(r"<think>.*?</think>", "", rep["choices"][0]["message"].get("content") or "", flags=re.S)
    m = re.search(r"\{.*\}", brut, re.S)
    if not m:
        raise ValueError("réponse vide ou illisible (coupe le mode réflexion dans LM Studio)")
    trouves = json.loads(m.group(0)).get("problemes", [])
    simple = lambda s: re.sub(r"\W+", " ", str(s).lower()).strip()
    page = simple(texte)
    # L'IA locale invente parfois : on ne garde que les extraits vraiment présents dans la page.
    gardes = [p for p in trouves if simple(p.get("extrait")) and simple(p["extrait"]) in page]
    return gardes, len(trouves) - len(gardes)


def main():
    nombre = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    nom_modele = modele()
    print("Relecture avec", nom_modele)
    lignes = ["# Relecture des maquettes du %s" % date.today().strftime("%d/%m/%Y"),
              "", "Faite par %s. À vérifier avant de corriger : une petite IA se trompe parfois." % nom_modele, ""]
    faites = 0
    if not (DOCS / "usine.json").exists():
        sys.exit("La liste des prospects est maintenant privée (base Supabase). La relecture reprendra avec le nouveau QG.")
    for f in json.loads((DOCS / "usine.json").read_text("utf-8")).get("items", []):
        if faites >= nombre:
            break
        page = DOCS / str(f.get("site_url", "")).rstrip("/").split("/")[-1] / "index.html"
        if not page.exists():
            continue
        faites += 1
        lignes += ["## %s" % f.get("nom"), f.get("site_url", ""), ""]
        try:
            problemes, rejetes = relire(nom_modele, f, texte_de(page))
        except Exception as e:
            lignes += ["Relecture impossible : %s" % str(e)[:200], ""]
            print("  %s : échec (%s)" % (f.get("nom"), str(e)[:80]))
            continue
        lignes += ["- **%s** : « %s » → %s" % (p["type"], p["extrait"], p["correction"]) for p in problemes] or ["Rien à signaler."]
        lignes.append("")
        print("  %s : %d problème(s), %d remarque(s) écartée(s)" % (f.get("nom"), len(problemes), rejetes))
    SORTIE.mkdir(exist_ok=True)
    fichier = SORTIE / (date.today().isoformat() + ".md")
    fichier.write_text("\n".join(lignes) + "\n", "utf-8")
    print("Rapport :", fichier)


if __name__ == "__main__":
    main()
