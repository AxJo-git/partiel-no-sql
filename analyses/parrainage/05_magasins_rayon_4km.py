"""
Objectif:
    Compter combien de clients du programme se trouvent
    dans un rayon de 4 km autour de chaque magasin.

Base cible:
    MongoDB uniquement.
    Python calcule les distances geographiques.

Pre-requis:
    - MongoDB importe.
    - Neo4j n'a pas besoin d'etre recharge avant ce script.

Sorties:
    Affiche dans la console le nombre de clients proches par magasin.
    Exporte exports/png/05_magasins_rayon_4km.png.

Pourquoi:
    Les coordonnees sont deja presentes dans les donnees.
    Une premiere version Python est souvent plus simple a valider
    avant une eventuelle version geospatiale.
"""

from collections import defaultdict

from common import get_mongo_db, haversine_km, save_horizontal_bar_chart


def main():
    db = get_mongo_db()
    shops = list(db["shops"].find({}, {"_id": 0}))
    clients = list(db["clients"].find({}, {"_id": 0, "id": 1, "prenom": 1, "nom": 1, "coords": 1}))

    counts = defaultdict(int)

    for shop in shops:
        for client in clients:
            coords = client.get("coords") or {}
            if "lat" not in coords or "lng" not in coords:
                continue

            distance = haversine_km(shop["lat"], shop["lng"], coords["lat"], coords["lng"])
            if distance <= 4:
                counts[shop["name"]] += 1

    print("Clients dans un rayon de 4 km par magasin :")
    sorted_counts = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    for shop_name, count in sorted_counts:
        print(f"- {shop_name} : {count}")

    if sorted_counts:
        output_path = save_horizontal_bar_chart(
            [shop_name for shop_name, _ in sorted_counts],
            [count for _, count in sorted_counts],
            "Clients dans un rayon de 4 km par magasin",
            "Nombre de clients",
            "05_magasins_rayon_4km.png",
        )
        print(f"\nGraphique exporte : {output_path}")


if __name__ == "__main__":
    main()