#!/usr/bin/env python3
"""Point d'entrée du pipeline de données culturelles.

    python run.py --input data/evenements_culturels.csv --output-dir output

Produit dans le dossier de sortie : evenements_enrichis.csv et rapport.html.
La même chaîne se branche sur un export réel (billetterie, CRM, tableur)
en remplaçant le fichier d'entrée.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from pipeline import build_report, clean_events, enrich_events, load_events


def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline de données culturelles.")
    parser.add_argument("--input", default="data/evenements_culturels.csv")
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()

    raw = load_events(args.input)
    print(f"Ingestion : {len(raw)} lignes brutes")
    clean, journal = clean_events(raw)
    print(f"Nettoyage : {journal}")
    enriched = enrich_events(clean)
    paths = build_report(enriched, journal, args.output_dir)
    print(f"Rapport : {paths['html']}")
    print(f"Données enrichies : {paths['csv']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
