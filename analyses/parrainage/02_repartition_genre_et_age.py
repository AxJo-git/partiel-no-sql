"""
Objectif:
    Calculer :
    - combien de H/F ont parraine,
    - combien de H/F ont ete parraines,
    - une repartition par tranches d'age.

Base cible:
    Neo4j uniquement pour lire les clients et les relations de parrainage.
    Python sert seulement a calculer les tranches d'age.

Pre-requis:
    - MongoDB importe.
    - Neo4j charge via scripts/load_neo4j_parrainage.py.

Sorties:
    Affiche dans la console les repartitions H/F et age.
    Exporte exports/png/02_repartition_genre.png.
    Exporte exports/png/02_repartition_age.png.
"""

from collections import Counter

from common import age_bucket, compute_age, get_neo4j_driver, save_vertical_bar_chart


QUERY_GENDER = """
MATCH (p:Client)-[:PARRAINE]->(f:Client)
RETURN
    count(DISTINCT CASE WHEN p.genre = 'H' THEN p END) AS hommes_parrains,
    count(DISTINCT CASE WHEN p.genre = 'F' THEN p END) AS femmes_parrains,
    count(DISTINCT CASE WHEN f.genre = 'H' THEN f END) AS hommes_filleuls,
    count(DISTINCT CASE WHEN f.genre = 'F' THEN f END) AS femmes_filleuls
"""

QUERY_CLIENTS_IN_NETWORK = """
MATCH (c:Client)
WHERE (c)-[:PARRAINE]->() OR ()-[:PARRAINE]->(c)
RETURN c.id AS id, c.prenom AS prenom, c.nom AS nom, c.naissance AS naissance
"""


def main():
    driver = get_neo4j_driver()
    with driver.session() as session:
        row = session.run(QUERY_GENDER).single()
        if row:
            print("Repartition H/F :")
            print(f"- Hommes parrains : {row['hommes_parrains']}")
            print(f"- Femmes parrains : {row['femmes_parrains']}")
            print(f"- Hommes filleuls : {row['hommes_filleuls']}")
            print(f"- Femmes filleuls : {row['femmes_filleuls']}")

            gender_path = save_vertical_bar_chart(
                ["Hommes parrains", "Femmes parrains", "Hommes filleuls", "Femmes filleuls"],
                [
                    row["hommes_parrains"],
                    row["femmes_parrains"],
                    row["hommes_filleuls"],
                    row["femmes_filleuls"],
                ],
                "Repartition H/F dans le reseau de parrainage",
                "Nombre de clients",
                "02_repartition_genre.png",
            )
            print(f"\nGraphique exporte : {gender_path}")

        buckets = Counter()
        for client in session.run(QUERY_CLIENTS_IN_NETWORK):
            if client["naissance"]:
                buckets[age_bucket(compute_age(client["naissance"]))] += 1

        print("\nRepartition par tranche d'age :")
        age_labels = ["<18", "18-25", "26-35", "36-45", "46-60", "60+"]
        for label in age_labels:
            print(f"- {label} : {buckets[label]}")

        age_path = save_vertical_bar_chart(
            age_labels,
            [buckets[label] for label in age_labels],
            "Repartition par tranche d'age",
            "Nombre de clients",
            "02_repartition_age.png",
        )
        print(f"\nGraphique exporte : {age_path}")

    driver.close()


if __name__ == "__main__":
    main()