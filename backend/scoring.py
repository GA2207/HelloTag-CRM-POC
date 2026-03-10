"""
Algorithme de scoring des prospects HelloTag.

Critères basés sur les données comportementales collectées par la carte NFC :
  - Nombre de scans      : 10 pts / scan  (plafond 40 pts)
  - Clic LinkedIn        :  5 pts / clic  (plafond 15 pts)
  - Clic Calendly        : 20 pts / clic  (plafond 20 pts)
  - Document téléchargé  : 15 pts / dl    (plafond 15 pts)
  - Visiteur récurrent   : 25 pts flat
  - Clic site / youtube  :  3 pts / clic  (plafond  9 pts)

Score max théorique : 124 pts → normalisé sur 100.
"""

from typing import List
from models import Scan


WEIGHTS = {
    "scan":      10,
    "linkedin":   5,
    "calendly":  20,
    "pdf":       15,
    "recurrent": 25,
    "site":       3,
    "youtube":    3,
}

CAPS = {
    "scan":      40,
    "linkedin":  15,
    "calendly":  20,
    "pdf":       15,
    "recurrent": 25,
    "site":       9,
    "youtube":    9,
}

MAX_SCORE = sum(CAPS.values())   # 133


def compute_score(scans: List[Scan]) -> float:
    """Retourne un score normalisé entre 0 et 100."""
    if not scans:
        return 0.0

    pts = {}

    # Points de scan bruts
    pts["scan"] = min(len(scans) * WEIGHTS["scan"], CAPS["scan"])

    # Points par lien cliqué
    for key in ("linkedin", "calendly", "pdf", "site", "youtube"):
        count = sum(1 for s in scans if s.lien_clique == key)
        pts[key] = min(count * WEIGHTS[key], CAPS[key])

    # Bonus visiteur récurrent
    pts["recurrent"] = CAPS["recurrent"] if any(s.recurrent for s in scans) else 0

    raw = sum(pts.values())
    return round(min(raw / MAX_SCORE * 100, 100), 1)


def get_statut(score: float) -> str:
    if score >= 80:
        return "chaud"
    elif score >= 50:
        return "tiede"
    elif score >= 20:
        return "froid"
    return "nouveau"
