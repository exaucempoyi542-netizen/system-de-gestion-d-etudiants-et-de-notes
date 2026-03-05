"""
demo.py — Démonstration de l'API interne du Système de Gestion Universitaire.
"""

import sys
import json
from uuid import uuid4
from pydantic import ValidationError

from models.etudiant import Etudiant
from models.cours import CoursObligatoire, CoursOptionnel
from models.note import Note
from services.bulletin_service import BulletinService
from services.etudiant_service import EtudiantService
from services.cours_service import CoursService
from services.note_service import NoteService


def main():
    print("=== DÉMONSTRATION DU SYSTÈME UNIVERSITAIRE ===\n")

    etudiant_service = EtudiantService()
    cours_service = CoursService()
    note_service = NoteService()
    bulletin_service = BulletinService()

    # 1. Validation des entrées avec Pydantic (Exceptions)
    print("1. TEST DES EXCEPTIONS ET VALIDATION DES ENTRÉES")
    try:
        print("   Tentative de création d'un étudiant avec un email invalide...")
        Etudiant(nom="Doe", prenom="John", email="email_invalide", date_naissance="1999-01-01")
    except ValidationError as e:
        print("   -> L'exception Pydantic a été levée avec succès :")
        for err in e.errors():
            print(f"      Erreur sur champ '{err['loc'][0]}' : {err['msg']}")

    try:
        print("\n   Tentative de création d'une note invalide (hors 0-20)...")
        Note(etudiant_id=uuid4(), cours_id=uuid4(), valeur=25, date_evaluation="2026-05-20")
    except ValidationError as e:
        print("   -> L'exception de note a été levée avec succès :")
        for err in e.errors():
            print(f"      Erreur sur champ '{err['loc'][0]}' : {err['msg']}")
            
    print("-" * 60)

    # 2. Création de données valides (Étudiants, Cours, Notes) avec Héritage et Encapsulation
    print("2. GÉNÉRATION DES DONNÉES (Étudiants, Cours avec héritage, Notes)")
    
    # Création d'un étudiant
    etudiant = etudiant_service.enregistrer(
        nom="Lumina", 
        prenom="Aurore", 
        email="aurore.lumina@universite.cd", 
        date_naissance="2002-11-15",
        faculte="Sciences Informatiques",
        promotion="L1 (Bachelier 1)"
    )
    print(f"   [+] Étudiant créé : {etudiant.nom_complet()}")

    # Création des cours (Héritage de la classe Cours)
    cours_prog = cours_service.ajouter(
        code="CS101", intitule="Programmation POO", credits=5, 
        faculte="Sciences Informatiques", promotion="L1 (Bachelier 1)",
        type_cours="obligatoire"
    )
    cours_math = cours_service.ajouter(
        code="MAT201", intitule="Algèbre Linéaire", credits=4, 
        faculte="Sciences Informatiques", promotion="L1 (Bachelier 1)",
        type_cours="optionnel", places_max=20
    )
    print(f"   [+] Cours ajoutés : {cours_prog.code} (Obligatoire), {cours_math.code} (Optionnel)")

    # Ajout des notes (Agrégation : Note contient les UUID de l'étudiant et du cours)
    note_service.ajouter(
        etudiant_id=etudiant.id, cours_id=cours_prog.id, 
        valeur=15.5, date_evaluation="2026-06-15",
        faculte=etudiant.faculte, promotion=etudiant.promotion
    )
    note_service.ajouter(
        etudiant_id=etudiant.id, cours_id=cours_math.id, 
        valeur=17.0, date_evaluation="2026-06-18",
        faculte=etudiant.faculte, promotion=etudiant.promotion
    )
    print(f"   [+] Notes enregistrées pour {etudiant.prenom}.")

    print("-" * 60)

    # 3. Génération et affichage du bulletin
    print("3. GÉNÉRATION DU BULLETIN DE NOTES")
    
    bulletin = bulletin_service.generer_bulletin(etudiant.id)
    print("\n" + "=" * 50)
    print("                BULLETIN OFFICIEL")
    print("=" * 50)
    print(f"Étudiant : {bulletin['etudiant']['prenom']} {bulletin['etudiant']['nom']} ({bulletin['etudiant']['email']})")
    print(f"Date de naissance : {bulletin['etudiant']['date_naissance']}")
    print(f"Faculté : {bulletin['etudiant']['faculte']} | Promotion : {bulletin['etudiant']['promotion']}")
    print("-" * 50)
    print(f"{'COURS':<20} | {'NOTE (/20)':<12} | {'CRÉDITS':<10}")
    print("-" * 50)
    for n in bulletin['notes']:
        print(f"{n['code']:<20} | {n['note']:<12.1f} | {n['credits']:<10}")
    print("-" * 50)
    print(f"MOYENNE GÉNÉRALE   : {bulletin['moyenne_generale']:.2f} / 20")
    print(f"MENTION OBTENUE    : {bulletin['mention'].upper()}")
    print("=" * 50)

    # 4. Export JSON
    print("\n4. EXPORT JSON (Agrégation complète)")
    with open('bulletin_export.json', 'w', encoding='utf-8') as f:
        json.dump(bulletin, f, indent=4, ensure_ascii=False)
    print("   [+] L'export JSON a été généré dans 'bulletin_export.json'.")


if __name__ == "__main__":
    main()
