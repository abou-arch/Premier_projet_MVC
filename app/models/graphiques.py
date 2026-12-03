# En haut du fichier, respecte cet ordre exact : import matplotlib, puis matplotlib.use("Agg"), puis import matplotlib.pyplot as plt, puis seaborn, io et base64.
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

# Écris une fonction utilitaire figure_en_base64(fig), qui doit :
#créer un io.BytesIO() ;
#appeler fig.savefig(buffer, format="png", bbox_inches="tight") ;
#appeler plt.close(fig) (obligatoire) ;
#renvoyer base64.b64encode(buffer.getvalue()).decode().

def figure_en_base64(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buffer.getvalue()).decode()

# Écris une fonction par graphique. Chacune crée sa propre figure avec fig, ax = plt.subplots(...) et renvoie figure_en_base64(fig).

# Clé	Graphique	Indications
#categories	Nombre de produits par catégorie	sns.countplot avec y="category", trié avec order=df["category"].value_counts().index

def graphique_categories(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.countplot(y="category", data=df, order=df["category"].value_counts().index, ax=ax)
    ax.set_title("Nombre de produits par catégorie")
    return figure_en_base64(fig)

# notes	Distribution des notes par source	sns.histplot avec x="rating" et hue="source". Les notes manquantes sont ignorées automatiquement

def graphique_notes(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.histplot(x="rating", hue="source", data=df, ax=ax, kde=True)
    ax.set_title("Distribution des notes par source")
    return figure_en_base64(fig)

# prix_note	Prix en fonction de la note	sns.scatterplot avec x="rating", y="price" et hue="source". Mets les devises dans le titre : EUR pour Amazon, USD pour Walmart

def graphique_prix_note(df):
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.scatterplot(x="rating", y="price", hue="source", data=df, ax=ax)
    ax.set_title("Prix en fonction de la note (EUR pour Amazon, USD pour Walmart)")
    return figure_en_base64(fig)

# marques	Comparaison des marques	Voir le détail ci-dessous

def graphique_marques(df):
    
    # Garde les marques qui ont au moins 3 produits : utilise value_counts() puis isin(). Tu dois en obtenir 9.
    df = df[df["brand"].isin(df["brand"].value_counts().where(lambda x: x >= 3).dropna().index)]
    # Regroupe par brand et source pour calculer la note moyenne et le prix moyen.
    df_grouped = df.groupby(["brand", "source"]).agg({"rating": "mean", "price": "mean"}).reset_index()
    # Crée la figure avec plt.subplots(1, 2, figsize=(12, 5)). À gauche, la note moyenne ; à droite, le prix moyen avec hue="source".
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    sns.barplot(x="brand", y="rating", hue="source", data=df_grouped, ax=ax1)
    ax1.set_title("Note moyenne par marque et source")
    ax1.set_xticklabels(ax1.get_xticklabels(), rotation=45, ha="right")
    sns.barplot(x="brand", y="price", hue="source", data=df_grouped, ax=ax2)
    ax2.set_title("Prix moyen par marque et source")
   
    ax2.set_xticklabels(ax2.get_xticklabels(), rotation=45, ha="right")
    return figure_en_base64(fig)
    # Sharp n'a aucune note : elle n'apparaît que dans le graphique de droite. C'est normal.
# Écris generer_graphiques(), qui renvoie le dictionnaire des 4 clés ci-dessus.

def generer_graphiques(df):
    return {
        "categories": graphique_categories(df),
        "notes": graphique_notes(df),
        "prix_note": graphique_prix_note(df),
        "marques": graphique_marques(df)
    }

