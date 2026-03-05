"""
etudiant_service.py — Logique métier pour la gestion des étudiants.
"""

from uuid import UUID

from models.etudiant import Etudiant
from repositories.repository import EtudiantRepository


class EtudiantService:
    """Service qui orchestre les opérations sur les étudiants."""

    def __init__(self, repo: EtudiantRepository | None = None):
        self._repo = repo or EtudiantRepository()

    def enregistrer(self, nom: str, prenom: str, email: str, date_naissance: str, faculte: str, promotion: str) -> Etudiant:
        """Crée et persiste un nouvel étudiant."""
        etudiant = Etudiant(
            nom=nom,
            prenom=prenom,
            email=email,
            date_naissance=date_naissance,
            faculte=faculte,
            promotion=promotion,
        )
        return self._repo.save(etudiant)

    def lister(self) -> list[Etudiant]:
        """Retourne tous les étudiants."""
        return self._repo.get_all()

    def obtenir(self, etudiant_id: UUID) -> Etudiant:
        """Récupère un étudiant par son ID."""
        etudiant = self._repo.get_by_id(etudiant_id)
        if etudiant is None:
            raise ValueError(f"Étudiant introuvable : {etudiant_id}")
        return etudiant

    def modifier(self, etudiant_id: UUID, **kwargs) -> Etudiant:
        """Met à jour un étudiant existant."""
        etudiant = self.obtenir(etudiant_id)
        
        # Mise à jour sélective
        data = etudiant.model_dump()
        data.update({k: v for k, v in kwargs.items() if v is not None})
        
        updated_etudiant = Etudiant(**data)
        return self._repo.save(updated_etudiant)

    def supprimer(self, etudiant_id: UUID) -> bool:
        """Supprime un étudiant. Lève une exception si introuvable."""
        if not self._repo.delete(etudiant_id):
            raise ValueError(f"Étudiant introuvable : {etudiant_id}")
        return True
