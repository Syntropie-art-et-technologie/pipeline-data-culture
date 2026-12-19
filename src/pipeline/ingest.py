"""Ingestion : lecture du CSV brut et contrôle du schéma attendu."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

EXPECTED_COLUMNS = [
    "id", "titre", "lieu", "ville", "date",
    "categorie", "jauge", "public", "prix_billet",
]


def load_events(path: str | Path) -> pd.DataFrame:
    """Charge le CSV brut (tout en texte) et vérifie les colonnes.

    Tout est lu en chaînes : la conversion typée appartient à l'étape de
    nettoyage, pour que les valeurs sales restent visibles et traçables.
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans {path} : {missing}")
    return df[EXPECTED_COLUMNS]
