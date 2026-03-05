"""
cours_service.py — Logique métier pour la gestion des cours.
"""

from uuid import UUID

from models.cours import Cours, CoursObligatoire, CoursOptionnel
from repositories.repository import CoursRepository


class CoursService:
    """Service qui orchestre les opérations sur les cours."""

    def __init__(self, repo: CoursRepository | None = None):
        self._repo = repo or CoursRepository()

    def ajouter(
        self,
        code: str,
        intitule: str,
        credits: int,
        faculte: str,
        promotion: str,
        type_cours: str = "obligatoire",
        **kwargs,
    ) -> Cours:
        """
        Crée et persiste un nouveau cours.

        type_cours : 'obligatoire' ou 'optionnel' → instancie la bonne sous-classe.
        """
        if type_cours == "optionnel":
            cours = CoursOptionnel(
                code=code, intitule=intitule, credits=credits,
                faculte=faculte, promotion=promotion, **kwargs
            )
        else:
            cours = CoursObligatoire(
                code=code, intitule=intitule, credits=credits,
                faculte=faculte, promotion=promotion, **kwargs
            )
        return self._repo.save(cours)

    def lister(self) -> list[Cours]:
        return self._repo.get_all()

    def obtenir(self, cours_id: UUID) -> Cours:
        """Récupère un cours par son ID."""
        cours = self._repo.get_by_id(cours_id)
        if cours is None:
            raise ValueError(f"Cours introuvable : {cours_id}")
        return cours

    def modifier(self, cours_id: UUID, **kwargs) -> Cours:
        """Met à jour un cours existant."""
        cours = self.obtenir(cours_id)
        data = cours.model_dump()
        data.update({k: v for k, v in kwargs.items() if v is not None})
        
        updated_cours = self._repo._deserialize(data)
        return self._repo.save(updated_cours)

    def supprimer(self, cours_id: UUID) -> bool:
        if not self._repo.delete(cours_id):
            raise ValueError(f"Cours introuvable : {cours_id}")
        return True
