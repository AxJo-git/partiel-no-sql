"""
Objectif:
    Trouver la personne qui a parraine le plus de clients
    et lister ses filleuls.

Base cible:
    Neo4j uniquement.

Pre-requis:
    - MongoDB importe
    - Neo4j charge via scripts/load_neo4j_parrainage.py

Sorties:
    Affiche dans la console le meilleur parrain et la liste de ses filleuls.
    Exporte exports/png/01_top_parrain_et_filleuls.png.
"""

from common import get_neo4j_driver, save_vertical_bar_chart


QUERY_TOP_PARRAIN = """
MATCH (p:Client)-[:PARRAINE]->(f:Client)
WITH p, count(f) AS nb_filleuls
ORDER BY nb_filleuls DESC
LIMIT 1
RETURN p.id AS id, p.prenom AS prenom, p.nom AS nom, nb_filleuls
"""

QUERY_FILLEULS = """
MATCH (p:Client {id: $client_id})-[:PARRAINE]->(f:Client)
RETURN f.id AS id, f.prenom AS prenom, f.nom AS nom, f.genre AS genre, f.commune AS commune
ORDER BY f.nom, f.prenom
"""

QUERY_TOP_10_PARRAINS = """
MATCH (p:Client)-[:PARRAINE]->(f:Client)
WITH p, count(f) AS nb_filleuls
ORDER BY nb_filleuls DESC, p.nom, p.prenom
LIMIT 10
RETURN p.id AS id, p.prenom AS prenom, p.nom AS nom, nb_filleuls
"""


def main():
    driver = get_neo4j_driver()
    with driver.session() as session:
        record = session.run(QUERY_TOP_PARRAIN).single()
        if not record:
            print("Aucun parrainage trouve.")
            return

        print("Top parrain :")
        print(
            f"- {record['prenom']} {record['nom']} (id={record['id']}) : "
            f"{record['nb_filleuls']} filleuls"
        )

        filleuls = list(session.run(QUERY_FILLEULS, client_id=record["id"]))

        print("\nListe des filleuls :")
        for row in filleuls:
            print(f"- {row['prenom']} {row['nom']} | {row['genre']} | {row['commune']}")

        top_parrains = list(session.run(QUERY_TOP_10_PARRAINS))
        output_path = save_vertical_bar_chart(
            [f"{row['prenom']} {row['nom']}" for row in top_parrains],
            [row["nb_filleuls"] for row in top_parrains],
            "Top 10 des parrains",
            "Nombre de filleuls",
            "01_top_parrain_et_filleuls.png",
        )
        print(f"\nGraphique exporte : {output_path}")

    driver.close()


if __name__ == "__main__":
    main()