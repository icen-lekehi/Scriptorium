import unicodedata
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .etapes_data import charger_donnees
from .models import Circuit, Etape, ProgressionCircuit


def _normaliser(texte: str) -> str:
    texte = unicodedata.normalize("NFKD", texte or "")
    sans_accents = "".join(ch for ch in texte if not unicodedata.combining(ch))
    return " ".join(sans_accents.lower().strip().split())


def _session_key(request) -> str:
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def index(request):
    if not Circuit.objects.exists():
        charger_donnees()

    circuits = list(Circuit.objects.all())
    slug_demande = request.GET.get("circuit")
    circuit_actif = next((c for c in circuits if c.slug == slug_demande), circuits[0])

    etapes = list(circuit_actif.etapes.all())
    cle = _session_key(request)
    progression, _ = ProgressionCircuit.objects.get_or_create(
        session_key=cle,
        circuit=circuit_actif,
    )

    etapes_validees_ids = list(progression.etapes_validees.values_list("id", flat=True))
    score_total = sum(
        ProgressionCircuit.objects.filter(session_key=cle).values_list("score", flat=True)
    )

    return render(
        request,
        "memoire/index.html",
        {
            "circuits": circuits,
            "circuit_actif": circuit_actif,
            "etapes": etapes,
            "etapes_validees_ids": etapes_validees_ids,
            "progression": progression,
            "score_total": score_total,
        },
    )


@require_POST
def valider_etape(request, etape_id: int):
    etape = get_object_or_404(Etape, pk=etape_id)
    cle = _session_key(request)
    progression, _ = ProgressionCircuit.objects.get_or_create(
        session_key=cle,
        circuit=etape.circuit,
    )

    reponse_joueur = _normaliser(request.POST.get("reponse", ""))
    attendue = _normaliser(etape.reponse_attendue)

    deja_validee = progression.etapes_validees.filter(pk=etape.pk).exists()
    if reponse_joueur and (reponse_joueur == attendue or attendue in reponse_joueur):
        if not deja_validee:
            progression.etapes_validees.add(etape)
            progression.score += etape.points
            if progression.score > progression.meilleur_score:
                progression.meilleur_score = progression.score
            progression.save()
        messages.success(request, f"Sceau émeraude apposé sur « {etape.titre} » (+{etape.points} pts).")
    else:
        messages.error(request, "Sceau bordeaux : ce n'est pas encore le bon terme. Consultez l'indice ou la fiche.")

    return redirect(f"/?circuit={etape.circuit.slug}")


@require_POST
def reset_circuit(request, slug: str):
    circuit = get_object_or_404(Circuit, slug=slug)
    cle = _session_key(request)
    progression = ProgressionCircuit.objects.filter(session_key=cle, circuit=circuit).first()
    if progression:
        progression.etapes_validees.clear()
        progression.score = 0
        progression.save()
    messages.info(request, f"Progression réinitialisée pour « {circuit.titre} ».")
    return redirect(f"/?circuit={circuit.slug}")
