import re
from urllib.parse import parse_qs, urlparse

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .forms import MediaForm
from .models import Media, MediaType


def _extract_embed_id(url):
    """Extrait l'ID d'une video YouTube ou Vimeo depuis son URL."""
    if not url:
        return ""
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    if "youtu.be" in host:
        return parsed.path.lstrip("/")
    if "youtube.com" in host:
        qs = parse_qs(parsed.query)
        if "v" in qs:
            return qs["v"][0]
        match = re.search(r"/embed/([\w-]+)", parsed.path)
        if match:
            return match.group(1)
    if "vimeo.com" in host:
        return parsed.path.lstrip("/").split("/")[0]
    return ""


@login_required
def index(request):
    """Liste de la mediatheque (MF-MED)."""
    media_type = request.GET.get("type")
    medias = Media.objects.all()
    if media_type:
        medias = medias.filter(media_type=media_type)
    return render(
        request,
        "media_library/index.html",
        {"medias": medias, "current_type": media_type},
    )


@login_required
def upload(request):
    """Ajout d'un media (image, document ou video embed)."""
    if request.method == "POST":
        form = MediaForm(request.POST, request.FILES)
        if form.is_valid():
            media = form.save(commit=False)
            uploaded = form.cleaned_data.get("file")

            if media.media_type == MediaType.VIDEO_EMBED:
                media.embed_id = _extract_embed_id(media.embed_url)
            elif uploaded:
                media.original_filename = uploaded.name[:255]
                media.file_size = uploaded.size
                if media.media_type == MediaType.IMAGE:
                    try:
                        from PIL import Image

                        with Image.open(uploaded) as img:
                            media.width, media.height = img.size
                    except Exception:
                        pass

            media.save()
            messages.success(request, _("Media ajoute avec succes."))
            return redirect("manage_media:index")
    else:
        form = MediaForm()
    return render(request, "media_library/upload.html", {"form": form})


@login_required
@require_POST
def delete(request, pk):
    """Suppression d'un media."""
    media = get_object_or_404(Media, pk=pk)
    if media.file:
        media.file.delete(save=False)
    if media.thumbnail:
        media.thumbnail.delete(save=False)
    media.delete()
    messages.success(request, _("Media supprime."))
    return redirect("manage_media:index")
