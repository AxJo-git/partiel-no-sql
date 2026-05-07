"""
Objectif:
    Traiter les questions :
    - entreprise avec le plus d'employes ayant la carte,
    - domaines d'activite avec le plus d'entreprises,
    - top 10 des entreprises qui generent le plus de parrains.

Base cible:
    Neo4j uniquement.

Pre-requis:
    - MongoDB importe.
    - Neo4j charge via scripts/load_neo4j_parrainage.py.

Sorties:
    Affiche dans la console l'entreprise la plus representee, les domaines,
    et les entreprises qui generent le plus de parrains.
    Exporte exports/png/04_top_domaines_activite.png.
    Exporte exports/png/04_top_entreprises_parrains.png.
"""

from common import get_neo4j_driver, save_horizontal_bar_chart


QUERY_TOP_EMPLOYER = """
MATCH (c:Client)-[:TRAVAILLE_POUR]->(e:Entreprise)
RETURN e.nom AS entreprise, e.siret AS siret, count(c) AS nb_clients
ORDER BY nb_clients DESC
LIMIT 1
"""

QUERY_TOP_DOMAINS = """
MATCH (e:Entreprise)
RETURN e.domain_label AS domaine, count(e) AS nb_entreprises
ORDER BY nb_entreprises DESC
LIMIT 10
"""

QUERY_TOP_COMPANIES_GENERATING_SPONSORS = """
MATCH (c:Client)-[:TRAVAILLE_POUR]->(e:Entreprise)
WHERE (c)-[:PARRAINE]->()
RETURN e.nom AS entreprise, e.siret AS siret, count(DISTINCT c) AS nb_parrains
ORDER BY nb_parrains DESC
LIMIT 10
"""


def main():
    driver = get_neo4j_driver()
    with driver.session() as session:
        top_employer = session.run(QUERY_TOP_EMPLOYER).single()
        if top_employer:
            print("Entreprise avec le plus d'employes ayant la carte :")
            print(
                f"- {top_employer['entreprise']} ({top_employer['siret']}) : "
                f"{top_employer['nb_clients']} clients"
            )

        domain_rows = list(session.run(QUERY_TOP_DOMAINS))
        print("\nTop domaines d'activite :")
        for row in domain_rows:
            print(f"- {row['domaine']} : {row['nb_entreprises']}")

        if domain_rows:
            output_path = save_horizontal_bar_chart(
                [row["domaine"] or "Non renseigne" for row in domain_rows],
                [row["nb_entreprises"] for row in domain_rows],
                "Top domaines d'activite",
                "Nombre d'entreprises",
                "04_top_domaines_activite.png",
            )
            print(f"\nGraphique exporte : {output_path}")

        company_rows = list(session.run(QUERY_TOP_COMPANIES_GENERATING_SPONSORS))
        print("\nTop 10 entreprises qui generent le plus de parrains :")
        for row in company_rows:
            print(f"- {row['entreprise']} ({row['siret']}) : {row['nb_parrains']}")

        if company_rows:
            output_path = save_horizontal_bar_chart(
                [row["entreprise"] or row["siret"] for row in company_rows],
                [row["nb_parrains"] for row in company_rows],
                "Entreprises qui generent le plus de parrains",
                "Nombre de parrains",
                "04_top_entreprises_parrains.png",
            )
            print(f"\nGraphique exporte : {output_path}")

    driver.close()


if __name__ == "__main__":
    main()