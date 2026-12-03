"""Modèle : chargement et nettoyage du CSV (pandas), fonctions de lecture des produits."""

import os

import pandas as pd

CHEMIN_CSV = os.path.join(
    os.path.dirname(__file__), "..", "..", "data", "ecommerce_product_dataset_amazon_walmart.csv"
)


def charger_donnees():
    df = pd.read_csv(CHEMIN_CSV, dtype={"product_id": str})

    # Supprimer les espaces en trop dans les colonnes de texte utilisées pour filtrer
    for colonne in ["brand", "category", "subcategory", "source"]:
        df[colonne] = df[colonne].str.strip()

    # Uniformiser la disponibilité : "In Stock" devient "In stock"
    df["availability"] = df["availability"].str.strip().str.capitalize()

    return df


# Le CSV est lu une seule fois, au démarrage de l'application
_df = charger_donnees()


def obtenir_dataframe():
    """DataFrame nettoyé, pour les statistiques et les graphiques."""
    return _df.copy()


def convertir_en_dictionnaires(df):
    """Transforme un DataFrame en liste de dictionnaires, avec None à la place de NaN."""
    df_sans_nan = df.astype(object).where(df.notna(), None)
    return df_sans_nan.to_dict(orient="records")


def lister_produits(categorie=None, source=None):
    df = _df
    if categorie:
        df = df[df["category"] == categorie]
    if source:
        df = df[df["source"] == source]
    return convertir_en_dictionnaires(df)


def trouver_produit(product_id):
    df = _df[_df["product_id"] == str(product_id)]
    if df.empty:
        return None
    return convertir_en_dictionnaires(df)[0]


def lister_categories():
    return sorted(_df["category"].unique())


def lister_sources():
    return sorted(_df["source"].unique())
