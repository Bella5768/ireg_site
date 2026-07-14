"""Commande de creation de contenu de demonstration.

Usage :
    python manage.py seed_demo

Cree (si absents) : departements, actualites, projets, publications,
evenements et partenaires pour animer le site en developpement.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Cree du contenu de demonstration (actualites, projets, publications, evenements, partenaires)."

    def handle(self, *args, **options):
        from apps.departments.models import Department
        from apps.events.models import Event
        from apps.news.models import Article
        from apps.partners.models import Partner
        from apps.projects.models import Project
        from apps.publications.models import Publication

        now = timezone.now()

        # --- Departements (requis par projets / publications) ---
        departments_data = [
            ("MREE", "Milieux Recepteurs, Ecotoxicologie et Ecosystemes", "Biodiversite et ecosystemes"),
            ("BAT", "Biotechnologies et Agro-Transformation", "Biotechnologies"),
            ("GD", "Gestion des Dechets", "Dechets et assainissement"),
            ("MAB", "Programme Man and Biosphere", "Reserves de biosphere"),
            ("HNG", "Herbier National de Guinee", "Botanique et conservation"),
        ]
        departments = {}
        for i, (code, name, domain) in enumerate(departments_data):
            dept, created = Department.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "domain": domain,
                    "description": f"Le departement {code} ({name}) conduit des recherches dans le domaine : {domain}.",
                    "order": i,
                },
            )
            departments[code] = dept
            if created:
                self.stdout.write(self.style.SUCCESS(f"Departement cree : {code}"))

        # --- Actualites ---
        articles_data = [
            ("Lancement du programme national de suivi de la biodiversite", "recherche",
             "L'IREG lance un programme quinquennal de suivi de la biodiversite dans les aires protegees de Guinee."),
            ("Atelier de formation sur la gestion des dechets plastiques", "formation",
             "Trente cadres formes aux techniques de valorisation des dechets plastiques a Conakry."),
            ("Signature d'un partenariat avec l'Universite de Conakry", "partenariat",
             "Un accord-cadre de cooperation scientifique signe pour renforcer la recherche environnementale."),
        ]
        for i, (title, category, excerpt) in enumerate(articles_data):
            article, created = Article.objects.get_or_create(
                title=title,
                defaults={
                    "category": category,
                    "excerpt": excerpt,
                    "content": f"<p>{excerpt}</p><p>Plus de details seront communiques prochainement par la Direction Generale de l'IREG.</p>",
                    "status": "published",
                    "published_at": now - timedelta(days=i * 5),
                    "author_name_override": "Cellule communication IREG",
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Article cree : {title[:50]}"))

        # --- Projets ---
        projects_data = [
            ("Cartographie des mangroves du littoral guineen", "MREE",
             "Inventaire et cartographie des mangroves pour orienter les politiques de conservation du littoral.",
             9.535, -13.68, "Littoral de Conakry"),
            ("Valorisation energetique des dechets menagers", "GD",
             "Etude pilote de production de biogaz a partir des dechets menagers de la ville de Conakry.",
             9.641, -13.578, "Commune de Ratoma"),
            ("Restauration ecologique du Mont Nimba", "MAB",
             "Programme de restauration des ecosystemes degrades de la reserve de biosphere du Mont Nimba.",
             7.617, -8.4, "Mont Nimba, Lola"),
        ]
        for i, (title, dept_code, description, lat, lng, location) in enumerate(projects_data):
            project, created = Project.objects.get_or_create(
                title=title,
                defaults={
                    "status": "en_cours",
                    "description": description,
                    "objectives": "Produire des donnees scientifiques fiables pour la decision publique.",
                    "latitude": lat,
                    "longitude": lng,
                    "location_description": location,
                    "department": departments[dept_code],
                    "start_date": (now - timedelta(days=200)).date(),
                    "is_featured": True,
                    "order": i,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Projet cree : {title[:50]}"))

        # --- Publications ---
        publications_data = [
            ("Diversite floristique des forets classees de Guinee maritime", "article", "HNG",
             "Camara S.; Diallo M.", "Journal of West African Botany", 2025),
            ("Evaluation de la qualite des eaux du bassin du Konkoure", "rapport", "MREE",
             "Bah A.; Sylla I.; Conde F.", "", 2024),
            ("Potentiel biotechnologique des micro-organismes des sols miniers", "these", "BAT",
             "Kourouma D.", "", 2024),
        ]
        for title, pub_type, dept_code, authors, journal, year in publications_data:
            pub, created = Publication.objects.get_or_create(
                title=title,
                defaults={
                    "pub_type": pub_type,
                    "authors": authors,
                    "journal": journal,
                    "year": year,
                    "department": departments[dept_code],
                    "abstract": "Resume disponible aupres du departement concerne.",
                    "status": "published",
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Publication creee : {title[:50]}"))

        # --- Evenements ---
        events_data = [
            ("Colloque international sur la biodiversite ouest-africaine", "colloque",
             "Conakry, Palais du Peuple", 20),
            ("Soutenance de these : ecotoxicologie des milieux aquatiques", "soutenance",
             "Amphi A, Universite de Conakry", 35),
            ("Seminaire de restitution du programme MAB 2026", "seminaire",
             "Siege IREG, Conakry", 50),
        ]
        for title, event_type, location, days_ahead in events_data:
            start = now + timedelta(days=days_ahead)
            event, created = Event.objects.get_or_create(
                title=title,
                defaults={
                    "event_type": event_type,
                    "description": f"{title}. Ouvert aux chercheurs, etudiants et partenaires institutionnels.",
                    "location": location,
                    "start_at": start,
                    "end_at": start + timedelta(hours=8),
                    "is_published": True,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Evenement cree : {title[:50]}"))

        # --- Partenaires ---
        partners_data = [
            ("Ministere de l'Environnement et du Developpement Durable", "institutionnel", "Guinee"),
            ("Universite Gamal Abdel Nasser de Conakry", "universitaire", "Guinee"),
            ("UNESCO - Programme MAB", "international", "France"),
            ("Union Internationale pour la Conservation de la Nature", "ong", "Suisse"),
            ("Banque Mondiale", "financier", "Etats-Unis"),
        ]
        for i, (name, category, country) in enumerate(partners_data):
            partner, created = Partner.objects.get_or_create(
                name=name,
                defaults={
                    "category": category,
                    "country": country,
                    "short_description": f"Partenaire {category} de l'IREG.",
                    "is_featured": True,
                    "is_active": True,
                    "order": i,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Partenaire cree : {name[:50]}"))

        self.stdout.write(self.style.SUCCESS("Contenu de demonstration cree avec succes."))
