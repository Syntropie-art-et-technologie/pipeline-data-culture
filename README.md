# Pipeline de données culturelles — de l'export sale au rapport lisible

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com*

---

## Français

### Ce que démontre ce projet

Le champ **Data Engineering** de la cartographie des compétences Syntropie, porté par le profil de Brendon Silva (data scientist senior : Python, PySpark, Databricks, Snowflake, FastAPI) : une chaîne de traitement complète, structurée comme un projet industriel, appliquée au cas que Syntropie connaît de l'intérieur — les données d'événements culturels.

Le fichier d'exemple est volontairement **sale**, comme le sont les exports réels de billetterie et de tableurs : trois formats de dates mélangés, catégories en sept graphies, prix en « 12,50 » et en « gratuit », une jauge manquante, un doublon, un public supérieur à la jauge, une date invalide. Le pipeline les absorbe tous, et **signale chaque anomalie au lieu de la corriger en silence**.

### Architecture

```
pipeline-data-culture/
├── data/evenements_culturels.csv   # export brut (fictif, sali à dessein)
├── src/pipeline/
│   ├── ingest.py   # lecture + contrôle de schéma (tout en texte, traçable)
│   ├── clean.py    # typage, catégories canoniques, doublons, drapeaux d'anomalies
│   ├── enrich.py   # saison, week-end, taux de remplissage, recette estimée
│   └── report.py   # agrégats + rapport HTML autonome (graphiques SVG en code)
├── run.py          # point d'entrée
├── tests/          # tests unitaires par étape
└── output/         # evenements_enrichis.csv + rapport.html (générés)
```

Chaque étape est une fonction pure `DataFrame → DataFrame`, testable isolément ; en production, la même chaîne se branche sur Databricks/Snowflake ou un simple export CSV, et le rapport HTML devient un tableau de bord vivant pour une direction des publics ou une production.

### Utilisation

```bash
pip install -r requirements.txt
python run.py --input data/evenements_culturels.csv --output-dir output
python -m unittest discover -s tests -v
```

Ouvrez ensuite `output/rapport.html` : synthèse (événements, public, remplissage moyen, recette estimée), public par catégorie, par ville et par mois, détail par catégorie, et la liste des anomalies signalées.

---

## English

### What this project demonstrates

The **Data Engineering** field of Syntropie's skills map, carried by Brendon Silva's profile (senior data scientist: Python, PySpark, Databricks, Snowflake, FastAPI): a complete processing chain, structured like an industrial project, applied to cultural event data.

The sample file is deliberately **dirty**, like real ticketing and spreadsheet exports: three mixed date formats, seven spellings of categories, prices as "12,50" and "gratuit", a missing capacity, a duplicate row, attendance above capacity, an invalid date. The pipeline absorbs all of it and **flags every anomaly instead of silently fixing it**.

### Layout & usage

- `src/pipeline/ingest.py` — loading + schema check; `clean.py` — typing, canonical categories, dedup, anomaly flags; `enrich.py` — season, weekend, fill rate, estimated revenue; `report.py` — aggregates + a self-contained HTML report (SVG charts built in code).
- Each stage is a pure `DataFrame → DataFrame` function, independently testable.

```bash
pip install -r requirements.txt
python run.py --input data/evenements_culturels.csv --output-dir output
python -m unittest discover -s tests -v
```

Then open `output/rapport.html`.

---

*Syntropie — agence de production et d'ingénierie culturelle, Paris. Art, science, technologie, philosophie en transversalité.*
