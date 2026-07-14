"""Formulaires de la mediatheque back-office (Phase 5)."""
from django import forms

from .models import Media, MediaType


class MediaForm(forms.ModelForm):
    """Formulaire d'ajout d'un media (image, document ou video embed)."""

    class Meta:
        model = Media
        fields = [
            "media_type",
            "file",
            "embed_url",
            "title",
            "description",
            "alt_text",
        ]
        widgets = {
            "media_type": forms.Select(attrs={"class": "form-select"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "embed_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://youtube.com/watch?v=..."}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "alt_text": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()
        media_type = cleaned.get("media_type")
        file = cleaned.get("file")
        embed_url = cleaned.get("embed_url")

        if media_type == MediaType.VIDEO_EMBED:
            if not embed_url:
                self.add_error("embed_url", "URL requise pour une video embed.")
        else:
            if not file:
                self.add_error("file", "Fichier requis pour une image ou un document.")
        return cleaned
