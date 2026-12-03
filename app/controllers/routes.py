"""Contrôleur : routes Flask. Elles appellent le Modèle puis passent les résultats aux templates."""

from flask import Blueprint, abort, redirect, render_template, request, url_for

from app.models.donnees import lister_categories, lister_produits, lister_sources, trouver_produit
from app.models.graphiques import generer_graphiques
from app.models.statistiques import calculer_statistiques

main = Blueprint("main", __name__)


@main.route("/")
def accueil():
    return redirect(url_for("main.catalogue"))


@main.route("/produits")
def catalogue():
    # Une valeur vide dans le formulaire ("Toutes") devient None
    categorie_choisie = request.args.get("categorie") or None
    source_choisie = request.args.get("source") or None

    return render_template(
        "catalogue.html",
        produits=lister_produits(categorie_choisie, source_choisie),
        categories=lister_categories(),
        sources=lister_sources(),
        categorie_choisie=categorie_choisie,
        source_choisie=source_choisie,
    )


@main.route("/produits/<product_id>")
def produit(product_id):
    produit_trouve = trouver_produit(product_id)
    if produit_trouve is None:
        abort(404)
    return render_template("produit.html", produit=produit_trouve)


@main.route("/statistiques")
def statistiques():
    return render_template(
        "statistiques.html",
        stats=calculer_statistiques(),
        graphiques=generer_graphiques(),
    )
