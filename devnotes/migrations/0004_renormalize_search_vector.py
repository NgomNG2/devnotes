import unicodedata

from django.contrib.postgres.search import SearchVector
from django.db import migrations
from django.db.models import Value


def normaliser(texte):
    return "".join(
        c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c)
    )


def renormalize(apps, schema_editor):
    """Reconstruit search_vector sans accents (copie locale de la logique du modèle)."""
    Note = apps.get_model("devnotes", "Note")
    db = schema_editor.connection.alias
    for note in Note.objects.using(db).iterator():
        Note.objects.using(db).filter(pk=note.pk).update(
            search_vector=SearchVector(Value(normaliser(note.titre)), weight="A", config="french")
            + SearchVector(Value(normaliser(note.corps)), weight="B", config="french")
        )


class Migration(migrations.Migration):

    dependencies = [
        ('devnotes', '0003_backfill_search_vector'),
    ]

    operations = [
        migrations.RunPython(renormalize, migrations.RunPython.noop),
    ]
