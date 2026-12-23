from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


def test_page_inscription_accessible(client, db):
    assert client.get(reverse("signup")).status_code == 200


def test_inscription_cree_un_utilisateur(client, db):
    response = client.post(
        reverse("signup"),
        {
            "username": "amina",
            "email": "amina@example.com",
            "password1": "un-mot-de-passe-solide-42",
            "password2": "un-mot-de-passe-solide-42",
        },
    )

    assert response.status_code == 302
    assert User.objects.filter(username="amina", email="amina@example.com").exists()


def test_page_reset_mot_de_passe(client, db):
    assert client.get(reverse("password_reset")).status_code == 200
