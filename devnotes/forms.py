from django import forms

from .models import Note, Tag


class NoteForm(forms.ModelForm):
    tags_text = forms.CharField(
        label="Tags",
        required=False,
        help_text="Séparés par des virgules, ex. : django, postgres",
        widget=forms.TextInput(attrs={"list": "tags-list", "placeholder": "django, postgres…"}),
    )

    class Meta:
        model = Note
        fields = ("titre", "corps", "epinglee")
        widgets = {
            "corps": forms.Textarea(attrs={"rows": 14}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["tags_text"].initial = ", ".join(
                self.instance.tags.values_list("nom", flat=True)
            )

    def clean_tags_text(self):
        noms = [
            nom.strip().lower() for nom in self.cleaned_data["tags_text"].split(",") if nom.strip()
        ]
        return list(dict.fromkeys(noms))  # dédoublonne en gardant l'ordre

    def save_tags(self):
        """Crée les tags manquants puis remplace les tags de la note."""
        tags = []
        for nom in self.cleaned_data.get("tags_text") or []:
            tag = Tag.objects.filter(nom__iexact=nom).first()
            tags.append(tag or Tag.objects.create(nom=nom))
        self.instance.tags.set(tags)
