from django.conf import settings
from django.db import models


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

    class Meta:
        # Les notes épinglées d'abord, puis les plus récemment modifiées.
        ordering = ["-epinglee", "-modifie_le"]

    def __str__(self):
        return self.titre
