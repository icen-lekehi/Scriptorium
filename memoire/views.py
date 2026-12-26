import unicodedata

from django.http import JsonResponse
from django.shortcuts import redirect, render

from .etapes_data import obtenir_chapitres, obtenir_fil_conducteur
from .models import Circuit, Etape, ProgressionCircuit

CIRCUITS_SLUGS = ("circuit-du-livre", "circuit-des-archives")
FILTRES_VALIDES = ("tous", "erreurs", "a_revoir")
TYPES_LABELS = {
    Etape.TYPE_SAISIE: "Saisie libre",
    Etape.TYPE_QCM: "QCM normatif",
    Etape.TYPE_TRI: "Tri de séquence",
    Etape.TYPE_CAS: "Diagnostic sur cas",
}


def _normaliser(texte: str) -> str:
    texte = (texte or "").strip().lower()
    sans_accents = "".join(
        c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn"
    )
    return " ".join(sans_accents.split())


def _champ_reponse(etape: Etape) -> str:
    noms = {f.name for f in etape._meta.fields}
    for candidat in ("reponse", "reponse_attendue", "solution", "bonne_reponse"):
        if candidat in noms:
            return candidat
    return "reponse"


def _reponse_valide(saisie: str, attendue: str) -> bool:
    saisie_norm = _normaliser(saisie)
    if not saisie_norm:
        return False
    alternatives = {
        _normaliser(alt)
        for alt in (attendue or "").replace(";", "|").split("|")
        if alt.strip()
    }
    return saisie_norm in alternatives


def _verifier_tri(tri_order_raw: str, config: dict) -> bool:
    attendu = [str(x) for x in config.get("ordre_attendu", [])]
    if not attendu:
        return False
    recu = [part.strip() for part in (tri_order_raw or "").split(",") if part.strip() != ""]
    return recu == attendu


def _resoudre_circuit(request) -> Circuit | None:
    circuits = Circuit.objects.filter(slug__in=CIRCUITS_SLUGS).order_by("id")
    slug_demande = request.POST.get("circuit") or request.GET.get("circuit")
    slug_actif = slug_demande or request.session.get("circuit_actif") or "circuit-du-livre"
    circuit = circuits.filter(slug=slug_actif).first() or circuits.first()
    if circuit:
        request.session["circuit_actif"] = circuit.slug
    return circuit


def _assurer_stores_session(request):
    validees = request.session.get("scriptorium_validees")
    if not isinstance(validees, dict):
        validees = {}
        request.session["scriptorium_validees"] = validees

    erreurs = request.session.get("scriptorium_erreurs")
    if not isinstance(erreurs, dict):
        erreurs = {}
        request.session["scriptorium_erreurs"] = erreurs

    a_revoir = request.session.get("scriptorium_a_revoir")
    if not isinstance(a_revoir, dict):
        a_revoir = {}
        request.session["scriptorium_a_revoir"] = a_revoir

    return validees, erreurs, a_revoir


def _est_requete_json(request) -> bool:
    accept = request.headers.get("Accept", "")
    xrw = request.headers.get("X-Requested-With", "")
    return xrw == "XMLHttpRequest" or "application/json" in accept


def _construire_chapitres(
    circuit: Circuit,
    etapes_circuit: list[Etape],
    validees_store: dict,
    erreurs_store: dict,
    a_revoir_store: dict,
    etape_courante: Etape | None,
) -> list[dict]:
    meta_chapitres = obtenir_chapitres(circuit.slug)
    par_chapitre: dict[int, list[Etape]] = {ch["numero"]: [] for ch in meta_chapitres}
    for et in etapes_circuit:
        num = getattr(et, "chapitre", None) or ((et.ordre - 1) // 10 + 1)
        par_chapitre.setdefault(num, []).append(et)

    resultats: list[dict] = []
    chapitre_precedent_clos = True

    for ch in meta_chapitres:
        num = ch["numero"]
        items = par_chapitre.get(num, [])
        nb_total = len(items) or 10
        nb_valides = 0
        nb_erreurs = 0
        nb_a_revoir = 0
        volumes = []

        for et in items:
            cle = f"{circuit.slug}:{et.pk}"
            est_valide = bool(validees_store.get(cle))
            est_erreur = cle in erreurs_store
            est_revoir = bool(a_revoir_store.get(cle))
            if est_valide:
                nb_valides += 1
            if est_erreur:
                nb_erreurs += 1
            if est_revoir:
                nb_a_revoir += 1
            volumes.append(
                {
                    "ordre": et.ordre,
                    "valide": est_valide,
                    "erreur": est_erreur,
                    "a_revoir": est_revoir,
                    "actif": bool(etape_courante and et.pk == etape_courante.pk),
                }
            )

        if nb_valides >= nb_total:
            etat = "clos"
            etat_label = "Clos"
        elif nb_valides > 0 or num == 1 or chapitre_precedent_clos:
            etat = "en_cours"
            etat_label = "En cours"
        else:
            etat = "scelle"
            etat_label = "Scellé"

        chapitre_precedent_clos = nb_valides >= nb_total

        resultats.append(
            {
                **ch,
                "nb_valides": nb_valides,
                "nb_total": nb_total,
                "nb_erreurs": nb_erreurs,
                "nb_a_revoir": nb_a_revoir,
                "etat": etat,
                "etat_label": etat_label,
                "pourcentage": int(round((nb_valides / nb_total) * 100)),
                "volumes": volumes,
                "est_actif": bool(
                    etape_courante
                    and (getattr(etape_courante, "chapitre", ((etape_courante.ordre - 1) // 10 + 1)) == num)
                ),
            }
        )
    return resultats


def _stats_circuit(circuit: Circuit, validees_store: dict, erreurs_store: dict, a_revoir_store: dict) -> dict:
    prefixe = f"{circuit.slug}:"
    nb_valides = sum(1 for k, v in validees_store.items() if k.startswith(prefixe) and v)
    nb_erreurs = sum(1 for k in erreurs_store if k.startswith(prefixe))
    nb_a_revoir = sum(1 for k, v in a_revoir_store.items() if k.startswith(prefixe) and v)
    return {
        "nb_valides": nb_valides,
        "nb_erreurs": nb_erreurs,
        "nb_a_revoir": nb_a_revoir,
    }


def _construire_etageres_accueil(
    circuits: list[Circuit],
    validees_store: dict,
    erreurs_store: dict,
    a_revoir_store: dict,
) -> list[dict]:
    """Construit les données des deux bibliothèques indexées pour la page d'accueil."""
    etageres = []
    # Hauteurs variées pour un rendu naturel de dos de livres sur étagère
    hauteurs_palette = (92, 78, 86, 96, 82, 90, 74, 88, 94, 80)

    for circuit in circuits:
        fc = obtenir_fil_conducteur(circuit.slug)
        st = _stats_circuit(circuit, validees_store, erreurs_store, a_revoir_store)
        etapes_circuit = list(circuit.etapes.order_by("ordre"))
        chapitres = _construire_chapitres(
            circuit, etapes_circuit, validees_store, erreurs_store, a_revoir_store, None
        )
        # Découper en 2 tablettes de 5 volumes/coffres chacune
        tablettes = []
        for idx_tab, slice_ch in enumerate((chapitres[:5], chapitres[5:10])):
            livres = []
            for j, ch in enumerate(slice_ch):
                g_idx = idx_tab * 5 + j
                livres.append(
                    {
                        **ch,
                        "hauteur": hauteurs_palette[g_idx % len(hauteurs_palette)],
                        "incline": (g_idx == 4 or g_idx == 9),
                    }
                )
            tablettes.append(
                {
                    "index": idx_tab + 1,
                    "plage": f"{fc['cote_prefixe']}-{(idx_tab * 50) + 1:03d} → {fc['cote_prefixe']}-{(idx_tab + 1) * 50:03d}",
                    "livres": livres,
                }
            )
        etageres.append(
            {
                "circuit": circuit,
                "slug": circuit.slug,
                "est_livre": circuit.slug == "circuit-du-livre",
                "fil": fc,
                "stats": st,
                "chapitres": chapitres,
                "tablettes": tablettes,
            }
        )
    return etageres


def _est_visite_accueil(request) -> bool:
    if request.method != "GET":
        return False
    params_jeu = ("circuit", "ordre", "palier", "etape", "filtre", "chapitre", "q")
    return not any(request.GET.get(p) for p in params_jeu)


def accueil(request):
    circuits = list(Circuit.objects.filter(slug__in=CIRCUITS_SLUGS).order_by("id"))
    validees_store, erreurs_store, a_revoir_store = _assurer_stores_session(request)
    score = int(request.session.get("scriptorium_score", 0))
    etageres = _construire_etageres_accueil(circuits, validees_store, erreurs_store, a_revoir_store)

    total_valides = sum(e["stats"]["nb_valides"] for e in etageres)
    total_erreurs = sum(e["stats"]["nb_erreurs"] for e in etageres)
    total_a_revoir = sum(e["stats"]["nb_a_revoir"] for e in etageres)

    return render(
        request,
        "memoire/accueil.html",
        {
            "etageres": etageres,
            "score": score,
            "total_valides": total_valides,
            "total_erreurs": total_erreurs,
            "total_a_revoir": total_a_revoir,
        },
    )


def jouer(request):
    return index(request, force_workspace=True)


def index(request, force_workspace: bool = False):
    if not force_workspace and _est_visite_accueil(request):
        return accueil(request)

    circuits = list(Circuit.objects.filter(slug__in=CIRCUITS_SLUGS).order_by("id"))
    circuit = _resoudre_circuit(request)
    validees_store, erreurs_store, a_revoir_store = _assurer_stores_session(request)
    score = int(request.session.get("scriptorium_score", 0))

    filtre = (request.GET.get("filtre") or request.POST.get("filtre") or "tous").strip().lower()
    if filtre not in FILTRES_VALIDES:
        filtre = "tous"

    chapitre_raw = (request.GET.get("chapitre") or "").strip()
    chapitre_filtre = int(chapitre_raw) if chapitre_raw.isdigit() and 1 <= int(chapitre_raw) <= 10 else None
    recherche = (request.GET.get("q") or "").strip()

    etapes_circuit: list[Etape] = []
    etape: Etape | None = None
    if circuit:
        etapes_circuit = list(circuit.etapes.order_by("ordre"))
        etape_id = request.POST.get("etape_id") or request.GET.get("etape")
        ordre_raw = request.GET.get("ordre") or request.GET.get("palier")

        if etape_id and etape_id.isdigit():
            etape = Etape.objects.filter(circuit=circuit, pk=int(etape_id)).first()
        elif ordre_raw and ordre_raw.isdigit():
            etape = Etape.objects.filter(circuit=circuit, ordre=int(ordre_raw)).first()

        if not etape:
            progression = ProgressionCircuit.objects.filter(circuit=circuit).first()
            if progression and getattr(progression, "etape_courante_id", None):
                etape = Etape.objects.filter(
                    circuit=circuit, pk=progression.etape_courante_id
                ).first()

        if not etape and etapes_circuit:
            etape = etapes_circuit[0]

    verdict = None
    bonne_reponse = ""
    explication = ""
    saisie_soumise = ""
    tri_correct = None
    est_a_revoir = False
    est_validee = False
    est_en_erreur = False

    if circuit and etape:
        cle_etape = f"{circuit.slug}:{etape.pk}"
        champ_rep = _champ_reponse(etape)
        attendue_brute = getattr(etape, champ_rep, "") or ""
        bonne_reponse = attendue_brute.split("|")[0].split(";")[0].strip()
        explication = getattr(etape, "explication", "") or ""
        config_etape = getattr(etape, "config_activite", None) or {}
        type_etape = getattr(etape, "type_activite", Etape.TYPE_SAISIE) or Etape.TYPE_SAISIE

        if request.method == "POST":
            action = (request.POST.get("action") or "valider").strip()

            if action == "toggle_a_revoir":
                nouvel_etat = not bool(a_revoir_store.get(cle_etape))
                if nouvel_etat:
                    a_revoir_store[cle_etape] = True
                else:
                    a_revoir_store.pop(cle_etape, None)
                request.session["scriptorium_a_revoir"] = a_revoir_store
                request.session.modified = True

                if _est_requete_json(request):
                    stats = _stats_circuit(circuit, validees_store, erreurs_store, a_revoir_store)
                    return JsonResponse(
                        {
                            "ok": True,
                            "a_revoir": nouvel_etat,
                            "nb_a_revoir": stats["nb_a_revoir"],
                            "label": "Retirer de À revoir" if nouvel_etat else "Marquer à revoir",
                        }
                    )
            else:
                saisie_soumise = request.POST.get("reponse", "")
                tri_order_raw = request.POST.get("tri_order", "")

                if type_etape == Etape.TYPE_TRI and tri_order_raw:
                    tri_correct = _verifier_tri(tri_order_raw, config_etape)
                    valide = tri_correct
                    saisie_soumise = "Ordre soumis"
                else:
                    valide = _reponse_valide(saisie_soumise, attendue_brute)

                if valide:
                    verdict = "VRAI"
                    erreurs_store.pop(cle_etape, None)
                    request.session["scriptorium_erreurs"] = erreurs_store
                    if not validees_store.get(cle_etape):
                        validees_store[cle_etape] = True
                        request.session["scriptorium_validees"] = validees_store
                        score += int(getattr(etape, "points", 100) or 100)
                        request.session["scriptorium_score"] = score
                    request.session.modified = True
                else:
                    verdict = "FAUX"
                    prev = erreurs_store.get(cle_etape, {})
                    count = int(prev.get("count", 0)) if isinstance(prev, dict) else 0
                    erreurs_store[cle_etape] = {
                        "count": count + 1,
                        "last": (saisie_soumise or "")[:120],
                    }
                    request.session["scriptorium_erreurs"] = erreurs_store
                    request.session.modified = True

        est_a_revoir = bool(a_revoir_store.get(cle_etape))
        est_validee = bool(validees_store.get(cle_etape))
        est_en_erreur = cle_etape in erreurs_store

    # Construction des fiches filtrées pour la trieuse / mode rayon & table
    etapes_catalogue: list[dict] = []
    stats_globales = {"nb_valides": 0, "nb_erreurs": 0, "nb_a_revoir": 0}
    chapitres: list[dict] = []
    fil_conducteur = obtenir_fil_conducteur(circuit.slug if circuit else "circuit-du-livre")
    circuits_infos = []

    for c in circuits:
        st = _stats_circuit(c, validees_store, erreurs_store, a_revoir_store)
        fc = obtenir_fil_conducteur(c.slug)
        circuits_infos.append(
            {
                "circuit": c,
                "fil": fc,
                "actif": bool(circuit and c.pk == circuit.pk),
                **st,
                "nb_total": 100,
                "pourcentage": st["nb_valides"],
            }
        )

    if circuit:
        stats_globales = _stats_circuit(circuit, validees_store, erreurs_store, a_revoir_store)
        chapitres = _construire_chapitres(
            circuit, etapes_circuit, validees_store, erreurs_store, a_revoir_store, etape
        )
        recherche_norm = _normaliser(recherche)

        for et in etapes_circuit:
            cle = f"{circuit.slug}:{et.pk}"
            ev = bool(validees_store.get(cle))
            ee = cle in erreurs_store
            er = bool(a_revoir_store.get(cle))
            num_chap = getattr(et, "chapitre", None) or ((et.ordre - 1) // 10 + 1)
            type_et = getattr(et, "type_activite", Etape.TYPE_SAISIE) or Etape.TYPE_SAISIE

            if filtre == "erreurs" and not ee:
                continue
            if filtre == "a_revoir" and not er:
                continue
            if chapitre_filtre and num_chap != chapitre_filtre:
                continue
            if recherche_norm:
                botte = _normaliser(f"{et.ordre} {et.titre} {et.enonce} {type_et} {fil_conducteur['cote_prefixe']}-{et.ordre:03d}")
                if recherche_norm not in botte:
                    continue

            etapes_catalogue.append(
                {
                    "ordre": et.ordre,
                    "cote": f"{fil_conducteur['cote_prefixe']}-{et.ordre:03d}",
                    "titre": et.titre,
                    "chapitre": num_chap,
                    "points": et.points,
                    "type_activite": type_et,
                    "type_label": TYPES_LABELS.get(type_et, "Saisie libre"),
                    "valide": ev,
                    "erreur": ee,
                    "a_revoir": er,
                    "actif": bool(etape and et.pk == etape.pk),
                    "erreur_count": (
                        int(erreurs_store[cle].get("count", 1))
                        if isinstance(erreurs_store.get(cle), dict)
                        else (1 if ee else 0)
                    ),
                }
            )

    etape_suivante = None
    etape_precedente = None
    if circuit and etape:
        etape_suivante = (
            circuit.etapes.filter(ordre__gt=etape.ordre).order_by("ordre").first()
        )
        etape_precedente = (
            circuit.etapes.filter(ordre__lt=etape.ordre).order_by("-ordre").first()
        )

    suffixe_filtre = f"&filtre={filtre}" if filtre != "tous" else ""
    next_url = (
        f"?circuit={circuit.slug}&ordre={etape_suivante.ordre}{suffixe_filtre}#zone-etape"
        if (circuit and etape_suivante)
        else ""
    )
    prev_url = (
        f"?circuit={circuit.slug}&ordre={etape_precedente.ordre}{suffixe_filtre}#zone-etape"
        if (circuit and etape_precedente)
        else ""
    )

    etape_config = (getattr(etape, "config_activite", None) or {}) if etape else {}
    etape_type = (getattr(etape, "type_activite", Etape.TYPE_SAISIE) or Etape.TYPE_SAISIE) if etape else Etape.TYPE_SAISIE
    etape_chapitre_num = (
        (getattr(etape, "chapitre", None) or ((etape.ordre - 1) // 10 + 1)) if etape else 1
    )
    chapitre_courant = next((ch for ch in chapitres if ch["numero"] == etape_chapitre_num), None)

    contexte = {
        "circuits": circuits,
        "circuits_infos": circuits_infos,
        "circuit": circuit,
        "fil_conducteur": fil_conducteur,
        "chapitres": chapitres,
        "chapitre_courant": chapitre_courant,
        "chapitre_filtre": chapitre_filtre,
        "etape": etape,
        "etape_cote": f"{fil_conducteur['cote_prefixe']}-{etape.ordre:03d}" if etape else "",
        "etape_type": etape_type,
        "etape_type_label": TYPES_LABELS.get(etape_type, "Saisie libre"),
        "etape_config": etape_config,
        "est_validee": est_validee,
        "est_en_erreur": est_en_erreur,
        "est_a_revoir": est_a_revoir,
        "score": score,
        "verdict": verdict,
        "bonne_reponse": bonne_reponse,
        "explication": explication,
        "saisie_soumise": saisie_soumise,
        "tri_correct": tri_correct,
        "next_url": next_url,
        "prev_url": prev_url,
        "filtre": filtre,
        "recherche": recherche,
        "stats": stats_globales,
        "etapes_catalogue": etapes_catalogue,
    }
    return render(request, "memoire/index.html", contexte)


def reinitialiser_circuit(request):
    slug = (
        request.POST.get("circuit")
        or request.GET.get("circuit")
        or request.session.get("circuit_actif")
        or "circuit-du-livre"
    )

    for store_key in ("scriptorium_validees", "scriptorium_erreurs", "scriptorium_a_revoir"):
        store = request.session.get(store_key)
        if isinstance(store, dict):
            for cle in [k for k in store if k.startswith(f"{slug}:")]:
                store.pop(cle, None)
            request.session[store_key] = store

    reset_score = request.POST.get("reset_score") or request.GET.get("reset_score")
    if reset_score == "1":
        request.session["scriptorium_score"] = 0

    ProgressionCircuit.objects.filter(circuit__slug=slug).delete()
    request.session["circuit_actif"] = slug
    request.session.modified = True

    return redirect(f"/?circuit={slug}&ordre=1#zone-etape")


def demo_motion(request):
    return render(request, "memoire/demo-scriptorium.html")
