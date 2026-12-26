from django.utils.text import slugify

from .models import Circuit, Etape

# Fils conducteurs narratifs (aucun chronomètre, progression libre)
FILS_CONDUCTEURS: dict[str, dict] = {
    "circuit-du-livre": {
        "intitule": "L’ouverture d’un fonds municipal",
        "section": "Section Bibliothèque · L-001 à L-100",
        "cote_prefixe": "L",
        "role": "Chargé de collections municipales",
        "resume": (
            "Constituer, signaler, équiper et ouvrir au public un nouveau fonds de lecture publique : "
            "marchés, acquisitions, signalement, cotation, accueil et désherbage."
        ),
    },
    "circuit-des-archives": {
        "intitule": "L’audit d’un dépôt menacé",
        "section": "Section Archives · A-001 à A-100",
        "cote_prefixe": "A",
        "role": "Archiviste inspecteur",
        "resume": (
            "Reprendre en main un dépôt municipal saturé avant déménagement : "
            "collecte, tri, DUA, classement, communicabilité, récolement et élimination."
        ),
    },
}

# 10 chapitres / coffres de 10 paliers par circuit
CHAPITRES_DATA: dict[str, list[dict]] = {
    "circuit-du-livre": [
        {"numero": 1, "debut": 1, "fin": 10, "cote": "BIB-C01", "phase": "Marchés & sélection", "titre": "Définir la commande", "resume": "Repérage, bon de commande, pointage, liquidation et premières classifications."},
        {"numero": 2, "debut": 11, "fin": 20, "cote": "BIB-C02", "phase": "Acquisitions", "titre": "Identifiants & entrées", "resume": "ISBN, ISSN, dépôt légal, PEB, formats UNIMARC/ISBD et contrôle physique."},
        {"numero": 3, "debut": 21, "fin": 30, "cote": "BIB-C03", "phase": "Signalement", "titre": "Normes & autorités", "resume": "RAMEAU, CDU, notices d'autorité, politique documentaire et loi Lang."},
        {"numero": 4, "debut": 31, "fin": 40, "cote": "BIB-C04", "phase": "Systèmes & réseaux", "titre": "Catalogues & numérique", "resume": "SIGB, RFID, FRBR/LRM, COUNTER, DOI, archives ouvertes, Sudoc et WorldCat."},
        {"numero": 5, "debut": 41, "fin": 50, "cote": "BIB-C05", "phase": "Cotation & équipement", "titre": "Contrôle de la chaîne", "resume": "Vigilance qualité sur le circuit acquisition, catalogage et mise en rayon."},
        {"numero": 6, "debut": 51, "fin": 60, "cote": "BIB-C06", "phase": "Accueil & accès", "titre": "Ouverture des rayons", "resume": "Identifiants, accès public, coopération inter-établissements et reliure."},
        {"numero": 7, "debut": 61, "fin": 70, "cote": "BIB-C07", "phase": "Pilotage & normes", "titre": "Audit documentaire", "resume": "Cohérence des autorités, cadrage budgétaire, SIGB et critères de tri."},
        {"numero": 8, "debut": 71, "fin": 80, "cote": "BIB-C08", "phase": "Désherbage", "titre": "Arbitrer le fonds", "resume": "Rejets raisonnés, conservation papier, usages numériques et pièges d'épreuve."},
        {"numero": 9, "debut": 81, "fin": 90, "cote": "BIB-C09", "phase": "Contrôle qualité", "titre": "Relecture de fin de chantier", "resume": "Consolidation des normes de catalogage, classifications et accès public."},
        {"numero": 10, "debut": 91, "fin": 100, "cote": "BIB-C10", "phase": "Commission d'ouverture", "titre": "Recette finale du fonds", "resume": "Synthèse transversale et situations complexes avant accueil du public."},
    ],
    "circuit-des-archives": [
        {"numero": 1, "debut": 1, "fin": 10, "cote": "ARC-C01", "phase": "Collecte & tri", "titre": "État des lieux du dépôt", "resume": "Trois âges, versement, DUA, sort final, élimination et récolement initial."},
        {"numero": 2, "debut": 11, "fin": 20, "cote": "ARC-C02", "phase": "Classement", "titre": "Provenance & protection", "resume": "Respect des fonds, communicabilité, tableau de gestion et conditionnement."},
        {"numero": 3, "debut": 21, "fin": 30, "cote": "ARC-C03", "phase": "Description", "titre": "Normes & encodage", "resume": "Valeur probante, ISAD(G), EAD, ISAAR(CPF), dérogation, PDF/A et SAE."},
        {"numero": 4, "debut": 31, "fin": 40, "cote": "ARC-C04", "phase": "Archivage pérenne", "titre": "Numérique & données", "resume": "OAIS, migration, émulation, pseudonymisation, anonymisation et reprise."},
        {"numero": 5, "debut": 41, "fin": 50, "cote": "ARC-C05", "phase": "DUA & sort final", "titre": "Contrôle réglementaire", "resume": "Vigilance métier sur le pré-archivage, la preuve et la traçabilité."},
        {"numero": 6, "debut": 51, "fin": 60, "cote": "ARC-C06", "phase": "Communicabilité", "titre": "Accès & conservation", "resume": "Instruments de recherche, dépôts privés, préemption et préservation."},
        {"numero": 7, "debut": 61, "fin": 70, "cote": "ARC-C07", "phase": "Récolement", "titre": "Vérification de masse", "resume": "Anoxie, métadonnées PREMIS, SAE et contrôle d'intégrité."},
        {"numero": 8, "debut": 71, "fin": 80, "cote": "ARC-C08", "phase": "Élimination", "titre": "Visas & dérogations", "resume": "Décisions de destruction contrôlée, cas limites et déontologie."},
        {"numero": 9, "debut": 81, "fin": 90, "cote": "ARC-C09", "phase": "Sécurisation", "titre": "Inspection approfondie", "resume": "Authenticité, réversibilité, fonds mixtes et règles de communicabilité."},
        {"numero": 10, "debut": 91, "fin": 100, "cote": "ARC-C10", "phase": "Rapport d'audit", "titre": "Validation avant transfert", "resume": "Synthèse opérationnelle sur ISAD(G), EAD, OAIS, SAE et RGPD."},
    ],
}

# Bases thématiques (sans duplication entre Livre et Archives)
_LIVRE_BASE: list[tuple[str, str, str, str, int]] = [
    ("Repérage & sélection", "Quelle opération ouvre l'acquisition selon la politique documentaire ?", "selection|reperage", "Sélection avant engagement budgétaire.", 100),
    ("Bon de commande", "Quel document fixe quantités, ISBN et prix chez le fournisseur ?", "bon de commande|commande", "Engage juridiquement et financièrement.", 100),
    ("Pointage à l'arrivée", "Quel contrôle compare le colis au bon de commande et à la facture ?", "pointage|reception", "Contrôle quantitatif et qualitatif.", 120),
    ("Liquidation comptable", "Quel acte certifie le service fait et fixe le montant à payer ?", "liquidation", "Précède le paiement.", 120),
    ("Catalogage", "Comment s'appelle la rédaction de la notice bibliographique ?", "catalogage", "Description normalisée de l'ouvrage.", 120),
    ("Équipement matériel", "Quel ensemble regroupe cote, antivol, code-barres et estampille ?", "equipement|cotation", "Préparation physique avant circulation.", 120),
    ("Mise en rayon", "Où place-t-on physiquement le livre selon sa cote ?", "mise en rayon|en rayon", "Ouverture à la lecture ou au prêt.", 150),
    ("Désherbage", "Quel retrait concerne les ouvrages obsolètes ou abîmés ?", "desherbage", "Évaluation régulière des collections.", 120),
    ("Indexation matière", "Quelle opération résume le sujet par vedettes contrôlées ?", "indexation", "Accès thématique (RAMEAU, LCSH).", 120),
    ("Classification Dewey", "Quel système décimal classe les savoirs de 000 à 900 ?", "dewey|cdd", "Classification décimale de Melvil Dewey.", 120),
    ("ISBN", "Quel identifiant désigne une édition monographique de livre ?", "isbn", "International Standard Book Number.", 100),
    ("ISSN", "Quel identifiant caractérise une revue ou publication en série ?", "issn", "International Standard Serial Number.", 100),
    ("OPAC", "Comment nomme-t-on le catalogue public en ligne ?", "opac", "Online Public Access Catalog.", 100),
    ("Dépôt légal", "Quel dispositif impose la remise d'exemplaires à l'État ?", "depot legal", "Mission patrimoniale nationale.", 120),
    ("PEB", "Quel service emprunte un ouvrage absent à un autre établissement ?", "peb|pret entre bibliotheques", "Coopération inter-établissements.", 120),
    ("UNIMARC", "Quel format structure les notices en zones et sous-zones ?", "unimarc|marc", "Format bibliographique lisible par machine.", 120),
    ("ISBD", "Quelle norme encadre la ponctuation d'une notice ?", "isbd", "International Standard Bibliographic Description.", 120),
    ("Pilon", "Quel terme désigne la destruction physique après désherbage ?", "pilon", "Sort matériel des retraits.", 100),
    ("Reliure", "Quelle technique renforce corps d'ouvrage et couverture ?", "reliure", "Conservation curative ou préventive.", 100),
    ("Fascicule", "Comment appelle-t-on chaque livraison datée d'une revue ?", "fascicule", "Unité matérielle d'un périodique.", 100),
    ("RAMEAU", "Quel langage d'indexation matière francophone est utilisé en France ?", "rameau", "Répertoire d'autorité-matière.", 120),
    ("CDU", "Quelle classification utilise des signes combinatoires (+, :, =) ?", "cdu", "Classification décimale universelle.", 120),
    ("Notice d'autorité", "Quelle notice normalise un nom d'auteur ou de collectivité ?", "autorite|notice d autorite", "Cohérence des points d'accès.", 120),
    ("Politique documentaire", "Quel document cadre fixe acquisitions, conservation et accès ?", "politique documentaire", "Outil stratégique de pilotage.", 120),
    ("Prix unique du livre", "Quelle loi encadre les remises sur le prix de vente au public ?", "loi lang|prix unique", "Plafonne généralement les remises.", 120),
    ("FRBR / LRM", "Quel modèle distingue Œuvre, Expression, Manifestation et Item ?", "lrm|frbr", "IFLA Library Reference Model.", 120),
    ("RFID", "Quelle technologie radio facilite l'inventaire et le prêt ?", "rfid", "Radio Frequency Identification.", 100),
    ("SIGB", "Quel logiciel gère acquisitions, catalogage et prêts ?", "sigb", "Système intégré de gestion de bibliothèque.", 100),
    ("MUSTIE", "Quel acronyme liste des critères de désherbage ?", "mustie", "Critères d'état, usage et pertinence.", 120),
    ("ISO 9706", "Quelle norme garantit la permanence du papier ?", "iso 9706|papier permanent", "Résistance au vieillissement.", 120),
    ("COUNTER", "Quel standard mesure l'usage des ressources électroniques ?", "counter", "Statistiques de consultation.", 120),
    ("DOI", "Quel identifiant pérenne cible un article ou jeu de données ?", "doi", "Digital Object Identifier.", 100),
    ("Voie verte", "Quel dépôt d'archive ouverte concerne un post-print ?", "voie verte|archive ouverte", "Souvent soumis à embargo.", 120),
    ("Sudoc", "Quel catalogue collectif relie les bibliothèques universitaires ?", "sudoc", "Système universitaire de documentation.", 120),
    ("WorldCat", "Quel catalogue collectif agrège des notices à l'échelle mondiale ?", "worldcat", "Réseau OCLC.", 100),
]

_ARCHIVES_BASE: list[tuple[str, str, str, str, int]] = [
    ("Archives courantes", "Quel est le premier âge des archives, utilisé au quotidien ?", "archives courantes|age courant", "Gestion courante par le producteur.", 100),
    ("Classement", "Quelle opération organise les dossiers selon un plan ?", "classement", "Structuration intellectuelle et matérielle.", 100),
    ("Versement", "Quel acte transfère des archives publiques vers un service ?", "versement", "Accompagné d'un bordereau.", 120),
    ("DUA", "Quel acronyme fixe la durée d'utilité administrative ?", "dua", "Conservation administrative et contentieuse.", 120),
    ("Sort final", "Quelle règle décide de la conservation ou de l'élimination ?", "sort final", "Conservation définitive, tri ou élimination.", 120),
    ("Élimination", "Quelle destruction exige le visa de l'autorité d'archives ?", "elimination", "Interdite sans visa préalable.", 120),
    ("Récolement", "Quel contrôle vérifie physiquement la présence des articles ?", "recolement|recollement", "Obligatoire lors de changements ou périodique.", 150),
    ("Archives intermédiaires", "Quel deuxième âge correspond au pré-archivage ?", "archives intermediaires|age intermediaire", "Dossiers en attente de tri.", 120),
    ("Archives définitives", "Quel troisième âge regroupe les fonds à valeur historique ?", "archives definitives", "Patrimoine archivistique durable.", 120),
    ("Bordereau de versement", "Quel document liste articles, dates extrêmes et cotes ?", "bordereau|bordereau de versement", "Traçabilité de l'entrée.", 100),
    ("Respect des fonds", "Quel principe interdit de mélanger deux provenances ?", "respect des fonds|provenance", "Fondement archivistique.", 120),
    ("Communicabilité", "Quel régime fixe les délais d'accès du public ?", "communicabilite", "Code du patrimoine et secrets.", 120),
    ("Tableau de gestion", "Quel référentiel associe typologies, DUA et sorts finals ?", "tableau de gestion", "Pilotage du cycle de vie.", 120),
    ("Instrument de recherche", "Comment nomme-t-on l'inventaire guidant vers un fonds ?", "instrument de recherche|inventaire", "Médiation vers les archives.", 100),
    ("Dépôt", "Quel mode conserve la propriété privée tout en confiant la garde ?", "depot", "Distinction avec don et legs.", 120),
    ("Conditionnement neutre", "Quel matériau sans acide protège boîtes et chemises ?", "conditionnement neutre", "Réserve alcaline / pH neutre.", 100),
    ("Réversibilité", "Quel critère impose qu'une restauration n'altère pas l'original ?", "reversibilite", "Déontologie de conservation.", 120),
    ("Échantillonnage", "Quelle méthode garde un sous-ensemble représentatif ?", "echantillonnage", "Tri de dossiers répétitifs.", 120),
    ("Intégrité", "Quelle propriété garantit l'absence d'altération sans trace ?", "integrite", "Essentielle pour la valeur probante.", 120),
    ("Authenticité", "Quelle qualité prouve l'origine réelle d'un document ?", "authenticite", "Chaîne de garde et métadonnées.", 120),
    ("Valeur probante", "Quelle valeur permet d'établir un droit ou une preuve ?", "valeur probante|probante", "Fiabilité et intégrité.", 120),
    ("Préemption", "Quel droit permet à l'État d'acheter en vente publique ?", "premption", "Protection du patrimoine.", 120),
    ("EAD", "Quel standard XML encode les instruments de recherche ?", "ead", "Encoded Archival Description.", 120),
    ("ISAD(G)", "Quelle norme fixe les règles générales de description ?", "isad g|isad(g)", "Description hiérarchique.", 120),
    ("ISAAR(CPF)", "Quelle norme décrit les notices d'autorité des producteurs ?", "isaar|isaar cpf", "Personnes, familles, organismes.", 120),
    ("Dérogation", "Quelle procédure ouvre l'accès anticipé à des archives ?", "derogation", "Examen au cas par cas.", 120),
    ("Anoxie", "Quel traitement sans poison élimine les insectes par privation d'O2 ?", "anoxie", "Conservation curative douce.", 120),
    ("PDF/A", "Quel sous-ensemble du PDF est normé pour l'archivage ?", "pdf a|pdf/a", "Intègre polices et métadonnées.", 120),
    ("PREMIS", "Quel schéma trace événements, empreintes et migrations ?", "premis", "Métadonnées de préservation.", 120),
    ("SAE", "Quel acronyme désigne un Système d'Archivage Électronique ?", "sae", "Versement, conservation, accès, élimination.", 120),
    ("OAIS", "Quel modèle organise SIP, AIP et DIP ?", "oais", "Référence d'archivage numérique.", 120),
    ("Migration", "Quelle stratégie transfère vers un format actuel ?", "migration", "Lutte contre l'obsolescence.", 120),
    ("Émulation", "Quelle stratégie reproduit l'environnement d'origine ?", "emulation", "Logiciels et œuvres interactives.", 120),
    ("Pseudonymisation", "Quelle technique remplace des identifiants de façon réversible ?", "pseudonymisation", "Distincte de l'anonymisation.", 120),
    ("Anonymisation", "Quel processus empêche toute ré-identification de façon irréversible ?", "anonymisation", "Hors champ des données personnelles.", 120),
]

_ANGLES: list[tuple[str, str, int]] = [
    ("Définition directe", "Quelle notion correspond à ce cas pratique : {enonce}", 0),
    ("Contrôle qualité", "Vigilance métier ({titre}) : {enonce}", 10),
    ("Piège d'examen", "Cas d'épreuve ({titre}) : {enonce}", 20),
]

# Banques de distracteurs crédibles (pièges normatifs) par circuit
_LIVRE_DISTRACTEURS = [
    "ISBD", "UNIMARC", "ISSN", "ISBN", "Dewey", "CDU", "RAMEAU", "OPAC",
    "SIGB", "PEB", "RFID", "DOI", "COUNTER", "Sudoc", "WorldCat", "MUSTIE",
    "Pilon", "Désherbage", "Liquidation", "Pointage", "Reliure", "Fascicule",
    "Catalogage", "Dépôt légal", "ISO 9706", "FRBR / LRM", "Voie verte",
    "Notice d'autorité", "Politique documentaire", "Prix unique du livre",
]

_ARCHIVES_DISTRACTEURS = [
    "DUA", "Sort final", "Versement", "Récolement", "Élimination", "Classement",
    "Respect des fonds", "Tableau de gestion", "Communicabilité", "Dérogation",
    "ISAD(G)", "EAD", "ISAAR(CPF)", "OAIS", "SAE", "PREMIS", "PDF/A",
    "Migration", "Émulation", "Anoxie", "Réversibilité", "Échantillonnage",
    "Conditionnement neutre", "Intégrité", "Authenticité", "Valeur probante",
    "Préemption", "Pseudonymisation", "Anonymisation", "Bordereau de versement",
]

# Séquences métier pour les activités de type "tri" (remettre dans l'ordre logique)
_LIVRE_SEQUENCES_TRI: list[dict] = [
    {
        "consigne": "Remettez dans l'ordre chronologique les étapes de la chaîne d'acquisition.",
        "etapes_triees": [
            "Sélection selon la politique documentaire",
            "Émission du bon de commande",
            "Pointage physique à la réception",
            "Liquidation comptable du service fait",
        ],
    },
    {
        "consigne": "Ordonnez le traitement d'un ouvrage entre l'arrivée et la mise à disposition.",
        "etapes_triees": [
            "Contrôle de la facture et du colis",
            "Rédaction de la notice (catalogage ISBD/UNIMARC)",
            "Indexation matière et cotation",
            "Équipement matériel et mise en rayon",
        ],
    },
    {
        "consigne": "Classez les phases d'une opération de désherbage réglementaire.",
        "etapes_triees": [
            "Évaluation selon les critères MUSTIE",
            "Isolement des titres candidats au retrait",
            "Arbitrage et sortie d'inventaire au SIGB",
            "Orientation vers don, vente ou pilon",
        ],
    },
    {
        "consigne": "Ordonnez les niveaux d'abstraction du modèle IFLA LRM (du plus abstrait au plus concret).",
        "etapes_triees": [
            "Œuvre (création intellectuelle)",
            "Expression (réalisation textuelle ou sonore)",
            "Manifestation (édition publiée)",
            "Item (exemplaire physique en rayon)",
        ],
    },
    {
        "consigne": "Replacez dans l'ordre le traitement d'un périodique reçu par abonnement.",
        "etapes_triees": [
            "Réception et bulletinage du fascicule",
            "Vérification de la liaison à l'ISSN",
            "Équipement antivol et marquage",
            "Présentation en salle d'actualité",
        ],
    },
]

_ARCHIVES_SEQUENCES_TRI: list[dict] = [
    {
        "consigne": "Ordonnez le cycle de vie classique d'un dossier public (théorie des trois âges).",
        "etapes_triees": [
            "Archives courantes (bureau producteur)",
            "Archives intermédiaires (pré-archivage sous DUA)",
            "Tri et application du sort final",
            "Archives définitives ou élimination visée",
        ],
    },
    {
        "consigne": "Remettez dans l'ordre les étapes d'un versement vers le service d'archives.",
        "etapes_triees": [
            "Identification du producteur et respect des fonds",
            "Rédaction et contrôle du bordereau de versement",
            "Transfert matériel et conditionnement neutre",
            "Enregistrement des cotes et récolement d'entrée",
        ],
    },
    {
        "consigne": "Ordonnez la procédure régulière d'élimination d'archives publiques.",
        "etapes_triees": [
            "Vérification de l'échéance de la DUA",
            "Établissement du bordereau d'élimination",
            "Obtention du visa préalable de l'autorité d'archives",
            "Destruction sécurisée et archivage du procès-verbal",
        ],
    },
    {
        "consigne": "Classez les paquets d'information du modèle OAIS dans l'ordre du flux.",
        "etapes_triees": [
            "Contrôle et versement du SIP (paquet à verser)",
            "Génération de l'AIP (paquet d'archive pérenne)",
            "Vérification d'intégrité et journal PREMIS",
            "Diffusion d'un DIP (paquet de consultation)",
        ],
    },
    {
        "consigne": "Ordonnez les niveaux de description hiérarchique ISAD(G) du plus large au plus fin.",
        "etapes_triees": [
            "Fonds (ensemble produit par une entité)",
            "Série ou sous-fonds",
            "Dossier (unité intellectuelle)",
            "Pièce (document élémentaire)",
        ],
    },
]

_LIVRE_DOSSIERS_CAS: list[str] = [
    "Avant l'ouverture de l'annexe municipale, un lot de 420 ouvrages arrive sans bordereau de livraison chiffré.",
    "Une notice importée présente un identifiant à 8 chiffres alors qu'il s'agit d'une monographie imprimée.",
    "Le rayon informatique cumule des guides vieux de 11 ans jamais empruntés depuis la réouverture.",
    "Un lecteur réclame un titre épuisé uniquement conservé dans une bibliothèque universitaire voisine.",
    "La direction demande des statistiques annuelles comparables sur l'usage de trois bouquets numériques.",
]

_ARCHIVES_DOSSIERS_CAS: list[str] = [
    "Deux cartons provenant d'un ancien cabinet et des services techniques ont été regroupés sur le même rayonnage.",
    "Un service municipal souhaite broyer 18 boîtes de factures échues sans passer par la direction des archives.",
    "À la veille d'un déménagement de dépôt, la municipalité exige un inventaire contradictoire des cotes présentes.",
    "Un chercheur sollicite un dossier nominatif couvert par un délai légal de communicabilité non encore expiré.",
    "Un jeu de données RH doit être diffusé publiquement sans aucune possibilité de ré-identification ultérieure.",
]


def _normaliser_simple(texte: str) -> str:
    import unicodedata

    t = (texte or "").strip().lower()
    sans = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return " ".join(sans.split())


def _type_pour_ordre(ordre: int) -> str:
    # Distribution équilibrée sur chaque chapitre de 10 paliers :
    # saisie (1, 4, 7, 10) | qcm (2, 5, 8) | tri (3, 9) | cas (6)
    mod = ordre % 10
    if mod in (2, 5, 8):
        return Etape.TYPE_QCM
    if mod in (3, 9):
        return Etape.TYPE_TRI
    if mod == 6:
        return Etape.TYPE_CAS
    return Etape.TYPE_SAISIE


def _construire_options_qcm(
    titre: str,
    reponse_raw: str,
    pool: list[str],
    ordre: int,
) -> list[dict]:
    alternatives_norm = {
        _normaliser_simple(alt)
        for alt in reponse_raw.replace(";", "|").split("|")
        if alt.strip()
    }
    bonne_valeur = reponse_raw.split("|")[0].split(";")[0].strip()
    bonne_label = titre.split(" — ")[0].strip()

    distracteurs: list[str] = []
    start = (ordre * 7) % len(pool)
    for idx in range(len(pool)):
        candidat = pool[(start + idx * 3) % len(pool)]
        cand_norm = _normaliser_simple(candidat)
        if cand_norm in alternatives_norm or cand_norm == _normaliser_simple(bonne_label):
            continue
        if candidat in distracteurs:
            continue
        distracteurs.append(candidat)
        if len(distracteurs) == 3:
            break

    options = [{"label": bonne_label, "value": bonne_valeur}] + [
        {"label": d, "value": d} for d in distracteurs
    ]
    # Rotation déterministe pour varier la position de la bonne réponse
    decalage = ordre % len(options)
    return options[decalage:] + options[:decalage]


def _construire_config_tri(sequences: list[dict], ordre: int) -> dict:
    seq = sequences[(ordre // 5 + ordre) % len(sequences)]
    etapes = list(seq["etapes_triees"])
    # Permutation déterministe garantissant un ordre différent de la solution
    indices = [2, 0, 3, 1] if (ordre % 2 == 0) else [3, 1, 0, 2]
    melangees = [{"id": i, "texte": etapes[i]} for i in indices if i < len(etapes)]
    return {
        "consigne": seq["consigne"],
        "etapes_triees": etapes,
        "etapes_melangees": melangees,
        "ordre_attendu": [str(i) for i in range(len(etapes))],
    }


def _construire_config_cas(
    prefixe: str,
    ordre: int,
    titre: str,
    enonce: str,
    reponse_raw: str,
    dossiers: list[str],
    pool: list[str],
) -> dict:
    chap = (ordre - 1) // 10 + 1
    ref_dossier = f"DOS-{prefixe}{chap:02d}-{ordre:03d}"
    contexte = dossiers[(ordre + chap) % len(dossiers)]
    options = _construire_options_qcm(titre, reponse_raw, pool, ordre + 11)
    return {
        "ref_dossier": ref_dossier,
        "contexte": contexte,
        "piece": f"Note de contrôle {prefixe}-{ordre:03d} — « {enonce} »",
        "options": options,
    }


def _etendre_100(
    base: list[tuple[str, str, str, str, int]],
    prefixe: str,
    distracteurs: list[str],
    sequences_tri: list[dict],
    dossiers_cas: list[str],
) -> list[dict]:
    etapes: list[dict] = []
    n = len(base)
    for ordre in range(1, 101):
        titre, enonce, reponse, explication, points = base[(ordre - 1) % n]
        angle_label, modele, bonus = _ANGLES[(ordre - 1) // n % len(_ANGLES)]
        reponse_principale = reponse.split("|")[0]
        chapitre = (ordre - 1) // 10 + 1
        type_activite = _type_pour_ordre(ordre)

        titre_complet = f"{titre} — {angle_label}" if ordre > n else titre
        enonce_complet = f"[{prefixe}-{ordre:03d}] {modele.format(titre=titre, enonce=enonce)}"

        config: dict = {"cote": f"{prefixe}-{ordre:03d}"}
        if type_activite == Etape.TYPE_QCM:
            config["options"] = _construire_options_qcm(titre, reponse, distracteurs, ordre)
        elif type_activite == Etape.TYPE_TRI:
            config.update(_construire_config_tri(sequences_tri, ordre))
        elif type_activite == Etape.TYPE_CAS:
            config.update(
                _construire_config_cas(
                    prefixe, ordre, titre, enonce, reponse, dossiers_cas, distracteurs
                )
            )

        etapes.append(
            {
                "ordre": ordre,
                "chapitre": chapitre,
                "type_activite": type_activite,
                "config_activite": config,
                "titre": titre_complet,
                "enonce": enonce_complet,
                "indice": f"Initiale : {reponse_principale[:1].upper()} ({len(reponse_principale)} car.) — piste : {explication}",
                "reponse": reponse,
                "explication": explication,
                "points": points + bonus,
            }
        )
    return etapes


QUESTIONS_LIVRE: list[dict] = _etendre_100(
    _LIVRE_BASE, "L", _LIVRE_DISTRACTEURS, _LIVRE_SEQUENCES_TRI, _LIVRE_DOSSIERS_CAS
)
QUESTIONS_ARCHIVES: list[dict] = _etendre_100(
    _ARCHIVES_BASE, "A", _ARCHIVES_DISTRACTEURS, _ARCHIVES_SEQUENCES_TRI, _ARCHIVES_DOSSIERS_CAS
)

assert len(QUESTIONS_LIVRE) == 100
assert len(QUESTIONS_ARCHIVES) == 100

CIRCUITS_DATA = [
    {
        "titre": "Circuit du livre — L’ouverture d’un fonds municipal",
        "slug": "circuit-du-livre",
        "description": (
            "100 paliers répartis en 10 coffres, sans contrainte de temps : "
            "marchés, acquisitions, signalement, cotation, accueil et désherbage."
        ),
        "etapes": QUESTIONS_LIVRE,
    },
    {
        "titre": "Circuit des archives — L’audit d’un dépôt menacé",
        "slug": "circuit-des-archives",
        "description": (
            "100 paliers répartis en 10 coffres, sans contrainte de temps : "
            "collecte, tri, DUA, classement, communicabilité, récolement et élimination."
        ),
        "etapes": QUESTIONS_ARCHIVES,
    },
]


def obtenir_fil_conducteur(slug: str) -> dict:
    return FILS_CONDUCTEURS.get(slug, FILS_CONDUCTEURS["circuit-du-livre"])


def obtenir_chapitres(slug: str) -> list[dict]:
    return [dict(ch) for ch in CHAPITRES_DATA.get(slug, CHAPITRES_DATA["circuit-du-livre"])]


def _champ_etape_reponse(etape_model) -> str:
    noms = {f.name for f in etape_model._meta.fields}
    for candidat in ("reponse", "reponse_attendue", "solution", "bonne_reponse"):
        if candidat in noms:
            return candidat
    return "reponse"


def charger_donnees(nb_par_circuit: int = 100):
    champ_reponse = _champ_etape_reponse(Etape)
    champs_etape = {f.name for f in Etape._meta.fields}
    champs_circuit = {f.name for f in Circuit._meta.fields}

    total = 0
    for bloc in CIRCUITS_DATA:
        slug = bloc["slug"] or slugify(bloc["titre"])
        circuit_defaults = {}
        if "titre" in champs_circuit:
            circuit_defaults["titre"] = bloc["titre"]
        if "description" in champs_circuit:
            circuit_defaults["description"] = bloc["description"]

        circuit, _ = Circuit.objects.update_or_create(slug=slug, defaults=circuit_defaults)
        etapes_bloc = bloc["etapes"][:nb_par_circuit]
        ordres_gardes = [item["ordre"] for item in etapes_bloc]

        for item in etapes_bloc:
            defaults = {}
            for champ in (
                "titre",
                "enonce",
                "indice",
                "explication",
                "points",
                "chapitre",
                "type_activite",
                "config_activite",
            ):
                if champ in champs_etape and champ in item:
                    defaults[champ] = item[champ]
            if champ_reponse in champs_etape:
                defaults[champ_reponse] = item["reponse"]

            Etape.objects.update_or_create(
                circuit=circuit,
                ordre=item["ordre"],
                defaults=defaults,
            )
            total += 1

        circuit.etapes.exclude(ordre__in=ordres_gardes).delete()

    return {"circuits": len(CIRCUITS_DATA), "etapes": total}
