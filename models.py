# Ce fichier définit concrètement nos TABLES SQL en base de données.
# En utilisant l'ORM SQLAlchemy, nous manipulons des Classes Python, 
# la librairie se chargera toute seule de rédiger les requêtes "CREATE TABLE..." associées.

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
import datetime
from database import Base

# -------------------------------------------------------------------
# TABLE : UTILISATEURS (Les Clients)
# -------------------------------------------------------------------
class User(Base):
    __tablename__ = "users" # Nom officiel de la table dans SQLite/Postgres

    # Colonnes
    id = Column(Integer, primary_key=True, index=True) # Clé unique de l'utilisateur
    email = Column(String, unique=True, index=True)    # L'email ne peut apparaitre qu'une fois (unique)
    password_hash = Column(String)                     # Empreinte sécurisée du mot de passe (ne jamais stocker en clair)
    name = Column(String)                              # Nom et prénom
    
    # "relationship" crée un raccourci Python. Il ne crée pas de colonne en base,
    # mais permet de faire par exemple : `mon_utilisateur.requests` pour lister toutes ses demandes d'un coup.
    requests = relationship("ServiceRequest", back_populates="owner")


# -------------------------------------------------------------------
# TABLE : GARAGISTES (Le réseau de prestataires DoctoCars)
# -------------------------------------------------------------------
class Mechanic(Base):
    __tablename__ = "mechanics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String) # Nom commercial du garagiste
    siret = Column(String, unique=True) # Aspect de la certification
    location = Column(String, index=True) # L'index accélère fortement la recherche lors du Matchmaking géographique
    
    # is_validated est crucial : si le SIRET n'est pas bon, il reste False et n'est pas publié
    is_validated = Column(Boolean, default=False) 
    rating = Column(Float, default=5.0) # La note de satisfaction "Travaux.com"

    requests = relationship("ServiceRequest", back_populates="mechanic")


# -------------------------------------------------------------------
# TABLE : REQUÊTES D'INTERVENTION (Le cœur du métier)
# -------------------------------------------------------------------
class ServiceRequest(Base):
    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True) # ex: Entretien, Pneus (indexé car on cherchera souvent par type)
    
    # === NOUVEAUX CHAMPS VOITURE (Phase 5) ===
    license_plate = Column(String, nullable=True) # Ex: AB-123-CD
    car_brand = Column(String, nullable=True)     # Ex: Peugeot
    car_model = Column(String, nullable=True)     # Ex: 208
    
    details = Column(String)              # Explication précise du bruit suspect ou de la panne
    location = Column(String)             # Code postal saisi dans le formulaire
    
    # Statut du devis : 
    # 'pending' = lancé dans le vide
    # 'accepted' = validé par un garagiste
    # 'completed' = la réparation a eu lieu
    status = Column(String, default="pending") 
    created_at = Column(DateTime, default=datetime.datetime.utcnow) # Date technique

    # Relation avec l'utilisateur (Optionnel au cas où le client n'a pas encore fini de s'inscrire, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True) 
    owner = relationship("User", back_populates="requests")           
    
    # Relation avec le garagiste attribué
    mechanic_id = Column(Integer, ForeignKey("mechanics.id"), nullable=True)
    mechanic = relationship("Mechanic", back_populates="requests")
