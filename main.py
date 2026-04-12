from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import models
import schemas
from database import engine, get_db

# -------------------------------------------------------------------
# INITIALISATION DE LA BASE DE DONNÉES
# -------------------------------------------------------------------
# La commande ci-dessous demande à SQLAlchemy d'inspecter les classes 
# définies dans `models.py` et de créer automatiquement les tables
# SQLite associées (users, mechanics, service_requests) si elles
# n'existent pas encore dans le fichier doctocars.db.
models.Base.metadata.create_all(bind=engine)

# -------------------------------------------------------------------
# CRÉATION DE L'APPLICATION FASTAPI (v2.0)
# -------------------------------------------------------------------
app = FastAPI(
    title="DoctoCars/SOSMeca API",
    description="Interface de communication publique (API Backend Cloud) pour l'application.",
    version="2.0.0-Cloud"
)

# -------------------------------------------------------------------
# SÉCURITÉ CORS (Cross-Origin Resource Sharing)
# -------------------------------------------------------------------
# Par défaut, les navigateurs bloquent les requêtes web faites par un 
# site (ex: localhost:3000) vers un serveur sur un port différent (localhost:8000).
# Configuration de CORS globale pour éviter tout blocage réseau local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Accepte n'importe quelle adresse (localhost, 127.0.0.1, etc)
    allow_credentials=False, # Désactivé car incompatible avec l'étoile '*' pour la sécurité
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------------------------
# ROUTES / POINTS D'ENTRÉE DE L'API
# -------------------------------------------------------------------

@app.get("/")
def read_root():
    """
    Route de test à la racine de l'API. Permet de vérifier rapidement
    que le serveur fonctionne en allant sur localhost:8000.
    """
    return {"message": "Bienvenue sur l'API de DoctoCars ! Le serveur est actif."}

@app.post("/api/requests", response_model=schemas.ServiceRequestResponse)
def create_service_request(request: schemas.ServiceRequestCreate, db: Session = Depends(get_db)):
    """
    Route principale du tunnel de conversion (Wizard).
    Elle intercepte les données JSON envoyées par le framework React (Frontend),
    les valide grâce à Pydantic (ServiceRequestCreate), et les insère dans la BDD.
    
    Arguments:
        request: Les données envoyées par l'utilisateur (validées par Pydantic).
        db: La session de connexion sécurisée à la base de données (injection `get_db`).
    """
    # 1. On "traduit" l'objet Pydantic (request) en une ligne de base de données réelle.
    db_request = models.ServiceRequest(
        category=request.category,
        details=request.details,
        location=request.location,
        license_plate=request.license_plate,
        car_brand=request.car_brand,
        car_model=request.car_model
    )
    
    # 2. On prépare l'insertion
    db.add(db_request)
    
    # 3. On valide et exécute formellement la transaction SQL
    db.commit()
    
    # 4. On rafraîchit l'objet pour récupérer l'ID qui vient d'être auto-généré
    db.refresh(db_request)
    
    # 5. On renvoie l'objet nouvellement créé pour informer le Frontend du succès
    return db_request

@app.get("/api/cars/lookup")
def lookup_license_plate(plate: str):
    """
    Simulation d'une API B2B de lecture du fichier français SIV.
    (Le système officiel SIV étant fermé au public et payant).
    """
    plate_clean = plate.replace("-", "").replace(" ", "").upper()
    
    mock_db = {
        "AB123CD": {"brand": "Peugeot", "model": "208 (2019)"},
        "XY987ZT": {"brand": "Renault", "model": "Clio IV"},
        "AA000AA": {"brand": "Volkswagen", "model": "Golf 7"}
    }
    
    if plate_clean in mock_db:
        return mock_db[plate_clean]
    
    raise HTTPException(status_code=404, detail="Plaque introuvable dans la simulation SIV")

@app.get("/api/mechanics")
def search_mechanics(location: str = "", db: Session = Depends(get_db)):
    """
    Route de "Matchmaking". Elle permet de rechercher les garagistes
    enregistrés autour d'un certain lieu (Code postal ou ville).
    
    Argument:
        location: Le texte contenant la ville (passé dans l'URL: ?location=lyon).
    """
    # Exécute une requête SQL: SELECT * FROM mechanics WHERE location LIKE '%<location>%'
    mechanics = db.query(models.Mechanic).filter(models.Mechanic.location.contains(location)).all()
    
    # Si la vraie base de données ne contient aucun garagiste (situation actuelle de maquette vide)
    # on simule dynamiquement des réponses réalistes pour ne pas bloquer l'application.
    if not mechanics:
        return [
            {"id": 1, "name": "Garage Dupont Performance", "rating": 4.8, "location": location, "verified": True},
            {"id": 2, "name": "Doc Auto Express - Mobile", "rating": 4.5, "location": location, "verified": True}
        ]
        
    return mechanics

# -------------------------------------------------------------------
# ROUTES / TABLEAUX DE BORD (PHASE 4)
# -------------------------------------------------------------------

@app.get("/api/requests", response_model=list[schemas.ServiceRequestResponse])
def get_service_requests(status: str = None, db: Session = Depends(get_db)):
    """
    Route Dashboard : Permet d'afficher la liste des demandes.
    Si le paramètre "status=pending" est passé, on filtre pour ne 
    montrer que ce qui n'a pas encore été accepté par un garagiste.
    """
    if status:
        return db.query(models.ServiceRequest).filter(models.ServiceRequest.status == status).all()
    return db.query(models.ServiceRequest).all()

@app.post("/api/requests/{request_id}/accept")
def accept_request(request_id: int, mechanic_id: int, db: Session = Depends(get_db)):
    """
    Route Action : Un garagiste (mechanic_id) clique sur "Accepter" 
    la demande (request_id). Le statut bascule de pending à accepted.
    """
    db_request = db.query(models.ServiceRequest).filter(models.ServiceRequest.id == request_id).first()
    if not db_request:
        raise HTTPException(status_code=404, detail="Requête introuvable")
    
    if db_request.status != "pending":
        raise HTTPException(status_code=400, detail="Cette requête a déjà été traitée")

    db_request.status = "accepted"
    db_request.mechanic_id = mechanic_id
    db.commit()
    db.refresh(db_request)
    return {"message": "Intervention acceptée avec succès", "request": db_request}

