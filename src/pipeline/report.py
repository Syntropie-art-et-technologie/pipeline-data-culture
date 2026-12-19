"""Rapport : agrégats + page HTML autonome avec graphiques SVG générés en code.

Aucune bibliothèque de visualisation : les barres SVG sont construites en
chaînes de caractères, le rapport s'ouvre dans n'importe quel navigateur et
s'archive tel quel.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

STYLE = """
body{background:#02040a;color:#e8eef7;font-family:'Segoe UI',system-ui,sans-serif;
margin:0;padding:36px 42px}h1{font-family:Georgia,serif;font-weight:400}
h1 em{color:#60a5fa;font-style:italic}h2{color:#93c5fd;margin-top:34px}
table{border-collapse:collapse;margin:10px 0 6px}td,th{border:1px solid rgba(96,165,250,.3);
padding:6px 12px;text-align:left}th{color:#93c5fd;font-weight:600}
.barre{fill:#2563eb}.barre:hover{fill:#60a5fa}.valeur{fill:#e8eef7;font-size:12px}
.axe{fill:#8fa3c0;font-size:12px}.note{color:#8fa3c0;font-size:13px}
"""


def _bar_chart(title: str, series: pd.Series, unit: str = "") -> str:
    """Graphique en barres horizontales SVG à partir d'une série nommée."""
    if series.empty:
        return f"<h2>{title}</h2><p class='note'>Aucune donnée.</p>"
    max_v = float(series.max()) or 1.0
    rows = []
    for i, (label, value) in enumerate(series.items()):
        y = i * 30
        width = 420 * float(value) / max_v
        rows.append(
            f'<text class="axe" x="0" y="{y + 16}">{label}</text>'
            f'<rect class="barre" x="150" y="{y + 3}" width="{width:.0f}" height="17" rx="3"/>'
            f'<text class="valeur" x="{158 + width:.0f}" y="{y + 16}">{value:,.0f}{unit}</text>'
        )
    height = len(series) * 30 + 8
    return (
        f"<h2>{title}</h2><svg width='640' height='{height}' "
        f"xmlns='http://www.w3.org/2000/svg'>{''.join(rows)}</svg>"
    )


def _table(df: pd.DataFrame) -> str:
    head = "".join(f"<th>{c}</th>" for c in df.columns)
    body = ""
    for _, row in df.iterrows():
        body += "<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>"
    return f"<table><tr>{head}</tr>{body}</table>"


def build_report(df: pd.DataFrame, journal: dict, out_dir: str | Path) -> dict:
    """Écrit evenements_enrichis.csv et rapport.html ; retourne les chemins."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_path = out_dir / "evenements_enrichis.csv"
    export = df.copy()
    export["date"] = export["date"].dt.strftime("%Y-%m-%d")
    export.to_csv(csv_path, index=False, encoding="utf-8")

    par_categorie = (
        df.groupby("categorie")
        .agg(evenements=("id", "count"), public_total=("public", "sum"),
             recette=("recette_estimee", "sum"),
             remplissage=("taux_remplissage", "mean"))
        .sort_values("public_total", ascending=False)
    )
    par_ville = df.groupby("ville")["public"].sum().sort_values(ascending=False)
    par_mois = df.groupby("mois")["public"].sum().sort_index()
    par_mois.index = [f"Mois {int(m)}" for m in par_mois.index]

    anomalies = df[df["anomalies"] != ""][["id", "titre", "lieu", "anomalies"]]
    remplissage_moyen = df["taux_remplissage"].mean()
    recette_totale = df["recette_estimee"].sum()

    html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Rapport — événements culturels · Pipeline Syntropie</title>
<style>{STYLE}</style></head><body>
<h1>Événements culturels — <em>rapport de pipeline</em></h1>
<p class="note">Produit par le pipeline data de Syntropie : ingestion, nettoyage,
enrichissement, agrégation. Données fictives de démonstration.</p>
<p><strong>{len(df)} événements</strong> analysés ·
public total <strong>{int(df['public'].sum()):,}</strong> ·
remplissage moyen <strong>{remplissage_moyen:.0%}</strong> ·
recette estimée <strong>{recette_totale:,.0f} €</strong>.</p>
<p class="note">Journal de nettoyage : {journal.get('doublons_retires', 0)} doublon(s) retiré(s),
{journal.get('dates_invalides', 0)} date(s) invalide(s),
{journal.get('lignes_avec_anomalies', 0)} ligne(s) avec anomalies signalées.</p>
{_bar_chart("Public par catégorie", par_categorie["public_total"])}
{_bar_chart("Public par ville", par_ville)}
{_bar_chart("Public par mois", par_mois)}
<h2>Détail par catégorie</h2>
{_table(par_categorie.reset_index().round(2))}
<h2>Anomalies signalées (jamais corrigées en silence)</h2>
{_table(anomalies) if len(anomalies) else "<p class='note'>Aucune.</p>"}
</body></html>"""

    html_path = out_dir / "rapport.html"
    html_path.write_text(html, encoding="utf-8")
    return {"csv": csv_path, "html": html_path}
