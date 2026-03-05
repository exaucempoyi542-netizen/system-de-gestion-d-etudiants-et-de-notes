"""
routes.py — Toutes les routes REST de l'API Flask.

Endpoints :
  /api/etudiants       GET, POST
  /api/etudiants/<id>  GET, DELETE
  /api/cours           GET, POST
  /api/cours/<id>      GET, DELETE
  /api/notes           POST
  /api/notes/etudiant/<id>  GET
  /api/bulletin/<id>   GET
"""

from uuid import UUID

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from services.etudiant_service import EtudiantService
from services.cours_service import CoursService
from services.note_service import NoteService
from services.bulletin_service import BulletinService
from repositories.repository import (
    EtudiantRepository,
    CoursRepository,
    NoteRepository,
)

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

def _services(data_dir: str | None = None):
    """Retourne les services."""
    kwargs = {"data_dir": data_dir} if data_dir else {}
    etudiant_repo = EtudiantRepository(**kwargs)
    cours_repo = CoursRepository(**kwargs)
    note_repo = NoteRepository(**kwargs)

    return (
        EtudiantService(repo=etudiant_repo),
        CoursService(repo=cours_repo),
        NoteService(
            note_repo=note_repo,
            etudiant_repo=etudiant_repo,
            cours_repo=cours_repo,
        ),
        BulletinService(
            etudiant_repo=etudiant_repo,
            cours_repo=cours_repo,
            note_repo=note_repo,
        ),
    )


def _error(message: str, status: int = 400):
    return jsonify({"erreur": message}), status


# ------------------------------------------------------------------
# ÉTUDIANTS
# ------------------------------------------------------------------

@api_bp.route("/etudiants", methods=["GET"])
def list_etudiants():
    svc, *_ = _services()
    etudiants = svc.lister()
    return jsonify([e.model_dump(mode="json") for e in etudiants])


@api_bp.route("/etudiants", methods=["POST"])
def create_etudiant():
    data = request.get_json(silent=True) or {}
    svc, *_ = _services()
    try:
        etudiant = svc.enregistrer(
            nom=data.get("nom", ""),
            prenom=data.get("prenom", ""),
            email=data.get("email", ""),
            date_naissance=data.get("date_naissance", ""),
            faculte=data.get("faculte", ""),
            promotion=data.get("promotion", ""),
        )
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(etudiant.model_dump(mode="json")), 201


@api_bp.route("/etudiants/<etudiant_id>", methods=["GET"])
def get_etudiant(etudiant_id: str):
    svc, *_ = _services()
    try:
        etudiant = svc.obtenir(UUID(etudiant_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify(etudiant.model_dump(mode="json"))


@api_bp.route("/etudiants/<etudiant_id>", methods=["PUT"])
def update_etudiant(etudiant_id: str):
    data = request.get_json(silent=True) or {}
    svc, *_ = _services()
    try:
        etudiant = svc.modifier(UUID(etudiant_id), **data)
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(etudiant.model_dump(mode="json"))


@api_bp.route("/etudiants/<etudiant_id>", methods=["DELETE"])
def delete_etudiant(etudiant_id: str):
    svc, *_ = _services()
    try:
        svc.supprimer(UUID(etudiant_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify({"message": "Étudiant supprimé"}), 200


# ------------------------------------------------------------------
# COURS
# ------------------------------------------------------------------

@api_bp.route("/cours", methods=["GET"])
def list_cours():
    _, cours_svc, *_ = _services()
    cours = cours_svc.lister()
    return jsonify([c.model_dump(mode="json") for c in cours])


@api_bp.route("/cours", methods=["POST"])
def create_cours():
    data = request.get_json(silent=True) or {}
    _, cours_svc, *_ = _services()
    try:
        cours = cours_svc.ajouter(
            code=data.get("code", ""),
            intitule=data.get("intitule", ""),
            credits=data.get("credits", 1),
            faculte=data.get("faculte", ""),
            promotion=data.get("promotion", ""),
            type_cours=data.get("type", "obligatoire"),
            **{k: v for k, v in data.items() if k not in ("code", "intitule", "credits", "type", "faculte", "promotion")},
        )
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(cours.model_dump(mode="json")), 201


@api_bp.route("/cours/<cours_id>", methods=["GET"])
def get_cours(cours_id: str):
    _, cours_svc, *_ = _services()
    try:
        cours = cours_svc.obtenir(UUID(cours_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify(cours.model_dump(mode="json"))


@api_bp.route("/cours/<cours_id>", methods=["PUT"])
def update_cours(cours_id: str):
    data = request.get_json(silent=True) or {}
    _, cours_svc, *_ = _services()
    try:
        # On extrait 'type' car il influe sur la désérialisation
        cours = cours_svc.modifier(UUID(cours_id), **data)
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(cours.model_dump(mode="json"))


@api_bp.route("/cours/<cours_id>", methods=["DELETE"])
def delete_cours(cours_id: str):
    _, cours_svc, *_ = _services()
    try:
        cours_svc.supprimer(UUID(cours_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify({"message": "Cours supprimé"}), 200


# ------------------------------------------------------------------
# NOTES
# ------------------------------------------------------------------

@api_bp.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True) or {}
    _, _, note_svc, _ = _services()
    try:
        note = note_svc.ajouter(
            etudiant_id=data.get("etudiant_id", ""),
            cours_id=data.get("cours_id", ""),
            valeur=data.get("valeur", 0),
            date_evaluation=data.get("date_evaluation", ""),
            faculte=data.get("faculte", ""),
            promotion=data.get("promotion", ""),
        )
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(note.model_dump(mode="json")), 201


@api_bp.route("/notes/<note_id>", methods=["PUT"])
def update_note(note_id: str):
    data = request.get_json(silent=True) or {}
    _, _, note_svc, _ = _services()
    try:
        note = note_svc.modifier(UUID(note_id), **data)
    except (ValidationError, ValueError, Exception) as e:
        return _error(str(e))
    return jsonify(note.model_dump(mode="json"))


@api_bp.route("/notes/<note_id>", methods=["DELETE"])
def delete_note(note_id: str):
    _, _, note_svc, _ = _services()
    try:
        note_svc.supprimer(UUID(note_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify({"message": "Note supprimée"}), 200


@api_bp.route("/notes/etudiant/<etudiant_id>", methods=["GET"])
def list_notes_etudiant(etudiant_id: str):
    _, _, note_svc, _ = _services()
    notes = note_svc.lister_par_etudiant(UUID(etudiant_id))
    return jsonify([n.model_dump(mode="json") for n in notes])


# ------------------------------------------------------------------
# BULLETIN
# ------------------------------------------------------------------

@api_bp.route("/bulletin/<etudiant_id>", methods=["GET"])
def get_bulletin(etudiant_id: str):
    _, _, _, bulletin_svc = _services()
    try:
        bulletin = bulletin_svc.generer_bulletin(UUID(etudiant_id))
    except ValueError as e:
        return _error(str(e), 404)
    return jsonify(bulletin)
