from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Prospect(Base):
    __tablename__ = "prospects"

    id            = Column(Integer, primary_key=True, index=True)
    nom           = Column(String, nullable=False)
    prenom        = Column(String, nullable=False)
    entreprise    = Column(String)
    poste         = Column(String)
    email         = Column(String)
    telephone     = Column(String)
    score         = Column(Float, default=0.0)
    statut        = Column(String, default="nouveau")   # nouveau / froid / tiede / chaud
    date_creation = Column(DateTime, default=datetime.utcnow)

    scans     = relationship("Scan", back_populates="prospect", cascade="all, delete")
    relances  = relationship("Relance", back_populates="prospect", cascade="all, delete")


class Scan(Base):
    __tablename__ = "scans"

    id          = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"), nullable=False)
    timestamp   = Column(DateTime, default=datetime.utcnow)
    lien_clique = Column(String)       # linkedin / calendly / pdf / youtube / site
    recurrent   = Column(Boolean, default=False)

    prospect = relationship("Prospect", back_populates="scans")


class Relance(Base):
    __tablename__ = "relances"

    id          = Column(Integer, primary_key=True, index=True)
    prospect_id = Column(Integer, ForeignKey("prospects.id"), nullable=False)
    sujet       = Column(String)
    corps       = Column(String)
    statut      = Column(String, default="suggeree")   # suggeree / envoyee / ignoree
    date_creation = Column(DateTime, default=datetime.utcnow)

    prospect = relationship("Prospect", back_populates="relances")
