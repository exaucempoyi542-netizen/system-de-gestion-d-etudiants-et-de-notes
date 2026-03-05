"""
repository.py — Dépôts (repositories) CRUD pour chaque entité.

Agrégation : les repositories encapsulent le stockage JSON
et exposent des opérations de haut niveau.
"""

import os
from typing import Optional
from uuid import UUID

from models.etudiant import Etudiant
from models.cours import Cours, CoursObligatoire, CoursOptionnel
from models.note import Note
from repositories.storage import load_json, save_json


# ---------------------------------------------------------------------------
# Répertoire de données par défaut
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


class EtudiantRepository:
    """Opérations CRUD sur les étudiants (persistance JSON)."""

    def __init__(self, data_dir: str = None):
        actual_dir = data_dir if data_dir is not None else DATA_DIR
        self._path = os.path.join(actual_dir, "etudiants.json")

    # --- Lecture ----------------------------------------------------------
    def get_all(self) -> list[Etudiant]:
        return [Etudiant(**d) for d in load_json(self._path)]

    def get_by_id(self, etudiant_id: UUID) -> Optional[Etudiant]:
        for d in load_json(self._path):
            if str(d.get("id")) == str(etudiant_id):
                return Etudiant(**d)
        return None

    # --- Écriture ---------------------------------------------------------
    def save(self, etudiant: Etudiant) -> Etudiant:
        items = load_json(self._path)
        # Mise à jour si existe, sinon ajout
        for i, d in enumerate(items):
            if str(d.get("id")) == str(etudiant.id):
                items[i] = etudiant.model_dump(mode="json")
                save_json(self._path, items)
                return etudiant
        items.append(etudiant.model_dump(mode="json"))
        save_json(self._path, items)
        return etudiant

    def delete(self, etudiant_id: UUID) -> bool:
        items = load_json(self._path)
        new_items = [d for d in items if str(d.get("id")) != str(etudiant_id)]
        if len(new_items) == len(items):
            return False
        save_json(self._path, new_items)
        return True


class CoursRepository:
    """Opérations CRUD sur les cours (persistance JSON)."""

    def __init__(self, data_dir: str = None):
        actual_dir = data_dir if data_dir is not None else DATA_DIR
        self._path = os.path.join(actual_dir, "cours.json")

    def get_all(self) -> list[Cours]:
        results: list[Cours] = []
        for d in load_json(self._path):
            results.append(self._deserialize(d))
        return results

    def get_by_id(self, cours_id: UUID) -> Optional[Cours]:
        for d in load_json(self._path):
            if str(d.get("id")) == str(cours_id):
                return self._deserialize(d)
        return None

    def save(self, cours: Cours) -> Cours:
        items = load_json(self._path)
        for i, d in enumerate(items):
            if str(d.get("id")) == str(cours.id):
                items[i] = cours.model_dump(mode="json")
                save_json(self._path, items)
                return cours
        items.append(cours.model_dump(mode="json"))
        save_json(self._path, items)
        return cours

    def delete(self, cours_id: UUID) -> bool:
        items = load_json(self._path)
        new_items = [d for d in items if str(d.get("id")) != str(cours_id)]
        if len(new_items) == len(items):
            return False
        save_json(self._path, new_items)
        return True

    @staticmethod
    def _deserialize(d: dict) -> Cours:
        """Instancie la bonne sous-classe selon le champ 'type'."""
        t = d.get("type", "")
        if t == "obligatoire":
            return CoursObligatoire(**d)
        elif t == "optionnel":
            return CoursOptionnel(**d)
        return Cours(**d)


class NoteRepository:
    """Opérations CRUD sur les notes (persistance JSON)."""

    def __init__(self, data_dir: str = None):
        actual_dir = data_dir if data_dir is not None else DATA_DIR
        self._path = os.path.join(actual_dir, "notes.json")

    def get_all(self) -> list[Note]:
        return [Note(**d) for d in load_json(self._path)]

    def get_by_id(self, note_id: UUID) -> Optional[Note]:
        for d in load_json(self._path):
            if str(d.get("id")) == str(note_id):
                return Note(**d)
        return None

    def get_by_etudiant(self, etudiant_id: UUID) -> list[Note]:
        """Agrégation : retrouver toutes les notes d'un étudiant."""
        return [
            Note(**d)
            for d in load_json(self._path)
            if str(d.get("etudiant_id")) == str(etudiant_id)
        ]

    def save(self, note: Note) -> Note:
        items = load_json(self._path)
        for i, d in enumerate(items):
            if str(d.get("id")) == str(note.id):
                items[i] = note.model_dump(mode="json")
                save_json(self._path, items)
                return note
        items.append(note.model_dump(mode="json"))
        save_json(self._path, items)
        return note

    def delete(self, note_id: UUID) -> bool:
        items = load_json(self._path)
        new_items = [d for d in items if str(d.get("id")) != str(note_id)]
        if len(new_items) == len(items):
            return False
        save_json(self._path, new_items)
        return True
