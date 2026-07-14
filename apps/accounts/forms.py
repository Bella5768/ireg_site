"""Formulaires du back-office IREG (Phase 5)."""
from django import forms

from apps.news.models import Article


class ArticleForm(forms.ModelForm):
    """Formulaire de creation/edition d'article avec editeur riche TipTap.

    Le champ ``content`` est alimente par TipTap cote client (HTML) puis
    assaini au serveur via bleach avant sauvegarde.
    """

    class Meta:
        model = Article
        fields = [
            "title",
            "category",
            "excerpt",
            "content",
            "image",
            "status",
            "scheduled_at",
            "meta_title",
            "meta_description",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "excerpt": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            # Textarea masque : TipTap ecrit le HTML dedans avant submit
            "content": forms.Textarea(attrs={"class": "form-control d-none", "id": "id_content"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "scheduled_at": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "meta_title": forms.TextInput(attrs={"class": "form-control"}),
            "meta_description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_at"].input_formats = ["%Y-%m-%dT%H:%M"]
        # L'image n'est requise qu'a la creation
        if self.instance and self.instance.pk:
            self.fields["image"].required = False

    def clean_content(self):
        """Assainit le HTML produit par TipTap (RGSEC / anti-XSS)."""
        import bleach

        content = self.cleaned_data.get("content", "")
        allowed_tags = [
            "p", "br", "strong", "em", "u", "s", "h1", "h2", "h3", "h4",
            "ul", "ol", "li", "blockquote", "a", "img", "pre", "code",
            "hr", "span",
        ]
        allowed_attrs = {
            "a": ["href", "title", "target", "rel"],
            "img": ["src", "alt", "title", "width", "height"],
            "span": ["style"],
        }
        return bleach.clean(
            content,
            tags=allowed_tags,
            attributes=allowed_attrs,
            strip=True,
        )
