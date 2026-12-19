"""Enrichissement : dimensions temporelles et indicateurs d'exploitation."""

from __future__ import annotations

import pandas as pd

SEASONS = {
    12: "Hiver", 1: "Hiver", 2: "Hiver",
    3: "Printemps", 4: "Printemps", 5: "Printemps",
    6: "Été", 7: "Été", 8: "Été",
    9: "Automne", 10: "Automne", 11: "Automne",
}


def enrich_events(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute mois, saison, week-end, taux de remplissage et recette estimée."""
    df = df.copy()
    df["mois"] = df["date"].dt.month
    df["saison"] = df["mois"].map(SEASONS)
    df["weekend"] = df["date"].dt.dayofweek >= 5
    # Taux de remplissage : borné à [0, 1] pour les agrégats ; la valeur brute
    # reste visible via le drapeau `public_superieur_jauge` du nettoyage.
    taux = df["public"] / df["jauge"]
    df["taux_remplissage"] = taux.clip(lower=0, upper=1).round(3)
    # Recette estimée : prix négatifs traités comme inconnus (NaN → 0 dans la somme).
    prix_valide = df["prix_billet"].where(df["prix_billet"] >= 0)
    df["recette_estimee"] = (df["public"] * prix_valide).round(2)
    return df
