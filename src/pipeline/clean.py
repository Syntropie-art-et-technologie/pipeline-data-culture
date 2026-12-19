"""Nettoyage : typage, normalisation, déduplication, drapeaux d'anomalies.

Règle d'or : aucune ligne n'est supprimée en silence. Les doublons exacts
sont retirés (et comptés), les valeurs invalides deviennent NaN, et chaque
problème détecté lève un drapeau dans la colonne `anomalies` du rapport.
"""

from __future__ import annotations

import unicodedata

import pandas as pd

# Catégories canoniques et leurs variantes rencontrées dans les exports.
CATEGORY_MAP = {
    "concert": "Concert", "musique": "Concert",
    "exposition": "Exposition",
    "theatre": "Théâtre",
    "atelier": "Atelier", "atelier pratique": "Atelier",
    "conference": "Conférence",
    "danse": "Danse",
    "projection": "Projection", "projection cinema": "Projection",
}

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d")


def _strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(c)
    )


def _parse_number(value: str) -> float:
    """'12,50' → 12.5 ; 'gratuit' → 0.0 ; '' → NaN ; '-5' → -5.0 (drapé ensuite)."""
    value = (value or "").strip().lower()
    if value in ("", "nan", "none"):
        return float("nan")
    if value == "gratuit":
        return 0.0
    try:
        return float(value.replace(" ", "").replace(",", "."))
    except ValueError:
        return float("nan")


def _parse_date(value: str) -> pd.Timestamp:
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(value.strip(), format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT


def clean_events(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Nettoie le DataFrame brut. Retourne (df propre, journal de nettoyage)."""
    journal: dict = {}
    df = df.copy()

    # 1. Chaînes : espaces superflus.
    for col in ("titre", "lieu", "ville"):
        df[col] = df[col].astype(str).str.strip()

    # 2. Doublons exacts.
    avant = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    journal["doublons_retires"] = avant - len(df)

    # 3. Dates multi-formats → ISO ; invalides → NaT (drapées).
    df["date"] = df["date"].map(_parse_date)
    journal["dates_invalides"] = int(df["date"].isna().sum())

    # 4. Catégories → forme canonique.
    def canon(value: str) -> str:
        key = _strip_accents(str(value).strip().lower())
        return CATEGORY_MAP.get(key, "Autre")

    df["categorie"] = df["categorie"].map(canon)

    # 5. Numériques : jauge et public en entiers, prix en flottant.
    df["jauge"] = df["jauge"].map(_parse_number)
    df["public"] = df["public"].map(_parse_number)
    df["prix_billet"] = df["prix_billet"].map(_parse_number)
    journal["jauges_manquantes"] = int(df["jauge"].isna().sum())

    # 6. Anomalies signalées, jamais corrigées en silence.
    anomalies = []
    for _, row in df.iterrows():
        flags = []
        if pd.isna(row["date"]):
            flags.append("date_invalide")
        if pd.isna(row["jauge"]):
            flags.append("jauge_manquante")
        if pd.notna(row["jauge"]) and pd.notna(row["public"]) \
                and row["public"] > row["jauge"]:
            flags.append("public_superieur_jauge")
        if pd.notna(row["prix_billet"]) and row["prix_billet"] < 0:
            flags.append("prix_negatif")
        anomalies.append(";".join(flags))
    df["anomalies"] = anomalies
    journal["lignes_avec_anomalies"] = int((df["anomalies"] != "").sum())
    journal["lignes_finales"] = len(df)
    return df, journal
