from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ── SCAN ──────────────────────────────────────────────
class ScanCreate(BaseModel):
    prospect_id: int
    lien_clique: Optional[str] = None
    recurrent: bool = False

class ScanOut(BaseModel):
    id: int
    prospect_id: int
    timestamp: datetime
    lien_clique: Optional[str]
    recurrent: bool

    class Config:
        from_attributes = True


# ── RELANCE ───────────────────────────────────────────
class RelanceOut(BaseModel):
    id: int
    prospect_id: int
    sujet: str
    corps: str
    statut: str
    date_creation: datetime

    class Config:
        from_attributes = True

class RelanceUpdate(BaseModel):
    statut: str   # envoyee / ignoree


# ── PROSPECT ──────────────────────────────────────────
class ProspectCreate(BaseModel):
    nom: str
    prenom: str
    entreprise: Optional[str] = None
    poste: Optional[str] = None
    email: Optional[str] = None
    telephone: Optional[str] = None

class ProspectUpdate(BaseModel):
    nom: Optional[str] = None
    prenom: Optional[str] = None
    entreprise: Optional[str] = None
    poste: Optional[str] = None
    email: Optional[str] = None
    telephone: Optional[str] = None
    statut: Optional[str] = None

class ProspectOut(BaseModel):
    id: int
    nom: str
    prenom: str
    entreprise: Optional[str]
    poste: Optional[str]
    email: Optional[str]
    telephone: Optional[str]
    score: float
    statut: str
    date_creation: datetime
    scans: List[ScanOut] = []
    relances: List[RelanceOut] = []

    class Config:
        from_attributes = True


# ── STATS DASHBOARD ───────────────────────────────────
class DashboardStats(BaseModel):
    total_scans: int
    leads_chauds: int
    relances_envoyees: int
    conversions: int
