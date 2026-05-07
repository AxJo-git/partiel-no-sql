"""
analyse_ventes.py
-----------------
Bloc ventes - Analyses MongoDB

Requete MongoDB (aggregations) sur les collections :
    - produits  : catalogue (Rayon, Categorie, SKU...)
    - achats    : tickets de caisse (acheteur, detail, total...)
    - clients   : genre, commune de chaque acheteur

Pré-requis :
    - docker-compose up -d
    - python scripts/import_mongodb.py déjà lancé
    - .env contenant MONGO_URI et MONGO_DB_NAME

Affiche les résultats en console et exporte les graphiques dans exports/png/

Usage :
    python analyses/ventes/analyse_ventes.py
"""

import os
import sys
from pathlib import Path
from pymongo import MongoClient
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from env_loader import load_project_env, required_env

#  Setup 
load_project_env()

MONGO_URI = required_env("MONGO_URI")
DB_NAME   = required_env("MONGO_DB_NAME")

client = MongoClient(MONGO_URI)
db     = client[DB_NAME]

EXPORT_DIR = Path(__file__).resolve().parent.parent.parent / "exports" / "png"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def titre(texte):
    print(f"\n{'─'*60}")
    print(f"  {texte}")
    print(f"{'─'*60}")


def save_fig(nom):
    path = EXPORT_DIR / nom
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()
    print(f"  → Graphique exporté : {path.name}")


#  Q1 : Top 10 catégories par nombre de produits 
def q1_top10_categories_produits():
    titre("Q1 — Top 10 catégories avec le plus de produits")

    pipeline = [
        {"$group": {"_id": "$Categorie", "nb_produits": {"$sum": 1}}},
        {"$sort": {"nb_produits": -1}},
        {"$limit": 10},
    ]
    rows = list(db.produits.aggregate(pipeline))
    df = pd.DataFrame(rows).rename(columns={"_id": "categorie"})
    print(df.to_string(index=False))

    # Graphique
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(df["categorie"][::-1], df["nb_produits"][::-1], color="#E87722")
    ax.set_xlabel("Nombre de produits")
    ax.set_title("Top 10 catégories par nombre de produits")
    plt.tight_layout()
    save_fig("q1_top10_categories_produits.png")


#  Q2 : Top 10 rayons par nombre de catégories 
def q2_top10_rayons_categories():
    titre("Q2 — Top 10 rayons avec le plus de catégories")

    pipeline = [
        {"$group": {"_id": "$Rayon", "categories": {"$addToSet": "$Categorie"}}},
        {"$project": {"rayon": "$_id", "nb_categories": {"$size": "$categories"}, "_id": 0}},
        {"$sort": {"nb_categories": -1}},
        {"$limit": 10},
    ]
    rows = list(db.produits.aggregate(pipeline))
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))


#  Q3 : Top 10 rayons par nombre de produits 
def q3_top10_rayons_produits():
    titre("Q3 — Top 10 rayons avec le plus de produits")

    pipeline = [
        {"$group": {"_id": "$Rayon", "nb_produits": {"$sum": 1}}},
        {"$sort": {"nb_produits": -1}},
        {"$limit": 10},
    ]
    rows = list(db.produits.aggregate(pipeline))
    df = pd.DataFrame(rows).rename(columns={"_id": "rayon"})
    print(df.to_string(index=False))

    # Graphique
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(df["rayon"], df["nb_produits"], color="#4A90D9")
    ax.set_ylabel("Nombre de produits")
    ax.set_title("Top 10 rayons par nombre de produits")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    save_fig("q3_top10_rayons_produits.png")


#  Q4 : Catégories avec le plus de lignes de vente 
def q4_categories_lignes_vente():
    titre("Q4 — Catégories avec le plus de lignes de vente")

    pipeline = [
        {"$unwind": "$detail"},
        {"$lookup": {
            "from": "produits",
            "localField": "detail.SKU",
            "foreignField": "SKU",
            "as": "prod"
        }},
        {"$unwind": "$prod"},
        {"$group": {"_id": "$prod.Categorie", "nb_lignes": {"$sum": 1}}},
        {"$sort": {"nb_lignes": -1}},
        {"$limit": 10},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows).rename(columns={"_id": "categorie"})
    print(df.to_string(index=False))


#  Q5 : Catégories avec le plus de quantité vendue 
def q5_categories_quantite():
    titre("Q5 — Catégories avec le plus de quantité vendue")

    pipeline = [
        {"$unwind": "$detail"},
        {"$lookup": {
            "from": "produits",
            "localField": "detail.SKU",
            "foreignField": "SKU",
            "as": "prod"
        }},
        {"$unwind": "$prod"},
        {"$group": {"_id": "$prod.Categorie", "qte_totale": {"$sum": "$detail.qte"}}},
        {"$sort": {"qte_totale": -1}},
        {"$limit": 10},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows).rename(columns={"_id": "categorie"})
    print(df.to_string(index=False))


#  Q6 : Achats et dépense par genre 
def q6_achats_depense_genre():
    titre("Q6 — Nombre d'achats et dépense totale par genre (H/F)")

    pipeline = [
        {"$lookup": {
            "from": "clients",
            "localField": "acheteur",
            "foreignField": "id",
            "as": "client"
        }},
        {"$unwind": "$client"},
        {"$group": {
            "_id": "$client.genre",
            "nb_achats": {"$sum": 1},
            "depense_totale": {"$sum": "$total"}
        }},
        {"$project": {
            "genre": "$_id",
            "nb_achats": 1,
            "depense_totale": {"$round": ["$depense_totale", 2]},
            "_id": 0
        }},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))

    # Graphique double
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    colors = ["#4A90D9", "#E87722"]
    ax1.bar(df["genre"], df["nb_achats"], color=colors)
    ax1.set_title("Nombre d'achats par genre")
    ax1.set_ylabel("Nombre d'achats")
    ax2.bar(df["genre"], df["depense_totale"], color=colors)
    ax2.set_title("Dépense totale par genre")
    ax2.set_ylabel("Dépense (€)")
    plt.suptitle("Achats et dépenses par genre (H/F)")
    plt.tight_layout()
    save_fig("q6_achats_depense_genre.png")


#  Q7 : Achats et dépense par genre et par rayon 
def q7_achats_genre_rayon():
    titre("Q7 — Nombre d'achats et dépense par genre et par rayon")

    pipeline = [
        {"$unwind": "$detail"},
        {"$lookup": {"from": "clients", "localField": "acheteur", "foreignField": "id", "as": "client"}},
        {"$unwind": "$client"},
        {"$lookup": {"from": "produits", "localField": "detail.SKU", "foreignField": "SKU", "as": "prod"}},
        {"$unwind": "$prod"},
        {"$group": {
            "_id": {"genre": "$client.genre", "rayon": "$prod.Rayon"},
            "nb_achats": {"$sum": 1},
            "depense": {"$sum": "$detail.total"}
        }},
        {"$project": {
            "genre": "$_id.genre",
            "rayon": "$_id.rayon",
            "nb_achats": 1,
            "depense": {"$round": ["$depense", 2]},
            "_id": 0
        }},
        {"$sort": {"depense": -1}},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows)
    print(df.head(20).to_string(index=False))


#  Q8 : Achats et dépense par commune 
def q8_achats_commune():
    titre("Q8 — Nombre d'achats et dépense totale par commune")

    pipeline = [
        {"$lookup": {"from": "clients", "localField": "acheteur", "foreignField": "id", "as": "client"}},
        {"$unwind": "$client"},
        {"$group": {
            "_id": "$client.commune",
            "nb_achats": {"$sum": 1},
            "depense": {"$sum": "$total"}
        }},
        {"$project": {
            "commune": "$_id",
            "nb_achats": 1,
            "depense": {"$round": ["$depense", 2]},
            "_id": 0
        }},
        {"$sort": {"depense": -1}},
        {"$limit": 15},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))

    # Graphique
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.barh(df["commune"][::-1], df["depense"][::-1], color="#4A90D9")
    ax.set_xlabel("Dépense totale (€)")
    ax.set_title("Top 15 communes par dépense totale")
    plt.tight_layout()
    save_fig("q8_depense_par_commune.png")


#  Q9 : Dépense par commune et par genre 
def q9_depense_commune_genre():
    titre("Q9 — Dépense totale par commune et par genre")

    pipeline = [
        {"$lookup": {"from": "clients", "localField": "acheteur", "foreignField": "id", "as": "client"}},
        {"$unwind": "$client"},
        {"$group": {
            "_id": {"commune": "$client.commune", "genre": "$client.genre"},
            "depense": {"$sum": "$total"}
        }},
        {"$project": {
            "commune": "$_id.commune",
            "genre": "$_id.genre",
            "depense": {"$round": ["$depense", 2]},
            "_id": 0
        }},
        {"$sort": {"depense": -1}},
    ]
    rows = list(db.achats.aggregate(pipeline))
    df = pd.DataFrame(rows)
    print(df.head(20).to_string(index=False))

    # Graphique groupé top 10 communes
    pivot = df.pivot_table(index="commune", columns="genre", values="depense", aggfunc="sum").fillna(0)
    top10 = pivot.sum(axis=1).nlargest(10).index
    pivot = pivot.loc[top10]

    pivot.plot(kind="bar", figsize=(13, 6), color=["#E87722", "#4A90D9"])
    plt.title("Dépense par commune et par genre (Top 10 communes)")
    plt.ylabel("Dépense (€)")
    plt.xlabel("")
    plt.xticks(rotation=35, ha="right")
    plt.legend(title="Genre")
    plt.tight_layout()
    save_fig("q9_depense_commune_genre.png")


#  Main 
def main():
    print("=" * 60)
    print("  ANALYSES VENTES — Mamion Miam (MongoDB)")
    print("=" * 60)

    q1_top10_categories_produits()
    q2_top10_rayons_categories()
    q3_top10_rayons_produits()
    q4_categories_lignes_vente()
    q5_categories_quantite()
    q6_achats_depense_genre()
    q7_achats_genre_rayon()
    q8_achats_commune()
    q9_depense_commune_genre()

    print(f"\n{'='*60}")
    print("  Analyses terminées. Graphiques dans exports/png/")
    print(f"{'='*60}")
    client.close()


if __name__ == "__main__":
    main()