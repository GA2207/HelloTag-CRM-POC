from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Prospect, Scan, Relance
from schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db)):
    total_scans       = db.query(Scan).count()
    leads_chauds      = db.query(Prospect).filter(Prospect.statut == "chaud").count()
    relances_envoyees = db.query(Relance).filter(Relance.statut == "envoyee").count()
    conversions       = db.query(Prospect).filter(Prospect.statut == "converti").count()

    return DashboardStats(
        total_scans=total_scans,
        leads_chauds=leads_chauds,
        relances_envoyees=relances_envoyees,
        conversions=conversions,
    )
