# system-de-gestion-d-etudiants-et-de-notes
API bakend de gestion des etudiants , cours et notes avec generation automatique de bulltins

# 🎓 Système de Gestion des Étudiants et des Notes

## 📖 Description
Application backend développée avec FastAPI permettant la gestion des étudiants, des cours et des notes, ainsi que la génération automatique des bulletins.

---

## 🎯 Objectifs
- Gérer les étudiants
- Gérer les cours
- Attribuer des notes
- Calculer les moyennes
- Générer des bulletins

---

## 🏗 Architecture
Le projet est structuré selon une architecture en couches :

- Models (Étudiant, Cours, Note)
- Services (logique métier)
- API (routes REST)
- Data (stockage JSON ou SQLite)

Cette architecture garantit maintenabilité et évolutivité.

---

## 🚀 Technologies Utilisées
- Python
- FastAPI
- Pydantic
- JSON / SQLite
- Unittest

---

## ▶️ Installation

```bash
git clone https://github.com/VOTRE_USERNAME/systeme-de-gestion-etudiants-notes.git
cd systeme-de-gestion-etudiants-notes
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## 📚 Documentation API
Accessible via :
http://127.0.0.1:8000/docs

---

## 👨‍💻 Auteur
Exauce Mpoyi
