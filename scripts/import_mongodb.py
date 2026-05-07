"""
Objectif:
    Importer les fichiers JSON du dossier data/ dans MongoDB.

Base utilisee:
    MongoDB uniquement.

Pre-requis:
    - MongoDB doit etre demarre avec Docker.
    - Le fichier .env doit contenir MONGO_URI et MONGO_DB_NAME.
    - Neo4j n'a pas besoin d'etre recharge avant ce script.

Sorties:
    Affiche dans la console le nombre de documents importes par collection.
    N'exporte pas de fichier PNG.
"""

from pathlib import Path
import json
from pymongo import MongoClient
from dotenv import load_dotenv
import os


def load_json_file(file_path: Path):
    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def import_collection(db, collection_name: str, data):
    collection = db[collection_name]

    # On vide la collection avant réimport
    collection.delete_many({})

    if isinstance(data, list):
        if data:
            collection.insert_many(data)
            print(f"[OK] {collection_name}: {len(data)} documents importés.")
        else:
            print(f"[INFO] {collection_name}: fichier vide.")
    elif isinstance(data, dict):
        collection.insert_one(data)
        print(f"[OK] {collection_name}: 1 document importé (objet JSON).")
    else:
        print(f"[WARN] {collection_name}: format non supporté.")


def main():
    load_dotenv()

    mongo_uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB_NAME")

    if not mongo_uri or not db_name:
        raise ValueError("MONGO_URI ou MONGO_DB_NAME manquant dans le fichier .env")

    client = MongoClient(mongo_uri)
    db = client[db_name]

    data_dir = Path(__file__).resolve().parent.parent / "data"

    files_to_import = {
        "shops": "shops.json",
        "clients": "clients.json",
        "parrainages": "parrainages.json",
        "entreprises": "entreprises.json",
        "achats": "achats.json",
        "produits": "produits.json",
    }

    print(f"Connexion à MongoDB OK. Base utilisée : {db_name}")
    print(f"Dossier de données : {data_dir}\n")

    for collection_name, file_name in files_to_import.items():
        file_path = data_dir / file_name

        if not file_path.exists():
            print(f"[ERREUR] Fichier introuvable : {file_path}")
            continue

        try:
            data = load_json_file(file_path)
            import_collection(db, collection_name, data)
        except Exception as e:
            print(f"[ERREUR] Import de {file_name} impossible : {e}")

    print("\nImport terminé.")


if __name__ == "__main__":
    main()