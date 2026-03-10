from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from fastapi import UploadFile, File
from database import get_db
from models import Scan, Prospect
from schemas import ScanCreate, ScanOut
from scoring import compute_score, get_statut

router = APIRouter(prefix="/scans", tags=["Scans"])


@router.post("/", response_model=ScanOut, status_code=201)
def add_scan(data: ScanCreate, db: Session = Depends(get_db)):
    """Ajoute un scan et recalcule le score du prospect."""
    p = db.query(Prospect).filter(Prospect.id == data.prospect_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Prospect introuvable")

    scan = Scan(**data.model_dump())
    db.add(scan)
    db.flush()

    # Recalcul du score
    p.score = compute_score(p.scans)
    p.statut = get_statut(p.score)
    db.commit()
    db.refresh(scan)
    return scan


@router.get("/prospect/{prospect_id}", response_model=List[ScanOut])
def get_scans_by_prospect(prospect_id: int, db: Session = Depends(get_db)):
    return db.query(Scan).filter(Scan.prospect_id == prospect_id).all()


@router.post("/import-csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Importe des scans depuis un CSV HelloTag.
    Format attendu : prospect_id,lien_clique,recurrent
    """
    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8")))

    created = 0
    errors = []

    for i, row in enumerate(reader, start=2):
        try:
            prospect_id = int(row["prospect_id"])
            p = db.query(Prospect).filter(Prospect.id == prospect_id).first()
            if not p:
                errors.append(f"Ligne {i} : prospect_id {prospect_id} introuvable")
                continue

            scan = Scan(
                prospect_id=prospect_id,
                lien_clique=row.get("lien_clique") or None,
                recurrent=row.get("recurrent", "false").lower() == "true",
            )
            db.add(scan)
            db.flush()
            p.score = compute_score(p.scans)
            p.statut = get_statut(p.score)
            created += 1
        except Exception as e:
            errors.append(f"Ligne {i} : {str(e)}")

    db.commit()
    return {"created": created, "errors": errors}
