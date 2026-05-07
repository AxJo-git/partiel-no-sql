# Etapes de la mise en place du projet
- créer la structure du projet (dossier et fichiers) 
- compléter docker-compose.yml puis build
- Setup python : créer un venv et installer toutes les dépendances
- fichier .env rempli pour connecter à MongoDB (modifier les ports chez vous s'ils ne sont pas les meme que les miens)
- script d'import des fichiers dans /data vers mongoDB (scripts/import_mongodb.py)

# Commandes à utiliser
- docker-compose up -d (créer le docker mongo et Neo4j)
- python -m venv venv (Créer le vevv)
- .\venv\Scripts\Activate (Activer le venv)
- pip install pymongo neo4j pandas matplotlib python-dotenv (Installer les libs essentielles)
- pip freeze > requirements.txt (Générer le requirements.txt)
- python scripts\import_mongodb.py (lancer le script d'import) 

# Accès MongoDB et Neo4J
- Neo4j :
  http://localhost:7474
  login : neo4j
  password : onzezero4
- MongoDB :
  localhost:27017
  database : mamion_miam