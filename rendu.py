"""Fabrique un site à partir d'un MODÈLE soigné, au lieu de laisser une IA tout dessiner.

Avant : une IA gratuite écrivait la page entière (HTML, CSS, JS), d'où un rendu « fait par une IA ».
Maintenant : le dossier `templates/` contient 5 vrais modèles dessinés à la main
(domaine, fleuriste, joaillerie, table, atelier), chacun avec 3 thèmes de couleurs et de polices.
L'IA ne fait qu'une chose : écrire quelques phrases courtes. Le code remplit le modèle.
Si l'IA échoue, des textes sobres et vrais prennent le relais : le site sort quand même, et il est beau.
"""
import hashlib
import html as _html
import json
import re
import unicodedata
import urllib.parse
from pathlib import Path

from icones3d import icones

DOSSIER = Path(__file__).resolve().parent / "templates"

# secteur -> (famille de modèle, étiquette de l'en-tête, type schema.org, vend de l'alcool)
SECTEURS = {
    "domaines viticoles et châteaux familiaux": ("domaine", "Domaine viticole", "Winery", True),
    "caves à vin et bars à vin": ("domaine", "Cave à vins", "LiquorStore", True),
    "restaurants indépendants de qualité": ("table", "Restaurant", "Restaurant", True),
    "chambres d'hôtes et gîtes de charme": ("table", "Chambres d’hôtes", "LodgingBusiness", False),
    "fleuristes créateurs": ("fleur", "Fleuriste", "Florist", False),
    "pâtissiers, chocolatiers, épiceries fines": ("table", "Maison gourmande", "FoodEstablishment", False),
    "artisans d'art": ("atelier", "Artisan d’art", "LocalBusiness", False),
    "décorateurs, antiquaires, galeries": ("atelier", "Décoration et galerie", "LocalBusiness", False),
    "bijoutiers, joailliers, horlogers": ("bijou", "Bijouterie · Joaillerie", "JewelryStore", False),
    "instituts de beauté et coiffeurs": ("bijou", "Institut de beauté", "HealthAndBeautyBusiness", False),
    "traiteurs et photographes": ("table", "Traiteur", "FoodEstablishment", True),
    "boutiques de mode et maroquinerie": ("bijou", "Boutique", "ClothingStore", False),
    "boulangeries et artisans du pain": ("table", "Boulangerie", "Bakery", False),
    "boucheries, poissonneries, produits du terroir": ("table", "Artisan du goût", "FoodEstablishment", False),
    "cafés et salons de thé": ("table", "Café · Salon de thé", "CafeOrCoffeeShop", False),
    "hôtels de charme": ("table", "Hôtel de charme", "Hotel", False),
    "spas, massages et bien-être": ("bijou", "Bien-être", "HealthAndBeautyBusiness", False),
    "opticiens et créateurs de lunettes": ("bijou", "Opticien", "Optician", False),
    "librairies, boutiques cadeaux, créateurs": ("atelier", "Boutique créateurs", "Store", False),
    "architectes, paysagistes, designers": ("atelier", "Atelier de création", "LocalBusiness", False),
    "studios de yoga, pilates et coachs sportifs": ("bijou", "Studio", "SportsActivityLocation", False),
    "tatoueurs et barbiers": ("atelier", "Atelier", "HealthAndBeautyBusiness", False),
    "plombiers, électriciens et artisans du bâtiment": ("atelier", "Artisan du bâtiment", "HomeAndConstructionBusiness", False),
    "réparateurs de téléphone et informatique": ("atelier", "Réparation téléphone", "ElectronicsStore", False),
    "poseurs de sols, parqueteurs et menuisiers": ("atelier", "Sols et menuiseries", "HomeAndConstructionBusiness", False),
    "garages et carrosseries indépendants": ("atelier", "Garage", "AutoRepair", False),
    "toiletteurs pour chiens": ("atelier", "Toilettage", "LocalBusiness", False),
    "services à domicile sur devis": ("atelier", "Services à domicile", "HomeAndConstructionBusiness", False),
}
MENU_SUR = {
    "restaurants indépendants de qualité": "La table",
    "chambres d'hôtes et gîtes de charme": "La maison",
    "pâtissiers, chocolatiers, épiceries fines": "La boutique",
    "traiteurs et photographes": "Nos prestations",
}

# ---- Thèmes : palettes + polices. Chaque famille en a trois ; le choix dépend du nom du commerce.
def _t(gf, titre, texte, **v):
    return {"gf": gf, "titre": titre, "texte": texte, "vars": v}

SERIF = "Georgia, 'Times New Roman', serif"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"

THEMES = {
    "domaine": {
        "bordeaux": _t("family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,400&family=Jost:wght@300;400;500",
                       "'Cormorant Garamond'," + SERIF, "'Jost'," + SANS,
                       bg="#f6f0e6", bg2="#efe6d6", ink="#2a1418", muted="#6b5a58", accent="#7b1e2b", accent2="#d9b36c", line="#d9ccb8",
                       **{"on-accent": "#ffffff", "dark": "#1d0d11", "on-dark": "#f6ede0", "c-ciel1": "#3b1520", "c-ciel2": "#c9744a",
                          "c-col1": "#4a1a26", "c-col2": "#35121c", "c-col3": "#1d0d11"}),
        "cuivre": _t("family=Instrument+Serif:ital@0;1&family=Hanken+Grotesk:wght@300;400;500",
                     "'Instrument Serif'," + SERIF, "'Hanken Grotesk'," + SANS,
                     bg="#f2efea", bg2="#e8e3db", ink="#14120f", muted="#5c564e", accent="#a85a30", accent2="#dc9a64", line="#d6cfc3",
                     **{"on-accent": "#ffffff", "dark": "#0e0d0c", "on-dark": "#f3eee6", "c-ciel1": "#0e0d0c", "c-ciel2": "#6a3c22",
                        "c-col1": "#26211c", "c-col2": "#1a1612", "c-col3": "#0e0d0c"}),
        "sauge": _t("family=Fraunces:ital,wght@0,300;0,400;0,600;1,300;1,400&family=DM+Sans:wght@300;400;500",
                    "'Fraunces'," + SERIF, "'DM Sans'," + SANS,
                    bg="#f4f3ec", bg2="#eae9dc", ink="#20291f", muted="#5d6657", accent="#4f6b3b", accent2="#d9a441", line="#d4d6c3",
                    **{"on-accent": "#ffffff", "dark": "#1c2a1d", "on-dark": "#f3f2e8", "c-ciel1": "#2d3f2f", "c-ciel2": "#e2b765",
                       "c-col1": "#3d5a3a", "c-col2": "#2c4430", "c-col3": "#1c2a1d"}),
    },
    "fleur": {
        "poudre": _t("family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500",
                     "'DM Serif Display'," + SERIF, "'DM Sans'," + SANS,
                     bg="#fbf5f1", bg2="#f5e9e3", ink="#2d1e22", muted="#766369", accent="#bf4d67", accent2="#e8a0ae", soft="#f6dfe0", soft2="#f3c6cc",
                     vert="#6f8f66", line="#e6d3cf", r="6px", **{"on-accent": "#ffffff", "dark": "#2d1e22", "on-dark": "#fbf0ec"}),
        "botanique": _t("family=Fraunces:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Work+Sans:wght@300;400;500",
                        "'Fraunces'," + SERIF, "'Work Sans'," + SANS,
                        bg="#f3f0e4", bg2="#e9e6d3", ink="#1f2a1f", muted="#5a6454", accent="#b04e26", accent2="#e0a458", soft="#e1e6cf", soft2="#c9d4a8",
                        vert="#3d5a3a", line="#d3d2bb", r="0px", **{"on-accent": "#ffffff", "dark": "#1f2e22", "on-dark": "#f1eedd"}),
        "vif": _t("family=Bricolage+Grotesque:opsz,wght@12..96,300..700&family=Figtree:wght@300;400;500;600",
                  "'Bricolage Grotesque'," + SANS, "'Figtree'," + SANS,
                  bg="#fff8ef", bg2="#fdeedd", ink="#231815", muted="#7a6458", accent="#d9382e", accent2="#f2a93b", soft="#ffe3c9", soft2="#ffd0a8",
                  vert="#2f6b4f", line="#f0d8bd", r="14px", **{"on-accent": "#ffffff", "dark": "#1d3a30", "on-dark": "#fff4e4"}),
    },
    "bijou": {
        "noir_or": _t("family=Bodoni+Moda:ital,wght@0,400;0,500;1,400&family=Jost:wght@300;400;500",
                      "'Bodoni Moda'," + SERIF, "'Jost'," + SANS,
                      bg="#f7f4ee", bg2="#efe9dd", ink="#15120e", muted="#6a6154", accent="#b8923f", line="#ddd3c0",
                      **{"on-accent": "#15120e", "dark": "#0b0a09", "on-dark": "#f4eee2", "c-lueur": "#2a2214",
                         "g1": "#fff5d6", "g2": "#e2c27a", "g3": "#b8923f", "g4": "#8a6a2a", "g5": "#6b4f1c"}),
        "nuit_argent": _t("family=Cormorant:ital,wght@0,300;0,400;0,500;1,300;1,400&family=Montserrat:wght@300;400;500",
                          "'Cormorant'," + SERIF, "'Montserrat'," + SANS,
                          bg="#f3f4f7", bg2="#e8eaf0", ink="#0f1424", muted="#5a6075", accent="#6b88bd", line="#d6dae6",
                          **{"on-accent": "#ffffff", "dark": "#070b18", "on-dark": "#eef1fa", "c-lueur": "#17224a",
                             "g1": "#f1f6ff", "g2": "#b9cdee", "g3": "#7f9bd0", "g4": "#4d6a9e", "g5": "#2f4676"}),
        "rose_ivoire": _t("family=Gilda+Display&family=Karla:wght@300;400;500",
                          "'Gilda Display'," + SERIF, "'Karla'," + SANS,
                          bg="#faf4ef", bg2="#f2e8df", ink="#2a1c1c", muted="#7a6666", accent="#b76e79", line="#e5d5cb",
                          **{"on-accent": "#ffffff", "dark": "#1e1214", "on-dark": "#f8ece6", "c-lueur": "#3a2227",
                             "g1": "#ffeef0", "g2": "#e9b3ba", "g3": "#b76e79", "g4": "#8c4a55", "g5": "#6a3540"}),
    },
    "table": {
        "brasserie": _t("family=Playfair+Display:ital,wght@0,400;0,600;1,400&family=Source+Sans+3:wght@300;400;500",
                        "'Playfair Display'," + SERIF, "'Source Sans 3'," + SANS,
                        bg="#f7f1e8", bg2="#f0e7d8", ink="#26201a", muted="#6d6256", accent="#a8412c", accent2="#e3a857", soft="#ecdcc4", line="#dccdb4",
                        r="4px", **{"on-accent": "#ffffff", "dark": "#2a2018", "on-dark": "#f6ecdb"}),
        "olive": _t("family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,400&family=Jost:wght@300;400;500",
                    "'Cormorant Garamond'," + SERIF, "'Jost'," + SANS,
                    bg="#f5f3ea", bg2="#ebe8da", ink="#232a1e", muted="#5f6655", accent="#66752b", accent2="#c9a24a", soft="#e3e2c6", line="#d6d4bb",
                    r="0px", **{"on-accent": "#ffffff", "dark": "#232a1e", "on-dark": "#f1efe0"}),
        "cacao": _t("family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500",
                    "'DM Serif Display'," + SERIF, "'DM Sans'," + SANS,
                    bg="#fbf3ee", bg2="#f4e6de", ink="#3a2418", muted="#7e6556", accent="#b3476a", accent2="#e8a87c", soft="#f4d9d2", line="#e8d2c7",
                    r="18px", **{"on-accent": "#ffffff", "dark": "#3a2418", "on-dark": "#fbeee4"}),
    },
    "atelier": {
        "terracotta": _t("family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@300;400;500",
                         "'Instrument Serif'," + SERIF, "'Inter Tight'," + SANS,
                         bg="#f4efe7", bg2="#ebe4d8", ink="#1b1713", muted="#6a6258", accent="#c1502e", accent2="#e8b04a", soft="#e9dcc8", soft2="#d9c3a3",
                         line="#d7cdbd", **{"on-accent": "#ffffff", "dark": "#1b1713", "on-dark": "#f4efe7"}),
        "encre": _t("family=Fraunces:ital,wght@0,300;0,400;0,600;1,300;1,400&family=Space+Grotesk:wght@300;400;500",
                    "'Fraunces'," + SERIF, "'Space Grotesk'," + SANS,
                    bg="#f1f2f0", bg2="#e6e8e5", ink="#101820", muted="#56606a", accent="#1f4e8c", accent2="#e9b949", soft="#dfe5ea", soft2="#b8c7d6",
                    line="#cfd5da", **{"on-accent": "#ffffff", "dark": "#0e1a28", "on-dark": "#eef1f4"}),
        "vert_rose": _t("family=Bricolage+Grotesque:opsz,wght@12..96,300..700&family=Figtree:wght@300;400;500;600",
                        "'Bricolage Grotesque'," + SANS, "'Figtree'," + SANS,
                        bg="#f6f2ea", bg2="#ece6da", ink="#1a2a22", muted="#5b6a60", accent="#2f6b4f", accent2="#e58f9b", soft="#dde7d9", soft2="#f1c9ce",
                        line="#d3d8cb", **{"on-accent": "#ffffff", "dark": "#16281f", "on-dark": "#f1f2e8"}),
    },
}

FAMILLES = {
    "domaine": {
        "nav": [("esprit", "Le domaine"), ("offre", "Au domaine"), ("saisons", "La vigne"), ("visite", "Visiter")],
        "cta_hero": "Découvrir le domaine",
        "objets": ["Une visite ou une dégustation", "Acheter des bouteilles", "Un événement privé", "Autre demande"],
        "texte_contact": "Pour une visite, une dégustation ou une question, écrivez-nous ou passez nous voir.",
        "indice": "domaine viticole : vignes, chai, vendanges, accueil des visiteurs, dégustation. Pas de nom de cuvée, de cépage, d'appellation ni de millésime.",
    },
    "fleur": {
        "nav": [("esprit", "L’atelier"), ("bouquet", "Bouquets"), ("offre", "Créations"), ("atelier", "Sur mesure")],
        "cta_hero": "Imaginer un bouquet",
        "objets": ["Un bouquet", "Un mariage ou un événement", "Un hommage", "Autre demande"],
        "texte_contact": "Un bouquet, une occasion, une idée ? Parlez-nous de votre projet.",
        "indice": "fleuriste créateur : bouquets, fleurs de saison, compositions, mariages et événements, hommages. Pas de nom de fleur précis ni de prix.",
    },
    "bijou": {
        "nav": [("esprit", "La maison"), ("sur-mesure", "Imaginer"), ("offre", "Collections"), ("services", "Services")],
        "cta_hero": "Imaginer une pièce",
        "objets": ["Une pièce ou un cadeau", "Un conseil ou un sur-mesure", "Un entretien ou une réparation", "Autre demande"],
        "texte_contact": "Pour un conseil, un projet ou une question, écrivez-nous ou passez en boutique.",
        "indice": "boutique de luxe et de précision : pièces choisies, conseil personnalisé, savoir-faire, services sur demande. Pas de marque, de matière précise ni de prix.",
    },
    "table": {
        "nav": [("esprit", "La maison"), ("carte", "À découvrir"), ("moment", "Votre moment"), ("plus", "À savoir")],
        "cta_hero": "Découvrir la maison",
        "objets": ["Une réservation ou une demande de disponibilités", "Un événement ou un groupe", "Une question", "Autre demande"],
        "texte_contact": "Pour réserver, connaître les disponibilités ou poser une question, écrivez-nous.",
        "indice": "lieu d'accueil et de gourmandise : accueil, saveurs de saison, convivialité. Aucun nom de plat, de produit, de chef ni de prix.",
    },
    "atelier": {
        "nav": [("esprit", "L’esprit"), ("realisations", "Réalisations"), ("offre", "Savoir-faire"), ("demarche", "Démarche")],
        "cta_hero": "Voir l’atelier",
        "objets": ["Un projet sur mesure", "Une pièce ou un conseil", "Une visite de l’atelier", "Autre demande"],
        "texte_contact": "Un projet, une pièce, une question ? Écrivez-nous, nous vous répondrons.",
        "indice": "atelier ou galerie : geste, matière, pièces uniques, travail sur mesure. Aucune réalisation précise, aucun nom de client, aucun prix.",
    },
}


# Kit premium : tuiles empilées, appel à l'action, puces du bandeau (textes sobres, vrais partout).
KIT = {
    "domaine": dict(tuiles_id="visite", tuiles_eyebrow="Visiter", tuiles_lead="Trois temps simples pour découvrir le domaine, à votre rythme.",
                    cta_eyebrow="Au domaine", cta_titre="Venez goûter le lieu.", cta_texte="Une visite, une dégustation ou une simple question : écrivez-nous, nous vous répondrons."),
    "fleur": dict(tuiles_id="atelier", tuiles_eyebrow="Comment ça se passe", tuiles_lead="De votre idée à la composition, tout se fait simplement, avec vous.",
                  cta_eyebrow="Une occasion ?", cta_titre="Racontez-nous votre bouquet.", cta_texte="Quelques mots suffisent : l’occasion, les couleurs, l’envie. Nous imaginons le reste."),
    "bijou": dict(tuiles_id="services", tuiles_eyebrow="Sur demande", tuiles_lead="Un accompagnement attentif, avant comme après le choix d’une pièce.",
                  cta_eyebrow="Rendez-vous", cta_titre="Prenons le temps de choisir.", cta_texte="Pour un conseil, un projet ou une question, écrivez-nous ou passez en boutique."),
    "table": dict(tuiles_id="plus", tuiles_eyebrow="À savoir", tuiles_lead="Tout ce qu’il faut pour venir l’esprit léger.",
                  cta_eyebrow="Votre table", cta_titre="On vous garde une place ?", cta_texte="Pour réserver ou connaître les disponibilités, un message suffit."),
    "atelier": dict(tuiles_id="demarche", tuiles_eyebrow="La démarche", tuiles_lead="Une façon de travailler claire, du premier échange à la pièce finie.",
                    cta_eyebrow="Votre projet", cta_titre="Parlons de ce que vous imaginez.", cta_texte="Une pièce, un lieu, une envie : décrivez-nous votre projet, nous vous répondrons."),
}

# Textes de secours : sobres, vrais pour n'importe quel commerce de la famille. Aucun fait inventé.
DEFAUTS = {
    "domaine": dict(
        accroche="La vigne, le temps et le geste juste", sous_titre="Un domaine à découvrir, entre vignes et chai, où l’on prend le temps de goûter.",
        esprit_titre="Un lieu façonné par la vigne", esprit_1="Ici, tout commence dans les rangs de vigne et se poursuit au chai. Chaque saison apporte son travail, sa lumière et son rythme.",
        esprit_2="Le domaine ouvre ses portes à ceux qui aiment comprendre ce qu’ils ont dans leur verre : le lieu, le geste et l’attention portée à chaque étape.",
        offre_titre="Ce que vous trouverez ici",
        o1_t="Les vins du domaine", o1_d="Des bouteilles à découvrir sur place, avec les conseils de ceux qui les font.",
        o2_t="La visite", o2_d="Un moment pour parcourir les vignes et le chai, et comprendre le travail de l’année.",
        o3_t="L’accueil", o3_d="Un lieu où l’on se retrouve, simplement, autour d’un verre.",
        exp_titre="Venir au domaine", e1_t="Prendre rendez-vous", e1_d="Écrivez-nous pour convenir d’un moment qui vous arrange.",
        e2_t="Goûter", e2_d="Un temps de dégustation, à votre rythme, pour trouver ce qui vous plaît.",
        e3_t="Repartir avec", e3_d="Quelques bouteilles pour prolonger la visite chez vous.",
        citation="Un grand vin se fait d’abord de patience.", contact_titre="Venir nous voir"),
    "fleur": dict(
        accroche="Des fleurs qui racontent quelque chose", sous_titre="Bouquets et compositions faits à la main, au fil des saisons.",
        esprit_titre="Le geste, la saison, l’intention", esprit_1="Un bouquet réussi tient à peu de choses : le bon choix de fleurs, une couleur juste, un geste sûr. Ici, chaque composition est pensée pour celui qui la reçoit.",
        esprit_2="Les fleurs changent avec les saisons, et l’atelier avec elles. Parlez-nous de l’occasion : nous imaginons le reste ensemble.",
        offre_titre="Ce que nous composons",
        o1_t="Bouquets", o1_d="Des bouquets faits à la main, au gré des fleurs de saison.",
        o2_t="Mariages et fêtes", o2_d="Des compositions pour les grands jours, pensées avec vous.",
        o3_t="Plantes et déco", o3_d="Des plantes et des touches de verdure pour la maison.",
        exp_titre="Comment ça se passe", e1_t="Vous nous parlez", e1_d="Occasion, couleurs, envies : quelques mots suffisent pour commencer.",
        e2_t="Nous composons", e2_d="Nous choisissons les fleurs de saison et préparons votre composition à la main.",
        e3_t="Vous recevez", e3_d="À retirer sur place ou à offrir : nous voyons ensemble ce qui vous convient.",
        citation="Une fleur dit parfois ce que les mots n’osent pas.", contact_titre="Parlons de votre bouquet"),
    "bijou": dict(
        accroche="L’éclat des belles choses, choisies avec soin", sous_titre="Une maison où l’on prend le temps de choisir, de comparer et d’être conseillé.",
        esprit_titre="Le goût du détail", esprit_1="Un bijou ou une montre se choisit avec le regard, puis avec le cœur. Ici, on prend le temps d’écouter votre histoire avant de vous présenter une pièce.",
        esprit_2="Conseil, précision et attention : une façon de faire qui laisse à chaque pièce sa juste place dans votre vie.",
        offre_titre="À découvrir en boutique",
        o1_t="Bijoux", o1_d="Une sélection de pièces à porter chaque jour ou à offrir.",
        o2_t="Montres", o2_d="Des garde-temps choisis pour leur élégance et leur précision.",
        o3_t="Cadeaux", o3_d="Des idées pour marquer une occasion, avec un conseil personnalisé.",
        exp_titre="Des services sur demande", e1_t="Conseil personnalisé", e1_d="Un échange pour trouver la pièce qui vous ressemble.",
        e2_t="Entretien et réparation", e2_d="Renseignez-vous en boutique sur ce qui est possible pour votre pièce.",
        e3_t="Gravure et sur-mesure", e3_d="Un projet particulier ? Parlons-en, nous verrons ce qui peut se faire.",
        citation="Le temps passe, l’éclat demeure.", contact_titre="Passez nous voir"),
    "table": dict(
        accroche="Le plaisir de se mettre à table", sous_titre="Une maison où l’on prend le temps, au rythme des saisons.",
        esprit_titre="Une maison, un accueil", esprit_1="Ici, on aime que les choses soient simples et bien faites : un accueil sincère, des saveurs qui suivent les saisons, le goût de partager.",
        esprit_2="Que vous veniez pour une pause, un repas ou un moment à part, l’idée reste la même : que vous vous sentiez bien.",
        offre_titre="Ce que vous trouverez ici",
        o1_t="Les saveurs de saison", o1_d="Une cuisine qui change avec ce que chaque saison apporte.",
        o2_t="L’accueil", o2_d="Un lieu chaleureux, où l’on prend le temps.",
        o3_t="Les moments à partager", o3_d="Pour un repas, une occasion ou une simple envie de se retrouver.",
        exp_titre="Avant de venir", e1_t="Nous écrire", e1_d="Dites-nous quand vous souhaitez venir : nous vous répondrons.",
        e2_t="Venir", e2_d="Les informations pratiques et l’itinéraire se trouvent juste en dessous.",
        e3_t="Profiter", e3_d="Le reste est l’affaire de la maison.",
        citation="On se souvient surtout des moments à table.", contact_titre="Venir nous voir"),
    "atelier": dict(
        accroche="Des pièces pensées, faites avec soin", sous_titre="Un atelier où chaque pièce se travaille avec patience et précision.",
        esprit_titre="La main et la matière", esprit_1="Dans cet atelier, tout part de la matière et du geste. On prend le temps d’imaginer, d’essayer, de recommencer jusqu’à ce que la pièce soit juste.",
        esprit_2="Chaque projet est une conversation : vos envies, nos savoir-faire, et un résultat qui n’existe nulle part ailleurs.",
        offre_titre="Ce que nous faisons",
        o1_t="Pièces uniques", o1_d="Des créations pensées une à une, avec soin.",
        o2_t="Sur mesure", o2_d="Un projet particulier ? Nous le construisons avec vous.",
        o3_t="Conseil", o3_d="Un regard professionnel pour choisir, adapter ou imaginer.",
        exp_titre="Notre manière de travailler", e1_t="Écouter", e1_d="Comprendre votre besoin, votre lieu, votre goût.",
        e2_t="Imaginer", e2_d="Proposer, ajuster, choisir ensemble les matières et les formes.",
        e3_t="Réaliser", e3_d="Fabriquer la pièce avec le temps qu’il faut.",
        citation="Ce qui est fait à la main se reconnaît.", contact_titre="Parlons de votre projet"),
}

# Longueur maximale de chaque texte écrit par l'IA.
LIMITES = dict(accroche=64, sous_titre=170, esprit_titre=56, esprit_1=340, esprit_2=300, offre_titre=44,
               o1_t=28, o1_d=150, o2_t=28, o2_d=150, o3_t=28, o3_d=150, exp_titre=50,
               e1_t=28, e1_d=140, e2_t=28, e2_d=140, e3_t=28, e3_d=140, citation=100, contact_titre=48)

# Tout ce qui ressemble à un fait invente est refusé : on retombe alors sur le texte de secours.
RISQUE = re.compile(r"\d|depuis|fond[ée]|génération|famil|primé|médaille|récompens|étoil|\blabel|meilleur|numéro|leader|"
                    r"authentique depuis|seul|unique au|certifi|bio\b|http|www|@|<|>", re.I)


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def esc(s):
    return _html.escape(str(s or ""), quote=True)


# Variantes par secteur : certains secteurs partagent un modèle mais ne doivent pas en garder
# les éléments propres à un autre métier (pas de configurateur de bague pour un coiffeur,
# pas de « domaine » ni de saisons de la vigne pour une cave en ville).
VARIANTES = {
    "caves à vin et bars à vin": dict(
        nav=[("esprit", "La cave"), ("offre", "La sélection"), ("visite", "Venir")], cta_hero="Découvrir la cave",
        retirer=["saisons"], marquee=["Sélection", "Conseil", "Dégustation", "Terroirs", "Partage"],
        remplacer=[("L’esprit du domaine", "L’esprit de la cave"), ("Au domaine", "À la cave")],
        indice="cave à vins ou bar à vins en ville : sélection de bouteilles, conseil, dégustation, convivialité. Ce n'est PAS un domaine viticole : pas de vignes, pas de chai, pas de vendanges. Pas de nom de vin, de cépage, d'appellation ni de prix.",
        kit=dict(tuiles_eyebrow="Venir", tuiles_lead="Trois temps simples pour trouver la bouteille qui vous ressemble.",
                 cta_eyebrow="À la cave", cta_titre="Passez nous voir.", cta_texte="Une bouteille à offrir, un conseil, une envie de découvrir : écrivez-nous ou poussez la porte."),
        defauts=dict(accroche="Des bouteilles choisies, des conseils sincères", sous_titre="Une cave où l’on prend le temps de choisir, de goûter et d’échanger.",
                     esprit_titre="Une cave, un regard", esprit_1="Chaque bouteille a été choisie pour une raison : un goût, une histoire, une rencontre. Ici, on aime en parler simplement, sans jargon.",
                     esprit_2="Que vous cherchiez un vin pour ce soir ou un cadeau qui marque, nous vous aidons à trouver la bonne bouteille.",
                     offre_titre="Ce que vous trouverez ici", o1_t="La sélection", o1_d="Des vins choisis avec soin, à découvrir au fil des visites.",
                     o2_t="Le conseil", o2_d="Un échange pour trouver la bouteille qui correspond à l’occasion.",
                     o3_t="Les moments", o3_d="Un lieu où l’on se retrouve, simplement, autour d’un verre.",
                     exp_titre="Venir à la cave", e1_t="Nous parler", e1_d="Une occasion, un plat, un budget : quelques mots suffisent pour commencer.",
                     e2_t="Goûter", e2_d="Découvrir, comparer, se laisser surprendre, à votre rythme.",
                     e3_t="Repartir avec", e3_d="La bonne bouteille, et l’envie de revenir.", citation="Un bon vin se partage.", contact_titre="Venir nous voir")),
    "instituts de beauté et coiffeurs": dict(
        visuel="orbe", icones=("bulle", "etoile", "coeur"),
        nav=[("esprit", "La maison"), ("offre", "Les soins"), ("services", "Votre visite")], cta_hero="Prendre rendez-vous", cta_cible="contact",
        retirer=["sur-mesure"], marquee=["Écoute", "Soin", "Précision", "Bien-être", "Élégance"],
        remplacer=[(">En boutique<", ">Au salon<"), (">Sur demande<", ">Votre visite<")],
        objets=["Un rendez-vous", "Une question sur une prestation", "Un conseil", "Autre demande"],
        texte_contact="Pour un rendez-vous, un conseil ou une question, écrivez-nous ou passez nous voir.",
        indice="salon de coiffure, barbier ou institut de beauté : accueil, écoute, soins, gestes précis, conseil, moment pour soi. Pas de marque de produit, de prix ni de nom de soin précis.",
        kit=dict(tuiles_eyebrow="Votre visite", tuiles_lead="Un moment pour vous, du premier mot à la touche finale.",
                 cta_eyebrow="Rendez-vous", cta_titre="Prenez un moment pour vous.", cta_texte="Pour réserver ou poser une question, un simple message suffit."),
        defauts=dict(accroche="Un moment pour soi, entre de bonnes mains", sous_titre="Un lieu où l’on prend le temps de vous écouter avant de prendre soin de vous.",
                     esprit_titre="L’écoute avant le geste", esprit_1="Chaque visite commence par un échange : vos envies, vos habitudes, ce qui vous ressemble. Le geste vient ensuite, précis et attentif.",
                     esprit_2="Ici, on aime que vous repartiez en vous sentant bien, simplement.", offre_titre="Nos prestations",
                     o1_t="Le soin", o1_d="Des prestations réalisées avec attention et précision.", o2_t="Le conseil", o2_d="Un regard professionnel pour trouver ce qui vous va.",
                     o3_t="Le moment", o3_d="Un temps calme, rien que pour vous.", exp_titre="Votre visite", e1_t="L’accueil", e1_d="Un échange pour comprendre vos attentes.",
                     e2_t="Le soin", e2_d="Des gestes sûrs, à votre rythme.", e3_t="La touche finale", e3_d="Des conseils pour prolonger l’effet chez vous.",
                     citation="Prendre soin de soi n’est jamais du temps perdu.", contact_titre="Prendre rendez-vous")),
    "boutiques de mode et maroquinerie": dict(
        visuel="orbe", icones=("bulle", "etoile", "coeur"),
        nav=[("esprit", "La boutique"), ("offre", "Les pièces"), ("services", "Le conseil")], cta_hero="Découvrir la boutique", cta_cible="offre",
        retirer=["sur-mesure"], marquee=["Style", "Matières", "Conseil", "Allure", "Élégance"],
        remplacer=[(">Sur demande<", ">Le conseil<")],
        indice="boutique de mode ou de maroquinerie indépendante : pièces choisies, matières, conseil, style. Pas de marque, de prix ni de produit précis.",
        kit=dict(tuiles_eyebrow="Le conseil", tuiles_lead="Un accompagnement attentif pour trouver la pièce qui vous ressemble.",
                 cta_eyebrow="En boutique", cta_titre="Venez essayer.", cta_texte="Pour une question, un conseil ou une pièce à mettre de côté, écrivez-nous."),
        defauts=dict(o1_t="Les pièces", o1_d="Une sélection choisie pour son style et sa qualité.", o2_t="Les matières", o2_d="Des matières que l’on aime toucher et porter.",
                     o3_t="Les idées cadeaux", o3_d="De quoi faire plaisir, avec un conseil personnalisé.")),
    "traiteurs et photographes": dict(
        nav=[("esprit", "La maison"), ("carte", "Prestations"), ("plus", "À savoir")], retirer=["moment"],
        indice="traiteur événementiel ou photographe : événements, réceptions, mariages, sur mesure, écoute, organisation. Pas de nom de client, de plat précis ni de prix.",
        kit=dict(cta_eyebrow="Votre événement", cta_titre="Parlons de votre événement.", cta_texte="Une date, un lieu, une envie : écrivez-nous, nous vous répondrons.")),
    "pâtissiers, chocolatiers, épiceries fines": dict(
        nav=[("esprit", "La maison"), ("carte", "À découvrir"), ("plus", "À savoir")], retirer=["moment"],
        marquee=["Gourmandise", "Saisons", "Savoir-faire", "Partage", "Douceur"],
        kit=dict(cta_eyebrow="La boutique", cta_titre="Une envie gourmande ?", cta_texte="Une commande, une occasion, une question : écrivez-nous ou passez nous voir.")),
    "plombiers, électriciens et artisans du bâtiment": dict(
        icones=("repere", "calendrier", "bulle"),
        nav=[("esprit", "L’entreprise"), ("realisations", "Chantiers"), ("offre", "Services"), ("demarche", "Intervention")],
        cta_hero="Demander un devis", cta_cible="contact",
        marquee=["Dépannage", "Installation", "Rénovation", "Devis", "Proximité"],
        remplacer=[("Un espace pour <em>vos pièces</em>", "Vos <em>chantiers</em>"),
                   ("Les cadres ci-dessous attendent vos photos : chaque création y trouvera sa place.", "Les cadres ci-dessous attendent les photos de vos chantiers.")],
        objets=["Un devis", "Un dépannage", "Une rénovation", "Autre demande"],
        texte_contact="Une panne, un projet, une question ? Décrivez-nous votre besoin, nous vous rappelons.",
        indice="artisan du bâtiment (plombier, électricien, chauffagiste, couvreur, peintre, carreleur) : dépannage, installation, rénovation, devis clair, travail propre, proximité. Pas de prix, pas de délai chiffré, pas de marque, pas de certification ni de label.",
        kit=dict(tuiles_eyebrow="Votre intervention", tuiles_lead="Une intervention simple et claire, de l’appel au travail terminé.",
                 cta_eyebrow="Votre projet", cta_titre="Un devis, une panne ?", cta_texte="Décrivez-nous votre besoin en quelques mots : nous vous rappelons pour en parler."),
        defauts=dict(accroche="Un travail propre, un devis clair", sous_titre="Dépannage, installation et rénovation, avec un interlocuteur qui vous explique tout.",
                     esprit_titre="Un artisan près de chez vous", esprit_1="Chaque intervention commence par écouter et regarder. Vous savez ce qui sera fait, pourquoi, et comment, avant que le travail commence.",
                     esprit_2="Nous laissons les lieux propres et nous restons joignables après le chantier.",
                     offre_titre="Nos services", o1_t="Dépannage", o1_d="Une panne, une fuite, un souci : nous intervenons et nous expliquons.",
                     o2_t="Installation", o2_d="Des équipements neufs, posés avec soin et dans les règles.",
                     o3_t="Rénovation", o3_d="Votre projet de rénovation, étudié avec vous du début à la fin.",
                     exp_titre="Comment se passe une intervention", e1_t="Vous nous contactez", e1_d="Quelques mots sur votre besoin, une photo si vous le pouvez.",
                     e2_t="Nous vous proposons", e2_d="Un diagnostic et un devis clair, sans surprise.",
                     e3_t="Nous intervenons", e3_d="Un travail soigné, un chantier laissé propre.",
                     citation="Un travail bien fait se voit longtemps.", contact_titre="Parlons de votre besoin")),
    "poseurs de sols, parqueteurs et menuisiers": dict(
        icones=("repere", "calendrier", "bulle"),
        nav=[("esprit", "L’entreprise"), ("realisations", "Réalisations"), ("offre", "Savoir-faire"), ("demarche", "Votre projet")],
        cta_hero="Demander un devis", cta_cible="contact",
        marquee=["Parquet", "Sols", "Murs", "Menuiseries", "Finitions"],
        remplacer=[("Un espace pour <em>vos pièces</em>", "Vos <em>réalisations</em>"),
                   ("Les cadres ci-dessous attendent vos photos : chaque création y trouvera sa place.", "Les cadres ci-dessous attendent les photos de vos chantiers : sols posés, murs, menuiseries.")],
        objets=["Un devis", "Pose de sol", "Menuiserie", "Autre demande"],
        texte_contact="Un sol à poser, une pièce à rénover, une menuiserie à changer ? Décrivez-nous votre projet, nous vous rappelons.",
        indice="entreprise de pose de revêtements de sols et de murs (parquet, sols souples, carrelage, revêtements muraux) et de menuiseries bois et PVC : conseil sur les matériaux, préparation du support, pose soignée, finitions, rénovation, devis clair. Pas de prix, pas de délai chiffré, pas de marque, pas de certification ni de label, pas d'année de création.",
        kit=dict(tuiles_eyebrow="Votre projet", tuiles_lead="De la première visite à la dernière finition, un projet suivi simplement.",
                 cta_eyebrow="Votre projet", cta_titre="Un sol, un mur, une menuiserie ?", cta_texte="Décrivez-nous votre projet en quelques mots : nous vous rappelons pour en parler."),
        defauts=dict(accroche="Des sols et des menuiseries posés avec soin", sous_titre="Revêtements de sols et de murs, menuiseries bois et PVC : un savoir-faire de pose, du conseil à la finition.",
                     esprit_titre="Le soin du détail, du support à la finition", esprit_1="Un beau sol commence bien avant la pose : nous prenons le temps de regarder votre pièce, le support et vos usages pour vous conseiller le bon matériau.",
                     esprit_2="Ensuite vient la pose, propre et précise, puis les finitions qui font la différence. Nous laissons le chantier net.",
                     offre_titre="Notre savoir-faire", o1_t="Revêtements de sols", o1_d="Parquet, sols souples et autres revêtements, posés sur un support bien préparé.",
                     o2_t="Revêtements de murs", o2_d="Des murs habillés avec soin, en accord avec vos sols et votre intérieur.",
                     o3_t="Menuiseries bois et PVC", o3_d="Des menuiseries choisies avec vous et posées dans les règles.",
                     exp_titre="Comment se passe votre projet", e1_t="La visite", e1_d="Nous venons voir la pièce, le support, et nous écoutons vos envies.",
                     e2_t="Le devis", e2_d="Une proposition claire, avec les matériaux conseillés et les étapes.",
                     e3_t="La pose", e3_d="Un travail précis, des finitions soignées, un chantier laissé propre.",
                     citation="Un sol bien posé se remarque chaque jour.", contact_titre="Parlons de votre projet")),
    "garages et carrosseries indépendants": dict(
        icones=("repere", "calendrier", "bulle"),
        nav=[("esprit", "Le garage"), ("offre", "Services"), ("demarche", "Rendez-vous")],
        cta_hero="Prendre rendez-vous", cta_cible="contact",
        marquee=["Entretien", "Réparation", "Carrosserie", "Devis", "Proximité"],
        remplacer=[("Un espace pour <em>vos pièces</em>", "L’<em>atelier</em>"),
                   ("Les cadres ci-dessous attendent vos photos : chaque création y trouvera sa place.", "Les cadres ci-dessous attendent les photos de votre atelier et de vos réparations.")],
        objets=["Un rendez-vous", "Un devis", "Une panne", "Autre demande"],
        texte_contact="Un entretien, une panne, un devis ? Dites-nous le modèle et le souci, nous vous rappelons.",
        indice="garage ou carrosserie indépendant : entretien, réparation, carrosserie, diagnostic, devis clair avant travaux, prise de rendez-vous. Pas de prix, pas de délai chiffré, pas de marque automobile, pas d'agrément ni de label, pas d'année de création.",
        kit=dict(tuiles_eyebrow="Votre rendez-vous", tuiles_lead="De la demande à la remise des clés, tout est simple et expliqué.",
                 cta_eyebrow="Votre véhicule", cta_titre="Un entretien, une panne ?", cta_texte="Décrivez-nous le souci en quelques mots : nous vous proposons un rendez-vous."),
        defauts=dict(accroche="Votre voiture entre de bonnes mains", sous_titre="Entretien, réparation et carrosserie, avec un devis clair avant chaque intervention.",
                     esprit_titre="Un garage près de chez vous", esprit_1="Nous prenons le temps de regarder votre véhicule et de vous expliquer ce qu'il faut faire, et pourquoi.",
                     esprit_2="Vous validez le devis avant les travaux : pas de surprise au moment de payer.",
                     offre_titre="Nos services", o1_t="Entretien", o1_d="Révision, vidange, freins, pneus : l'entretien courant de votre véhicule.",
                     o2_t="Réparation", o2_d="Un diagnostic, puis une réparation expliquée et validée avec vous.",
                     o3_t="Carrosserie", o3_d="Rayures, chocs, pièces abîmées : votre carrosserie remise en état.",
                     exp_titre="Comment ça se passe", e1_t="Vous nous contactez", e1_d="Le modèle, le souci, et le moment qui vous arrange.",
                     e2_t="Nous vous proposons", e2_d="Un diagnostic et un devis clair, avant toute intervention.",
                     e3_t="Nous réparons", e3_d="Un travail soigné, et nous vous expliquons ce qui a été fait.",
                     citation="Une voiture bien entretenue vous le rend chaque jour.", contact_titre="Prenons rendez-vous")),
    "toiletteurs pour chiens": dict(
        icones=("repere", "calendrier", "bulle"),
        nav=[("esprit", "Le salon"), ("offre", "Soins"), ("demarche", "Rendez-vous")],
        cta_hero="Prendre rendez-vous", cta_cible="contact",
        marquee=["Bain", "Coupe", "Brossage", "Douceur", "Rendez-vous"],
        remplacer=[("Un espace pour <em>vos pièces</em>", "Nos <em>pensionnaires</em>"),
                   ("Les cadres ci-dessous attendent vos photos : chaque création y trouvera sa place.", "Les cadres ci-dessous attendent les photos des chiens passés au salon.")],
        objets=["Un rendez-vous", "Une question", "Autre demande"],
        texte_contact="La race, la taille, le soin souhaité : écrivez-nous, nous vous proposons un créneau.",
        indice="salon de toilettage pour chiens (et parfois chats) : bain, coupe, brossage, soins, douceur, patience, prise de rendez-vous. Pas de prix, pas de durée chiffrée, pas de marque de produit, pas de diplôme ni de label, pas d'année de création.",
        kit=dict(tuiles_eyebrow="Votre rendez-vous", tuiles_lead="Un créneau, un soin adapté, et votre compagnon repart tout beau.",
                 cta_eyebrow="Votre compagnon", cta_titre="Un bain, une coupe ?", cta_texte="Dites-nous la race et le soin souhaité : nous vous proposons un créneau."),
        defauts=dict(accroche="Des soins tout en douceur pour votre compagnon", sous_titre="Bain, coupe et brossage, dans le calme et avec patience.",
                     esprit_titre="Un salon où votre chien est à l'aise", esprit_1="Chaque chien est différent : nous prenons le temps de faire connaissance avant les soins.",
                     esprit_2="Les gestes sont doux, le rythme est le sien. Il repart propre et détendu.",
                     offre_titre="Nos soins", o1_t="Bain", o1_d="Un bain adapté au pelage et à la peau de votre chien.",
                     o2_t="Coupe", o2_d="Une coupe selon la race, ou selon vos envies.",
                     o3_t="Brossage et finitions", o3_d="Démêlage, brossage et petits soins pour finir en beauté.",
                     exp_titre="Comment se passe un rendez-vous", e1_t="Vous réservez", e1_d="La race, la taille, le soin souhaité, et le créneau qui vous arrange.",
                     e2_t="Nous nous occupons de lui", e2_d="Des soins doux, à son rythme.",
                     e3_t="Vous le récupérez", e3_d="Propre, beau et détendu.",
                     citation="Un chien bien dans son poil, c'est un chien heureux.", contact_titre="Réservons un créneau")),
    "services à domicile sur devis": dict(
        icones=("repere", "calendrier", "bulle"),
        nav=[("esprit", "L’entreprise"), ("offre", "Services"), ("demarche", "Votre demande")],
        cta_hero="Demander un devis", cta_cible="contact",
        marquee=["Jardin", "Entretien", "Petits travaux", "Devis", "Proximité"],
        remplacer=[("Un espace pour <em>vos pièces</em>", "Nos <em>interventions</em>"),
                   ("Les cadres ci-dessous attendent vos photos : chaque création y trouvera sa place.", "Les cadres ci-dessous attendent les photos de vos interventions.")],
        objets=["Un devis", "Une intervention", "Autre demande"],
        texte_contact="Un jardin à entretenir, un nettoyage, des petits travaux ? Décrivez-nous votre besoin, nous vous envoyons un devis.",
        indice="entreprise de services à domicile (jardinage, entretien, nettoyage, petits travaux ou déménagement selon le nom) : intervention chez le client, devis clair, travail soigné, proximité. Pas de prix, pas de délai chiffré, pas de crédit d'impôt, pas d'agrément ni de label, pas d'année de création.",
        kit=dict(tuiles_eyebrow="Votre demande", tuiles_lead="De la demande au travail terminé, un service simple et clair.",
                 cta_eyebrow="Votre besoin", cta_titre="Besoin d’un coup de main ?", cta_texte="Décrivez-nous votre besoin en quelques mots : nous vous envoyons un devis."),
        defauts=dict(accroche="On s'occupe de tout, chez vous", sous_titre="Des interventions à domicile, avec un devis clair avant de commencer.",
                     esprit_titre="Un service près de chez vous", esprit_1="Nous venons chez vous, nous regardons ce qu'il faut faire et nous vous proposons un devis simple.",
                     esprit_2="Le travail est fait avec soin, et nous laissons les lieux propres.",
                     offre_titre="Nos services", o1_t="Entretien", o1_d="Un entretien régulier ou ponctuel, selon vos besoins.",
                     o2_t="Interventions", o2_d="Les travaux que vous n'avez pas le temps de faire, faits avec soin.",
                     o3_t="Sur mesure", o3_d="Une demande particulière ? Parlons-en, nous trouvons une solution.",
                     exp_titre="Comment ça se passe", e1_t="Vous nous écrivez", e1_d="Quelques mots sur votre besoin, une photo si vous le pouvez.",
                     e2_t="Nous vous proposons", e2_d="Un devis clair, sans surprise.",
                     e3_t="Nous intervenons", e3_d="Un travail soigné, chez vous, au moment convenu.",
                     citation="Le travail bien fait, c'est celui qu'on n'a pas à refaire.", contact_titre="Parlons de votre besoin")),
}

# 14 nov. 2026 : nouveaux métiers du recentrage, habillés comme le métier le plus proche.
ALIAS_SECTEURS = {
    "charpentiers, couvreurs et maçons": "plombiers, électriciens et artisans du bâtiment",
    "plombiers, électriciens et chauffagistes": "plombiers, électriciens et artisans du bâtiment",
    "peintres, plaquistes, carreleurs et menuisiers alu": "plombiers, électriciens et artisans du bâtiment",
    "paysagistes et créateurs de jardins": "architectes, paysagistes, designers",
    "ébénistes et artisans du bois": "artisans d'art",
    # 15 nov. 2026 : métiers à gros chantiers ajoutés au profil du bon client (cible.py).
    "cuisinistes et salles de bain": "décorateurs, antiquaires, galeries",
    "piscinistes et pergolas": "architectes, paysagistes, designers",
    "serruriers et vitriers": "plombiers, électriciens et artisans du bâtiment",
}
for _n, _o in ALIAS_SECTEURS.items():
    for _d in (SECTEURS, VARIANTES):
        if _o in _d and _n not in _d:
            _d[_n] = _d[_o]


# Visuel du bandeau pour les secteurs du modèle « bijou » qui ne vendent pas de bijoux : une perle de verre.
ORBE_SVG = ('<svg viewBox="0 0 300 300" role="img" aria-label="Sphère de verre illustrée"><defs>'
            '<radialGradient id="ob1" cx=".35" cy=".3" r=".75"><stop offset="0" style="stop-color:var(--g1)"/>'
            '<stop offset=".45" style="stop-color:var(--g2)"/><stop offset=".8" style="stop-color:var(--g4)"/><stop offset="1" style="stop-color:var(--g5)"/></radialGradient>'
            '<radialGradient id="ob2" cx=".5" cy=".5" r=".5"><stop offset=".7" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></radialGradient>'
            '<linearGradient id="ob3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            '<ellipse cx="150" cy="268" rx="70" ry="10" fill="#000" opacity=".25"/>'
            '<circle cx="150" cy="140" r="104" fill="url(#ob1)"/><circle cx="150" cy="140" r="104" fill="url(#ob2)"/>'
            '<ellipse cx="118" cy="92" rx="46" ry="28" fill="url(#ob3)" transform="rotate(-28 118 92)"/>'
            '<circle class="reflet" cx="196" cy="186" r="7"/><circle class="reflet r2" cx="88" cy="160" r="4"/></svg>')


def variante(secteur):
    return VARIANTES.get(secteur, {})


def famille_de(secteur):
    return SECTEURS.get(secteur, ("atelier", "Commerce", "LocalBusiness", False))


def choisir_theme(nom, famille):
    noms = sorted(THEMES[famille])
    n = int(hashlib.sha1(norm(nom).encode()).hexdigest(), 16)
    return noms[n % len(noms)]


def consigne_textes(secteur, faits):
    fam, _, _, _ = famille_de(secteur)
    cles = ", ".join('"%s" (%d signes max)' % (k, v) for k, v in LIMITES.items())
    return (
        "Tu écris les textes du site vitrine d'un commerce, pour une clientèle exigeante. Style : sobre, élégant, précis, jamais pompeux. "
        "Vouvoiement ou formulation neutre. Français impeccable. Phrases courtes.\n"
        "Contexte du métier : " + variante(secteur).get("indice", FAMILLES[fam]["indice"]) + "\n"
        "RÈGLE ABSOLUE : tu ne connais que la fiche fournie. N'invente RIEN : aucun chiffre, aucune date, aucune année, aucun prix, "
        "aucun nom de personne, de plat, de vin, de produit, aucune récompense, aucun avis, aucune ancienneté, aucune affirmation sur "
        "la famille ou l'histoire du lieu, aucun superlatif (« meilleur », « unique »). Écris seulement des phrases vraies pour n'importe quel "
        "commerce de ce métier, avec quelques mots du lieu (la ville) si elle est connue.\n"
        "Les textes ne contiennent ni chiffre, ni lien, ni balise.\n"
        "Réponds uniquement avec un objet JSON ayant exactement ces clés : " + cles + ".\n"
        "Rôles : accroche = phrase courte sous le nom ; sous_titre = une phrase d'accueil ; esprit_titre/esprit_1/esprit_2 = présentation du lieu ; "
        "offre_titre + o1..o3 = trois choses que le commerce propose (titre court + une phrase) ; exp_titre + e1..e3 = trois étapes ou services "
        "(titre court + une phrase) ; citation = une courte maxime sur le métier, non attribuée ; contact_titre = titre de la section contact."
    )


def valider_textes(brut, famille, secteur=None):
    """Garde seulement les textes propres et prudents ; sinon le texte de secours."""
    sortie = dict(DEFAUTS[famille])
    sortie.update(variante(secteur).get("defauts", {}))
    refuses = []
    if not isinstance(brut, dict):
        return sortie, list(LIMITES)
    for k, lim in LIMITES.items():
        v = brut.get(k)
        if not isinstance(v, str):
            refuses.append(k)
            continue
        v = " ".join(v.split()).strip(" \"«»")
        if len(v) < 6 or RISQUE.search(v):
            refuses.append(k)
            continue
        if len(v) > lim:
            v = v[:lim].rsplit(" ", 1)[0].rstrip(",;:—-") + ("" if v[:lim].rstrip().endswith(".") else "")
        sortie[k] = v
    return sortie, refuses


def _initiale(nom):
    m = re.sub(r"^(?:le|la|les|l['’]|à l['’]|au|aux|chez)\s*", "", str(nom).strip(), flags=re.I)
    for c in m or nom:
        if c.isalpha():
            return c.upper()
    return "·"


def _ville_courte(f):
    return str(f.get("ville") or "").strip()


def _coord(f):
    out = []
    adr = str(f.get("adresse") or "").strip()
    if adr:
        out.append("<li><small>Adresse</small><span>%s</span></li>" % esc(adr))
    tel = str(f.get("telephone") or "").strip()
    if tel:
        out.append('<li><small>Téléphone</small><a href="tel:%s">%s</a></li>' % (esc(re.sub(r"[^\d+]", "", tel)), esc(tel)))
    mail = str(f.get("email") or "").strip()
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", mail):
        out.append('<li><small>Email</small><a href="mailto:%s">%s</a></li>' % (esc(mail), esc(mail)))
    insta = re.sub(r"^https?://(www\.)?instagram\.com/", "", str(f.get("instagram") or "")).split("/")[0].split("?")[0].lstrip("@")
    if len(insta) > 1 and re.fullmatch(r"[\w.]+", insta):
        out.append('<li><small>Instagram</small><a href="https://www.instagram.com/%s/" target="_blank" rel="noopener">@%s</a></li>' % (esc(insta), esc(insta)))
    fb = str(f.get("facebook") or "").strip()
    if re.match(r"https?://(www\.|m\.)?facebook\.com/", fb):
        out.append('<li><small>Facebook</small><a href="%s" target="_blank" rel="noopener">Page Facebook</a></li>' % esc(fb))
    return "\n".join(out) or "<li><small>Contact</small><span>Écrivez-nous via le formulaire ci-contre.</span></li>"


def _jsonld(f, type_ld):
    d = {"@context": "https://schema.org", "@type": type_ld, "name": f.get("nom", "")}
    if f.get("adresse"):
        d["address"] = {"@type": "PostalAddress", "streetAddress": f["adresse"], "addressCountry": "FR"}
    if f.get("telephone"):
        d["telephone"] = f["telephone"]
    if f.get("email"):
        d["email"] = f["email"]
    return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def _texte_rond(nom, ville):
    """Texte qui fait le tour de l'assiette ; le navigateur l'étire pour boucler exactement."""
    unite = nom.upper() + " · " + ((ville.upper() + " · ") if ville else "")
    s = unite
    while len(s) + len(unite) <= 64:
        s += unite
    return s[:90]


def _galerie(lire, photos, etiquette, section_id, eyebrow, titre):
    """Section de photos d'illustration (4 au maximum), avec le nom des photographes."""
    figs, credits, vus = [], [], []
    for i, ph in enumerate(photos[:4]):
        src = ph["src"] if i == 0 else ph.get("src_petit") or ph["src"]
        figs.append('<figure class="g g%d reveal"%s><img src="%s" alt="%s" loading="%s" decoding="async" referrerpolicy="no-referrer"></figure>'
                    % (i + 1, (' style="--d:%.2fs"' % (i * .08)) if i else "", esc(src),
                       esc("Photo d’illustration · " + etiquette), "eager" if i == 0 else "lazy"))
        if ph.get("auteur") not in vus:
            vus.append(ph.get("auteur"))
            credits.append('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>'
                           % (esc(ph.get("lien") or "#"), esc(ph.get("auteur") or "photographe")))
    sources = sorted({str(ph.get("source") or "").split(",")[0] for ph in photos[:4]} - {""})
    if len(figs) < 3:
        return ""
    return (lire("_galerie.html").replace("{{galerie_id}}", section_id).replace("{{galerie_eyebrow}}", esc(eyebrow))
            .replace("{{galerie_titre}}", titre).replace("{{galerie_photos}}", "".join(figs))
            .replace("{{galerie_credits}}", ", ".join(credits) + ((" sur " + esc(" et ".join(sources))) if sources else "")))


def fabriquer(secteur, faits, textes, photos=None):
    """Renvoie le HTML complet du site : modèle de la famille + thème + textes (+ photos d'illustration)."""
    fam, etiquette, type_ld, alcool = famille_de(secteur)
    theme_nom = choisir_theme(faits.get("nom", ""), fam)
    th = THEMES[fam][theme_nom]
    nom = str(faits.get("nom", "")).strip()
    ville = _ville_courte(faits)
    var = variante(secteur)
    txt = dict(DEFAUTS[fam])
    txt.update(var.get("defauts", {}))
    txt.update({k: v for k, v in (textes or {}).items() if k in LIMITES})
    cfg = dict(FAMILLES[fam])
    cfg.update({k: var[k] for k in ("nav", "cta_hero", "objets", "texte_contact") if k in var})
    base = DOSSIER
    lire = lambda n: (base / n).read_text("utf-8")

    adresse = str(faits.get("adresse") or "").strip()
    recherche = adresse or (nom + " " + ville).strip()
    maps = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(recherche)
    css_vars = ":root{" + "".join("--%s:%s;" % (k, v) for k, v in th["vars"].items()) \
        + "--f-titre:%s;--f-texte:%s;" % (th["titre"], th["texte"]) + ("--r:0px;" if "r" not in th["vars"] else "") + "}"
    initiale = _initiale(nom)
    favicon = ("data:image/svg+xml," + urllib.parse.quote(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="%s"/>'
        '<text x="32" y="44" text-anchor="middle" font-family="Georgia,serif" font-size="38" fill="%s">%s</text></svg>'
        % (th["vars"]["accent"], th["vars"].get("on-accent", "#fff"), esc(initiale))))
    titre_page = "%s — %s" % (nom, etiquette) + ((" · " + ville) if ville else "")
    desc = ("%s. %s" % (txt["accroche"].rstrip("."), txt["sous_titre"]))[:200]
    head = (
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex, nofollow">'
        "<title>%s</title><meta name=\"description\" content=\"%s\">"
        '<meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:locale" content="fr_FR"><meta name="theme-color" content="%s">'
        '<link rel="icon" href="%s">'
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?%s&display=swap">%s'
        % (esc(titre_page), esc(desc), esc(titre_page), esc(desc), th["vars"]["bg"], favicon, th["gf"], _jsonld(faits, type_ld)))

    nav = "".join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in cfg["nav"])
    kit = dict(KIT[fam])
    kit.update(var.get("kit", {}))
    tel = str(faits.get("telephone") or "").strip()
    tel_lien = re.sub(r"[^\d+]", "", tel)
    puces = ['<span class="puce"><i></i>%s</span>' % esc(etiquette)]
    if ville:
        puces.append('<span class="puce">%s</span>' % esc(ville))
    hero_fx = lire("_hero_fx.html").replace("{{puces}}", "".join(puces))
    ico = icones(fam, var.get("icones"))
    tuiles = lire("_tuiles.html")
    second = ('<a class="btn ligne" href="tel:%s">Appeler</a>' % esc(tel_lien)) if len(tel_lien) >= 10 else \
             ('<a class="btn ligne" href="%s" target="_blank" rel="noopener">Itinéraire</a>' % esc(maps))
    bloc_cta = lire("_cta.html").replace("{{cta_second}}", second)
    pied_nav = "".join('<li><a href="#%s">%s</a></li>' % (a, esc(l)) for a, l in cfg["nav"]) + '<li><a href="#contact">Contact</a></li>'
    pied_adr = ("<li>%s</li>" % esc(adresse) if adresse else "<li>%s</li>" % esc(ville or "Nouvelle-Aquitaine")) + \
               '<li><a href="%s" target="_blank" rel="noopener">Itinéraire →</a></li>' % esc(maps)
    contacts = []
    if tel:
        contacts.append('<li><a href="tel:%s">%s</a></li>' % (esc(tel_lien), esc(tel)))
    mail = str(faits.get("email") or "").strip()
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", mail):
        contacts.append('<li><a href="mailto:%s">%s</a></li>' % (esc(mail), esc(mail)))
    contacts.append('<li><a href="#contact">Formulaire de contact</a></li>')
    entete = lire("_entete.html").replace("{{nav_liens}}", nav).replace("{{cta}}", "Nous écrire")
    contact = (lire("_contact.html").replace("{{coord_items}}", _coord(faits))
               .replace("{{objets_options}}", "".join("<option>%s</option>" % esc(o) for o in cfg["objets"]))
               .replace("{{contact_texte}}", esc(cfg["texte_contact"])).replace("{{maps_url}}", esc(maps)))
    pied = (lire("_pied.html").replace("{{adresse_mentions}}", (", " + esc(adresse)) if adresse else "")
            .replace("{{pied_nav}}", pied_nav).replace("{{pied_adresse}}", pied_adr).replace("{{pied_contact}}", "".join(contacts))
            .replace("{{alcool}}", '<p class="alcool">L’abus d’alcool est dangereux pour la santé, à consommer avec modération.</p>' if alcool else ""))

    valeurs = {k: esc(v) for k, v in txt.items()}
    valeurs.update({
        "nom": esc(nom), "nom_titre": esc(nom), "initiale": esc(initiale), "ville": esc(ville),
        "hero_eyebrow": esc(etiquette + ((" · " + ville) if ville else "")), "cta_hero": esc(cfg["cta_hero"]), "cta": "Nous écrire",
        "etiq_haut": esc(etiquette), "etiq_bas": esc(ville or "Nouvelle-Aquitaine"),
        "texte_rond": esc(_texte_rond(nom, ville)), "menu_sur": esc(MENU_SUR.get(secteur, "La maison")),
        "contact_texte": esc(cfg["texte_contact"]),
        "ico1": ico[0], "ico2": ico[1], "ico3": ico[2],
    })
    valeurs.update({k: esc(v) for k, v in kit.items()})
    page = lire(fam + ".html")
    for jeton, bloc in (("{{head}}", head), ("{{theme_css}}", css_vars), ("{{css_commun}}", lire("_commun.css")),
                        ("{{js_commun}}", lire("_commun.js")), ("{{entete}}", entete), ("{{hero_fx}}", hero_fx), ("{{tuiles}}", tuiles),
                        ("{{bloc_cta}}", bloc_cta), ("{{contact}}", contact), ("{{pied}}", pied)):
        page = page.replace(jeton, bloc)
    # Variante du secteur : retirer les sections d'un autre métier, adapter les mots du modèle.
    for sid in var.get("retirer", []):
        page = re.sub(r'<section[^>]*\bid="%s"[^>]*>.*?</section>' % re.escape(sid), "", page, count=1, flags=re.S)
        page = page.replace('href="#%s"' % sid, 'href="#%s"' % var.get("cta_cible", "offre"))
    if var.get("cta_cible"):
        page = re.sub(r'(<section class="hero".*?<a class="btn" href=")#[\w-]+', lambda m: m.group(1) + "#" + var["cta_cible"], page, count=1, flags=re.S)
    if var.get("visuel") == "orbe":
        page = re.sub(r'(<div class="gemme-box[^"]*"[^>]*>(?:\s*<div[^>]*></div>)*\s*)<svg.*?</svg>', lambda m: m.group(1) + ORBE_SVG, page, count=1, flags=re.S)
    for a, b in var.get("remplacer", []):
        page = page.replace(a, b)
    if var.get("marquee"):
        mots, sep = var["marquee"], (re.search(r'class="marquee"[^>]*><div><span>[^<]*</span><b>([^<]*)</b>', page) or [None, "✦"])[1]
        bande = "".join("<span>%s</span><b>%s</b>" % (esc(m), sep) for m in mots * 2)
        page = re.sub(r'(<div class="marquee"[^>]*><div>).*?(</div></div>)', lambda m: m.group(1) + bande + m.group(2), page, count=1, flags=re.S)
    # Photos d'illustration : une vraie galerie, au lieu de cadres vides.
    if photos:
        if 'id="realisations"' in page:
            lab = dict(cfg["nav"]).get("realisations", "Réalisations")
            bloc = _galerie(lire, photos, etiquette, "realisations", lab, "Un aperçu <em>en images</em>")
            if bloc:
                page = re.sub(r'<section id="realisations".*?</section>', lambda m: bloc, page, count=1, flags=re.S)
        else:
            bloc = _galerie(lire, photos, etiquette, "galerie", "En images", "L’univers <em>en images</em>")
            if bloc:
                page = re.sub(r'(<section[^>]*\bid="esprit"[^>]*>.*?</section>)', lambda m: m.group(1) + "\n" + bloc, page, count=1, flags=re.S)
    # Les blocs injectés contiennent eux-mêmes des jetons : on les remplit après.
    for k in sorted(valeurs, key=len, reverse=True):
        page = page.replace("{{%s}}" % k, valeurs[k])
    restes = re.findall(r"\{\{[a-z0-9_]+\}\}", page)
    if restes:
        raise ValueError("jetons non remplis : %s" % sorted(set(restes)))
    return page, "%s/%s" % (fam, theme_nom)


# =====================================================================================
# Modèle v2 (octobre 2026) : une mise en page éditoriale sobre, comme celle d'une bonne agence.
# Fini le verre, les halos, les icônes 3D et le bandeau qui défile : une grande photo, de la
# typographie, des filets fins, les infos pratiques en évidence, une vraie carte.
# =====================================================================================

JOURS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
NOMS_JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def _heure(h):
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", h.strip())
    if not m:
        raise ValueError(h)
    hh, mm = int(m.group(1)), m.group(2)
    return "%d h" % hh if mm == "00" else "%d h %s" % (hh, mm)


def horaires_fr(oh):
    """« Mo-Fr 09:00-12:00,14:00-19:00; Sa 09:00-12:30 » -> [("Lundi – vendredi", "9 h – 12 h, 14 h – 19 h"), …].
    Si la ligne est trop compliquée, on renvoie [] (mieux vaut rien qu'une erreur)."""
    oh = str(oh or "").strip()
    if not oh:
        return []
    if oh == "24/7":
        return [("Tous les jours", "24 h/24")]
    semaine = {}
    try:
        for regle in [r.strip() for r in oh.split(";") if r.strip()]:
            if regle.startswith(("PH", "SH")):
                continue  # jours fériés et vacances : on n'en parle pas
            if re.search(r"PH|SH|week|[A-Z][a-z]{2}\b|\[|\"|sunrise|sunset|\+", regle) and not re.match(r"^(?:Mo|Tu|We|Th|Fr|Sa|Su)", regle):
                return []
            m = re.match(r"^((?:(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?,?)+)\s+(.+)$", regle)
            if not m:
                if re.fullmatch(r"\d{1,2}:\d{2}-\d{1,2}:\d{2}(?:,\d{1,2}:\d{2}-\d{1,2}:\d{2})*", regle):
                    m = re.match(r"^()(.+)$", regle)
                    jours = list(range(7))
                else:
                    return []
            else:
                jours = []
                for part in m.group(1).strip(",").split(","):
                    if "-" in part:
                        a, b = [JOURS.index(x) for x in part.split("-")]
                        jours += list(range(a, b + 1)) if a <= b else list(range(a, 7)) + list(range(0, b + 1))
                    else:
                        jours.append(JOURS.index(part))
            plage = m.group(2).strip()
            if plage in ("off", "closed"):
                txt = "Fermé"
            else:
                bouts = []
                for p in plage.split(","):
                    a, b = p.split("-")
                    bouts.append("%s – %s" % (_heure(a), _heure(b)))
                txt = ", ".join(bouts)
            for j in jours:
                semaine[j] = txt
    except Exception:
        return []
    if not semaine:
        return []
    lignes, j = [], 0
    while j < 7:
        txt = semaine.get(j, "Fermé")
        k = j
        while k + 1 < 7 and semaine.get(k + 1, "Fermé") == txt:
            k += 1
        nom = NOMS_JOURS[j].capitalize() if j == k else "%s – %s" % (NOMS_JOURS[j].capitalize(), NOMS_JOURS[k])
        lignes.append((nom, txt))
        j = k + 1
    return lignes


MISE_EN_PAGE = {"domaine": ["plein", "plein", "cadre"], "table": ["plein", "cadre", "plein"], "fleur": ["split", "cadre"],
                "bijou": ["split", "cadre"], "atelier": ["cadre", "split", "plein"]}
# Polices trop « tendance » remplacées par des paires classiques.
REMPLACE_POLICES = {
    "Bricolage+Grotesque": ("family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;1,6..72,300;1,6..72,400&family=Inter:wght@300;400;500",
                            "'Newsreader',Georgia,serif", "'Inter',system-ui,sans-serif"),
}


def _theme_v2(fam, nom, theme=None):
    th = dict(THEMES[fam][theme if theme in THEMES[fam] else choisir_theme(nom, fam)])
    for cle, (gf, titre, texte) in REMPLACE_POLICES.items():
        if cle in th["gf"]:
            th.update(gf=gf, titre=titre, texte=texte)
    return th


def _photo(ph, petit=False, alt="", eager=False):
    src = (ph.get("src_petit") if petit else None) or ph["src"]
    return '<img src="%s" alt="%s" loading="%s" decoding="async" referrerpolicy="no-referrer">' % (
        esc(src), esc(alt), "eager" if eager else "lazy")


def fabriquer(secteur, faits, textes, photos=None, theme=None, mise=None):
    """Renvoie (html, nom du modèle) : modèle v2 + thème de la famille + textes vérifiés + photos d'illustration.
    theme / mise : pour forcer une ambiance et une mise en page (commande « plusieurs maquettes pour un client »)."""
    fam, etiquette, type_ld, alcool = famille_de(secteur)
    th = _theme_v2(fam, faits.get("nom", ""), theme)
    theme_nom = theme if theme in THEMES[fam] else choisir_theme(faits.get("nom", ""), fam)
    nom = str(faits.get("nom", "")).strip()
    ville = _ville_courte(faits)
    var = variante(secteur)
    txt = dict(DEFAUTS[fam])
    txt.update(var.get("defauts", {}))
    txt.update({k: v for k, v in (textes or {}).items() if k in LIMITES})
    cfg = dict(FAMILLES[fam])
    cfg.update({k: var[k] for k in ("nav", "cta_hero", "objets", "texte_contact") if k in var})
    kit = dict(KIT[fam])
    kit.update(var.get("kit", {}))
    lire = lambda n: (DOSSIER / n).read_text("utf-8")
    photos = [p for p in (photos or []) if p.get("src", "").startswith("https://")]

    graine = int(hashlib.sha1(norm(nom).encode()).hexdigest(), 16)
    mise = mise if mise in ("plein", "split", "cadre") else MISE_EN_PAGE.get(fam, ["cadre"])[graine % len(MISE_EN_PAGE.get(fam, ["cadre"]))]
    if not photos:
        mise = "split"
    classes = mise + ("" if photos else " sans-photo")

    adresse = str(faits.get("adresse") or "").strip()
    recherche = adresse or (nom + " " + ville).strip()
    maps = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(recherche)
    tel = str(faits.get("telephone") or "").strip()
    tel_lien = re.sub(r"[^\d+]", "", tel)
    tel_ok = len(tel_lien) >= 10
    mail = str(faits.get("email") or "").strip()
    mail_ok = bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", mail))
    insta = re.sub(r"^https?://(www\.)?instagram\.com/", "", str(faits.get("instagram") or "")).split("/")[0].split("?")[0].lstrip("@")
    insta_ok = len(insta) > 1 and bool(re.fullmatch(r"[\w.]+", insta))
    fb = str(faits.get("facebook") or "").strip()
    fb_ok = bool(re.match(r"https?://(www\.|m\.)?facebook\.com/", fb))
    horaires = horaires_fr(faits.get("horaires"))

    nav_d = dict(cfg["nav"])
    lab_esprit = nav_d.get("esprit", "La maison")
    lab_offre = nav_d.get("offre") or nav_d.get("carte") or "L’offre"
    lab_exp = kit.get("tuiles_eyebrow", "En pratique")
    nav = "".join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in
                  (("esprit", lab_esprit), ("offre", lab_offre), ("experience", lab_exp), ("contact", "Contact")))
    bar_tel = ('<a class="tel" href="tel:%s">%s</a>' % (esc(tel_lien), esc(tel))) if tel_ok else \
              ('<a class="tel" href="mailto:%s">Nous écrire</a>' % esc(mail)) if mail_ok else '<a class="tel" href="#contact">Nous contacter</a>'

    # Boutons d'action : ce que le client fera vraiment (appeler, écrire, venir).
    if tel_ok:
        principal = ('Appeler le %s' % tel, "tel:" + tel_lien)
    elif mail_ok:
        principal = ("Nous écrire", "mailto:" + mail)
    else:
        principal = ("Nous contacter", "#contact")
    cible = "#" + var.get("cta_cible", "esprit") if var.get("cta_cible", "esprit") != "contact" else "#offre"
    secondaire = (cfg["cta_hero"] if var.get("cta_cible") != "contact" else "Découvrir", cible)
    actions_hero = '<div class="actions"><a class="btn" href="%s">%s</a><a class="btn clair" href="%s">%s</a></div>' % (
        esc(principal[1]), esc(principal[0]), esc(secondaire[1]), esc(secondaire[0]))
    lieu = esc(etiquette + ((" · " + ville) if ville else ""))
    alt0 = "Photo d’illustration · " + etiquette
    if mise == "plein":
        hero = ('<section class="hero" aria-label="Accueil"><div class="fond">%s</div><div class="wrap">'
                '<p class="lieu">%s</p><h1>%s</h1><p class="accroche">%s</p>%s</div></section>'
                % (_photo(photos[0], alt=alt0, eager=True), lieu, esc(nom), esc(txt["accroche"]), actions_hero))
    elif mise == "split":
        hero = ('<section class="hero" aria-label="Accueil"><div class="wrap grille"><div class="texte">'
                '<p class="lieu">%s</p><h1>%s</h1><p class="accroche">%s</p>%s</div><div class="photo">%s</div></div></section>'
                % (lieu, esc(nom), esc(txt["accroche"]), actions_hero, _photo(photos[0], alt=alt0, eager=True) if photos else ""))
    else:
        hero = ('<section class="hero" aria-label="Accueil"><div class="wrap"><div class="entete"><div>'
                '<p class="lieu">%s</p><h1>%s</h1></div><div><p class="intro">%s</p>%s</div></div>'
                '<div class="photo">%s</div></div></section>'
                % (lieu, esc(nom), esc(txt["sous_titre"]), actions_hero, _photo(photos[0], alt=alt0, eager=True)))

    # Infos pratiques
    cases = []
    cases.append('<div class="case"><h2>Adresse</h2><p>%s</p><p><a href="%s" target="_blank" rel="noopener">Itinéraire</a></p></div>'
                 % (esc(adresse or ville or "Nouvelle-Aquitaine"), esc(maps)))
    if horaires:
        ouverts = [(j, h) for j, h in horaires if h != "Fermé"] or horaires
        h_txt = "<br>".join("%s : %s" % (esc(j), esc(h)) for j, h in ouverts[:3])
        cases.append('<div class="case"><h2>Horaires</h2><p>%s</p>%s</div>' % (h_txt, '<p><a href="#contact">Tous les horaires</a></p>' if len(ouverts) > 3 else ""))
    else:
        cases.append('<div class="case"><h2>%s</h2><p>%s</p></div>' % (
            "Rendez-vous" if fam in ("bijou", "atelier") else "Horaires",
            "Sur rendez-vous ou aux heures d’ouverture : contactez-nous." if fam in ("bijou", "atelier") else "Contactez-nous pour connaître nos horaires."))
    joindre = []
    if tel_ok:
        joindre.append('<a href="tel:%s">%s</a>' % (esc(tel_lien), esc(tel)))
    if mail_ok:
        joindre.append('<a href="mailto:%s">%s</a>' % (esc(mail), esc(mail)))
    if insta_ok and len(joindre) < 2:
        joindre.append('<a href="https://www.instagram.com/%s/" target="_blank" rel="noopener">@%s</a>' % (esc(insta), esc(insta)))
    cases.append('<div class="case"><h2>Nous joindre</h2><p>%s</p></div>' % ("<br>".join(joindre) or '<a href="#contact">Voir le contact</a>'))

    figure = ""
    if len(photos) >= 2:
        figure = ('<figure class="apparait"><div class="img">%s</div><figcaption>%s</figcaption></figure>'
                  % (_photo(photos[1], petit=True, alt="Photo d’illustration"), esc(txt["sous_titre"] if mise != "cadre" else txt["citation"])))
    duo = ""
    if len(photos) >= 3:
        une = len(photos) < 4
        duo = ('<section class="duo%s" aria-label="En images"><div class="wrap grille"><div class="a apparait">%s</div>'
               '<div><div class="b apparait">%s</div><blockquote class="apparait">%s</blockquote></div></div></section>'
               % (" une" if une else "", _photo(photos[2], petit=True, alt="Photo d’illustration"),
                  "" if une else _photo(photos[3], petit=True, alt="Photo d’illustration"), esc(txt["citation"])))

    coord = []
    if adresse or ville:
        coord.append("<dt>Adresse</dt><dd>%s</dd>" % esc(adresse or ville))
    if tel_ok:
        coord.append('<dt>Téléphone</dt><dd><a href="tel:%s">%s</a></dd>' % (esc(tel_lien), esc(tel)))
    if mail_ok:
        coord.append('<dt>Email</dt><dd><a href="mailto:%s">%s</a></dd>' % (esc(mail), esc(mail)))
    if insta_ok:
        coord.append('<dt>Instagram</dt><dd><a href="https://www.instagram.com/%s/" target="_blank" rel="noopener">@%s</a></dd>' % (esc(insta), esc(insta)))
    if fb_ok:
        coord.append('<dt>Facebook</dt><dd><a href="%s" target="_blank" rel="noopener">Notre page</a></dd>' % esc(fb))
    if horaires:
        coord.append("<dt>Horaires</dt><dd><table>%s</table></dd>" % "".join("<tr><td>%s</td><td>%s</td></tr>" % (esc(j), esc(h)) for j, h in horaires))
    acts = []
    if tel_ok:
        acts.append('<a class="btn" href="tel:%s">Appeler</a>' % esc(tel_lien))
    if mail_ok:
        acts.append('<a class="btn%s" href="mailto:%s">Écrire un email</a>' % (" clair" if acts else "", esc(mail)))
    acts.append('<a class="btn clair" href="%s" target="_blank" rel="noopener">Itinéraire</a>' % esc(maps))

    carte = ""
    try:
        lat, lon = float(faits.get("lat")), float(faits.get("lon"))
        bbox = "%.5f,%.5f,%.5f,%.5f" % (lon - .007, lat - .0035, lon + .007, lat + .0035)
        carte = ('<iframe title="Plan d’accès" loading="lazy" referrerpolicy="no-referrer" '
                 'src="https://www.openstreetmap.org/export/embed.html?bbox=%s&amp;layer=mapnik&amp;marker=%.5f,%.5f"></iframe>' % (bbox, lat, lon))
    except (TypeError, ValueError):
        if photos:
            carte = _photo(photos[-1], petit=True, alt="Photo d’illustration")

    credits, vus = [], []
    for ph in photos[:4]:
        if ph.get("auteur") not in vus:
            vus.append(ph.get("auteur"))
            credits.append('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (esc(ph.get("lien") or "#"), esc(ph.get("auteur") or "photographe")))
    sources = sorted({str(ph.get("source") or "").split(",")[0] for ph in photos[:4]} - {""})
    credits_txt = ("Photos d’illustration : %s%s. Elles seront remplacées par les vôtres." % (", ".join(credits), (" (" + esc(", ".join(sources)) + ")") if sources else "")) if credits else ""

    initiale = _initiale(nom)
    favicon = ("data:image/svg+xml," + urllib.parse.quote(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="%s"/>'
        '<text x="32" y="45" text-anchor="middle" font-family="Georgia,serif" font-size="40" fill="%s">%s</text></svg>'
        % (th["vars"]["dark"], th["vars"].get("on-dark", "#fff"), esc(initiale))))
    titre_page = "%s — %s" % (nom, etiquette) + ((" · " + ville) if ville else "")
    desc = ("%s. %s" % (txt["accroche"].rstrip("."), txt["sous_titre"]))[:200]
    og_img = ('<meta property="og:image" content="%s">' % esc(photos[0]["src"])) if photos else ""
    head = (
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex, nofollow">'
        "<title>%s</title><meta name=\"description\" content=\"%s\">"
        '<meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s">%s'
        '<meta property="og:locale" content="fr_FR"><meta name="theme-color" content="%s">'
        '<link rel="icon" href="%s">'
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?%s&display=swap">%s%s'
        % (esc(titre_page), esc(desc), esc(titre_page), esc(desc), og_img, th["vars"]["bg"], favicon, th["gf"], _jsonld(faits, type_ld),
           ('<link rel="preload" as="image" href="%s">' % esc(photos[0]["src"])) if photos else ""))
    v = th["vars"]
    css_vars = (":root{" + "".join("--%s:%s;" % (k, x) for k, x in v.items())
                + "--f-titre:%s;--f-texte:%s;--r:%s;}" % (th["titre"], th["texte"], "0px" if fam in ("domaine", "bijou") else v.get("r", "2px")))

    valeurs = {k: esc(x) for k, x in txt.items()}
    valeurs.update({
        "head": head, "theme_css": css_vars, "css": lire("v2.css"), "js": lire("v2.js"), "classes": classes,
        "nom": esc(nom), "nav": nav, "bar_tel": bar_tel, "hero": hero, "infos": "".join(cases),
        "lab_esprit": esc(lab_esprit), "lab_offre": esc(lab_offre), "lab_exp": esc(lab_exp),
        "figure_esprit": figure, "duo": duo, "contact_texte": esc(cfg["texte_contact"]), "coordonnees": "".join(coord),
        "contact_actions": "".join(acts), "carte": carte, "pied_lieu": esc(adresse or ville or "Nouvelle-Aquitaine"),
        "alcool": '<p>L’abus d’alcool est dangereux pour la santé, à consommer avec modération.</p>' if alcool else "",
        "credits": credits_txt,
    })
    page = lire("v2.html")
    # un seul passage : les valeurs insérées ne sont jamais relues comme des jetons
    page = re.sub(r"\{\{([a-z0-9_]+)\}\}", lambda m: valeurs[m.group(1)] if m.group(1) in valeurs else m.group(0), page)
    restes = re.findall(r"\{\{[a-z0-9_]+\}\}", page)
    if restes:
        raise ValueError("jetons non remplis : %s" % sorted(set(restes)))
    if not carte:
        page = page.replace('<div class="carte apparait"></div>', "")
    return page, "v2-%s/%s/%s" % (fam, theme_nom, mise)


def donnees(secteur, faits, textes, photos):
    """Tout ce dont structures.py a besoin pour composer un site : textes vérifiés, coordonnées réelles, photos."""
    fam, etiquette, type_ld, alcool = famille_de(secteur)
    nom, ville = str(faits.get("nom", "")).strip(), _ville_courte(faits)
    var = variante(secteur)
    txt = dict(DEFAUTS[fam])
    txt.update(var.get("defauts", {}))
    txt.update({k: v for k, v in (textes or {}).items() if k in LIMITES})
    nav = dict(var.get("nav") or FAMILLES[fam]["nav"])
    adresse = str(faits.get("adresse") or "").strip()
    if adresse and ville and norm(ville) not in norm(adresse):
        adresse += ", " + ville
    maps = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(adresse or (nom + " " + ville).strip())
    tel = str(faits.get("telephone") or "").strip()
    num = re.sub(r"[^\d+]", "", tel)
    mail = str(faits.get("email") or "").strip()
    mail = mail if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", mail) else ""
    lien, joindre, verbe = ("tel:" + num, tel, "Appeler") if len(num) >= 10 else ("mailto:" + mail, mail, "Écrire") if mail else (maps, "Nous trouver", "Venir")
    lignes = [("Adresse", '%s<br><a href="%s" target="_blank" rel="noopener">Itinéraire</a>' % (esc(adresse or ville or "Nouvelle-Aquitaine"), esc(maps)))]
    if len(num) >= 10:
        lignes.append(("Téléphone", '<a href="tel:%s">%s</a>' % (esc(num), esc(tel))))
    if mail:
        lignes.append(("E-mail", '<a href="mailto:%s">%s</a>' % (esc(mail), esc(mail))))
    horaires = horaires_fr(faits.get("horaires"))
    lignes.append(("Horaires", "<table>%s</table>" % "".join("<tr><td>%s</td><td>%s</td></tr>" % (esc(j), esc(h)) for j, h in horaires) if horaires else "Appelez-nous pour connaître nos horaires." if len(num) >= 10 else "Contactez-nous pour connaître nos horaires."))
    gestes = ['<a class="b" href="%s">%s</a>' % (esc(lien), esc(verbe))]
    if not lien.startswith("https"):
        gestes.append('<a class="b c" href="%s" target="_blank" rel="noopener">Itinéraire</a>' % esc(maps))
    carte = ""
    try:
        lat, lon = float(faits.get("lat")), float(faits.get("lon"))
        carte = ('<iframe title="Plan d’accès" loading="lazy" referrerpolicy="no-referrer" src="https://www.openstreetmap.org/export/embed.html?bbox=%.5f,%.5f,%.5f,%.5f&amp;layer=mapnik&amp;marker=%.5f,%.5f"></iframe>'
                 % (lon - .007, lat - .0035, lon + .007, lat + .0035, lat, lon))
    except (TypeError, ValueError):
        pass
    auteurs = {}
    for ph in photos:
        auteurs.setdefault(ph.get("auteur") or "photographe", ph.get("lien") or "#")
    mentions = "<p>© %s</p>%s<p>Photos d’illustration : %s. Elles seront remplacées par les vôtres.</p><p>Proposition de site réalisée par ORBE, Bordeaux.</p>" % (
        esc(nom), "<p>L’abus d’alcool est dangereux pour la santé, à consommer avec modération.</p>" if alcool else "",
        ", ".join('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (esc(u), esc(a)) for a, u in auteurs.items()))
    favicon = "data:image/svg+xml," + urllib.parse.quote('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#111"/><text x="32" y="45" text-anchor="middle" font-family="Georgia,serif" font-size="40" fill="#fff">%s</text></svg>' % esc(_initiale(nom)))
    desc = ("%s. %s" % (txt["accroche"].rstrip("."), txt["sous_titre"]))[:200]
    tete = ('<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow">'
            '<meta name="description" content="%s"><meta property="og:title" content="%s"><meta property="og:image" content="%s"><link rel="icon" href="%s">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>%s' % (esc(desc), esc(nom), esc(photos[0]["src"]), favicon, _jsonld(faits, type_ld)))
    return {"nom": nom, "lieu": etiquette + (", " + ville if ville else ""), "adresse": adresse or ville, "lien": esc(lien), "joindre": joindre, "verbe": verbe,
            "t": txt, "lab_offre": nav.get("offre") or nav.get("carte") or "L’offre", "alt": "Photo d’illustration, " + etiquette.lower(),
            "photos": photos, "coord": "<dl>%s</dl>" % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % l for l in lignes), "gestes": "".join(gestes), "carte": carte, "mentions": mentions, "tete": tete}
