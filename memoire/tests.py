import unicodedata

from django.test import TestCase

from .etapes_data import charger_donnees
from .models import Circuit, Etape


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
    brut = (attendue or "").replace(";", "|")
    alternatives = {_normaliser(alt) for alt in brut.split("|") if alt.strip()}
    return saisie_norm in alternatives


class ScriptoriumEtapesTests(TestCase):
    def test_charger_donnees_100_et_idempotence(self):
        premier = charger_donnees(100)
        self.assertEqual(premier["circuits"], 2)
        self.assertEqual(premier["etapes"], 200)
        self.assertEqual(Circuit.objects.count(), 2)
        self.assertEqual(Etape.objects.count(), 200)

        # Un second appel ne doit pas créer de doublons
        second = charger_donnees(100)
        self.assertEqual(second["etapes"], 200)
        self.assertEqual(Circuit.objects.count(), 2)
        self.assertEqual(Etape.objects.count(), 200)

    def test_purge_ordres_excedentaires(self):
        charger_donnees(100)
        circuit = Circuit.objects.get(slug="circuit-du-livre")
        Etape.objects.create(
            circuit=circuit,
            ordre=101,
            titre="Orpheline",
            enonce="Enonce test",
            indice="Indice",
            explication="Explication",
            points=10,
            **{_champ_reponse(Etape()): "test"},
        )
        self.assertEqual(circuit.etapes.count(), 101)

        charger_donnees(100)
        self.assertEqual(circuit.etapes.count(), 100)
        self.assertFalse(circuit.etapes.filter(ordre=101).exists())

    def test_unicite_des_ordres_et_champs_non_vides(self):
        charger_donnees(100)
        for slug in ("circuit-du-livre", "circuit-des-archives"):
            circuit = Circuit.objects.get(slug=slug)
            ordres = list(circuit.etapes.order_by("ordre").values_list("ordre", flat=True))
            self.assertEqual(len(ordres), 100)
            self.assertEqual(len(set(ordres)), 100)
            self.assertEqual(ordres, list(range(1, 101)))

            for etape in circuit.etapes.all():
                champ_rep = _champ_reponse(etape)
                self.assertTrue(etape.titre.strip())
                self.assertTrue(etape.enonce.strip())
                self.assertTrue(getattr(etape, champ_rep).strip())
                self.assertGreater(etape.points, 0)

    def test_normalisation_et_alternatives(self):
        self.assertTrue(_reponse_valide("RÉCOLEMENT", "recolement|recollement"))
        self.assertTrue(_reponse_valide("  recollement  ", "recolement|recollement"))
        self.assertTrue(_reponse_valide("DéPôt LéGaL", "depot legal;depot-legal"))
        self.assertTrue(_reponse_valide("bon de commande", "bon de commande|commande"))
        self.assertFalse(_reponse_valide("", "isbn"))
        self.assertFalse(_reponse_valide("issn", "isbn"))