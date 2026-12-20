from django.urls import path

from . import views

urlpatterns = [
    path("", views.note_liste, name="note_liste"),
    path("notes/nouvelle/", views.note_create, name="note_create"),
    path("notes/<int:pk>/", views.note_detail, name="note_detail"),
    path("notes/<int:pk>/editer/", views.note_update, name="note_update"),
    path("notes/<int:pk>/supprimer/", views.note_delete, name="note_delete"),
]
