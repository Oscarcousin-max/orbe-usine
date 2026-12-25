# Règles de l'usine ORBE (pour Claude Code, Codex et toute autre IA)

ORBE crée des sites pour des commerces. L'usine cherche des commerces sans site, fabrique une maquette et prépare un message.

## Qui fait quoi
- **Claude Code** construit et modifie le code et les modèles de sites.
- **Codex (ChatGPT)** relit les changements de Claude Code et propose des corrections, sans réécrire tout le projet.
- **Qwen (IA locale, LM Studio)** relit les textes : `python3 outils/relecture_qwen.py`. Son rapport est un avis, à vérifier avant toute correction.
- **Oscar** décide. Rien n'est envoyé, publié ou poussé sur GitHub sans son accord.

## Qui on vise
- Hôtels, chambres d'hôtes, déco, mode, bijoux, fleuristes, opticiens, domaines, studios, garages. Toujours varier. Liste : `cible.py`.
- Jamais : artisans du bâtiment, coiffeurs, restaurants.
- Vérifier que le commerce est ouvert et n'a pas de site avant de dire qu'il n'en a pas.

## Les maquettes
- Chaque site est très différent des autres : mise en page, police et couleurs. Deux maquettes qui se ressemblent sont invendables.
- On reconnaît le commerce tout de suite : photos, grande image à l'arrivée, plusieurs pages (`site_v3.py`).
- Style sobre et classe. Pas de dégradés lumineux, de globes ni de néon.
- Rien d'inventé : ni date, ni chiffre, ni avis, ni prix.

## Attention
- **Ce dépôt est public** : ne jamais y ajouter de clé, de mot de passe, ni de nouvelle liste de prospects (mails, téléphones). Les anciens fichiers de prospects sont dans le dépôt privé `orbe-prospects`.
- `docs/usine.json` et `docs/chasseur.json` ne sont plus dans le dépôt : ces listes vivent dans la base privée Supabase (table `usine_listes`). Les workflows les lisent et les renvoient avec `outils/liste_privee.py`.
- Modifier `usine.py`, `rendu.py`, `photos.py`, `verif.py`, `icones3d.py` ou `templates/` relance l'usine et refait les sites récents. Mettre `[skip ci]` dans le message du commit pour l'éviter.
- `docs/` contient les sites en ligne : ne pas renommer ni supprimer un dossier, les liens déjà envoyés cesseraient de marcher.

## Lien avec le QG (25/12/2026)
- Le QG est l'appli https://qg-orbe.vercel.app (comptes d'Oscar et Marin). Les contacts restent dans Supabase, jamais ici.
- `outils/lien_qg.py` : la nuit, l'usine prend les contacts les mieux notés du QG, fabrique leur maquette, la contrôle, puis la livre au QG. Une maquette refusée est refaite au passage suivant.
- `.github/workflows/contacts.yml` : chaque nuit, écarte les nouvelles entreprises qui ont déjà un site. Sans IA payante.

## Architectures de site (26/12/2026)

- `structures.py` : six architectures vraiment différentes (affiche, journal, vitrine, colonne, comptoir, rideau), trois ambiances chacune, trois pages par site (accueil, offre, contact). Polices et composition ne sont jamais partagées entre architectures.
- `usine.py` passe à l'architecture suivante à chaque maquette commandée : deux maquettes qui se suivent ne se ressemblent pas. Sans au moins 3 photos, l'ancien modèle `v2.html` prend le relais.
- Pour varier encore : ajouter une fonction dans `structures.py`, son nom dans `NOMS`, ses `POLICES` et ses `PALETTES`. Ne pas décliner une architecture existante.
