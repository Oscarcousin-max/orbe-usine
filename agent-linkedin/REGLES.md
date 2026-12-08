# Agent LinkedIn ORBE : les règles

Chaque matin, l'agent prépare **5 prospects très qualifiés** avec leurs messages prêts à envoyer.
**Oscar envoie lui-même** les invitations et messages depuis son compte (2 minutes par prospect).
L'agent ne se connecte jamais à LinkedIn : le compte a déjà été suspendu une fois pour usage automatique.

## 1. Qui on cherche
- Dirigeants ou gérants de petites entreprises (1 à 50 salariés), Gironde d'abord, puis toute la France.
- Métiers où l'on peut **chiffrer une perte** : artisans à gros chantiers (cuisinistes, menuisiers, couvreurs, piscinistes, chauffagistes), agences, cabinets, commerces avec devis ou rendez-vous.
- Un **signal d'achat** visible : recrute un(e) assistant(e) ou commercial(e), poste sur LinkedIn sur la gestion, les devis, le manque de temps, vient de créer/reprendre l'entreprise, ouvre un 2e site, site web absent, vieux ou lent, fiche Google faible.
- Profils simples, décideurs directs. Pas d'intermédiaires, pas de consultants, pas de grandes enseignes, pas d'agences web.
- Jamais deux fois la même personne : vérifier `suivi.csv` avant.

## 2. Ce qu'on vérifie avant d'écrire (recherche réelle, sources publiques)
- Qui c'est, son rôle, son entreprise (site, fiche Google, annuaire des entreprises, posts récents).
- **Un problème concret repéré** et vérifié, avec un chiffre si possible (ex. « pas de site : vos 23 avis Google mènent vers rien », « devis à remplir à la main : ~5 h/semaine », « vous recrutez une assistante pour les relances »).
- Rien d'inventé. Si on ne trouve pas de vrai problème, on prend un autre prospect.

## 3. Les messages
- **Invitation** (moins de 280 caractères) : personnelle, cite un détail réel, aucune vente.
- **Message 1** (après acceptation), structure fixe :
  1. On a repéré ce problème chez vous (concret, chiffré).
  2. Ce que ça vous coûte.
  3. La solution ORBE (référencement Google et IA, site, ou logiciel sur mesure qui automatise le poste), présentée comme un service à forte valeur. Jamais « on fait des sites, fiche Google, SMS ».
  4. **Mini-audit** : 3 constats précis sur son entreprise.
  5. Question simple pour un appel de 15 min (lien de rendez-vous si Oscar en a un).
- **Relance** à J+4 si pas de réponse : courte, un nouvel élément utile.
- Ton : vouvoiement, simple, humain, court. Pas d'emoji, pas de jargon, pas de prix.

## 4. Ce que l'agent livre chaque jour
- `prospects/AAAA-MM-JJ.md` : pour chaque prospect, lien du profil, pourquoi lui, problème + sources, invitation, message 1, relance.
- Les relances du jour (prospects contactés il y a 4 jours) en tête du fichier.
- Une ligne par prospect ajoutée à `suivi.csv` (statut « à inviter »).
- Une notification à Oscar : « 5 prospects prêts ».

## 5. Ce qu'Oscar fait (10 min par jour)
- Envoie les 5 invitations, colle le message 1 quand l'invitation est acceptée.
- Met à jour le statut dans `suivi.csv` (invité / accepté / répondu / rendez-vous / non), ou le dit à Claude.
- Limite de sécurité : 20 invitations par jour au plus, pas d'outil d'automatisation.
