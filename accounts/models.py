from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Utilisateur du projet, basé sur AbstractUser avec un email unique."""

    email = models.EmailField("adresse e-mail", unique=True)

    def __str__(self):
        return self.username
