"""
Modèle Etudiant — représente un étudiant inscrit dans le système.

Encapsulation : les champs sont validés par Pydantic (types, format email).
"""

from datetime import date
from uuid import UUID, uuid4

from pydantic import BaseModel, EmailStr, Field


class Etudiant(BaseModel):
    """Un étudiant avec ses informations personnelles."""

    id: UUID = Field(default_factory=uuid4, description="Identifiant unique")
    nom: str = Field(..., min_length=1, max_length=100, description="Nom de famille")
    prenom: str = Field(..., min_length=1, max_length=100, description="Prénom")
    email: EmailStr = Field(..., description="Adresse e-mail valide")
    date_naissance: date = Field(..., description="Date de naissance (AAAA-MM-JJ)")
    faculte: str = Field(..., min_length=1, max_length=100, description="Faculté d'appartenance")
    promotion: str = Field(..., min_length=1, max_length=50, description="Niveau / Promotion (ex: L1, M2...)")

    def nom_complet(self) -> str:
        """Retourne le nom complet de l'étudiant."""
        return f"{self.prenom} {self.nom}"

    def __str__(self) -> str:
        return f"Etudiant({self.nom_complet()}, {self.email})"
