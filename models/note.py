"""
Modèle Note — représente la note obtenue par un étudiant dans un cours.

Encapsulation : la valeur est validée (0 ≤ note ≤ 20).
Agrégation : une Note référence un Etudiant et un Cours par leur ID.
"""

from datetime import date
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class Note(BaseModel):
    """Note obtenue par un étudiant dans un cours donné."""

    id: UUID = Field(default_factory=uuid4, description="Identifiant unique")
    etudiant_id: UUID = Field(..., description="Référence vers l'étudiant")
    cours_id: UUID = Field(..., description="Référence vers le cours")
    valeur: float = Field(..., description="Note sur 20 (0-20)")
    date_evaluation: date = Field(..., description="Date de l'évaluation")
    faculte: str = Field(..., min_length=1, max_length=100, description="Faculté contextuelle")
    promotion: str = Field(..., min_length=1, max_length=50, description="Promotion contextuelle")

    @field_validator("valeur")
    @classmethod
    def valeur_dans_intervalle(cls, v: float) -> float:
        """Lève une ValueError si la note n'est pas entre 0 et 20."""
        if not (0 <= v <= 20):
            raise ValueError(f"La note doit être entre 0 et 20, reçu : {v}")
        return round(v, 2)

    def __str__(self) -> str:
        return f"Note(etudiant={self.etudiant_id}, cours={self.cours_id}, valeur={self.valeur})"
