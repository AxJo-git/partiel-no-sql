"""
Objectif:
    Chercher la plus longue chaine de parrainage.

Base cible:
    Neo4j uniquement.

Pre-requis:
    - MongoDB importe.
    - Neo4j charge via scripts/load_neo4j_parrainage.py.

Sorties:
    Affiche dans la console la longueur et les personnes de la chaine.
    Exporte exports/png/03_chaine_parrainage.png.

Note:
    Cette version donne une base de travail. Selon la taille du graphe,
    tu pourras optimiser la requete ou affiner la notion de "plus longue chaine".
"""

from common import get_neo4j_driver, save_horizontal_bar_chart


QUERY_LONGEST_CHAIN = """
MATCH p = (start:Client)-[:PARRAINE*]->(end:Client)
WHERE NOT ()-[:PARRAINE]->(start)
RETURN [n IN nodes(p) | n.prenom + ' ' + n.nom] AS chaine, length(p) AS longueur
ORDER BY longueur DESC
LIMIT 1
"""


def main():
    driver = get_neo4j_driver()
    with driver.session() as session:
        row = session.run(QUERY_LONGEST_CHAIN).single()
        if not row:
            print("Aucune chaine de parrainage trouvee.")
            return

        print(f"Longueur de la chaine : {row['longueur']}")
        print("Chaine :")
        for person in row["chaine"]:
            print(f"- {person}")

        output_path = save_horizontal_bar_chart(
            row["chaine"],
            list(range(len(row["chaine"]) - 1, -1, -1)),
            "Plus longue chaine de parrainage",
            "Position dans la chaine",
            "03_chaine_parrainage.png",
        )
        print(f"\nGraphique exporte : {output_path}")

    driver.close()


if __name__ == "__main__":
    main()