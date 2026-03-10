from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Prospect, Relance
from schemas import RelanceOut, RelanceUpdate
from ai_service import generer_relance

router = APIRouter(prefix="/relances", tags=["Relances"])


@router.post("/generer/{prospect_id}", response_model=RelanceOut, status_code=201)
def generer(prospect_id: int, db: Session = Depends(get_db)):
    """Génère une relance IA pour un prospect et la sauvegarde en base."""
    p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")
    if not p.scans:
        raise HTTPException(status_code=400, detail="Aucun scan disponible pour ce prospect")

    try:
        result = generer_relance(p, p.scans)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur OpenAI : {str(e)}")

    relance = Relance(
        prospect_id=prospect_id,
        sujet=result["sujet"],
        corps=result["corps"],
        statut="suggeree",
    )
    db.add(relance)
    db.commit()
    db.refresh(relance)
    return relance


@router.get("/prospect/{prospect_id}", response_model=List[RelanceOut])
def get_relances(prospect_id: int, db: Session = Depends(get_db)):
    return db.query(Relance).filter(Relance.prospect_id == prospect_id).all()


@router.put("/{relance_id}", response_model=RelanceOut)
def update_relance(relance_id: int, data: RelanceUpdate, db: Session = Depends(get_db)):
    """Met à jour le statut d'une relance (envoyee / ignoree)."""
    r = db.query(Relance).filter(Relance.id == relance_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Relance introuvable")
    if data.statut not in ("envoyee", "ignoree", "suggeree"):
        raise HTTPException(status_code=400, detail="Statut invalide")
    r.statut = data.statut
    db.commit()
    db.refresh(r)
    return r
