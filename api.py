"""
API FastAPI pour la gestion de la médiathèque
Conforme au schéma TP: IDENTIFIANT, NOM, PRENOM, TYPE, TITRE, AUTEUR, DATE_EMPRUNT
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
import uvicorn

from database import DatabaseManager

# Création de l'application FastAPI
app = FastAPI(
    title="API Médiathèque",
    description="API pour la gestion d'une médiathèque - Emprunts de livres, CD et vinyles",
    version="1.0.0"
)

# Configuration CORS pour permettre les appels depuis Tkinter
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instance de la base de données
db = DatabaseManager("mediatheque.db")
db.connect()
db.create_tables()
db.init_admin()


# ==================== PAGE D'ACCUEIL ====================

@app.get("/", tags=["Accueil"])
def accueil():
    """Page d'accueil de l'API Médiathèque"""
    return {
        "message": "Bienvenue sur l'API Médiathèque",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "utilisateurs": "/utilisateurs",
            "medias": "/medias",
            "emprunts": "/emprunts",
            "authentification": "/auth/login"
        },
        "admin": {
            "login": "adm",
            "password": "p@ssw0rd"
        }
    }


# ==================== MODÈLES PYDANTIC ====================

class UtilisateurCreate(BaseModel):
    """Modèle pour créer un utilisateur"""
    login: str
    password: str
    nom: str
    prenom: str
    date_inscription: Optional[str] = None  # Format dd/mm/YYYY


class UtilisateurUpdate(BaseModel):
    """Modèle pour mettre à jour un utilisateur"""
    login: Optional[str] = None
    password: Optional[str] = None
    nom: Optional[str] = None
    prenom: Optional[str] = None


class UtilisateurLogin(BaseModel):
    """Modèle pour l'authentification"""
    login: str
    password: str


class MediaCreate(BaseModel):
    """Modèle pour créer/modifier un média - conforme au schéma TP"""
    identifiant: Optional[int] = None
    type: str  # Livre, CD, Vinyle
    titre: str
    auteur: Optional[str] = None
    date_emprunt: Optional[str] = None


class MediaUpdate(BaseModel):
    """Modèle pour mettre à jour un média"""
    type: Optional[str] = None
    titre: Optional[str] = None
    auteur: Optional[str] = None
    date_emprunt: Optional[str] = None


class EmpruntCreate(BaseModel):
    """Modèle pour créer un emprunt"""
    id_utilisateur: int
    id_media: int


# ==================== ENDPOINTS UTILISATEURS ====================

@app.get("/utilisateurs", tags=["Utilisateurs"])
def get_all_utilisateurs():
    """Récupère tous les utilisateurs"""
    try:
        return db.get_all_utilisateurs()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/utilisateurs/usagers", tags=["Utilisateurs"])
def get_all_usagers():
    """Récupère tous les usagers (non admin)"""
    try:
        return db.get_all_usagers()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/utilisateurs/{id}", tags=["Utilisateurs"])
def get_utilisateur(id: int):
    """Récupère un utilisateur par son ID"""
    try:
        user = db.get_utilisateur(id)
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/utilisateurs", tags=["Utilisateurs"])
def create_utilisateur(utilisateur: UtilisateurCreate):
    """Crée un nouvel utilisateur"""
    try:
        id = db.add_utilisateur(
            login=utilisateur.login,
            password=utilisateur.password,
            nom=utilisateur.nom,
            prenom=utilisateur.prenom,
            date_inscription=utilisateur.date_inscription
        )
        return {"IDENTIFIANT": id, "message": "Utilisateur créé avec succès"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/utilisateurs/{id}", tags=["Utilisateurs"])
def update_utilisateur(id: int, utilisateur: UtilisateurUpdate):
    """Met à jour un utilisateur"""
    try:
        # Filtrer les champs non None
        update_data = {k: v for k, v in utilisateur.dict().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="Aucune donnée à mettre à jour")
        
        success = db.update_utilisateur(id, **update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        return {"message": "Utilisateur mis à jour avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/utilisateurs/{id}", tags=["Utilisateurs"])
def delete_utilisateur(id: int):
    """Supprime un utilisateur"""
    try:
        success = db.delete_utilisateur(id)
        if not success:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        return {"message": "Utilisateur supprimé avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/auth/login", tags=["Authentification"])
def login(credentials: UtilisateurLogin):
    """Authentifie un utilisateur"""
    try:
        user = db.authenticate(credentials.login, credentials.password)
        if not user:
            raise HTTPException(status_code=401, detail="Login ou mot de passe incorrect")
        
        # Ajouter l'info si c'est un admin
        user['is_admin'] = db.is_admin(user)
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/auth/change-password/{id}", tags=["Authentification"])
def change_password(id: int, new_password: str = Query(...)):
    """Change le mot de passe d'un utilisateur"""
    try:
        success = db.update_utilisateur(id, password=new_password)
        if not success:
            raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
        return {"message": "Mot de passe changé avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ENDPOINTS MEDIAS ====================

@app.get("/medias", tags=["Médias"])
def get_all_medias():
    """Récupère tous les médias"""
    try:
        return db.get_all_medias()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/medias/disponibles", tags=["Médias"])
def get_medias_disponibles():
    """Récupère tous les médias disponibles"""
    try:
        return db.get_medias_disponibles()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/medias/type/{type}", tags=["Médias"])
def get_medias_by_type(type: str):
    """Récupère les médias par type (Livre, CD, Vinyle)"""
    try:
        if type not in ['Livre', 'CD', 'Vinyle']:
            raise HTTPException(status_code=400, detail="Type invalide. Doit être: Livre, CD ou Vinyle")
        return db.get_medias_by_type(type)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/medias/{id}", tags=["Médias"])
def get_media(id: int):
    """Récupère un média par son ID"""
    try:
        media = db.get_media(id)
        if not media:
            raise HTTPException(status_code=404, detail="Média non trouvé")
        return media
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/medias", tags=["Médias"])
def create_media(media: MediaCreate):
    """Crée un nouveau média"""
    try:
        id = db.add_media(
            titre=media.titre,
            type=media.type,
            auteur=media.auteur
        )
        return {"IDENTIFIANT": id, "message": "Média créé avec succès"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/medias/{id}", tags=["Médias"])
def update_media(id: int, media: MediaUpdate):
    """Met à jour un média"""
    try:
        update_data = {k: v for k, v in media.dict().items() if v is not None}
        if not update_data:
            raise HTTPException(status_code=400, detail="Aucune donnée à mettre à jour")
        
        success = db.update_media(id, **update_data)
        if not success:
            raise HTTPException(status_code=404, detail="Média non trouvé")
        return {"message": "Média mis à jour avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/medias/{id}", tags=["Médias"])
def delete_media(id: int):
    """Supprime un média"""
    try:
        success = db.delete_media(id)
        if not success:
            raise HTTPException(status_code=404, detail="Média non trouvé")
        return {"message": "Média supprimé avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ENDPOINTS EMPRUNTS ====================

@app.get("/emprunts", tags=["Emprunts"])
def get_all_emprunts():
    """Récupère tous les emprunts"""
    try:
        return db.get_all_emprunts()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/details", tags=["Emprunts"])
def get_emprunts_details():
    """Récupère tous les emprunts avec détails (média + utilisateur)"""
    try:
        return db.get_emprunts_details()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/en-cours", tags=["Emprunts"])
def get_emprunts_en_cours():
    """Récupère tous les emprunts en cours (non retournés)"""
    try:
        return db.get_emprunts_en_cours()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/en-cours/details", tags=["Emprunts"])
def get_emprunts_en_cours_details():
    """Récupère les emprunts en cours avec détails"""
    try:
        return db.get_emprunts_en_cours_details()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/en-retard", tags=["Emprunts"])
def get_emprunts_en_retard():
    """Récupère les emprunts dont la date de retour est dépassée"""
    try:
        return db.get_emprunts_en_retard()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/utilisateur/{id_utilisateur}", tags=["Emprunts"])
def get_emprunts_utilisateur(id_utilisateur: int):
    """Récupère l'historique des emprunts d'un utilisateur"""
    try:
        return db.get_emprunts_utilisateur(id_utilisateur)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/emprunts/{id}", tags=["Emprunts"])
def get_emprunt(id: int):
    """Récupère un emprunt par son ID"""
    try:
        emprunt = db.get_emprunt(id)
        if not emprunt:
            raise HTTPException(status_code=404, detail="Emprunt non trouvé")
        return emprunt
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/emprunts", tags=["Emprunts"])
def create_emprunt(emprunt: EmpruntCreate):
    """Crée un nouvel emprunt"""
    try:
        # Vérifier si l'utilisateur est banni
        if db.is_utilisateur_banni(emprunt.id_utilisateur):
            raise HTTPException(status_code=403, detail="Utilisateur banni - Impossible d'emprunter")
        
        id = db.add_emprunt(
            id_utilisateur=emprunt.id_utilisateur,
            id_media=emprunt.id_media
        )
        return {"ID": id, "message": "Emprunt enregistré avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/emprunts/{id}/retour", tags=["Emprunts"])
def retourner_emprunt(id: int, etat_retour: str = Query("Bon", description="État de l'article: Bon, Abîmé, Très abîmé")):
    """Enregistre le retour d'un emprunt avec l'état de l'article"""
    try:
        if etat_retour not in ('Bon', 'Abîmé', 'Très abîmé'):
            raise HTTPException(status_code=400, detail="État invalide. Doit être: Bon, Abîmé ou Très abîmé")
        
        result = db.retourner_emprunt(id, etat_retour)
        if not result["success"]:
            raise HTTPException(status_code=404, detail=result["message"])
        
        response = {"message": "Retour enregistré avec succès", "etat_retour": etat_retour}
        
        if result.get("banni"):
            response["alerte"] = "⚠️ UTILISATEUR BANNI - 3 retours en mauvais état atteints!"
        elif result.get("nb_mauvais_retours", 0) > 0:
            response["avertissement"] = f"Attention: {result['nb_mauvais_retours']}/3 retours en mauvais état"
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/emprunts/{id}", tags=["Emprunts"])
def delete_emprunt(id: int):
    """Supprime un emprunt"""
    try:
        success = db.delete_emprunt(id)
        if not success:
            raise HTTPException(status_code=404, detail="Emprunt non trouvé")
        return {"message": "Emprunt supprimé avec succès"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== DÉMARRAGE DU SERVEUR ====================

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
