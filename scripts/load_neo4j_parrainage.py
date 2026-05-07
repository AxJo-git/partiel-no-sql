"""
Objectif:
    Charger dans Neo4j le graphe necessaire aux analyses de parrainage.

Base utilisee:
    MongoDB comme source de verite.
    Neo4j comme moteur d'analyse relationnelle.

Pre-requis:
    - MongoDB alimente via scripts/import_mongodb.py
    - Neo4j demarre
    - Variables MONGO_* et NEO4J_* presentes dans .env
    - Neo4j est vide puis recharge par ce script.

Etat:
    Script complet pour les analyses parrainage:
    - noeuds Client, Entreprise et Shop
    - relations PARRAINE
    - relations TRAVAILLE_POUR

Sorties:
    Affiche dans la console les nombres de noeuds et relations charges.
    N'exporte pas de fichier PNG.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from neo4j import GraphDatabase
from pymongo import MongoClient


def get_mongo_db():
    load_dotenv()
    mongo_uri = os.getenv("MONGO_URI")
    mongo_db_name = os.getenv("MONGO_DB_NAME")

    if not mongo_uri or not mongo_db_name:
        raise ValueError("MONGO_URI ou MONGO_DB_NAME manquant dans .env")

    client = MongoClient(mongo_uri)
    return client[mongo_db_name]


def get_neo4j_driver():
    load_dotenv()
    neo4j_uri = os.getenv("NEO4J_URI")
    neo4j_user = os.getenv("NEO4J_USER")
    neo4j_password = os.getenv("NEO4J_PASSWORD")

    if not neo4j_uri or not neo4j_user or not neo4j_password:
        raise ValueError("Variables Neo4j manquantes dans .env")

    return GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))


def create_constraints(tx):
    tx.run("CREATE CONSTRAINT client_id IF NOT EXISTS FOR (c:Client) REQUIRE c.id IS UNIQUE")
    tx.run(
        "CREATE CONSTRAINT entreprise_siret IF NOT EXISTS "
        "FOR (e:Entreprise) REQUIRE e.siret IS UNIQUE"
    )
    tx.run("CREATE CONSTRAINT shop_id IF NOT EXISTS FOR (s:Shop) REQUIRE s.id IS UNIQUE")


def clear_graph(tx):
    tx.run("MATCH (n) DETACH DELETE n")


def load_clients(tx, clients):
    query = """
    UNWIND $rows AS row
    MERGE (c:Client {id: row.id})
    SET c.nom = row.nom,
        c.prenom = row.prenom,
        c.genre = row.genre,
        c.naissance = row.naissance,
        c.commune = row.commune,
        c.code_postal = row.code_postal,
        c.insee = row.insee,
        c.lat = row.coords.lat,
        c.lng = row.coords.lng
    """
    tx.run(query, rows=clients)


def load_entreprises(tx, entreprises):
    query = """
    UNWIND $rows AS row
    MERGE (e:Entreprise {siret: row.siret})
    SET e.nom = row.nom,
        e.ville = row.ville,
        e.codepostal = row.codepostal,
        e.domain_code = row.domain_code,
        e.domain_label = row.domain_label,
        e.naf_code = row.naf_code,
        e.naf_label = row.naf_label,
        e.lat = row.coords.lat,
        e.lng = row.coords.lng
    """
    tx.run(query, rows=entreprises)


def load_shops(tx, shops):
    query = """
    UNWIND $rows AS row
    MERGE (s:Shop {id: row.id})
    SET s.name = row.name,
        s.adresse = row.adresse,
        s.lat = row.lat,
        s.lng = row.lng
    """
    tx.run(query, rows=shops)


def load_parrainages(tx, parrainages):
    query = """
    UNWIND $rows AS row
    MATCH (parrain:Client {id: row.idParrain})
    MATCH (filleul:Client {id: row.idFilleul})
    MERGE (parrain)-[r:PARRAINE]->(filleul)
    SET r.dateParrainage = row.dateParrainage
    """
    tx.run(query, rows=parrainages)


def link_clients_to_entreprises(tx, clients):
    query = """
    UNWIND $rows AS row
    WITH row
    WHERE row.entreprise IS NOT NULL AND row.entreprise.siret IS NOT NULL
    MATCH (c:Client {id: row.id})
    MATCH (e:Entreprise {siret: row.entreprise.siret})
    MERGE (c)-[:TRAVAILLE_POUR]->(e)
    """
    tx.run(query, rows=clients)


def get_graph_stats(tx):
    node_rows = tx.run(
        """
        MATCH (n)
        RETURN labels(n) AS labels, count(n) AS total
        ORDER BY labels
        """
    ).data()
    relation_rows = tx.run(
        """
        MATCH ()-[r]->()
        RETURN type(r) AS type, count(r) AS total
        ORDER BY type
        """
    ).data()
    return node_rows, relation_rows


def main():
    db = get_mongo_db()
    driver = get_neo4j_driver()

    clients = list(db["clients"].find({}, {"_id": 0}))
    entreprises = list(db["entreprises"].find({}, {"_id": 0}))
    shops = list(db["shops"].find({}, {"_id": 0}))
    parrainages = list(db["parrainages"].find({}, {"_id": 0}))

    with driver.session() as session:
        session.execute_write(clear_graph)
        session.execute_write(create_constraints)
        session.execute_write(load_clients, clients)
        session.execute_write(load_entreprises, entreprises)
        session.execute_write(load_shops, shops)
        session.execute_write(load_parrainages, parrainages)
        session.execute_write(link_clients_to_entreprises, clients)
        node_stats, relation_stats = session.execute_read(get_graph_stats)

    driver.close()
    print("Chargement Neo4j termine.")

    print("\nNoeuds charges :")
    for row in node_stats:
        labels = ", ".join(row["labels"])
        print(f"- {labels} : {row['total']}")

    print("\nRelations chargees :")
    for row in relation_stats:
        print(f"- {row['type']} : {row['total']}")


if __name__ == "__main__":
    main()