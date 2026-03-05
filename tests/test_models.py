"""
test_models.py — Tests unitaires pour les modèles Pydantic.

Vérifie la validation des données (encapsulation) et l'héritage.
"""

import unittest
from datetime import date
from uuid import UUID

from pydantic import ValidationError

# Ajouter le chemin racine
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.etudiant import Etudiant
from models.cours import Cours, CoursObligatoire, CoursOptionnel
from models.note import Note


class TestEtudiant(unittest.TestCase):
    """Tests pour le modèle Etudiant."""

    def test_creation_valide(self):
        e = Etudiant(
            nom="Kabila", prenom="Jean",
            email="jean@example.com", date_naissance="2001-05-10",
            faculte="Sciences Informatiques", promotion="Bachelier 2"
        )
        self.assertEqual(e.nom, "Kabila")
        self.assertEqual(e.prenom, "Jean")
        self.assertEqual(e.faculte, "Sciences Informatiques")
        self.assertEqual(e.promotion, "Bachelier 2")
        self.assertEqual(e.nom_complet(), "Jean Kabila")
        self.assertIsInstance(e.id, UUID)
        self.assertEqual(e.date_naissance, date(2001, 5, 10))

    def test_email_invalide(self):
        with self.assertRaises(ValidationError):
            Etudiant(
                nom="Test", prenom="User",
                email="pas-un-email", date_naissance="2000-01-01",
                faculte="Sciences Informatiques", promotion="Bachelier 2"
            )

    def test_nom_vide(self):
        with self.assertRaises(ValidationError):
            Etudiant(
                nom="", prenom="Jean",
                email="jean@example.com", date_naissance="2000-01-01",
                faculte="Sciences Informatiques", promotion="Bachelier 2"
            )

    def test_date_invalide(self):
        with self.assertRaises(ValidationError):
            Etudiant(
                nom="Test", prenom="User",
                email="test@example.com", date_naissance="pas-une-date",
                faculte="Sciences Informatiques", promotion="Bachelier 2"
            )


class TestCours(unittest.TestCase):
    """Tests pour le modèle Cours et ses sous-classes (héritage)."""

    def test_cours_obligatoire(self):
        c = CoursObligatoire(
            code="info101", intitule="Algorithmes", credits=4, semestre=1,
            faculte="Informatique", promotion="L1"
        )
        self.assertEqual(c.code, "INFO101")  # Validateur uppercase
        self.assertEqual(c.type, "obligatoire")
        self.assertEqual(c.faculte, "Informatique")
        self.assertIsInstance(c, Cours)  # Héritage

    def test_cours_optionnel(self):
        c = CoursOptionnel(
            code="ART200", intitule="Dessin", credits=2, places_max=25,
            faculte="Arts", promotion="L2"
        )
        self.assertEqual(c.type, "optionnel")
        self.assertEqual(c.places_max, 25)
        self.assertIsInstance(c, Cours)  # Héritage

    def test_credits_hors_limites(self):
        with self.assertRaises(ValidationError):
            Cours(code="X", intitule="Test", credits=0)
        with self.assertRaises(ValidationError):
            Cours(code="X", intitule="Test", credits=11)

    def test_code_trop_court(self):
        with self.assertRaises(ValidationError):
            Cours(code="X", intitule="Test", credits=3)


class TestNote(unittest.TestCase):
    """Tests pour le modèle Note (validation de valeur)."""

    def test_note_valide(self):
        n = Note(
            etudiant_id="550e8400-e29b-41d4-a716-446655440000",
            cours_id="550e8400-e29b-41d4-a716-446655440001",
            valeur=15.5,
            date_evaluation="2026-01-15",
            faculte="Informatique",
            promotion="L1"
        )
        self.assertEqual(n.valeur, 15.5)
        self.assertEqual(n.faculte, "Informatique")

    def test_note_zero(self):
        n = Note(
            etudiant_id="550e8400-e29b-41d4-a716-446655440000",
            cours_id="550e8400-e29b-41d4-a716-446655440001",
            valeur=0,
            date_evaluation="2026-01-15",
            faculte="X", promotion="Y"
        )
        self.assertEqual(n.valeur, 0)

    def test_note_vingt(self):
        n = Note(
            etudiant_id="550e8400-e29b-41d4-a716-446655440000",
            cours_id="550e8400-e29b-41d4-a716-446655440001",
            valeur=20,
            date_evaluation="2026-01-15",
            faculte="X", promotion="Y"
        )
        self.assertEqual(n.valeur, 20)

    def test_note_hors_limite(self):
        with self.assertRaises(ValidationError):
            Note(
                etudiant_id="550e8400-e29b-41d4-a716-446655440000",
                cours_id="550e8400-e29b-41d4-a716-446655440001",
                valeur=25,
                date_evaluation="2026-01-15",
                faculte="X", promotion="Y"
            )

    def test_note_negative(self):
        with self.assertRaises(ValidationError):
            Note(
                etudiant_id="550e8400-e29b-41d4-a716-446655440000",
                cours_id="550e8400-e29b-41d4-a716-446655440001",
                valeur=-1,
                date_evaluation="2026-01-15",
                faculte="X", promotion="Y"
            )

    def test_note_superieure_a_vingt(self):
        with self.assertRaises(ValidationError):
            Note(
                etudiant_id="550e8400-e29b-41d4-a716-446655440000",
                cours_id="550e8400-e29b-41d4-a716-446655440001",
                valeur=21,
                date_evaluation="2026-01-15",
                faculte="X", promotion="Y"
            )

    def test_date_evaluation_invalide(self):
        with self.assertRaises(ValidationError):
            Note(
                etudiant_id="550e8400-e29b-41d4-a716-446655440000",
                cours_id="550e8400-e29b-41d4-a716-446655440001",
                valeur=10,
                date_evaluation="invalide",
                faculte="X", promotion="Y"
            )


if __name__ == "__main__":
    unittest.main()
