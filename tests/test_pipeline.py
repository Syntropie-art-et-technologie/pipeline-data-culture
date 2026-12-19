"""Tests du pipeline — unittest + pandas.

Lancement : python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pipeline.clean import _parse_date, _parse_number, clean_events
from pipeline.enrich import enrich_events


def brut(rows):
    return pd.DataFrame(rows, columns=[
        "id", "titre", "lieu", "ville", "date",
        "categorie", "jauge", "public", "prix_billet",
    ])


class TestParsing(unittest.TestCase):
    def test_nombres(self):
        self.assertEqual(_parse_number("12,50"), 12.5)
        self.assertEqual(_parse_number("gratuit"), 0.0)
        self.assertTrue(pd.isna(_parse_number("")))

    def test_dates_multi_formats(self):
        attendu = pd.Timestamp("2027-03-14")
        self.assertEqual(_parse_date("2027-03-14"), attendu)
        self.assertEqual(_parse_date("14/03/2027"), attendu)
        self.assertEqual(_parse_date("2027/03/14"), attendu)
        self.assertTrue(pd.isna(_parse_date("32/13/2027")))


class TestPipeline(unittest.TestCase):
    def test_nettoyage_complet(self):
        df = brut([
            ["1", "Concert X", " Lieu A ", "Paris", "14/03/2027", "CONCERT", "200", "150", "12,50"],
            ["1", "Concert X", " Lieu A ", "Paris", "14/03/2027", "CONCERT", "200", "150", "12,50"],
            ["2", "Expo Y", "Lieu B", "Lyon", "2027-06-01", "exposition", "", "80", "gratuit"],
            ["3", "Danse Z", "Lieu C", "Nantes", "2027/09/10", "danse", "100", "140", "20"],
        ])
        propre, journal = clean_events(df)
        self.assertEqual(journal["doublons_retires"], 1)
        self.assertEqual(len(propre), 3)
        self.assertEqual(propre.iloc[0]["categorie"], "Concert")
        self.assertEqual(propre.iloc[0]["lieu"], "Lieu A")
        ligne_anomalie = propre[propre["id"] == "3"].iloc[0]
        self.assertIn("public_superieur_jauge", ligne_anomalie["anomalies"])
        enrichi = enrich_events(propre)
        self.assertEqual(enrichi.iloc[0]["saison"], "Printemps")
        self.assertAlmostEqual(enrichi.iloc[0]["taux_remplissage"], 0.75)
        self.assertAlmostEqual(enrichi.iloc[0]["recette_estimee"], 1875.0)
        # Taux borné à 1 malgré le dépassement de jauge.
        self.assertEqual(
            enrichi[enrichi["id"] == "3"].iloc[0]["taux_remplissage"], 1.0
        )


if __name__ == "__main__":
    unittest.main()
