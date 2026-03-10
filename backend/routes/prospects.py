from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Prospect
from schemas import ProspectCreate, ProspectOut, ProspectUpdate
from scoring import compute_score, get_statut

router = APIRouter(prefix="/prospects", tags=["Prospects"])


@router.get("/", response_model=List[ProspectOut])
def get_all_prospects(db: Session = Depends(get_db)):
    prospects = db.query(Prospect).order_by(Prospect.score.desc()).all()
    return prospects


@router.get("/{prospect_id}", response_model=ProspectOut)
def get_prospect(prospect_id: int, db: Session = Depends(get_db)):
    p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")
    return p


@router.post("/", response_model=ProspectOut, status_code=201)
def create_prospect(data: ProspectCreate, db: Session = Depends(get_db)):
    p = Prospect(**data.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.put("/{prospect_id}", response_model=ProspectOut)
def update_prospect(prospect_id: int, data: ProspectUpdate, db: Session = Depends(get_db)):
    p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(p, field, value)
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{prospect_id}", status_code=204)
def delete_prospect(prospect_id: int, db: Session = Depends(get_db)):
    p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")
    db.delete(p)
    db.commit()


@router.post("/{prospect_id}/recalculate", response_model=ProspectOut)
def recalculate_score(prospect_id: int, db: Session = Depends(get_db)):
    """Recalcule le score IA d'un prospect à partir de ses scans."""
    p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")
    p.score = compute_score(p.scans)
    p.statut = get_statut(p.score)
    db.commit()
    db.refresh(p)
    return p
