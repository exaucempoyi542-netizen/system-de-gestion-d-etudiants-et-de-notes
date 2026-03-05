"""
storage.py — Lecture / écriture générique de données JSON.

Gère les exceptions d'I/O de manière transparente.
"""

import json
import os
from typing import Any


def load_json(path: str) -> list[dict[str, Any]]:
    """
    Charge une liste d'objets depuis un fichier JSON.

    Retourne une liste vide si le fichier n'existe pas.
    Lève une exception si le fichier est corrompu.
    """
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, list):
                raise ValueError(f"Le fichier {path} ne contient pas une liste JSON.")
            return data
    except json.JSONDecodeError as e:
        raise ValueError(f"Fichier JSON corrompu ({path}): {e}") from e


def save_json(path: str, data: list[dict[str, Any]]) -> None:
    """
    Sauvegarde une liste d'objets dans un fichier JSON.

    Crée le répertoire parent si nécessaire.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
