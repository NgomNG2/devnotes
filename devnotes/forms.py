from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ("titre", "corps", "tags", "epinglee")
        widgets = {
            "corps": forms.Textarea(attrs={"rows": 14}),
        }
