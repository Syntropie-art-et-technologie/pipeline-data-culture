"""Pipeline de données culturelles — Syntropie.

Chaîne complète : ingestion → nettoyage → enrichissement → rapport.
Chaque étape est une fonction pure (DataFrame → DataFrame) testable
indépendamment, comme dans un projet data industriel.
"""

from .ingest import load_events
from .clean import clean_events
from .enrich import enrich_events
from .report import build_report

__all__ = ["load_events", "clean_events", "enrich_events", "build_report"]
