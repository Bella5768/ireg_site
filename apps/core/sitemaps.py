"""Sitemaps pour SEO (Phase 8)."""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.departments.models import Department, Laboratory
from apps.news.models import Article
from apps.publications.models import Publication
from apps.projects.models import Project
from apps.events.models import Event
from apps.library.models import Document
from apps.partners.models import Partner


class StaticSitemap(Sitemap):
    """Sitemap pour les pages statiques."""
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return ["core:home", "institution:index"]

    def location(self, item):
        return reverse(item)


class DepartmentSitemap(Sitemap):
    """Sitemap pour les departements."""
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Department.objects.filter(is_active=True)

    def location(self, obj):
        return obj.get_absolute_url()


class LaboratorySitemap(Sitemap):
    """Sitemap pour les laboratoires."""
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Laboratory.objects.filter(is_active=True)

    def location(self, obj):
        return obj.get_absolute_url()


class ArticleSitemap(Sitemap):
    """Sitemap pour les articles."""
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Article.objects.filter(status="published")

    def lastmod(self, obj):
        return obj.published_at or obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class PublicationSitemap(Sitemap):
    """Sitemap pour les publications."""
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Publication.objects.filter(status="published")

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class ProjectSitemap(Sitemap):
    """Sitemap pour les projets."""
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Project.objects.all()

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class EventSitemap(Sitemap):
    """Sitemap pour les evenements."""
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Event.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class DocumentSitemap(Sitemap):
    """Sitemap pour les documents."""
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Document.objects.filter(is_public=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class PartnerSitemap(Sitemap):
    """Sitemap pour les partenaires."""
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Partner.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()
