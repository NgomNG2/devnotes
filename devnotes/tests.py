import html

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Note

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="fatou", email="fatou@example.com", password="secret123"
    )


@pytest.fixture
def autre_utilisateur(db):
    return User.objects.create_user(
        username="moussa", email="moussa@example.com", password="secret123"
    )


@pytest.fixture
def note(user):
    return Note.objects.create(
        owner=user,
        titre="Recherche Postgres",
        corps="Le plein-texte avec tsvector et index GIN.",
    )


def test_liste_exige_une_connexion(client):
    response = client.get(reverse("note_liste"))
    assert response.status_code == 302
    assert reverse("login") in response["Location"]


def test_liste_ne_montre_que_ses_notes(client, user, autre_utilisateur):
    Note.objects.create(owner=user, titre="Note de Fatou", corps="x")
    Note.objects.create(owner=autre_utilisateur, titre="Note de Moussa", corps="x")
    client.force_login(user)

    response = client.get(reverse("note_liste"))

    assert response.status_code == 200
    # unescape : inverse l'auto-échappement HTML du template (apostrophes, &, <…)
    contenu = html.unescape(response.content.decode())
    assert "Note de Fatou" in contenu
    assert "Note de Moussa" not in contenu


def test_detail_dune_note_dautrui_renvoie_404(client, user, autre_utilisateur):
    note = Note.objects.create(owner=autre_utilisateur, titre="Privée", corps="x")
    client.force_login(user)

    response = client.get(reverse("note_detail", args=[note.pk]))

    assert response.status_code == 404


def test_creation_attribue_le_proprietaire(client, user):
    client.force_login(user)

    response = client.post(
        reverse("note_create"), {"titre": "Nouvelle", "corps": "corps", "tags": []}
    )

    assert response.status_code == 302
    assert Note.objects.get(titre="Nouvelle").owner == user


def test_recherche_plein_texte(client, user, note):
    client.force_login(user)

    response = client.get(reverse("note_liste"), {"q": "tsvector"})

    assert response.status_code == 200
    assert list(response.context["notes"]) == [note]


def test_recherche_insensible_aux_accents(client, user):
    Note.objects.create(owner=user, titre="Première note", corps="x")
    client.force_login(user)

    response = client.get(reverse("note_liste"), {"q": "premiere"})

    assert response.status_code == 200
    assert response.context["notes"].count() == 1


def test_markdown_est_rendu_en_html(client, user, note):
    client.force_login(user)

    response = client.get(reverse("note_detail", args=[note.pk]))

    assert response.status_code == 200
    assert "<p>" in response.context["corps_html"]
