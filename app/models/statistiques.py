"""Modèle : analyses statistiques avec NumPy.

Les prix sont toujours calculés séparément par source :
Amazon est en EUR, Walmart en USD.
"""

import numpy as np

DEVISES = {"Amazon": "EUR", "Walmart": "USD"}


def arrondir(valeur):
    """Arrondit à 2 décimales et renvoie un float Python simple."""
    return float(round(valeur, 2))


def retirer_nan(tableau):
    """Retire les valeurs manquantes d'un tableau NumPy."""
    return tableau[~np.isnan(tableau)]


def stats_prix(prix, devise):
    return {
        "devise": devise,
        "moyenne": arrondir(np.mean(prix)),
        "mediane": arrondir(np.median(prix)),
        "ecart_type": arrondir(np.std(prix)),
        "min": arrondir(np.min(prix)),
        "q1": arrondir(np.percentile(prix, 25)),
        "q3": arrondir(np.percentile(prix, 75)),
        "max": arrondir(np.max(prix)),
    }


def calculer_prix_par_source(df):
    prix_par_source = {}
    for source, devise in DEVISES.items():
        prix = df[df["source"] == source]["price"].to_numpy(dtype=float)
        prix_par_source[source] = stats_prix(retirer_nan(prix), devise)
    return prix_par_source


def calculer_notes(df):
    note_par_source = {}
    for source in DEVISES:
        notes = df[df["source"] == source]["rating"].to_numpy(dtype=float)
        note_par_source[source] = arrondir(np.mean(retirer_nan(notes)))

    note_par_categorie = {}
    for categorie in sorted(df["category"].unique()):
        notes = df[df["category"] == categorie]["rating"].to_numpy(dtype=float)
        notes = retirer_nan(notes)
        if len(notes) > 0:
            note_par_categorie[categorie] = arrondir(np.mean(notes))

    return note_par_source, note_par_categorie


def calculer_correlations(df):
    # On garde seulement les produits qui ont une note,
    # pour que les prix et les notes restent alignés ligne par ligne
    df_notes = df[df["rating"].notna()]

    correlation_prix_note = {}
    for source in DEVISES:
        df_source = df_notes[df_notes["source"] == source]
        prix = df_source["price"].to_numpy(dtype=float)
        notes = df_source["rating"].to_numpy(dtype=float)
        correlation_prix_note[source] = arrondir(np.corrcoef(prix, notes)[0, 1])

    # log1p(x) = log(1 + x) : réduit l'écart entre 0 et plus de 12 000 notes
    notes = df_notes["rating"].to_numpy(dtype=float)
    popularite = np.log1p(df_notes["rating_count"].to_numpy(dtype=float))
    correlation_note_popularite = arrondir(np.corrcoef(notes, popularite)[0, 1])

    return correlation_prix_note, correlation_note_popularite


def calculer_promotions(df):
    df_walmart = df[df["source"] == "Walmart"]
    df_promo = df_walmart[df_walmart["discount_pct"].notna()]

    nombre_promos = len(df_promo)
    nombre_total = len(df_walmart)

    promos = {
        "nombre": nombre_promos,
        "total": nombre_total,
        "part": arrondir(nombre_promos / nombre_total * 100),
        "remise_moyenne": arrondir(np.mean(df_promo["discount_pct"].to_numpy(dtype=float))),
    }

    remises_par_marque = []
    for marque in df_promo["brand"].unique():
        remises = df_promo[df_promo["brand"] == marque]["discount_pct"].to_numpy(dtype=float)
        remises_par_marque.append({
            "marque": marque,
            "remise_moyenne": arrondir(np.mean(remises)),
            "remise_max": arrondir(np.max(remises)),
            "nombre": len(remises),
        })

    remises_par_marque = sorted(remises_par_marque, key=lambda ligne: ligne["remise_moyenne"], reverse=True)

    return promos, remises_par_marque


def calculer_statistiques(df=None):
    """Renvoie le dictionnaire lu par statistiques.html.

    Appelée sans argument depuis la route : les données viennent du modèle donnees.py.
    """
    if df is None:
        from app.models.donnees import obtenir_dataframe
        df = obtenir_dataframe()

    note_par_source, note_par_categorie = calculer_notes(df)
    correlation_prix_note, correlation_note_popularite = calculer_correlations(df)
    promos, remises_par_marque = calculer_promotions(df)

    return {
        "prix_par_source": calculer_prix_par_source(df),
        "note_par_source": note_par_source,
        "note_par_categorie": note_par_categorie,
        "correlation_prix_note": correlation_prix_note,
        "correlation_note_popularite": correlation_note_popularite,
        "promos": promos,
        "remises_par_marque": remises_par_marque,
    }
