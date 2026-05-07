"""
analyse_coachats_neo4j.py
--------------------------
Produits souvent achetés ensemble — analyse Neo4J

Cette analyse nécessite Neo4J car elle exploite les relations entre
tickets et produits sous forme de graphe, ce qui est difficile à faire
efficacement avec MongoDB.

Schéma Neo4J attendu (chargé par scripts/import_neo4j_ventes.py) :
    (User)-[:HAS_BOUGHT]->(Ticket)-[:CONTAINS]->(Produit)

Pré-requis :
    - docker-compose up -d
    - scripts/import_neo4j_ventes.py déjà lancé
    - mot de passe Neo4J : onzezero4

Affiche les 15 paires de produits les plus souvent achetées ensemble.

Usage :
    python analyses/ventes/analyse_coachats_neo4j.py
"""

import os

from neo4j import GraphDatabase
import pandas as pd

from env_loader import load_project_env

load_project_env()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "onzezero4")
NEO4J_AUTH = (NEO4J_USER, NEO4J_PASSWORD)


def q_coachats(session):
    print("\n" + "─"*60)
    print("  Produits souvent achetés ensemble (co-achats)")
    print("─"*60)

    result = session.run("""
        MATCH (p1:Produit)<-[:CONTAINS]-(t:Ticket)-[:CONTAINS]->(p2:Produit)
        WHERE p1.sku < p2.sku
        WITH p1.label AS produit1, p2.label AS produit2, count(t) AS co_achats
        ORDER BY co_achats DESC
        LIMIT 15
        RETURN produit1, produit2, co_achats
    """)
    rows = [r.data() for r in result]
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))


def main():
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    with driver.session() as session:
        q_coachats(session)
    driver.close()


if __name__ == "__main__":
    main()