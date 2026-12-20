from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Fournit login, logout, changement/reset de mot de passe, etc.
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("devnotes.urls")),
]
