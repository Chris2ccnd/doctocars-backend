# Ce fichier est le pare-feu du serveur. 
# FastAPI va l'utiliser pour valider OBLIGATOIREMENT le type de données qui transite.
# Si une virgule, ou un type est manquant, le serveur renverra directement une erreur "422 Unprocessable Entity"
# en expliquant quel champ était manquant.

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# -------------------------------------------------------------------
# SCHÉMAS DE CRÉATION (Données entrantes / INPUT)
# -------------------------------------------------------------------

# Ce schéma "ServiceRequestCreate" représente très exactement les données
# que le REACT Frontend (le paramètre `formData` de Wizard.tsx) va envoyer en JSON.
class ServiceRequestCreate(BaseModel):
    category: str        # Le type (ex: "Pneus", "Révision") DOIT être une chaine de caractères
    details: str         # L'explication DOIT être une chaine de caractères
    location: str        # Le code postal ou ville visée
    license_plate: Optional[str] = None
    car_brand: Optional[str] = None
    car_model: Optional[str] = None

# Ce schéma est utilisé pour formatter poliment ce que l'API renvoie au Frontend React.
class ServiceRequestResponse(BaseModel):
    id: int              # Une fois en base, on connait son ID, on peut le renvoyer.
    category: str
    details: str
    location: str
    license_plate: Optional[str] = None
    car_brand: Optional[str] = None
    car_model: Optional[str] = None
    status: str
    created_at: datetime # Et sa vraie date de publication calculée par le système.

    class Config:
        # Option indispensable de Pydantic pour lui permettre de directement
        # "lire" les objets issus de la base de données (l'ORM SQLAlchemy).
        from_attributes = True
