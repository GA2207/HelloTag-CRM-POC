# HelloTag CRM - POC IA

Mini-CRM intelligent avec scoring IA et relances automatiques,
concu specifiquement pour HelloTag Corporation.

Realise par **Lukas HAULET** & **Guillaume AVERBOUCH** | La Plateforme Marseille

---

## Structure

```
HelloTag-CRM-POC/
├── backend/
│   ├── main.py           # API FastAPI principale
│   ├── database.py       # Configuration SQLite
│   ├── models.py         # Modeles BDD (Prospect, Scan, Relance)
│   ├── schemas.py        # Schemas Pydantic
│   ├── scoring.py        # Algorithme de scoring IA
│   ├── ai_service.py     # Generation de relances via OpenAI
│   ├── seed.py           # Donnees de demo
│   ├── routes/
│   │   ├── prospects.py  # CRUD prospects
│   │   ├── scans.py      # Gestion scans + import CSV
│   │   ├── relances.py   # Generation et gestion relances
│   │   └── dashboard.py  # Stats globales
│   ├── data/
│   │   └── sample_scans.csv
│   ├── requirements.txt
│   └── .env.example
└── index.html            # Frontend (maquette visuelle)
```

---

## Installation & Lancement

### 1. Aller dans le dossier backend
```bash
cd backend
```

### 2. Creer l'environnement virtuel
```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

### 3. Installer les dependances
```bash
pip install -r requirements.txt
```

### 4. Configurer la cle OpenAI
```bash
cp .env.example .env
# Editer .env et ajouter ta cle OPENAI_API_KEY
```

### 5. Initialiser la base de donnees avec des donnees de demo
```bash
python seed.py
```

### 6. Lancer le serveur
```bash
uvicorn main:app --reload
```

API disponible sur : http://127.0.0.1:8000
Documentation interactive : http://127.0.0.1:8000/docs

---

## Endpoints principaux

| Methode | Route | Description |
|---------|-------|-------------|
| GET | `/prospects/` | Liste tous les prospects tries par score |
| POST | `/prospects/` | Creer un prospect |
| POST | `/prospects/{id}/recalculate` | Recalculer le score IA |
| POST | `/scans/` | Ajouter un scan |
| POST | `/scans/import-csv` | Importer des scans depuis CSV HelloTag |
| POST | `/relances/generer/{id}` | Generer une relance IA |
| PUT | `/relances/{id}` | Mettre a jour le statut d'une relance |
| GET | `/dashboard/stats` | Stats globales du CRM |

---

## Algorithme de Scoring

| Critere | Points | Plafond |
|---------|--------|---------|
| Scan de la carte | 10 pts/scan | 40 pts |
| Clic LinkedIn | 5 pts/clic | 15 pts |
| Clic Calendly | 20 pts/clic | 20 pts |
| Document telecharge | 15 pts/dl | 15 pts |
| Visiteur recurrent | 25 pts flat | 25 pts |
| Clic Site/YouTube | 3 pts/clic | 9 pts |

| Score | Statut |
|-------|--------|
| 80-100 | Lead Chaud |
| 50-79 | Lead Tiede |
| 20-49 | Lead Froid |
| 0-19 | Nouveau |

---

## Stack Technique

| Composant | Technologie |
|-----------|-------------|
| Backend | Python 3.12 + FastAPI |
| Base de donnees | SQLite + SQLAlchemy |
| IA | OpenAI GPT-4o |
| Frontend | HTML + Tailwind CSS |
