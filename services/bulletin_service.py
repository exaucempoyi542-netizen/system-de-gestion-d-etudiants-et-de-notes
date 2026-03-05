"""
bulletin_service.py — Génération du relevé de notes (bulletin) par étudiant.
"""

from typing import Any
from uuid import UUID

from repositories.repository import EtudiantRepository, CoursRepository, NoteRepository


class BulletinService:
    """Génère le bulletin complet d'un étudiant."""

    def __init__(
        self,
        etudiant_repo: EtudiantRepository | None = None,
        cours_repo: CoursRepository | None = None,
        note_repo: NoteRepository | None = None,
    ):
        self._etudiant_repo = etudiant_repo or EtudiantRepository()
        self._cours_repo = cours_repo or CoursRepository()
        self._note_repo = note_repo or NoteRepository()

    # ------------------------------------------------------------------
    # Mention selon la moyenne
    # ------------------------------------------------------------------
    @staticmethod
    def _mention(moyenne: float) -> str:
        if moyenne >= 16:
            return "Très Bien"
        elif moyenne >= 14:
            return "Bien"
        elif moyenne >= 12:
            return "Assez Bien"
        elif moyenne >= 10:
            return "Passable"
        else:
            return "Échec"

    # ------------------------------------------------------------------
    # Génération du bulletin
    # ------------------------------------------------------------------
    def generer_bulletin(self, etudiant_id: UUID) -> dict[str, Any]:
        """
        Retourne un dictionnaire représentant le bulletin complet :
        {
            "etudiant": { ... },
            "notes": [
                {"cours": "...", "code": "...", "credits": 3, "note": 15.5, "date": "..."},
                ...
            ],
            "moyenne_generale": 14.2,
            "total_credits": 12,
            "mention": "Bien"
        }
        """
        etudiant = self._etudiant_repo.get_by_id(etudiant_id)
        if etudiant is None:
            raise ValueError(f"Étudiant introuvable : {etudiant_id}")

        notes = self._note_repo.get_by_etudiant(etudiant_id)
        if not notes:
            return {
                "etudiant": etudiant.model_dump(mode="json"),
                "notes": [],
                "moyenne_generale": None,
                "total_credits": 0,
                "mention": "Aucune note enregistrée",
            }

        details: list[dict[str, Any]] = []
        somme_ponderee = 0.0
        total_credits = 0

        for note in notes:
            cours = self._cours_repo.get_by_id(note.cours_id)
            if cours is None:
                continue
            credits = cours.credits
            somme_ponderee += note.valeur * credits
            total_credits += credits
            details.append(
                {
                    "cours": cours.intitule,
                    "code": cours.code,
                    "credits": credits,
                    "note": note.valeur,
                    "date": str(note.date_evaluation),
                }
            )

        moyenne = round(somme_ponderee / total_credits, 2) if total_credits > 0 else 0.0

        return {
            "etudiant": etudiant.model_dump(mode="json"),
            "notes": details,
            "moyenne_generale": moyenne,
            "total_credits": total_credits,
            "mention": self._mention(moyenne),
        }
