"""Script pour creer les fixtures initiales (Phase 9)."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
django.setup()

from apps.departments.models import Department, Laboratory
from apps.institution.models import Decret, HistoryEntry, GovernanceMember
from apps.accounts.models import User


def create_departments():
    """Creer 5 departements."""
    deps_data = [
        ("DEP01", "Biodiversite et Conservation", "Etude de la faune et flore guineenne"),
        ("DEP02", "Changement Climatique", "Suivi des impacts climatiques et adaptation"),
        ("DEP03", "Qualite de l'Eau", "Analyse des ressources hydriques"),
        ("DEP04", "Sols et Agriculture", "Etude des sols et pratiques agricoles durables"),
        ("DEP05", "Energie Renouvelable", "Developpement des energies propres"),
    ]
    for code, name, domain in deps_data:
        Department.objects.get_or_create(code=code, defaults={"name": name, "domain": domain})
    print("5 departements crees.")


def create_laboratories():
    """Creer 10 laboratoires (2 par departement)."""
    deps = Department.objects.all()
    labs_data = [
        ("LAB01", "Ecologie Terrestre", "DEP01"),
        ("LAB02", "Botanique", "DEP01"),
        ("LAB03", "Meteorologie", "DEP02"),
        ("LAB04", "Oceanographie", "DEP02"),
        ("LAB05", "Hydrologie", "DEP03"),
        ("LAB06", "Chimie de l'Eau", "DEP03"),
        ("LAB07", "Pedologie", "DEP04"),
        ("LAB08", "Agroecologie", "DEP04"),
        ("LAB09", "Solaire", "DEP05"),
        ("LAB10", "Eolien", "DEP05"),
    ]
    for code, name, dep_code in labs_data:
        dept = Department.objects.get(code=dep_code)
        Laboratory.objects.get_or_create(code=code, defaults={"name": name, "department": dept})
    print("10 laboratoires crees.")


def create_institution():
    """Creer decrets, historique et gouvernance."""
    # Decret
    Decret.objects.get_or_create(
        reference="D/2024/0134/PRG/CNRD/SGG",
        defaults={
            "title": "Decret de creation de l'IREG",
            "date_signature": "2024-07-05",
            "order": 1,
        }
    )
    # Historique
    HistoryEntry.objects.get_or_create(
        year=2024,
        defaults={
            "title": "Creation de l'IREG",
            "description": "L'Institut de Recherche en Environnement de Guinee est cree par decret.",
            "icon": "bi-flag",
        }
    )
    # Direction
    dg, _ = GovernanceMember.objects.get_or_create(
        body="direction",
        role="Directeur General",
        defaults={
            "full_name": "Dr. Alpha Oumar Barry",
            "matricule": "DG-001",
            "order": 1,
        }
    )
    # Creer un utilisateur pour le DG
    User.objects.get_or_create(
        email="dg@ireg.edu.gn",
        defaults={
            "first_name": "Alpha Oumar",
            "last_name": "Barry",
            "role": "DG",
            "is_staff": True,
            "is_superuser": True,
        }
    )
    print("Institution et direction crees.")


if __name__ == "__main__":
    create_departments()
    create_laboratories()
    create_institution()
    print("Fixtures terminees !")
