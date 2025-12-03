# Médiathèque - Application de gestion

Application de gestion de médiathèque développée en Python avec SQLite, FastAPI et Tkinter.

## Architecture

```
mediatheque/
├── database.py        # Classe d'accès aux données SQLite
├── api.py             # API FastAPI avec tous les endpoints
├── app.py             # Interface graphique Tkinter
├── mediatheque.db     # Base de données SQLite (créée automatiquement)
├── requirements.txt   # Dépendances Python
└── README.md          # Ce fichier
```

## Installation

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## Utilisation

### Étape 1 : Démarrer l'API FastAPI

```bash
python api.py
```

L'API sera accessible sur http://127.0.0.1:8000

Documentation Swagger : http://127.0.0.1:8000/docs

### Étape 2 : Lancer l'interface graphique

Dans un autre terminal :
```bash
python app.py
```

### Connexion

**Administrateur par défaut :**
- Login : `adm`
- Mot de passe : `p@ssw0rd`

## Fonctionnalités

### Administrateur
- Gérer les usagers (ajouter, modifier, supprimer)
- Gérer les médias (livres, CD, vinyles)
- Enregistrer les emprunts et les retours
- Consulter la liste des médias en retard

### Usager
- Consulter le catalogue des médias disponibles
- Consulter son historique d'emprunts

## Règles métier

- **Durée d'emprunt Livre** : 3 semaines
- **Durée d'emprunt CD/Vinyle** : 1 semaine
- Un admin a une `date_inscription = NULL`
- Un nouvel usager doit changer son mot de passe à la première connexion

## API Endpoints

### Utilisateurs
- `GET /utilisateurs` - Liste tous les utilisateurs
- `GET /utilisateurs/usagers` - Liste les usagers (non admin)
- `GET /utilisateurs/{id}` - Récupère un utilisateur
- `POST /utilisateurs` - Crée un utilisateur
- `PUT /utilisateurs/{id}` - Modifie un utilisateur
- `DELETE /utilisateurs/{id}` - Supprime un utilisateur

### Authentification
- `POST /auth/login` - Connexion
- `PUT /auth/change-password/{id}` - Change le mot de passe

### Médias
- `GET /medias` - Liste tous les médias
- `GET /medias/disponibles` - Liste les médias disponibles
- `GET /medias/type/{type}` - Liste par type
- `GET /medias/{id}` - Récupère un média
- `POST /medias` - Crée un média
- `PUT /medias/{id}` - Modifie un média
- `DELETE /medias/{id}` - Supprime un média

### Emprunts
- `GET /emprunts` - Liste tous les emprunts
- `GET /emprunts/details` - Avec détails (jointures)
- `GET /emprunts/en-cours` - Emprunts non retournés
- `GET /emprunts/en-retard` - Emprunts en retard
- `GET /emprunts/utilisateur/{id}` - Historique d'un usager
- `POST /emprunts` - Crée un emprunt
- `PUT /emprunts/{id}/retour` - Enregistre un retour
- `DELETE /emprunts/{id}` - Supprime un emprunt

## Auteur

Projet TP - Programmation événementielle
