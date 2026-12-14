# Graph Report - orbe-usine  (2026-12-14)

## Corpus Check
- 32 files · ~80,598 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .ico 1, .toml 1)

## Summary
- 586 nodes · 1151 edges · 22 communities (20 shown, 2 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 32 edges (avg confidence: 0.77)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `63c5cbc1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- chasseur.py
- usine.py
- re
- env
- env
- json
- rendu.py
- steps
- build.py
- steps
- steps
- enrichir.yml
- monnier-photos.yml
- steps
- app.js
- site_v3.py
- cible.py
- monnier.yml
- verif-sites.yml
- rappels.yml

## God Nodes (most connected - your core abstractions)
1. `journal()` - 24 edges
2. `main()` - 21 edges
3. `fabriquer()` - 21 edges
4. `main()` - 20 edges
5. `norm()` - 16 edges
6. `fabriquer()` - 15 edges
7. `verifier()` - 15 edges
8. `img()` - 15 edges
9. `chercher_linkedin()` - 13 edges
10. `auditer()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `fabriquer()` --indirect_call--> `entete()`  [INFERRED]
  rendu.py → site_v3.py
- `trouver_site()` --indirect_call--> `journal()`  [INFERRED]
  chasseur.py → usine.py
- `analyser()` --uses--> `ErreurIA`  [INFERRED]
  chasseur.py → usine.py
- `chercher_france_travail()` --calls--> `journal()`  [EXTRACTED]
  chasseur.py → usine.py
- `chercher_france_travail_site()` --calls--> `journal()`  [EXTRACTED]
  chasseur.py → usine.py

## Import Cycles
- None detected.

## Communities (22 total, 2 thin omitted)

### Community 0 - "chasseur.py"
Cohesion: 0.07
Nodes (41): chercher_france_travail(), chercher_france_travail_site(), chercher_linkedin(), choisir_constats(), choisir_email(), court_erreur(), date_offre(), ecrire_fichiers() (+33 more)

### Community 1 - "usine.py"
Cohesion: 0.08
Nodes (26): analyser(), borne(), appel_http(), appeler(), classer(), tri(), contact_de(), _demander_modeles() (+18 more)

### Community 2 - "re"
Cohesion: 0.11
Nodes (30): auditer(), description_meta(), _emails_de(), emails_du_site(), lire(), site_correspond(), trouver_site(), main() (+22 more)

### Community 3 - "env"
Cohesion: 0.05
Nodes (43): concurrency, cancel-in-progress, group, GEMINI_API_KEY, GROQ_API_KEY, NOMBRE, OPENROUTER_API_KEY, PEXELS_API_KEY (+35 more)

### Community 4 - "env"
Cohesion: 0.05
Nodes (40): runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, CHASSEUR_DEPTS, CHASSEUR_HEURES (+32 more)

### Community 5 - "json"
Cohesion: 0.11
Nodes (13): _bon_format(), _commons(), _garder_pertinentes(), _get(), _mots(), _openverse(), _parle_du_sujet(), _pexels() (+5 more)

### Community 6 - "rendu.py"
Cohesion: 0.12
Nodes (19): icones(), choisir_theme(), consigne_textes(), _coord(), esc(), fabriquer(), famille_de(), _galerie() (+11 more)

### Community 7 - "steps"
Cohesion: 0.08
Nodes (26): default, description, if, runs-on, steps, NETLIFY_AUTH_TOKEN, action, jobs (+18 more)

### Community 8 - "build.py"
Cohesion: 0.32
Nodes (24): actions(), appel(), btn(), construire(), document(), essences(), etapes(), faq() (+16 more)

### Community 9 - "steps"
Cohesion: 0.08
Nodes (25): concurrency, cancel-in-progress, group, PEXELS_API_KEY, UNSPLASH_ACCESS_KEY, jobs, v3, name (+17 more)

### Community 10 - "steps"
Cohesion: 0.09
Nodes (22): PEXELS_API_KEY, UNSPLASH_ACCESS_KEY, jobs, test, name, on, push, workflow_dispatch (+14 more)

### Community 11 - "enrichir.yml"
Cohesion: 0.09
Nodes (21): concurrency, cancel-in-progress, group, runs-on, steps, timeout-minutes, jobs, enrichir (+13 more)

### Community 12 - "monnier-photos.yml"
Cohesion: 0.10
Nodes (20): PEXELS_API_KEY, UNSPLASH_ACCESS_KEY, jobs, photos, name, on, push, workflow_dispatch (+12 more)

### Community 13 - "steps"
Cohesion: 0.10
Nodes (20): GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY, jobs, test, name, on, workflow_dispatch (+12 more)

### Community 14 - "app.js"
Cohesion: 0.22
Nodes (19): aller(), bloc(), boutonHeure(), choisir(), confirmer(), date(), dessiner(), ecrire() (+11 more)

### Community 15 - "site_v3.py"
Cohesion: 0.24
Nodes (18): accueil(), bloc_avis(), entete(), fabriquer(), faits(), faq(), hero(), img() (+10 more)

### Community 16 - "cible.py"
Cohesion: 0.19
Nodes (10): chercher_annuaire(), departement_du_cp(), exclu_par_nom(), gerant(), _mots(), noter(), _ouvrir(), qualifier() (+2 more)

### Community 17 - "monnier.yml"
Cohesion: 0.12
Nodes (15): runs-on, steps, jobs, construire, name, on, push, workflow_dispatch (+7 more)

### Community 18 - "verif-sites.yml"
Cohesion: 0.12
Nodes (13): urls, jobs, verif, name, on, workflow_dispatch, run, uses (+5 more)

### Community 19 - "rappels.yml"
Cohesion: 0.17
Nodes (11): jobs, rappel, name, on, schedule, workflow_dispatch, runs-on, steps (+3 more)

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Are the 2 inferred relationships involving `journal()` (e.g. with `trouver_site()` and `nettoyer_recents()`) actually correct?**
  _`journal()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `chasseur.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06610259122157588 - nodes in this community are weakly interconnected._
- **Should `usine.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08333333333333333 - nodes in this community are weakly interconnected._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.11008325624421832 - nodes in this community are weakly interconnected._
- **Should `env` be split into smaller, more focused modules?**
  _Cohesion score 0.045454545454545456 - nodes in this community are weakly interconnected._
- **Should `env` be split into smaller, more focused modules?**
  _Cohesion score 0.04878048780487805 - nodes in this community are weakly interconnected._
- **Should `json` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._