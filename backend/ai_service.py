"""
Service IA - Génération de relances personnalisées via OpenAI.
"""

import os
from openai import OpenAI
from models import Prospect, Scan
from typing import List
from dotenv import load_dotenv

load_dotenv()

def _get_client():
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def _resumer_comportement(scans: List[Scan]) -> str:
    """Construit un résumé textuel du comportement du prospect."""
    nb_scans = len(scans)
    liens = [s.lien_clique for s in scans if s.lien_clique]
    recurrent = any(s.recurrent for s in scans)

    resume = f"Le prospect a scanné la carte {nb_scans} fois."

    if "calendly" in liens:
        resume += " Il a cliqué sur le lien Calendly (intention de prise de RDV)."
    if "linkedin" in liens:
        nb = liens.count("linkedin")
        resume += f" Il a consulté le profil LinkedIn {nb} fois."
    if "pdf" in liens:
        resume += " Il a téléchargé un document PDF."
    if recurrent:
        resume += " C'est un visiteur récurrent, il est revenu plusieurs fois."

    return resume


def generer_relance(prospect: Prospect, scans: List[Scan]) -> dict:
    """
    Génère un email de relance personnalisé basé sur le comportement du prospect.
    Retourne un dict {sujet, corps}.
    """
    comportement = _resumer_comportement(scans)
    prenom = prospect.prenom
    entreprise = prospect.entreprise or "votre entreprise"
    poste = prospect.poste or "votre poste"

    prompt = f"""Tu es un assistant commercial pour un professionnel utilisant HelloTag, une carte de visite NFC intelligente.

Génère un email de relance court, professionnel mais chaleureux, en français.

Informations sur le prospect :
- Prénom : {prenom}
- Entreprise : {entreprise}
- Poste : {poste}

Comportement observé :
{comportement}

Contraintes :
- L'email doit faire maximum 5 phrases
- Ton naturel et direct, pas trop commercial
- Proposer une action concrète (appel, RDV, réponse)
- Ne pas mentionner explicitement qu'on a "tracké" ses clics
- Commencer par "Bonjour {prenom},"

Réponds uniquement avec un JSON de ce format :
{{
  "sujet": "...",
  "corps": "..."
}}
"""

    client = _get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.7,
    )

    import json
    result = json.loads(response.choices[0].message.content)
    return result
