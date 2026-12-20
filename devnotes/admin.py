from django.contrib import admin

from .models import Note, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("nom",)
    search_fields = ("nom",)


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("titre", "owner", "epinglee", "modifie_le")
    list_filter = ("epinglee", "tags")
    search_fields = ("titre", "corps")
