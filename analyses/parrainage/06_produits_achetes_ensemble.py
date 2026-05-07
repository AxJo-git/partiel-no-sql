"""
Objectif:
    Identifier les produits souvent achetes ensemble.

Base cible:
    MongoDB uniquement.

Pre-requis:
    - MongoDB importe.
    - Neo4j n'a pas besoin d'etre recharge avant ce script.

Sorties:
    Affiche dans la console les 10 paires de produits les plus achetees ensemble.
    Exporte exports/png/06_produits_achetes_ensemble.png.
"""

from collections import Counter
from itertools import combinations

from common import get_mongo_db, save_horizontal_bar_chart


def short_label(label: str, max_length: int = 42) -> str:
    if len(label) <= max_length:
        return label
    return f"{label[: max_length - 3]}..."


def main():
    db = get_mongo_db()
    pair_counts = Counter()
    labels_by_sku = {}

    for achat in db["achats"].find({}, {"_id": 0, "detail": 1}):
        articles = achat.get("detail") or []
        unique_skus = sorted(
            {
                str(article["SKU"])
                for article in articles
                if article.get("SKU") is not None
            }
        )

        for article in articles:
            sku = article.get("SKU")
            label = article.get("label")
            if sku is not None and label:
                labels_by_sku[str(sku)] = label

        for sku_a, sku_b in combinations(unique_skus, 2):
            pair_counts[(sku_a, sku_b)] += 1

    top_pairs = pair_counts.most_common(10)

    if not top_pairs:
        print("Aucune paire de produits trouvee.")
        return

    print("Top produits achetes ensemble :")
    for (sku_a, sku_b), count in top_pairs:
        label_a = labels_by_sku.get(sku_a, sku_a)
        label_b = labels_by_sku.get(sku_b, sku_b)
        print(f"- {label_a} + {label_b} : {count}")

    output_path = save_horizontal_bar_chart(
        [
            f"{short_label(labels_by_sku.get(sku_a, sku_a), 28)} + "
            f"{short_label(labels_by_sku.get(sku_b, sku_b), 28)}"
            for (sku_a, sku_b), _ in top_pairs
        ],
        [count for _, count in top_pairs],
        "Top produits achetes ensemble",
        "Nombre de tickets communs",
        "06_produits_achetes_ensemble.png",
    )
    print(f"\nGraphique exporte : {output_path}")


if __name__ == "__main__":
    main()