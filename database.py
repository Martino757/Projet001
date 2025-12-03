"""
Classe de gestion de la base de données SQLite pour la médiathèque
Noms de colonnes conformes au TP
"""

import sqlite3
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any


class DatabaseManager:
    """Classe pour gérer toutes les opérations sur la base de données SQLite"""
    
    def __init__(self, db_path: str = "mediatheque.db"):
        self.db_path = db_path
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """Établit la connexion à la base de données"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
        except sqlite3.Error as e:
            raise Exception(f"Erreur de connexion à la base de données: {e}")
    
    def disconnect(self):
        """Ferme la connexion à la base de données"""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.cursor = None
    
    def _execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Exécute une requête SQL"""
        try:
            if not self.connection:
                self.connect()
            result = self.cursor.execute(query, params)
            self.connection.commit()
            return result
        except sqlite3.Error as e:
            raise Exception(f"Erreur d'exécution SQL: {e}")
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Convertit une Row SQLite en dictionnaire"""
        if row is None:
            return None
        return dict(row)
    
    # ==================== CRÉATION DES TABLES ====================
    
    def create_tables(self):
        """Crée toutes les tables nécessaires (conformes au TP)"""
        # Table UTILISATEUR avec compteur mauvais retours et statut banni
        self._execute("""
            CREATE TABLE IF NOT EXISTS UTILISATEUR (
                IDENTIFIANT INTEGER PRIMARY KEY AUTOINCREMENT,
                NOM TEXT NOT NULL,
                PRENOM TEXT NOT NULL,
                LOGIN TEXT UNIQUE NOT NULL,
                PASSWORD TEXT NOT NULL,
                DATE_INSCRIPTION DATE,
                NB_MAUVAIS_RETOURS INTEGER DEFAULT 0,
                BANNI INTEGER DEFAULT 0
            )
        """)
        
        # Table MEDIA
        self._execute("""
            CREATE TABLE IF NOT EXISTS MEDIA (
                IDENTIFIANT INTEGER PRIMARY KEY AUTOINCREMENT,
                TYPE TEXT NOT NULL CHECK(TYPE IN ('Livre', 'CD', 'Vinyle')),
                TITRE TEXT NOT NULL,
                AUTEUR TEXT,
                DATE_EMPRUNT DATE
            )
        """)
        
        # Table HISTO_EMPRUNTS avec état de retour
        self._execute("""
            CREATE TABLE IF NOT EXISTS HISTO_EMPRUNTS (
                ID_MEDIA INTEGER NOT NULL,
                ID_UTILISATEUR INTEGER NOT NULL,
                DATE_EMPRUNT DATE NOT NULL,
                DATE_RETOUR_THEO DATE NOT NULL,
                DATE_RETOUR_REELLE DATE,
                ETAT_RETOUR TEXT CHECK(ETAT_RETOUR IN ('Bon', 'Abîmé', 'Très abîmé', NULL)),
                PRIMARY KEY (ID_MEDIA, ID_UTILISATEUR, DATE_EMPRUNT),
                FOREIGN KEY (ID_UTILISATEUR) REFERENCES UTILISATEUR(IDENTIFIANT),
                FOREIGN KEY (ID_MEDIA) REFERENCES MEDIA(IDENTIFIANT)
            )
        """)
        
        print("Tables créées avec succès!")
    
    def init_admin(self):
        """Initialise l'administrateur par défaut si inexistant"""
        admin = self.get_utilisateur_by_login("adm")
        if not admin:
            self.add_utilisateur(
                login="adm",
                password="p@ssw0rd",
                nom="Admin",
                prenom="Admin",
                date_inscription=None  # None = admin
            )
            print("Administrateur créé avec succès!")
    
    # ==================== UTILISATEUR - CRUD ====================
    
    def add_utilisateur(self, login: str, password: str, nom: str, prenom: str, 
                        date_inscription: Optional[str] = None) -> int:
        """Ajoute un nouvel utilisateur"""
        try:
            self._execute(
                """INSERT INTO UTILISATEUR (NOM, PRENOM, LOGIN, PASSWORD, DATE_INSCRIPTION)
                   VALUES (?, ?, ?, ?, ?)""",
                (nom, prenom, login, password, date_inscription)
            )
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            raise Exception(f"Le login '{login}' existe déjà")
    
    def get_utilisateur(self, id: int) -> Optional[Dict]:
        """Récupère un utilisateur par son ID"""
        result = self._execute("SELECT * FROM UTILISATEUR WHERE IDENTIFIANT = ?", (id,))
        row = result.fetchone()
        return self._row_to_dict(row)
    
    def get_utilisateur_by_login(self, login: str) -> Optional[Dict]:
        """Récupère un utilisateur par son login"""
        result = self._execute("SELECT * FROM UTILISATEUR WHERE LOGIN = ?", (login,))
        row = result.fetchone()
        return self._row_to_dict(row)
    
    def get_all_utilisateurs(self) -> List[Dict]:
        """Récupère tous les utilisateurs"""
        result = self._execute("SELECT * FROM UTILISATEUR")
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_all_usagers(self) -> List[Dict]:
        """Récupère tous les usagers (non admin)"""
        result = self._execute("SELECT * FROM UTILISATEUR WHERE DATE_INSCRIPTION IS NOT NULL")
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def update_utilisateur(self, id: int, **kwargs) -> bool:
        """Met à jour un utilisateur"""
        if not kwargs:
            return False
        
        # Mapper les noms de champs
        field_map = {
            'login': 'LOGIN', 'password': 'PASSWORD', 
            'nom': 'NOM', 'prenom': 'PRENOM',
            'date_inscription': 'DATE_INSCRIPTION'
        }
        
        set_parts = []
        values = []
        for k, v in kwargs.items():
            col = field_map.get(k, k.upper())
            set_parts.append(f"{col} = ?")
            values.append(v)
        
        values.append(id)
        self._execute(f"UPDATE UTILISATEUR SET {', '.join(set_parts)} WHERE IDENTIFIANT = ?", tuple(values))
        return self.cursor.rowcount > 0
    
    def delete_utilisateur(self, id: int) -> bool:
        """Supprime un utilisateur par son ID"""
        self._execute("DELETE FROM UTILISATEUR WHERE IDENTIFIANT = ?", (id,))
        return self.cursor.rowcount > 0
    
    def authenticate(self, login: str, password: str) -> Optional[Dict]:
        """Authentifie un utilisateur"""
        result = self._execute(
            "SELECT * FROM UTILISATEUR WHERE LOGIN = ? AND PASSWORD = ?",
            (login, password)
        )
        row = result.fetchone()
        return self._row_to_dict(row)
    
    def is_admin(self, user: Dict) -> bool:
        """Vérifie si l'utilisateur est un admin (DATE_INSCRIPTION = NULL)"""
        return user.get('DATE_INSCRIPTION') is None
    
    # ==================== MEDIA - CRUD ====================
    
    def add_media(self, titre: str, type: str, auteur: str = None) -> int:
        """Ajoute un nouveau média"""
        if type not in ['Livre', 'CD', 'Vinyle']:
            raise Exception("Type de média invalide. Doit être: Livre, CD ou Vinyle")
        
        self._execute(
            """INSERT INTO MEDIA (TYPE, TITRE, AUTEUR, DATE_EMPRUNT)
               VALUES (?, ?, ?, NULL)""",
            (type, titre, auteur)
        )
        return self.cursor.lastrowid
    
    def get_media(self, id: int) -> Optional[Dict]:
        """Récupère un média par son ID"""
        result = self._execute("SELECT * FROM MEDIA WHERE IDENTIFIANT = ?", (id,))
        row = result.fetchone()
        return self._row_to_dict(row)
    
    def get_all_medias(self) -> List[Dict]:
        """Récupère tous les médias"""
        result = self._execute("SELECT * FROM MEDIA")
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_medias_disponibles(self) -> List[Dict]:
        """Récupère tous les médias disponibles (DATE_EMPRUNT = NULL)"""
        result = self._execute("SELECT * FROM MEDIA WHERE DATE_EMPRUNT IS NULL")
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_medias_by_type(self, type: str) -> List[Dict]:
        """Récupère les médias par type"""
        result = self._execute("SELECT * FROM MEDIA WHERE TYPE = ?", (type,))
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def update_media(self, id: int, **kwargs) -> bool:
        """Met à jour un média"""
        if not kwargs:
            return False
        
        field_map = {
            'titre': 'TITRE', 'auteur': 'AUTEUR', 
            'type': 'TYPE', 'date_emprunt': 'DATE_EMPRUNT'
        }
        
        set_parts = []
        values = []
        for k, v in kwargs.items():
            col = field_map.get(k, k.upper())
            set_parts.append(f"{col} = ?")
            values.append(v)
        
        values.append(id)
        self._execute(f"UPDATE MEDIA SET {', '.join(set_parts)} WHERE IDENTIFIANT = ?", tuple(values))
        return self.cursor.rowcount > 0
    
    def delete_media(self, id: int) -> bool:
        """Supprime un média par son ID"""
        self._execute("DELETE FROM MEDIA WHERE IDENTIFIANT = ?", (id,))
        return self.cursor.rowcount > 0
    
    # ==================== EMPRUNTS - CRUD ====================
    
    def _calculer_date_retour(self, type_media: str) -> str:
        """Calcule la date de retour prévue selon le type de média"""
        if type_media == 'Livre':
            delta = timedelta(weeks=3)
        else:  # CD ou Vinyle
            delta = timedelta(weeks=1)
        return (datetime.now() + delta).strftime('%d/%m/%Y')
    
    def add_emprunt(self, id_utilisateur: int, id_media: int) -> bool:
        """Enregistre un nouvel emprunt"""
        # Vérifier que le média existe et est disponible
        media = self.get_media(id_media)
        if not media:
            raise Exception("Média introuvable")
        if media['DATE_EMPRUNT'] is not None:
            raise Exception("Ce média n'est pas disponible")
        
        # Vérifier que l'utilisateur existe
        user = self.get_utilisateur(id_utilisateur)
        if not user:
            raise Exception("Utilisateur introuvable")
        
        date_emprunt = datetime.now().strftime('%d/%m/%Y')
        date_retour_theo = self._calculer_date_retour(media['TYPE'])
        
        # Créer l'emprunt
        self._execute(
            """INSERT INTO HISTO_EMPRUNTS (ID_MEDIA, ID_UTILISATEUR, DATE_EMPRUNT, DATE_RETOUR_THEO, DATE_RETOUR_REELLE)
               VALUES (?, ?, ?, ?, NULL)""",
            (id_media, id_utilisateur, date_emprunt, date_retour_theo)
        )
        
        # Mettre à jour DATE_EMPRUNT dans MEDIA
        self._execute("UPDATE MEDIA SET DATE_EMPRUNT = ? WHERE IDENTIFIANT = ?", (date_emprunt, id_media))
        
        return True
    
    def retourner_emprunt(self, id_media: int, etat_retour: str = "Bon") -> dict:
        """
        Enregistre le retour d'un emprunt avec l'état de l'article
        etat_retour: 'Bon', 'Abîmé', 'Très abîmé'
        Retourne un dict avec le résultat et si l'utilisateur est banni
        """
        date_retour = datetime.now().strftime('%d/%m/%Y')
        
        # Trouver l'emprunt en cours pour ce média
        result = self._execute(
            """SELECT * FROM HISTO_EMPRUNTS 
               WHERE ID_MEDIA = ? AND DATE_RETOUR_REELLE IS NULL""",
            (id_media,)
        )
        emprunt = result.fetchone()
        if not emprunt:
            return {"success": False, "message": "Emprunt non trouvé"}
        
        id_utilisateur = emprunt[1]  # ID_UTILISATEUR
        
        # Mettre à jour l'emprunt avec l'état de retour
        self._execute(
            """UPDATE HISTO_EMPRUNTS SET DATE_RETOUR_REELLE = ?, ETAT_RETOUR = ?
               WHERE ID_MEDIA = ? AND DATE_RETOUR_REELLE IS NULL""",
            (date_retour, etat_retour, id_media)
        )
        
        # Remettre le média disponible
        self._execute("UPDATE MEDIA SET DATE_EMPRUNT = NULL WHERE IDENTIFIANT = ?", (id_media,))
        
        # Si mauvais état, incrémenter le compteur et vérifier bannissement
        banni = False
        nb_mauvais = 0
        if etat_retour in ('Abîmé', 'Très abîmé'):
            self._execute(
                """UPDATE UTILISATEUR SET NB_MAUVAIS_RETOURS = NB_MAUVAIS_RETOURS + 1 
                   WHERE IDENTIFIANT = ?""",
                (id_utilisateur,)
            )
            
            # Vérifier si 3 mauvais retours atteints
            result = self._execute(
                "SELECT NB_MAUVAIS_RETOURS FROM UTILISATEUR WHERE IDENTIFIANT = ?",
                (id_utilisateur,)
            )
            row = result.fetchone()
            nb_mauvais = row[0] if row else 0
            
            if nb_mauvais >= 3:
                self._execute(
                    "UPDATE UTILISATEUR SET BANNI = 1 WHERE IDENTIFIANT = ?",
                    (id_utilisateur,)
                )
                banni = True
        
        return {
            "success": True, 
            "message": "Retour enregistré",
            "etat_retour": etat_retour,
            "nb_mauvais_retours": nb_mauvais,
            "banni": banni
        }
    
    def is_utilisateur_banni(self, id_utilisateur: int) -> bool:
        """Vérifie si un utilisateur est banni"""
        result = self._execute(
            "SELECT BANNI FROM UTILISATEUR WHERE IDENTIFIANT = ?",
            (id_utilisateur,)
        )
        row = result.fetchone()
        return row[0] == 1 if row else False
    
    def get_emprunt(self, id_media: int, id_utilisateur: int, date_emprunt: str) -> Optional[Dict]:
        """Récupère un emprunt spécifique"""
        result = self._execute(
            """SELECT * FROM HISTO_EMPRUNTS 
               WHERE ID_MEDIA = ? AND ID_UTILISATEUR = ? AND DATE_EMPRUNT = ?""",
            (id_media, id_utilisateur, date_emprunt)
        )
        row = result.fetchone()
        return self._row_to_dict(row)
    
    def get_all_emprunts(self) -> List[Dict]:
        """Récupère tous les emprunts"""
        result = self._execute("SELECT * FROM HISTO_EMPRUNTS")
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_emprunts_en_cours(self) -> List[Dict]:
        """Récupère tous les emprunts en cours (non retournés)"""
        result = self._execute(
            "SELECT * FROM HISTO_EMPRUNTS WHERE DATE_RETOUR_REELLE IS NULL"
        )
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_emprunts_utilisateur(self, id_utilisateur: int) -> List[Dict]:
        """Récupère l'historique des emprunts d'un utilisateur"""
        result = self._execute(
            """SELECT e.*, m.TITRE, m.AUTEUR, m.TYPE 
               FROM HISTO_EMPRUNTS e
               JOIN MEDIA m ON e.ID_MEDIA = m.IDENTIFIANT
               WHERE e.ID_UTILISATEUR = ?
               ORDER BY e.DATE_EMPRUNT DESC""",
            (id_utilisateur,)
        )
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_emprunts_en_retard(self) -> List[Dict]:
        """Récupère tous les emprunts dont la date de retour est dépassée"""
        today = datetime.now().strftime('%d/%m/%Y')
        result = self._execute(
            """SELECT e.*, m.TITRE, m.AUTEUR, m.TYPE, u.NOM, u.PRENOM, u.LOGIN
               FROM HISTO_EMPRUNTS e
               JOIN MEDIA m ON e.ID_MEDIA = m.IDENTIFIANT
               JOIN UTILISATEUR u ON e.ID_UTILISATEUR = u.IDENTIFIANT
               WHERE e.DATE_RETOUR_REELLE IS NULL
               AND e.DATE_RETOUR_THEO < ?
               ORDER BY e.DATE_RETOUR_THEO ASC""",
            (today,)
        )
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_emprunts_details(self) -> List[Dict]:
        """Récupère tous les emprunts avec les détails"""
        result = self._execute(
            """SELECT e.*, m.TITRE, m.AUTEUR, m.TYPE, u.NOM, u.PRENOM, u.LOGIN
               FROM HISTO_EMPRUNTS e
               JOIN MEDIA m ON e.ID_MEDIA = m.IDENTIFIANT
               JOIN UTILISATEUR u ON e.ID_UTILISATEUR = u.IDENTIFIANT
               ORDER BY e.DATE_EMPRUNT DESC"""
        )
        return [self._row_to_dict(row) for row in result.fetchall()]
    
    def get_emprunts_en_cours_details(self) -> List[Dict]:
        """Récupère les emprunts en cours avec détails"""
        result = self._execute(
            """SELECT e.*, m.TITRE, m.AUTEUR, m.TYPE, u.NOM, u.PRENOM, u.LOGIN
               FROM HISTO_EMPRUNTS e
               JOIN MEDIA m ON e.ID_MEDIA = m.IDENTIFIANT
               JOIN UTILISATEUR u ON e.ID_UTILISATEUR = u.IDENTIFIANT
               WHERE e.DATE_RETOUR_REELLE IS NULL
               ORDER BY e.DATE_RETOUR_THEO ASC"""
        )
        return [self._row_to_dict(row) for row in result.fetchall()]


# Test de la classe
if __name__ == "__main__":
    db = DatabaseManager("mediatheque.db")
    db.connect()
    db.create_tables()
    db.init_admin()
    
    # Ajouter quelques médias de test
    try:
        db.add_media("1984", "Livre", "George Orwell")
        db.add_media("Brother in arms", "CD", "Dire Straits")
        db.add_media("Highway 61", "Vinyle", "Bob Dylan")
        db.add_media("Dune", "Livre", "Franck Herbert")
        db.add_media("Ubick", "Livre", "P. K. Dick")
        print("Médias de test ajoutés!")
    except:
        print("Médias déjà existants")
    
    db.disconnect()
