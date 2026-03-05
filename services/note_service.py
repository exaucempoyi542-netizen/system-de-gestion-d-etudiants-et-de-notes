"""
note_service.py — Logique métier pour la gestion des notes.
"""

from uuid import UUID

from models.note import Note
from repositories.repository import NoteRepository, EtudiantRepository, CoursRepository


class NoteService:
    """Service qui orchestre les opérations sur les notes."""

    def __init__(
        self,
        note_repo: NoteRepository | None = None,
        etudiant_repo: EtudiantRepository | None = None,
        cours_repo: CoursRepository | None = None,
    ):
        self._note_repo = note_repo or NoteRepository()
        self._etudiant_repo = etudiant_repo or EtudiantRepository()
        self._cours_repo = cours_repo or CoursRepository()

    def ajouter(
        self,
        etudiant_id: str | UUID,
        cours_id: str | UUID,
        valeur: float,
        date_evaluation: str,
        faculte: str,
        promotion: str,
    ) -> Note:
        """
        Ajoute une note après vérification que l'étudiant et le cours existent.
        """
        eid = UUID(str(etudiant_id))
        cid = UUID(str(cours_id))

        if self._etudiant_repo.get_by_id(eid) is None:
            raise ValueError(f"Étudiant introuvable : {eid}")
        if self._cours_repo.get_by_id(cid) is None:
            raise ValueError(f"Cours introuvable : {cid}")

        note = Note(
            etudiant_id=eid,
            cours_id=cid,
            valeur=valeur,
            date_evaluation=date_evaluation,
            faculte=faculte,
            promotion=promotion,
        )
        return self._note_repo.save(note)

    def modifier(self, note_id: UUID, valeur: float | None = None, **kwargs) -> Note:
        """Met à jour une note existante."""
        items = self._note_repo.get_all()
        note = None
        for n in items:
            if n.id == note_id:
                note = n
                break
        
        if note is None:
            raise ValueError(f"Note introuvable : {note_id}")
            
        data = note.model_dump()
        if valeur is not None:
            data['valeur'] = valeur
        data.update({k: v for k, v in kwargs.items() if v is not None})
        
        updated_note = Note(**data)
        return self._note_repo.save(updated_note)

    def lister(self) -> list[Note]:
        return self._note_repo.get_all()

    def obtenir(self, note_id: UUID) -> Note:
        """Récupère une note par son ID."""
        note = self._note_repo.get_by_id(note_id)
        if note is None:
            raise ValueError(f"Note introuvable : {note_id}")
        return note

    def lister_par_etudiant(self, etudiant_id: UUID) -> list[Note]:
        return self._note_repo.get_by_etudiant(etudiant_id)

    def supprimer(self, note_id: UUID) -> bool:
        if not self._note_repo.delete(note_id):
            raise ValueError(f"Note introuvable : {note_id}")
        return True
