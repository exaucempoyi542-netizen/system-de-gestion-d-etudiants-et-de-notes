"""
test_services.py — Tests unitaires pour les services métier.

Utilise un répertoire temporaire pour isoler les données de test.
"""

import unittest
import tempfile
import shutil
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from repositories.repository import EtudiantRepository, CoursRepository, NoteRepository
from services.etudiant_service import EtudiantService
from services.cours_service import CoursService
from services.note_service import NoteService
from services.bulletin_service import BulletinService


class TestServicesBase(unittest.TestCase):
    """Classe de base : crée un dossier temporaire pour chaque test."""

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.etudiant_repo = EtudiantRepository(data_dir=self.tmp_dir)
        self.cours_repo = CoursRepository(data_dir=self.tmp_dir)
        self.note_repo = NoteRepository(data_dir=self.tmp_dir)

        self.etudiant_svc = EtudiantService(repo=self.etudiant_repo)
        self.cours_svc = CoursService(repo=self.cours_repo)
        self.note_svc = NoteService(
            note_repo=self.note_repo,
            etudiant_repo=self.etudiant_repo,
            cours_repo=self.cours_repo,
        )
        self.bulletin_svc = BulletinService(
            etudiant_repo=self.etudiant_repo,
            cours_repo=self.cours_repo,
            note_repo=self.note_repo,
        )

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)


class TestEtudiantService(TestServicesBase):

    def test_enregistrer_et_lister(self):
        e = self.etudiant_svc.enregistrer(
            nom="Dupont", prenom="Marie",
            email="marie@example.com", date_naissance="2000-03-15",
            faculte="Economie", promotion="L1"
        )
        self.assertEqual(e.nom, "Dupont")
        etudiants = self.etudiant_svc.lister()
        self.assertEqual(len(etudiants), 1)

    def test_obtenir(self):
        e = self.etudiant_svc.enregistrer(
            nom="Dupont", prenom="Marie",
            email="marie@example.com", date_naissance="2000-03-15",
            faculte="Economie", promotion="L1"
        )
        found = self.etudiant_svc.obtenir(e.id)
        self.assertEqual(found.email, "marie@example.com")

    def test_supprimer(self):
        e = self.etudiant_svc.enregistrer(
            nom="Dupont", prenom="Marie",
            email="marie@example.com", date_naissance="2000-03-15",
            faculte="Economie", promotion="L1"
        )
        self.etudiant_svc.supprimer(e.id)
        self.assertEqual(len(self.etudiant_svc.lister()), 0)

    def test_supprimer_introuvable(self):
        from uuid import uuid4
        with self.assertRaises(ValueError):
            self.etudiant_svc.supprimer(uuid4())


class TestCoursService(TestServicesBase):

    def test_ajouter_obligatoire(self):
        c = self.cours_svc.ajouter(
            code="INFO101", intitule="Algorithmes", credits=4,
            faculte="Informatique", promotion="L1",
            type_cours="obligatoire", semestre=1
        )
        self.assertEqual(c.code, "INFO101")
        self.assertEqual(len(self.cours_svc.lister()), 1)

    def test_ajouter_optionnel(self):
        c = self.cours_svc.ajouter(
            code="ART200", intitule="Dessin", credits=2,
            faculte="Arts", promotion="L2",
            type_cours="optionnel", places_max=20
        )
        self.assertEqual(c.code, "ART200")


class TestNoteService(TestServicesBase):

    def _creer_etudiant_et_cours(self):
        e = self.etudiant_svc.enregistrer(
            nom="Test", prenom="User",
            email="test@example.com", date_naissance="2001-01-01",
            faculte="Droit", promotion="L2"
        )
        c = self.cours_svc.ajouter(
            code="MAT100", intitule="Mathématiques", credits=5,
            faculte="Sciences", promotion="L1"
        )
        return e, c

    def test_ajouter_note(self):
        e, c = self._creer_etudiant_et_cours()
        n = self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c.id,
            valeur=16.5, date_evaluation="2026-01-20",
            faculte=e.faculte, promotion=e.promotion
        )
        self.assertEqual(n.valeur, 16.5)

    def test_note_etudiant_introuvable(self):
        from uuid import uuid4
        c = self.cours_svc.ajouter(
            code="X100", intitule="Test", credits=1,
            faculte="Droit", promotion="L2"
        )
        with self.assertRaises(ValueError):
            self.note_svc.ajouter(
                etudiant_id=uuid4(), cours_id=c.id,
                valeur=10, date_evaluation="2026-01-20",
                faculte="X", promotion="Y"
            )

    def test_note_cours_introuvable(self):
        from uuid import uuid4
        e = self.etudiant_svc.enregistrer(
            nom="T", prenom="U", email="t@e.com", date_naissance="2000-01-01",
            faculte="D", promotion="P"
        )
        with self.assertRaises(ValueError):
            self.note_svc.ajouter(
                etudiant_id=e.id, cours_id=uuid4(),
                valeur=10, date_evaluation="2026-01-20",
                faculte=e.faculte, promotion=e.promotion
            )

    def test_lister_par_etudiant(self):
        e, c = self._creer_etudiant_et_cours()
        self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c.id,
            valeur=14, date_evaluation="2026-01-20",
            faculte=e.faculte, promotion=e.promotion
        )
        notes = self.note_svc.lister_par_etudiant(e.id)
        self.assertEqual(len(notes), 1)


class TestBulletinService(TestServicesBase):

    def test_bulletin_complet(self):
        e = self.etudiant_svc.enregistrer(
            nom="Kabila", prenom="Jean",
            email="jean@example.com", date_naissance="2001-05-10",
            faculte="Droit", promotion="L1"
        )
        c1 = self.cours_svc.ajouter(
            code="INFO101", intitule="Algorithmes", credits=4,
            faculte="Droit", promotion="L1"
        )
        c2 = self.cours_svc.ajouter(
            code="MAT201", intitule="Analyse", credits=3,
            faculte="Droit", promotion="L1"
        )

        self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c1.id, valeur=16, date_evaluation="2026-01-15",
            faculte=e.faculte, promotion=e.promotion
        )
        self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c2.id, valeur=14, date_evaluation="2026-01-16",
            faculte=e.faculte, promotion=e.promotion
        )

        bulletin = self.bulletin_svc.generer_bulletin(e.id)

        self.assertEqual(bulletin["etudiant"]["nom"], "Kabila")
        self.assertEqual(len(bulletin["notes"]), 2)
        self.assertEqual(bulletin["total_credits"], 7)
        # Moyenne pondérée : (16*4 + 14*3) / 7 = (64+42)/7 = 106/7 ≈ 15.14
        self.assertAlmostEqual(bulletin["moyenne_generale"], 15.14, places=2)
        self.assertEqual(bulletin["mention"], "Bien")

    def test_bulletin_sans_notes(self):
        e = self.etudiant_svc.enregistrer(
            nom="Vide", prenom="Test",
            email="vide@example.com", date_naissance="2002-01-01",
            faculte="Droit", promotion="L1"
        )
        bulletin = self.bulletin_svc.generer_bulletin(e.id)
        self.assertIsNone(bulletin["moyenne_generale"])
        self.assertEqual(bulletin["mention"], "Aucune note enregistrée")

    def test_bulletin_etudiant_introuvable(self):
        from uuid import uuid4
        with self.assertRaises(ValueError):
            self.bulletin_svc.generer_bulletin(uuid4())

    def test_mention_tres_bien(self):
        e = self.etudiant_svc.enregistrer(
            nom="Exc", prenom="Student",
            email="exc@example.com", date_naissance="2001-01-01",
            faculte="Droit", promotion="L1"
        )
        c = self.cours_svc.ajouter(
            code="PHY100", intitule="Physique", credits=5,
            faculte="Droit", promotion="L1"
        )
        self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c.id, valeur=18, date_evaluation="2026-02-01",
            faculte=e.faculte, promotion=e.promotion
        )
        bulletin = self.bulletin_svc.generer_bulletin(e.id)
        self.assertEqual(bulletin["mention"], "Très Bien")

    def test_mention_echec(self):
        e = self.etudiant_svc.enregistrer(
            nom="Fail", prenom="Student",
            email="fail@example.com", date_naissance="2001-01-01",
            faculte="Droit", promotion="L1"
        )
        c = self.cours_svc.ajouter(
            code="CHM100", intitule="Chimie", credits=3,
            faculte="Droit", promotion="L1"
        )
        self.note_svc.ajouter(
            etudiant_id=e.id, cours_id=c.id, valeur=5, date_evaluation="2026-02-01",
            faculte=e.faculte, promotion=e.promotion
        )
        bulletin = self.bulletin_svc.generer_bulletin(e.id)
        self.assertEqual(bulletin["mention"], "Échec")


if __name__ == "__main__":
    unittest.main()
