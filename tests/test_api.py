"""
test_api.py — Tests d'intégration pour les endpoints REST Flask.

Utilise le test_client de Flask avec un répertoire de données temporaire.
"""

import unittest
import tempfile
import shutil
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import create_app


class TestAPI(unittest.TestCase):
    """Tests d'intégration pour l'API REST."""

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        # Monkey-patch le DATA_DIR pour que les repos utilisent le dossier temp
        import repositories.repository as repo_mod
        self._original_data_dir = repo_mod.DATA_DIR
        repo_mod.DATA_DIR = self.tmp_dir

        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        import repositories.repository as repo_mod
        repo_mod.DATA_DIR = self._original_data_dir
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _post_json(self, url, data):
        return self.client.post(
            url, data=json.dumps(data), content_type="application/json"
        )

    def _create_etudiant(self):
        resp = self._post_json("/api/etudiants", {
            "nom": "Kabila", "prenom": "Jean",
            "email": "jean@example.com", "date_naissance": "2001-05-10",
            "faculte": "Sciences Informatiques", "promotion": "L3"
        })
        return json.loads(resp.data)

    def _create_cours(self):
        resp = self._post_json("/api/cours", {
            "code": "INFO101", "intitule": "Algorithmes",
            "credits": 4, "faculte": "Sciences Informatiques",
            "promotion": "L3", "type": "obligatoire"
        })
        return json.loads(resp.data)

    # ------------------------------------------------------------------
    # ÉTUDIANTS
    # ------------------------------------------------------------------
    def test_index(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)

    def test_create_etudiant(self):
        resp = self._post_json("/api/etudiants", {
            "nom": "Test", "prenom": "User",
            "email": "test@example.com", "date_naissance": "2000-01-01",
            "faculte": "Sciences Informatiques", "promotion": "L3"
        })
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertEqual(data["nom"], "Test")
        self.assertIn("id", data)

    def test_create_etudiant_email_invalide(self):
        resp = self._post_json("/api/etudiants", {
            "nom": "Test", "prenom": "User",
            "email": "invalid", "date_naissance": "2000-01-01",
            "faculte": "Sciences Informatiques", "promotion": "L3"
        })
        self.assertEqual(resp.status_code, 400)

    def test_list_etudiants(self):
        self._create_etudiant()
        resp = self.client.get("/api/etudiants")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(len(data), 1)

    def test_get_etudiant(self):
        e = self._create_etudiant()
        resp = self.client.get(f"/api/etudiants/{e['id']}")
        self.assertEqual(resp.status_code, 200)

    def test_get_etudiant_introuvable(self):
        resp = self.client.get("/api/etudiants/550e8400-e29b-41d4-a716-446655440000")
        self.assertEqual(resp.status_code, 404)

    def test_delete_etudiant(self):
        e = self._create_etudiant()
        resp = self.client.delete(f"/api/etudiants/{e['id']}")
        self.assertEqual(resp.status_code, 200)

    # ------------------------------------------------------------------
    # COURS
    # ------------------------------------------------------------------
    def test_create_cours(self):
        resp = self._post_json("/api/cours", {
            "code": "TEST101", "intitule": "Test Course", "credits": 3,
            "faculte": "Sciences", "promotion": "L1", "type": "obligatoire"
        })
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertEqual(data["code"], "TEST101")

    def test_list_cours(self):
        self._create_cours()
        resp = self.client.get("/api/cours")
        self.assertEqual(resp.status_code, 200)

    def test_get_cours(self):
        c = self._create_cours()
        resp = self.client.get(f"/api/cours/{c['id']}")
        self.assertEqual(resp.status_code, 200)

    def test_delete_cours(self):
        c = self._create_cours()
        resp = self.client.delete(f"/api/cours/{c['id']}")
        self.assertEqual(resp.status_code, 200)

    # ------------------------------------------------------------------
    # NOTES
    # ------------------------------------------------------------------
    def test_create_note(self):
        e = self._create_etudiant()
        c = self._create_cours()
        resp = self._post_json("/api/notes", {
            "etudiant_id": e["id"], "cours_id": c["id"],
            "valeur": 15.5, "date_evaluation": "2026-01-15",
            "faculte": e["faculte"], "promotion": e["promotion"]
        })
        self.assertEqual(resp.status_code, 201)

    def test_create_note_valeur_invalide(self):
        e = self._create_etudiant()
        c = self._create_cours()
        resp = self._post_json("/api/notes", {
            "etudiant_id": e["id"], "cours_id": c["id"],
            "valeur": 25, "date_evaluation": "2026-01-01",
            "faculte": "Sciences Informatiques", "promotion": "L3"
        })
        self.assertEqual(resp.status_code, 400)

    def test_list_notes_etudiant(self):
        e = self._create_etudiant()
        c = self._create_cours()
        self._post_json("/api/notes", {
            "etudiant_id": e["id"], "cours_id": c["id"],
            "valeur": 12, "date_evaluation": "2026-01-20",
            "faculte": e["faculte"], "promotion": e["promotion"]
        })
        resp = self.client.get(f"/api/notes/etudiant/{e['id']}")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(len(data), 1)

    # ------------------------------------------------------------------
    # BULLETIN
    # ------------------------------------------------------------------
    def test_bulletin(self):
        e = self._create_etudiant()
        c = self._create_cours()
        self._post_json("/api/notes", {
            "etudiant_id": e["id"], "cours_id": c["id"],
            "valeur": 16, "date_evaluation": "2026-01-15",
            "faculte": e["faculte"], "promotion": e["promotion"]
        })
        resp = self.client.get(f"/api/bulletin/{e['id']}")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("moyenne_generale", data)
        self.assertIn("mention", data)
        self.assertEqual(data["mention"], "Très Bien")

    def test_bulletin_introuvable(self):
        resp = self.client.get("/api/bulletin/550e8400-e29b-41d4-a716-446655440000")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
