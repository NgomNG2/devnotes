import unicodedata

from django.conf import settings
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector, SearchVectorField
from django.db import models
from django.db.models import Value


def normaliser(texte: str) -> str:
    """Retire les accents : 'première' et 'premiere' doivent se rejoindre."""
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFKD", texte)
        if not unicodedata.combining(caractere)
    )


class Tag(models.Model):
    nom = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Note(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notes",
    )
    titre = models.CharField(max_length=200)
    corps = models.TextField()
    tags = models.ManyToManyField(Tag, blank=True, related_name="notes")
    epinglee = models.BooleanField(default=False)
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)
    # Document tsvector rempli automatiquement, indexé en GIN par PostgreSQL.
    search_vector = SearchVectorField(null=True, editable=False)

    class Meta:
        # Les notes épinglées d'abord, puis les plus récemment modifiées.
        ordering = ["-epinglee", "-modifie_le"]
        indexes = [GinIndex(fields=["search_vector"], name="note_search_vector_gin")]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Recalcule le vecteur : titre pondéré A, corps pondéré B, en français.
        Note.objects.filter(pk=self.pk).update(
            search_vector=SearchVector(Value(normaliser(self.titre)), weight="A", config="french")
            + SearchVector(Value(normaliser(self.corps)), weight="B", config="french")
        )
