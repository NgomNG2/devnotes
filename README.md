# devnotes

Un starter Django + PostgreSQL : notes personnelles en Markdown, avec recherche
plein-texte, prêt à être étendu.

## Stack

- Python 3.14, Django 6.1
- PostgreSQL (champ `tsvector` + index GIN pour la recherche)
- uv pour la gestion des dépendances
- ruff + pytest pour la qualité

## Fonctionnalités

- Utilisateur personnalisé (`AUTH_USER_MODEL`) avec email unique
- Authentification : inscription, login/logout, réinitialisation de mot de passe
- Notes en Markdown (rendu sûr via `markdown` + `bleach`)
- Tags libres avec autocomplétion, notes épinglées
- Recherche plein-texte PostgreSQL, racinisée en français et insensible aux accents
- Pagination et recherche live (HTMX)
- Chaque utilisateur ne voit que ses propres notes

## Démarrage

Prérequis : PostgreSQL en local et [uv](https://docs.astral.sh/uv/).

```bash
# 1. Dépendances
uv sync

# 2. Configuration
cp .env.example .env
#    puis renseigner SECRET_KEY, DB_NAME, DB_USER, DB_PASSWORD…

# 3. Base de données
#    (créer la base et l'utilisateur Postgres si nécessaire)
uv run python manage.py migrate
uv run python manage.py createsuperuser

# 4. Lancer
uv run python manage.py runserver
```

Application : http://127.0.0.1:8000/ · Admin : http://127.0.0.1:8000/admin/

## Tests et qualité

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

> Le rôle PostgreSQL doit avoir le droit `CREATEDB` pour que Django puisse créer la base de test :
> `psql -U postgres -c "ALTER ROLE django_user CREATEDB;"`

## Structure

```
config/          # projet Django (settings, urls, wsgi/asgi)
accounts/        # app utilisateur personnalisé
devnotes/        # app notes : models, vues CRUD, recherche plein-texte
templates/       # templates partagés (base, login)
```

## Roadmap

- [x] Inscription publique
- [ ] Partage de notes entre utilisateurs
- [ ] API REST (DRF ou Django Ninja)
- [ ] Export Markdown / import de fichiers
- [ ] Déploiement (Dockerfile, CI/CD)

## Licence

MIT
