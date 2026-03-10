"""
Génère des données de test réalistes pour le POC HelloTag CRM.
Lance avec : python seed.py
"""

from database import engine, SessionLocal
from models import Base, Prospect, Scan, Relance
from scoring import compute_score, get_statut
from datetime import datetime, timedelta
import random

Base.metadata.create_all(bind=engine)

PROSPECTS = [
    {"nom": "Laurent",  "prenom": "Marie",   "entreprise": "TechCorp",     "poste": "Directrice Marketing", "email": "marie.laurent@techcorp.fr"},
    {"nom": "Dubois",   "prenom": "Pierre",  "entreprise": "StartupXYZ",   "poste": "CEO",                  "email": "pierre.dubois@startupxyz.fr"},
    {"nom": "Chen",     "prenom": "Sophie",  "entreprise": "GroupeABC",    "poste": "Responsable RH",       "email": "sophie.chen@groupeabc.fr"},
    {"nom": "Martin",   "prenom": "Jean",    "entreprise": "FreelancePro", "poste": "Consultant",           "email": "jean.martin@gmail.com"},
    {"nom": "Bernard",  "prenom": "Claire",  "entreprise": "InnovateCo",   "poste": "CTO",                  "email": "claire.bernard@innovateco.fr"},
    {"nom": "Moreau",   "prenom": "Thomas",  "entreprise": "DigitalAgency","poste": "Directeur Commercial", "email": "thomas.moreau@digitalagency.fr"},
    {"nom": "Leroy",    "prenom": "Emma",    "entreprise": "RetailGroup",  "poste": "CMO",                  "email": "emma.leroy@retailgroup.fr"},
    {"nom": "Simon",    "prenom": "Lucas",   "entreprise": "BankFinance",  "poste": "Analyste",             "email": "lucas.simon@bankfinance.fr"},
    {"nom": "Petit",    "prenom": "Julie",   "entreprise": "MedTech",      "poste": "Business Dev",         "email": "julie.petit@medtech.fr"},
    {"nom": "Garcia",   "prenom": "Antoine", "entreprise": "AutoMotive",   "poste": "Directeur Achats",     "email": "antoine.garcia@automotive.fr"},
]

# Scénarios de comportement
SCENARIOS = [
    # (nb_scans, liens, recurrent) → lead chaud
    (7, ["linkedin", "calendly", "linkedin", "pdf", "calendly", "linkedin", "site"], True),
    (5, ["calendly", "linkedin", "pdf", "linkedin", "calendly"], True),
    # → lead tiède
    (3, ["linkedin", "pdf", "linkedin"], False),
    (2, ["linkedin", "site"], False),
    (4, ["youtube", "linkedin", "site", "linkedin"], False),
    # → lead froid
    (1, ["linkedin"], False),
    (2, ["site", "youtube"], False),
    (1, [None], False),
    (3, ["youtube", "site", None], False),
    (1, [None], False),
]


def seed():
    db = SessionLocal()
    db.query(Relance).delete()
    db.query(Scan).delete()
    db.query(Prospect).delete()
    db.commit()

    for i, (p_data, (nb_scans, liens, recurrent)) in enumerate(zip(PROSPECTS, SCENARIOS)):
        p = Prospect(**p_data)
        db.add(p)
        db.flush()

        base_time = datetime.utcnow() - timedelta(days=random.randint(1, 14))
        for j in range(nb_scans):
            lien = liens[j] if j < len(liens) else None
            scan = Scan(
                prospect_id=p.id,
                lien_clique=lien,
                recurrent=(recurrent and j > 0),
                timestamp=base_time + timedelta(hours=random.randint(1, 48) * j),
            )
            db.add(scan)

        db.flush()
        p.score = compute_score(p.scans)
        p.statut = get_statut(p.score)

    db.commit()
    db.close()
    print("OK - Base de donnees initialisee avec 10 prospects et leurs scans.")


if __name__ == "__main__":
    seed()
