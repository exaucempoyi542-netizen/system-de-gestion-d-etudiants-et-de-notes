"""
Modèle Cours — représente un cours dispensé.

Héritage : CoursObligatoire et CoursOptionnel héritent de Cours.
"""

from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class Cours(BaseModel):
    """Classe de base pour un cours."""

    id: UUID = Field(default_factory=uuid4, description="Identifiant unique")
    code: str = Field(..., min_length=2, max_length=20, description="Code du cours (ex: INFO101)")
    intitule: str = Field(..., min_length=1, max_length=200, description="Intitulé du cours")
    credits: int = Field(..., ge=1, le=10, description="Nombre de crédits (1-10)")
    faculte: str = Field(..., min_length=1, max_length=100, description="Faculté d'appartenance")
    promotion: str = Field(..., min_length=1, max_length=50, description="Niveau / Promotion")

    @field_validator("code")
    @classmethod
    def code_uppercase(cls, v: str) -> str:
        return v.upper()

    def __str__(self) -> str:
        return f"Cours({self.code} – {self.intitule}, {self.credits} cr.)"


class CoursObligatoire(Cours):
    """Cours obligatoire dans le programme (héritage)."""

    type: str = Field(default="obligatoire", frozen=True)
    semestre: int = Field(default=1, ge=1, le=2, description="Semestre (1 ou 2)")


class CoursOptionnel(Cours):
    """Cours optionnel / électif (héritage)."""

    type: str = Field(default="optionnel", frozen=True)
    places_max: int = Field(default=30, ge=1, description="Nombre max d'inscrits")
