"""Modèle : génération des graphiques (matplotlib / seaborn) en images PNG base64."""

import matplotlib

matplotlib.use("Agg")  # pas d'écran côté serveur : doit être appelé avant pyplot
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

# Même couleur pour chaque source dans tous les graphiques
COULEURS_SOURCES = {"Amazon": "tab:orange", "Walmart": "tab:blue"}
LABEL_PRIX = "Prix (EUR pour Amazon, USD pour Walmart)"


def figure_en_base64(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode()


def graphique_categories(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    ordre_categories = df["category"].value_counts().index
    sns.countplot(y="category", data=df, order=ordre_categories, ax=ax)
    ax.set_title("Nombre de produits par catégorie")
    ax.set_xlabel("Nombre de produits")
    ax.set_ylabel("Catégorie")
    return figure_en_base64(fig)


def graphique_notes(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.histplot(x="rating", hue="source", data=df, palette=COULEURS_SOURCES, kde=True, ax=ax)
    ax.set_title("Distribution des notes par source")
    ax.set_xlabel("Note (sur 5)")
    ax.set_ylabel("Nombre de produits")
    return figure_en_base64(fig)


def graphique_prix_note(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.scatterplot(x="rating", y="price", hue="source", data=df, palette=COULEURS_SOURCES, ax=ax)
    ax.set_title("Prix en fonction de la note")
    ax.set_xlabel("Note (sur 5)")
    ax.set_ylabel(LABEL_PRIX)
    return figure_en_base64(fig)


def graphique_marques(df):
    # Garder seulement les marques qui ont au moins 3 produits (9 marques)
    nombre_par_marque = df["brand"].value_counts()
    marques_retenues = nombre_par_marque[nombre_par_marque >= 3].index
    df_marques = df[df["brand"].isin(marques_retenues)]

    # Note moyenne et prix moyen par marque et par source
    moyennes = df_marques.groupby(["brand", "source"]).agg({"rating": "mean", "price": "mean"}).reset_index()

    fig, (ax_notes, ax_prix) = plt.subplots(1, 2, figsize=(12, 5))

    # Sharp n'a aucune note : elle n'apparaît que dans le graphique des prix
    sns.barplot(x="brand", y="rating", hue="source", data=moyennes, palette=COULEURS_SOURCES, ax=ax_notes)
    ax_notes.set_title("Note moyenne par marque")
    ax_notes.set_xlabel("Marque")
    ax_notes.set_ylabel("Note moyenne (sur 5)")
    ax_notes.tick_params(axis="x", rotation=45)
    ax_notes.get_legend().remove()  # la légende du graphique de droite suffit (elle cachait des barres)

    sns.barplot(x="brand", y="price", hue="source", data=moyennes, palette=COULEURS_SOURCES, ax=ax_prix)
    ax_prix.set_title("Prix moyen par marque")
    ax_prix.set_xlabel("Marque")
    ax_prix.set_ylabel(LABEL_PRIX)
    ax_prix.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    return figure_en_base64(fig)


def generer_graphiques(df=None):
    """Renvoie {nom_graphique: image_base64}.

    Appelée sans argument depuis la route : les données viennent du modèle donnees.py.
    """
    if df is None:
        from app.models.donnees import obtenir_dataframe
        df = obtenir_dataframe()

    return {
        "categories": graphique_categories(df),
        "notes": graphique_notes(df),
        "prix_note": graphique_prix_note(df),
        "marques": graphique_marques(df),
    }
