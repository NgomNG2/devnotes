import bleach
import markdown
from django.contrib.auth.decorators import login_required
from django.contrib.postgres.search import SearchQuery, SearchRank
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import NoteForm
from .models import Note, Tag, normaliser

# Balises autorisées après conversion Markdown -> HTML (anti-XSS).
ALLOWED_TAGS = {
    "p",
    "br",
    "hr",
    "pre",
    "code",
    "blockquote",
    "ul",
    "ol",
    "li",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "strong",
    "em",
    "a",
    "table",
    "thead",
    "tbody",
    "tr",
    "th",
    "td",
}
ALLOWED_ATTRIBUTES = {"a": ["href", "title"]}


def render_markdown(text: str) -> str:
    html = markdown.markdown(text, extensions=["fenced_code", "tables"])
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRIBUTES)


def _tags_du_user(user):
    """Tags utilisés dans les notes d'un utilisateur."""
    return Tag.objects.filter(notes__owner=user).distinct()


@login_required
def note_liste(request):
    notes = Note.objects.filter(owner=request.user)
    q = request.GET.get("q", "").strip()
    tag = request.GET.get("tag", "").strip()

    if q:
        # Recherche plein-texte Postgres, racinisée en français.
        query = SearchQuery(normaliser(q), config="french", search_type="websearch")
        notes = (
            notes.annotate(rank=SearchRank("search_vector", query))
            .filter(search_vector=query)
            .order_by("-rank", "-epinglee", "-modifie_le")
        )
    if tag:
        notes = notes.filter(tags__nom=tag)

    page_obj = Paginator(notes, 6).get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "q": q,
        "tag": tag,
        "tags": _tags_du_user(request.user),
    }
    # Requête HTMX (recherche live) : on ne renvoie que le fragment de résultats.
    template = (
        "devnotes/_resultats_notes.html"
        if request.headers.get("HX-Request")
        else "devnotes/note_liste.html"
    )
    return render(request, template, context)


@login_required
def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    return render(
        request,
        "devnotes/note_detail.html",
        {"note": note, "corps_html": render_markdown(note.corps)},
    )


@login_required
def note_create(request):
    form = NoteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        note = form.save(commit=False)
        note.owner = request.user
        note.save()
        form.save_tags()
        return redirect("note_detail", pk=note.pk)
    return render(
        request,
        "devnotes/note_form.html",
        {"form": form, "all_tags": _tags_du_user(request.user)},
    )


@login_required
def note_update(request, pk):
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    form = NoteForm(request.POST or None, instance=note)
    if request.method == "POST" and form.is_valid():
        note = form.save()
        form.save_tags()
        return redirect("note_detail", pk=note.pk)
    return render(
        request,
        "devnotes/note_form.html",
        {"form": form, "note": note, "all_tags": _tags_du_user(request.user)},
    )


@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    if request.method == "POST":
        note.delete()
        return redirect("note_liste")
    return render(request, "devnotes/note_confirm_delete.html", {"note": note})
