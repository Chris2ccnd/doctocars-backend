# Ce fichier gère la connexion pure entre Python et la base de données.
# Nous utilisons SQLAlchemy, la librairie ORM (Object Relational Mapping) la plus robuste de l'écosystème Python.

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# -------------------------------------------------------------------
# CONFIGURATION DE LA BASE DE DONNÉES
# -------------------------------------------------------------------
# On utilise SQLite par défaut. C'est idéal pour le développement (v1) 
# car la base de données résidera dans un simple fichier "doctocars.db".
# Lorsque le serveur sera prêt, on pourra facilement passer sur un SGBD lourd.
# Pour basculer sur PostgreSQL en production, on remplacera par exemple la variable ainsi :
# SQLALCHEMY_DATABASE_URL = "postgresql://mon_user:mon_motdepasse@serveur/doctocars"
SQLALCHEMY_DATABASE_URL = "sqlite:///./doctocars.db"

# L'Engine est le "moteur" central qui discute avec la base de données.
# "check_same_thread": False est une syntaxe requise uniquement par SQLite
# afin qu'il autorise FastAPI (qui gère l'asynchrone) à lire le fichier sur différents threads.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# SessionLocal est une « usine » pour concevoir des sessions de base de données.
# autocommit=False : On préfère committer (valider) manuellement les transactions en cours 
# afin de s'assurer d'éviter les erreurs ou les données fragmentées.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base est une classe matrice. Tous nos futurs modèles (tables) SQL vont 
# en hériter. Cela dit à SQLAlchemy : "Regarde toutes les classes filles de type Base,
# ce sont mes tables".
Base = declarative_base()

# -------------------------------------------------------------------
# INJECTION DE DÉPENDANCE (Dependency Injection)
# -------------------------------------------------------------------
def get_db():
    """
    Cette fonction est vitale pour la sécurité : elle fournit une 'session'
    SQL indépendante pour CHAQUE requête web qui frappe le serveur, puis
    elle s'assure (grâce au 'finally') que la connexion est fermée proprement
    une fois la réponse envoyée.
    """
    db = SessionLocal()
    try:
        # yield est un mot magique en Python, la route FastAPI "reçoit" db, fait son traitement...
        yield db
    finally:
        # ... et qu'il y ait erreur ou succès, la porte se referme proprement !
        db.close()
