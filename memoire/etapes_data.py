CIRCUITS_DATA = [
    {
        "slug": "circuit-du-livre",
        "titre": "Circuit du livre en bibliothèque",
        "description": "De la réception au désherbage.",
    },
    {
        "slug": "circuit-de-l-archivage",
        "titre": "Circuit de l'archivage",
        "description": "Des archives courantes au sort final.",
    },
]

ETAPES_DATA = {
    "circuit-du-livre": [
        {"ordre": 1, "titre": "Acquisition & réception", "enonce": "Quelle opération vérifie la conformité avec le bon de commande et la facture ?", "indice": "Pointage à l'arrivée.", "reponse_attendue": "reception", "explication": "La réception valide exemplaires, état et facture.", "points": 10},
        {"ordre": 2, "titre": "Estampillage & inventaire", "enonce": "Quel registre rattache juridiquement l'exemplaire au patrimoine ?", "indice": "Registre d'entrée.", "reponse_attendue": "inventaire", "explication": "L'inventaire et le tampon établissent la propriété.", "points": 10},
        {"ordre": 3, "titre": "Catalogage", "enonce": "Comment s'appelle la rédaction de la notice (auteur, titre, ISBN) ?", "indice": "Alimente le catalogue.", "reponse_attendue": "catalogage", "explication": "Notice bibliographique normalisée.", "points": 15},
        {"ordre": 4, "titre": "Indexation", "enonce": "Quelle opération résume le sujet par mots-clés ou Dewey ?", "indice": "Recherche thématique.", "reponse_attendue": "indexation", "explication": "Représentation du contenu intellectuel.", "points": 15},
        {"ordre": 5, "titre": "Équipement matériel", "enonce": "Quel ensemble pose cote, code-barres, antivol et couverture ?", "indice": "Préparation physique.", "reponse_attendue": "equipement", "explication": "Protection et préparation au prêt.", "points": 15},
        {"ordre": 6, "titre": "Mise en rayon", "enonce": "Où place-t-on physiquement le livre selon sa cote ?", "indice": "Rayonnages.", "reponse_attendue": "mise en rayon", "explication": "Rangement selon la cote.", "points": 15},
        {"ordre": 7, "titre": "Prêt, retour & désherbage", "enonce": "Comment s'appelle le retrait des ouvrages obsolètes ou abîmés ?", "indice": "Commence par D.", "reponse_attendue": "desherbage", "explication": "Entretien des collections.", "points": 20},
    ],
    "circuit-de-l-archivage": [
        {"ordre": 1, "titre": "Création / réception", "enonce": "À quel âge se trouve un dossier utile au quotidien ?", "indice": "Premier âge.", "reponse_attendue": "archives courantes", "explication": "Usage quotidien dans le service.", "points": 10},
        {"ordre": 2, "titre": "Tri & évaluation", "enonce": "Quelle opération fixe valeur et durée d'utilité ?", "indice": "Tableau de gestion.", "reponse_attendue": "tri", "explication": "Détermine conservation ou élimination.", "points": 15},
        {"ordre": 3, "titre": "Classement & conditionnement", "enonce": "Quel geste protège les dossiers dans des contenants neutres ?", "indice": "Boîtes neutres.", "reponse_attendue": "conditionnement", "explication": "Ralentit la dégradation.", "points": 15},
        {"ordre": 4, "titre": "Cotation & bordereau", "enonce": "Quel document accompagne le transfert vers les archives ?", "indice": "Bordereau de...", "reponse_attendue": "bordereau de versement", "explication": "Trace juridique et matérielle.", "points": 15},
        {"ordre": 5, "titre": "Conservation intermédiaire", "enonce": "Quel âge couvre les dossiers hors usage quotidien mais consultables ?", "indice": "Deuxième âge (DUA).", "reponse_attendue": "archives intermediaires", "explication": "Durée d'utilité administrative.", "points": 15},
        {"ordre": 6, "titre": "Sort final", "enonce": "Quel acte encadre la destruction après DUA avec visa ?", "indice": "Autorisation écrite.", "reponse_attendue": "elimination", "explication": "Exige le visa des archives.", "points": 20},
        {"ordre": 7, "titre": "Communication", "enonce": "Comment s'appelle l'accès encadré aux lecteurs ?", "indice": "Salle de lecture.", "reponse_attendue": "communication", "explication": "Accès encadré par la loi.", "points": 15},
    ],
}


def charger_donnees():
    from .models import Circuit, Etape

    total = 0
    for c in CIRCUITS_DATA:
        circuit, _ = Circuit.objects.update_or_create(
            slug=c["slug"],
            defaults={"titre": c["titre"], "description": c["description"]},
        )
        for e in ETAPES_DATA.get(c["slug"], []):
            Etape.objects.update_or_create(
                circuit=circuit,
                ordre=e["ordre"],
                defaults={k: v for k, v in e.items() if k != "ordre"},
            )
            total += 1
    return len(CIRCUITS_DATA), total