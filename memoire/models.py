from django.db import models


class Circuit(models.Model):
    slug = models.SlugField(unique=True, max_length=80)
    titre = models.CharField(max_length=150)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.titre


class Etape(models.Model):
    TYPE_SAISIE = "saisie"
    TYPE_QCM = "qcm"
    TYPE_TRI = "tri"
    TYPE_CAS = "cas"
    TYPE_CHOICES = [
        (TYPE_SAISIE, "Saisie libre"),
        (TYPE_QCM, "QCM normatif"),
        (TYPE_TRI, "Tri de séquence"),
        (TYPE_CAS, "Diagnostic sur cas"),
    ]

    circuit = models.ForeignKey(Circuit, on_delete=models.CASCADE, related_name="etapes")
    ordre = models.PositiveIntegerField()
    titre = models.CharField(max_length=150)
    enonce = models.TextField()
    indice = models.TextField(blank=True, default="")
    reponse_attendue = models.CharField(max_length=200)
    explication = models.TextField(blank=True, default="")
    points = models.PositiveIntegerField(default=10)
    chapitre = models.PositiveSmallIntegerField(default=1)
    type_activite = models.CharField(
        max_length=16,
        choices=TYPE_CHOICES,
        default=TYPE_SAISIE,
        blank=True,
    )
    config_activite = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["circuit", "ordre"]
        unique_together = [("circuit", "ordre")]

    def __str__(self):
        return f"{self.circuit.titre} - {self.ordre}. {self.titre}"


class ProgressionCircuit(models.Model):
    session_key = models.CharField(max_length=64, db_index=True)
    circuit = models.ForeignKey(Circuit, on_delete=models.CASCADE, related_name="progressions")
    score = models.PositiveIntegerField(default=0)
    meilleur_score = models.PositiveIntegerField(default=0)
    etapes_validees = models.ManyToManyField(Etape, blank=True, related_name="progressions_validees")
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("session_key", "circuit")]

    def __str__(self):
        return f"{self.session_key[:8]} - {self.circuit.slug} ({self.score} pts)"
