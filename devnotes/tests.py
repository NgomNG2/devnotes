import html

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Note, Tag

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
        reverse("note_create"), {"titre": "Nouvelle", "corps": "corps", "tags_text": ""}
    )

    assert response.status_code == 302
    assert Note.objects.get(titre="Nouvelle").owner == user


def test_recherche_plein_texte(client, user, note):
    client.force_login(user)

    response = client.get(reverse("note_liste"), {"q": "tsvector"})

    assert response.status_code == 200
    assert list(response.context["page_obj"]) == [note]


def test_recherche_insensible_aux_accents(client, user):
    Note.objects.create(owner=user, titre="Première note", corps="x")
    client.force_login(user)

    response = client.get(reverse("note_liste"), {"q": "premiere"})

    assert response.status_code == 200
    assert response.context["page_obj"].paginator.count == 1


def test_markdown_est_rendu_en_html(client, user, note):
    client.force_login(user)

    response = client.get(reverse("note_detail", args=[note.pk]))

    assert response.status_code == 200
    assert "<p>" in response.context["corps_html"]


def test_creation_avec_tags_en_texte_libre(client, user):
    client.force_login(user)

    client.post(
        reverse("note_create"),
        {"titre": "Avec tags", "corps": "x", "tags_text": "Django, Postgres, django"},
    )

    note = Note.objects.get(titre="Avec tags")
    # minuscules et sans doublon
    assert set(note.tags.values_list("nom", flat=True)) == {"django", "postgres"}


def test_reutilisation_dun_tag_existant(client, user):
    Tag.objects.create(nom="django")
    client.force_login(user)

    client.post(reverse("note_create"), {"titre": "T", "corps": "x", "tags_text": "django"})

    assert Tag.objects.filter(nom__iexact="django").count() == 1


def test_edition_remplace_les_tags(client, user):
    note = Note.objects.create(owner=user, titre="T", corps="x")
    note.tags.add(Tag.objects.create(nom="vieux"))
    client.force_login(user)

    client.post(
        reverse("note_update", args=[note.pk]),
        {"titre": "T", "corps": "x", "tags_text": "nouveau"},
    )

    assert list(note.tags.values_list("nom", flat=True)) == ["nouveau"]


def test_formulaire_edition_pre_remplit_les_tags(client, user):
    note = Note.objects.create(owner=user, titre="T", corps="x")
    note.tags.add(Tag.objects.create(nom="django"), Tag.objects.create(nom="postgres"))
    client.force_login(user)

    response = client.get(reverse("note_update", args=[note.pk]))

    assert response.context["form"]["tags_text"].value() == "django, postgres"


def test_pagination(client, user):
    for i in range(8):
        Note.objects.create(owner=user, titre=f"Note {i:02d}", corps="x")
    client.force_login(user)

    page1 = client.get(reverse("note_liste"))
    page2 = client.get(reverse("note_liste"), {"page": 2})

    assert page1.context["page_obj"].paginator.count == 8
    assert len(page1.context["page_obj"]) == 6
    assert len(page2.context["page_obj"]) == 2


def test_recherche_htmx_renvoie_le_fragment(client, user, note):
    client.force_login(user)

    response = client.get(reverse("note_liste"), headers={"HX-Request": "true"})

    assert response.status_code == 200
    noms = [t.name for t in response.templates if t.name]
    assert "devnotes/_resultats_notes.html" in noms
    assert "devnotes/note_liste.html" not in noms
