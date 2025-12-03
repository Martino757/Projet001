"""
Interface graphique Tkinter pour la gestion de la médiathèque
Style moderne avec couleurs inspirées de DB Browser for SQLite
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import requests
from datetime import datetime

# URL de base de l'API
API_BASE_URL = "http://127.0.0.1:8000"

# ==================== COULEURS ET STYLES ====================
COLORS = {
    'primary': '#1a73e8',      # Bleu principal
    'primary_dark': '#1557b0', # Bleu foncé
    'secondary': '#34a853',    # Vert
    'warning': '#fbbc04',      # Jaune
    'danger': '#ea4335',       # Rouge
    'bg_dark': '#2b2b2b',      # Fond sombre
    'bg_medium': '#3c3f41',    # Fond moyen
    'bg_light': '#45494a',     # Fond clair
    'text_light': '#ffffff',   # Texte blanc
    'text_dark': '#333333',    # Texte foncé
    'header_bg': '#1e5799',    # En-tête tableau (bleu DB Browser)
    'row_even': '#ffffff',     # Ligne paire
    'row_odd': '#f0f4f8',      # Ligne impaire
    'border': '#cccccc',       # Bordure
}


class ApiClient:
    """Classe pour gérer les appels à l'API"""
    
    @staticmethod
    def get(endpoint: str):
        """Effectue une requête GET"""
        try:
            response = requests.get(f"{API_BASE_URL}{endpoint}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise Exception("Impossible de se connecter au serveur. Vérifiez que l'API est lancée.")
        except requests.exceptions.HTTPError as e:
            error_detail = e.response.json().get('detail', str(e))
            raise Exception(error_detail)
    
    @staticmethod
    def post(endpoint: str, data: dict):
        """Effectue une requête POST"""
        try:
            response = requests.post(f"{API_BASE_URL}{endpoint}", json=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise Exception("Impossible de se connecter au serveur. Vérifiez que l'API est lancée.")
        except requests.exceptions.HTTPError as e:
            error_detail = e.response.json().get('detail', str(e))
            raise Exception(error_detail)
    
    @staticmethod
    def put(endpoint: str, data: dict = None, params: dict = None):
        """Effectue une requête PUT"""
        try:
            response = requests.put(f"{API_BASE_URL}{endpoint}", json=data, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise Exception("Impossible de se connecter au serveur. Vérifiez que l'API est lancée.")
        except requests.exceptions.HTTPError as e:
            error_detail = e.response.json().get('detail', str(e))
            raise Exception(error_detail)
    
    @staticmethod
    def delete(endpoint: str):
        """Effectue une requête DELETE"""
        try:
            response = requests.delete(f"{API_BASE_URL}{endpoint}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise Exception("Impossible de se connecter au serveur. Vérifiez que l'API est lancée.")
        except requests.exceptions.HTTPError as e:
            error_detail = e.response.json().get('detail', str(e))
            raise Exception(error_detail)


class LoginWindow:
    """Fenêtre de connexion avec style moderne"""
    
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("Médiathèque - Connexion")
        self.root.geometry("450x400")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS['bg_dark'])
        
        self.setup_styles()
        self.create_widgets()
    
    def setup_styles(self):
        """Configure les styles personnalisés"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Style pour le bouton de connexion
        style.configure('Login.TButton',
                       font=('Segoe UI', 12, 'bold'),
                       padding=10)
        
    def create_widgets(self):
        # Frame principal avec fond coloré
        main_frame = tk.Frame(self.root, bg=COLORS['bg_dark'], padx=40, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titre avec icône
        title_frame = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        title_frame.pack(pady=(0, 30))
        
        title_label = tk.Label(title_frame, 
                               text="📚 MÉDIATHÈQUE",
                               font=('Segoe UI', 24, 'bold'),
                               fg=COLORS['text_light'],
                               bg=COLORS['bg_dark'])
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame,
                                  text="Système de gestion",
                                  font=('Segoe UI', 11),
                                  fg='#aaaaaa',
                                  bg=COLORS['bg_dark'])
        subtitle_label.pack()
        
        # Cadre de connexion
        login_card = tk.Frame(main_frame, bg=COLORS['bg_medium'], padx=25, pady=25)
        login_card.pack(fill=tk.X)
        
        # Login
        tk.Label(login_card, text="Login", font=('Segoe UI', 10),
                fg=COLORS['text_light'], bg=COLORS['bg_medium']).pack(anchor=tk.W)
        self.login_entry = tk.Entry(login_card, font=('Segoe UI', 12),
                                    bg=COLORS['bg_light'], fg=COLORS['text_light'],
                                    insertbackground=COLORS['text_light'],
                                    relief=tk.FLAT, width=30)
        self.login_entry.pack(fill=tk.X, pady=(5, 15), ipady=8)
        
        # Mot de passe
        tk.Label(login_card, text="Mot de passe", font=('Segoe UI', 10),
                fg=COLORS['text_light'], bg=COLORS['bg_medium']).pack(anchor=tk.W)
        self.password_entry = tk.Entry(login_card, font=('Segoe UI', 12),
                                       bg=COLORS['bg_light'], fg=COLORS['text_light'],
                                       insertbackground=COLORS['text_light'],
                                       relief=tk.FLAT, width=30, show="●")
        self.password_entry.pack(fill=tk.X, pady=(5, 20), ipady=8)
        
        # Bouton connexion
        login_btn = tk.Button(login_card, text="SE CONNECTER",
                             font=('Segoe UI', 11, 'bold'),
                             bg=COLORS['primary'], fg=COLORS['text_light'],
                             activebackground=COLORS['primary_dark'],
                             activeforeground=COLORS['text_light'],
                             relief=tk.FLAT, cursor='hand2',
                             command=self.login)
        login_btn.pack(fill=tk.X, ipady=10)
        
        # Bind Enter
        self.root.bind('<Return>', lambda e: self.login())
    
    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not login or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        
        try:
            user = ApiClient.post("/auth/login", {"login": login, "password": password})
            
            # Vérifier si première connexion - l'admin n'a pas de date_inscription
            # Les usagers normaux ont une date_inscription
            if not user.get('is_admin') and not user.get('DATE_INSCRIPTION'):
                self.change_password_dialog(user)
            else:
                self.on_login_success(user)
                
        except Exception as e:
            messagebox.showerror("Erreur de connexion", str(e))
    
    def change_password_dialog(self, user):
        """Dialogue pour changer le mot de passe à la première connexion"""
        new_password = simpledialog.askstring(
            "Changement de mot de passe",
            "C'est votre première connexion.\nVeuillez choisir un nouveau mot de passe:",
            show='*'
        )
        
        if new_password:
            try:
                ApiClient.put(f"/auth/change-password/{user['IDENTIFIANT']}", params={"new_password": new_password})
                messagebox.showinfo("Succès", "Mot de passe changé avec succès!")
                self.on_login_success(user)
            except Exception as e:
                messagebox.showerror("Erreur", str(e))


class MainApplication:
    """Application principale après connexion avec style moderne"""
    
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.is_admin = user.get('is_admin', False)
        
        self.root.title(f"Médiathèque - {'Administrateur' if self.is_admin else 'Usager'}: {user['PRENOM']} {user['NOM']}")
        self.root.geometry("1100x750")
        self.root.configure(bg=COLORS['bg_dark'])
        
        self.setup_styles()
        self.create_widgets()
    
    def setup_styles(self):
        """Configure les styles personnalisés pour l'application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Style Notebook (onglets)
        style.configure('Custom.TNotebook', background=COLORS['bg_dark'])
        style.configure('Custom.TNotebook.Tab',
                       font=('Segoe UI', 10, 'bold'),
                       padding=[15, 8],
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text_light'])
        style.map('Custom.TNotebook.Tab',
                 background=[('selected', COLORS['primary'])],
                 foreground=[('selected', COLORS['text_light'])])
        
        # Style Treeview (tableau style DB Browser)
        style.configure('Custom.Treeview',
                       font=('Segoe UI', 10),
                       rowheight=28,
                       background=COLORS['row_even'],
                       foreground=COLORS['text_dark'],
                       fieldbackground=COLORS['row_even'])
        style.configure('Custom.Treeview.Heading',
                       font=('Segoe UI', 10, 'bold'),
                       background=COLORS['header_bg'],
                       foreground=COLORS['text_light'],
                       padding=8)
        style.map('Custom.Treeview',
                 background=[('selected', COLORS['primary'])],
                 foreground=[('selected', COLORS['text_light'])])
        
        # Style boutons
        style.configure('Action.TButton',
                       font=('Segoe UI', 9),
                       padding=8)
        
    def create_widgets(self):
        # En-tête avec informations utilisateur
        header_frame = tk.Frame(self.root, bg=COLORS['header_bg'], height=50)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Logo et titre
        title_lbl = tk.Label(header_frame, text="📚 MÉDIATHÈQUE",
                            font=('Segoe UI', 14, 'bold'),
                            fg=COLORS['text_light'], bg=COLORS['header_bg'])
        title_lbl.pack(side=tk.LEFT, padx=20)
        
        # Info utilisateur et déconnexion
        user_frame = tk.Frame(header_frame, bg=COLORS['header_bg'])
        user_frame.pack(side=tk.RIGHT, padx=20)
        
        role = "👑 Admin" if self.is_admin else "👤 Usager"
        user_lbl = tk.Label(user_frame, 
                           text=f"{role}: {self.user['PRENOM']} {self.user['NOM']}",
                           font=('Segoe UI', 10),
                           fg=COLORS['text_light'], bg=COLORS['header_bg'])
        user_lbl.pack(side=tk.LEFT, padx=10)
        
        logout_btn = tk.Button(user_frame, text="🚪 Déconnexion",
                              font=('Segoe UI', 9),
                              bg=COLORS['danger'], fg=COLORS['text_light'],
                              activebackground='#c62828',
                              relief=tk.FLAT, cursor='hand2',
                              command=self.logout)
        logout_btn.pack(side=tk.LEFT, padx=5, ipady=3, ipadx=10)
        
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(self.root, style='Custom.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        if self.is_admin:
            # Onglets administrateur
            self.create_usagers_tab()
            self.create_medias_tab()
            self.create_emprunts_tab()
            self.create_retards_tab()
        else:
            # Onglets usager
            self.create_catalogue_tab()
            self.create_historique_tab()
    
    def logout(self):
        """Déconnexion"""
        self.root.destroy()
        main()
    
    # ==================== ONGLETS ADMINISTRATEUR ====================
    
    def create_styled_button(self, parent, text, command, color='primary'):
        """Crée un bouton stylisé"""
        colors_map = {
            'primary': (COLORS['primary'], COLORS['primary_dark']),
            'success': (COLORS['secondary'], '#2e7d32'),
            'warning': (COLORS['warning'], '#f57c00'),
            'danger': (COLORS['danger'], '#c62828'),
        }
        bg, active_bg = colors_map.get(color, colors_map['primary'])
        
        btn = tk.Button(parent, text=text,
                       font=('Segoe UI', 9),
                       bg=bg, fg=COLORS['text_light'],
                       activebackground=active_bg,
                       activeforeground=COLORS['text_light'],
                       relief=tk.FLAT, cursor='hand2',
                       command=command)
        return btn
    
    def create_usagers_tab(self):
        """Onglet de gestion des usagers"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  👥 Usagers  ")
        
        # Barre de boutons
        btn_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.create_styled_button(btn_frame, "➕ Ajouter usager", self.add_usager, 'success').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "✏️ Modifier", self.edit_usager, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "🗑️ Supprimer", self.delete_usager, 'danger').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "🔄 Actualiser", self.refresh_usagers, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Treeview avec style
        columns = ('IDENTIFIANT', 'LOGIN', 'NOM', 'PRÉNOM', 'DATE_INSCRIPTION')
        self.usagers_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        # Configuration des colonnes
        col_widths = {'IDENTIFIANT': 80, 'LOGIN': 120, 'NOM': 150, 'PRÉNOM': 150, 'DATE_INSCRIPTION': 130}
        for col in columns:
            self.usagers_tree.heading(col, text=col)
            self.usagers_tree.column(col, width=col_widths.get(col, 120), anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.usagers_tree.yview)
        self.usagers_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.usagers_tree.pack(fill=tk.BOTH, expand=True)
        
        # Alternance des couleurs de lignes
        self.usagers_tree.tag_configure('odd', background=COLORS['row_odd'])
        self.usagers_tree.tag_configure('even', background=COLORS['row_even'])
        
        self.refresh_usagers()
    
    def refresh_usagers(self):
        """Rafraîchit la liste des usagers"""
        try:
            for item in self.usagers_tree.get_children():
                self.usagers_tree.delete(item)
            
            usagers = ApiClient.get("/utilisateurs/usagers")
            for i, u in enumerate(usagers):
                tag = 'odd' if i % 2 else 'even'
                self.usagers_tree.insert('', tk.END, values=(
                    u['IDENTIFIANT'], u['LOGIN'], u['NOM'], u['PRENOM'], u['DATE_INSCRIPTION'] or ''
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def add_usager(self):
        """Ajoute un nouvel usager"""
        dialog = UsagerDialog(self.root, "Ajouter un usager")
        if dialog.result:
            try:
                data = dialog.result
                data['date_inscription'] = datetime.now().strftime('%d/%m/%Y')
                ApiClient.post("/utilisateurs", data)
                messagebox.showinfo("Succès", "Usager ajouté avec succès!")
                self.refresh_usagers()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def edit_usager(self):
        """Modifie un usager"""
        selected = self.usagers_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un usager")
            return
        
        item = self.usagers_tree.item(selected[0])
        usager_id = item['values'][0]
        
        try:
            usager = ApiClient.get(f"/utilisateurs/{usager_id}")
            dialog = UsagerDialog(self.root, "Modifier l'usager", usager)
            if dialog.result:
                ApiClient.put(f"/utilisateurs/{usager_id}", dialog.result)
                messagebox.showinfo("Succès", "Usager modifié avec succès!")
                self.refresh_usagers()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def delete_usager(self):
        """Supprime un usager"""
        selected = self.usagers_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un usager")
            return
        
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer cet usager?"):
            try:
                item = self.usagers_tree.item(selected[0])
                usager_id = item['values'][0]
                ApiClient.delete(f"/utilisateurs/{usager_id}")
                messagebox.showinfo("Succès", "Usager supprimé avec succès!")
                self.refresh_usagers()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def create_medias_tab(self):
        """Onglet de gestion des médias"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  📚 Médias  ")
        
        # Barre de boutons
        btn_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.create_styled_button(btn_frame, "➕ Ajouter média", self.add_media, 'success').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "✏️ Modifier", self.edit_media, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "🗑️ Supprimer", self.delete_media, 'danger').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "🔄 Actualiser", self.refresh_medias, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Treeview avec style
        columns = ('IDENTIFIANT', 'TITRE', 'AUTEUR', 'TYPE', 'DISPONIBLE')
        self.medias_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        col_widths = {'IDENTIFIANT': 80, 'TITRE': 250, 'AUTEUR': 200, 'TYPE': 100, 'DISPONIBLE': 100}
        for col in columns:
            self.medias_tree.heading(col, text=col)
            self.medias_tree.column(col, width=col_widths.get(col, 120), anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.medias_tree.yview)
        self.medias_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.medias_tree.pack(fill=tk.BOTH, expand=True)
        
        self.medias_tree.tag_configure('odd', background=COLORS['row_odd'])
        self.medias_tree.tag_configure('even', background=COLORS['row_even'])
        self.medias_tree.tag_configure('emprunte', background='#ffebee')  # Rouge clair si emprunté
        
        self.refresh_medias()
    
    def refresh_medias(self):
        """Rafraîchit la liste des médias"""
        try:
            for item in self.medias_tree.get_children():
                self.medias_tree.delete(item)
            
            medias = ApiClient.get("/medias")
            for i, m in enumerate(medias):
                disponible = "✅ Oui" if m['DATE_EMPRUNT'] is None else "❌ Non"
                tag = 'emprunte' if m['DATE_EMPRUNT'] else ('odd' if i % 2 else 'even')
                self.medias_tree.insert('', tk.END, values=(
                    m['IDENTIFIANT'], m['TITRE'], m['AUTEUR'] or '-', m['TYPE'], disponible
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def add_media(self):
        """Ajoute un nouveau média"""
        dialog = MediaDialog(self.root, "Ajouter un média")
        if dialog.result:
            try:
                ApiClient.post("/medias", dialog.result)
                messagebox.showinfo("Succès", "Média ajouté avec succès!")
                self.refresh_medias()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def edit_media(self):
        """Modifie un média"""
        selected = self.medias_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un média")
            return
        
        item = self.medias_tree.item(selected[0])
        media_id = item['values'][0]
        
        try:
            media = ApiClient.get(f"/medias/{media_id}")
            dialog = MediaDialog(self.root, "Modifier le média", media)
            if dialog.result:
                ApiClient.put(f"/medias/{media_id}", dialog.result)
                messagebox.showinfo("Succès", "Média modifié avec succès!")
                self.refresh_medias()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def delete_media(self):
        """Supprime un média"""
        selected = self.medias_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un média")
            return
        
        if messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer ce média?"):
            try:
                item = self.medias_tree.item(selected[0])
                media_id = item['values'][0]
                ApiClient.delete(f"/medias/{media_id}")
                messagebox.showinfo("Succès", "Média supprimé avec succès!")
                self.refresh_medias()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def create_emprunts_tab(self):
        """Onglet de gestion des emprunts"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  📖 Emprunts  ")
        
        # Barre de boutons
        btn_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.create_styled_button(btn_frame, "➕ Nouvel emprunt", self.add_emprunt, 'success').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "📥 Enregistrer retour", self.return_emprunt, 'warning').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        self.create_styled_button(btn_frame, "🔄 Actualiser", self.refresh_emprunts, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Treeview
        columns = ('ID', 'USAGER', 'MÉDIA', 'TYPE', 'DATE_EMPRUNT', 'RETOUR_PRÉVU', 'RETOUR_EFFECTIF')
        self.emprunts_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        col_widths = {'ID': 50, 'USAGER': 150, 'MÉDIA': 200, 'TYPE': 80, 'DATE_EMPRUNT': 110, 'RETOUR_PRÉVU': 110, 'RETOUR_EFFECTIF': 120}
        for col in columns:
            self.emprunts_tree.heading(col, text=col)
            self.emprunts_tree.column(col, width=col_widths.get(col, 100), anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.emprunts_tree.yview)
        self.emprunts_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.emprunts_tree.pack(fill=tk.BOTH, expand=True)
        
        self.emprunts_tree.tag_configure('odd', background=COLORS['row_odd'])
        self.emprunts_tree.tag_configure('even', background=COLORS['row_even'])
        self.emprunts_tree.tag_configure('en_cours', background='#fff3e0')  # Orange clair
        
        self.refresh_emprunts()
    
    def refresh_emprunts(self):
        """Rafraîchit la liste des emprunts"""
        try:
            for item in self.emprunts_tree.get_children():
                self.emprunts_tree.delete(item)
            
            emprunts = ApiClient.get("/emprunts/details")
            for i, e in enumerate(emprunts):
                usager = f"{e['PRENOM']} {e['NOM']}"
                retour_eff = e['DATE_RETOUR_REELLE'] or "📌 En cours"
                tag = 'en_cours' if not e['DATE_RETOUR_REELLE'] else ('odd' if i % 2 else 'even')
                self.emprunts_tree.insert('', tk.END, values=(
                    e['ID_MEDIA'], usager, e['TITRE'], e['TYPE'],
                    e['DATE_EMPRUNT'], e['DATE_RETOUR_THEO'], retour_eff
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def add_emprunt(self):
        """Ajoute un nouvel emprunt"""
        dialog = EmpruntDialog(self.root)
        if dialog.result:
            try:
                ApiClient.post("/emprunts", dialog.result)
                messagebox.showinfo("Succès", "Emprunt enregistré avec succès!")
                self.refresh_emprunts()
                self.refresh_medias()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def return_emprunt(self):
        """Enregistre le retour d'un emprunt avec état de l'article"""
        selected = self.emprunts_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un emprunt")
            return
        
        item = self.emprunts_tree.item(selected[0])
        if "En cours" not in str(item['values'][6]):
            messagebox.showwarning("Attention", "Ce média a déjà été retourné")
            return
        
        # Dialogue pour choisir l'état de retour
        dialog = EtatRetourDialog(self.root)
        if dialog.result:
            try:
                emprunt_id = item['values'][0]
                response = ApiClient.put(f"/emprunts/{emprunt_id}/retour", params={"etat_retour": dialog.result})
                
                # Afficher le message approprié
                msg = f"Retour enregistré avec succès!\nÉtat: {dialog.result}"
                
                if response.get("alerte"):
                    messagebox.showwarning("⚠️ UTILISATEUR BANNI", response["alerte"])
                elif response.get("avertissement"):
                    messagebox.showwarning("Avertissement", f"{msg}\n\n{response['avertissement']}")
                else:
                    messagebox.showinfo("Succès", msg)
                
                self.refresh_emprunts()
                self.refresh_medias()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def create_retards_tab(self):
        """Onglet des retards"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  ⚠️ Retards  ")
        
        # Barre de boutons et info
        header_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        header_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.create_styled_button(header_frame, "🔄 Actualiser", self.refresh_retards, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Info retards
        self.retards_info = tk.Label(header_frame, text="", 
                                     font=('Segoe UI', 12, 'bold'),
                                     fg=COLORS['danger'], bg=COLORS['bg_dark'])
        self.retards_info.pack(side=tk.RIGHT, padx=20)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Treeview
        columns = ('ID', 'USAGER', 'LOGIN', 'MÉDIA', 'TYPE', 'DATE_EMPRUNT', 'RETOUR_PRÉVU', 'JOURS_RETARD')
        self.retards_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        col_widths = {'ID': 50, 'USAGER': 130, 'LOGIN': 80, 'MÉDIA': 180, 'TYPE': 70, 'DATE_EMPRUNT': 100, 'RETOUR_PRÉVU': 100, 'JOURS_RETARD': 100}
        for col in columns:
            self.retards_tree.heading(col, text=col)
            self.retards_tree.column(col, width=col_widths.get(col, 100), anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.retards_tree.yview)
        self.retards_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.retards_tree.pack(fill=tk.BOTH, expand=True)
        
        self.retards_tree.tag_configure('retard', background='#ffcdd2')  # Rouge clair
        self.retards_tree.tag_configure('retard_grave', background='#ef9a9a')  # Rouge plus foncé
        
        self.refresh_retards()
    
    def refresh_retards(self):
        """Rafraîchit la liste des retards"""
        try:
            for item in self.retards_tree.get_children():
                self.retards_tree.delete(item)
            
            retards = ApiClient.get("/emprunts/en-retard")
            self.retards_info.config(text=f"⚠️ {len(retards)} média(s) en retard")
            
            today = datetime.now().date()
            for e in retards:
                usager = f"{e['PRENOM']} {e['NOM']}"
                date_retour = datetime.strptime(e['DATE_RETOUR_THEO'], '%d/%m/%Y').date()
                jours_retard = (today - date_retour).days
                
                tag = 'retard_grave' if jours_retard > 7 else 'retard'
                self.retards_tree.insert('', tk.END, values=(
                    e['ID_MEDIA'], usager, e['LOGIN'], e['TITRE'], e['TYPE'],
                    e['DATE_EMPRUNT'], e['DATE_RETOUR_THEO'], f"🔴 {jours_retard} jours"
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    # ==================== ONGLETS USAGER ====================
    
    def create_catalogue_tab(self):
        """Onglet catalogue pour usager"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  📚 Catalogue  ")
        
        # En-tête
        header = tk.Frame(tab, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(header, text="📚 Médias disponibles à l'emprunt",
                font=('Segoe UI', 14, 'bold'),
                fg=COLORS['text_light'], bg=COLORS['bg_dark']).pack(side=tk.LEFT)
        
        # Boutons
        btn_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=15)
        
        self.create_styled_button(btn_frame, "📖 Emprunter", self.emprunter_media, 'success').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=15)
        self.create_styled_button(btn_frame, "🔄 Actualiser", self.refresh_catalogue, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Treeview
        columns = ('IDENTIFIANT', 'TITRE', 'AUTEUR', 'TYPE', 'DURÉE')
        self.catalogue_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        col_widths = {'IDENTIFIANT': 80, 'TITRE': 280, 'AUTEUR': 200, 'TYPE': 100, 'DURÉE': 120}
        for col in columns:
            self.catalogue_tree.heading(col, text=col)
            self.catalogue_tree.column(col, width=col_widths.get(col, 120), anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.catalogue_tree.yview)
        self.catalogue_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.catalogue_tree.pack(fill=tk.BOTH, expand=True)
        
        self.catalogue_tree.tag_configure('odd', background=COLORS['row_odd'])
        self.catalogue_tree.tag_configure('even', background=COLORS['row_even'])
        self.catalogue_tree.tag_configure('livre', background='#e3f2fd')  # Bleu clair
        self.catalogue_tree.tag_configure('cd', background='#f3e5f5')  # Violet clair
        self.catalogue_tree.tag_configure('vinyle', background='#fff8e1')  # Jaune clair
        
        self.refresh_catalogue()
    
    def emprunter_media(self):
        """Emprunte le média sélectionné"""
        selected = self.catalogue_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un média à emprunter")
            return
        
        item = self.catalogue_tree.item(selected[0])
        media_id = item['values'][0]
        media_titre = item['values'][1]
        media_type = item['values'][3]
        
        duree = "3 semaines" if media_type == "Livre" else "1 semaine"
        
        if messagebox.askyesno("Confirmer l'emprunt", 
                               f"Voulez-vous emprunter :\n\n{media_titre}\n\nDurée : {duree}"):
            try:
                ApiClient.post("/emprunts", {
                    "id_utilisateur": self.user['IDENTIFIANT'],
                    "id_media": media_id
                })
                messagebox.showinfo("Succès", f"Emprunt enregistré !\n\nVous avez {duree} pour retourner ce média.")
                self.refresh_catalogue()
                self.refresh_historique()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def refresh_catalogue(self):
        """Rafraîchit le catalogue"""
        try:
            for item in self.catalogue_tree.get_children():
                self.catalogue_tree.delete(item)
            
            medias = ApiClient.get("/medias/disponibles")
            for i, m in enumerate(medias):
                duree = "📗 3 semaines" if m['TYPE'] == 'Livre' else "💿 1 semaine"
                tag = m['TYPE'].lower() if m['TYPE'] in ['Livre', 'CD', 'Vinyle'] else ('odd' if i % 2 else 'even')
                self.catalogue_tree.insert('', tk.END, values=(
                    m['IDENTIFIANT'], m['TITRE'], m['AUTEUR'] or '-', m['TYPE'], duree
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def create_historique_tab(self):
        """Onglet historique pour usager"""
        tab = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(tab, text="  📋 Mon historique  ")
        
        # En-tête
        header = tk.Frame(tab, bg=COLORS['bg_dark'])
        header.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(header, text="📋 Historique de vos emprunts",
                font=('Segoe UI', 14, 'bold'),
                fg=COLORS['text_light'], bg=COLORS['bg_dark']).pack(side=tk.LEFT)
        
        # Boutons
        btn_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=15)
        
        self.create_styled_button(btn_frame, "📥 Rendre le média", self.rendre_media, 'warning').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=15)
        self.create_styled_button(btn_frame, "🔄 Actualiser", self.refresh_historique, 'primary').pack(side=tk.LEFT, padx=5, ipady=5, ipadx=10)
        
        # Container pour le tableau
        tree_frame = tk.Frame(tab, bg=COLORS['bg_dark'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Treeview
        columns = ('ID', 'TITRE', 'AUTEUR', 'TYPE', 'DATE_EMPRUNT', 'RETOUR_PRÉVU', 'RETOUR_EFFECTIF', 'STATUT')
        self.historique_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', style='Custom.Treeview')
        
        col_widths = {'ID': 50, 'TITRE': 200, 'AUTEUR': 150, 'TYPE': 80, 'DATE_EMPRUNT': 100, 'RETOUR_PRÉVU': 100, 'RETOUR_EFFECTIF': 110, 'STATUT': 100}
        for col in columns:
            self.historique_tree.heading(col, text=col)
            self.historique_tree.column(col, width=col_widths.get(col, 100), anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.historique_tree.yview)
        self.historique_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.historique_tree.pack(fill=tk.BOTH, expand=True)
        
        self.historique_tree.tag_configure('retourne', background='#e8f5e9')  # Vert clair
        self.historique_tree.tag_configure('en_cours', background='#fff3e0')  # Orange clair
        self.historique_tree.tag_configure('en_retard', background='#ffcdd2')  # Rouge clair
        
        self.refresh_historique()
    
    def rendre_media(self):
        """Rend le média sélectionné avec état de retour"""
        selected = self.historique_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un emprunt à retourner")
            return
        
        item = self.historique_tree.item(selected[0])
        emprunt_id = item['values'][0]
        media_titre = item['values'][1]
        statut = item['values'][7]
        
        if "Retourné" in str(statut):
            messagebox.showwarning("Attention", "Ce média a déjà été retourné")
            return
        
        # Dialogue pour choisir l'état de retour
        dialog = EtatRetourDialog(self.root, media_titre)
        if dialog.result:
            try:
                response = ApiClient.put(f"/emprunts/{emprunt_id}/retour", params={"etat_retour": dialog.result})
                
                msg = f"Retour enregistré avec succès!\nÉtat: {dialog.result}"
                
                if response.get("alerte"):
                    messagebox.showerror("⚠️ COMPTE BANNI", 
                        f"{response['alerte']}\n\nVous ne pouvez plus emprunter de médias.")
                elif response.get("avertissement"):
                    messagebox.showwarning("Avertissement", f"{msg}\n\n{response['avertissement']}")
                else:
                    messagebox.showinfo("Succès", msg)
                
                self.refresh_historique()
                self.refresh_catalogue()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
    
    def refresh_historique(self):
        """Rafraîchit l'historique"""
        try:
            for item in self.historique_tree.get_children():
                self.historique_tree.delete(item)
            
            emprunts = ApiClient.get(f"/emprunts/utilisateur/{self.user['IDENTIFIANT']}")
            today = datetime.now().date()
            
            for e in emprunts:
                retour_eff = e['DATE_RETOUR_REELLE'] or "-"
                
                if e['DATE_RETOUR_REELLE']:
                    statut = "✅ Retourné"
                    tag = 'retourne'
                else:
                    date_retour = datetime.strptime(e['DATE_RETOUR_THEO'], '%d/%m/%Y').date()
                    if today > date_retour:
                        statut = "🔴 En retard!"
                        tag = 'en_retard'
                    else:
                        statut = "📌 En cours"
                        tag = 'en_cours'
                
                self.historique_tree.insert('', tk.END, values=(
                    e['ID_MEDIA'], e['TITRE'], e['AUTEUR'] or '-', e['TYPE'],
                    e['DATE_EMPRUNT'], e['DATE_RETOUR_THEO'], retour_eff, statut
                ), tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))


# ==================== DIALOGUES ====================

class UsagerDialog:
    """Dialogue pour ajouter/modifier un usager"""
    
    def __init__(self, parent, title, usager=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x250")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Login
        ttk.Label(frame, text="Login:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.login_entry = ttk.Entry(frame, width=30)
        self.login_entry.grid(row=0, column=1, pady=5)
        
        # Mot de passe
        ttk.Label(frame, text="Mot de passe:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(frame, width=30)
        self.password_entry.grid(row=1, column=1, pady=5)
        
        # Nom
        ttk.Label(frame, text="Nom:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.nom_entry = ttk.Entry(frame, width=30)
        self.nom_entry.grid(row=2, column=1, pady=5)
        
        # Prénom
        ttk.Label(frame, text="Prénom:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.prenom_entry = ttk.Entry(frame, width=30)
        self.prenom_entry.grid(row=3, column=1, pady=5)
        
        # Remplir si modification
        if usager:
            self.login_entry.insert(0, usager.get('login', ''))
            self.password_entry.insert(0, usager.get('password', ''))
            self.nom_entry.insert(0, usager.get('nom', ''))
            self.prenom_entry.insert(0, usager.get('prenom', ''))
        
        # Boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Valider", command=self.validate).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Annuler", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)
        
        self.dialog.wait_window()
    
    def validate(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get().strip()
        nom = self.nom_entry.get().strip()
        prenom = self.prenom_entry.get().strip()
        
        if not all([login, password, nom, prenom]):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires")
            return
        
        self.result = {
            'login': login,
            'password': password,
            'nom': nom,
            'prenom': prenom
        }
        self.dialog.destroy()


class MediaDialog:
    """Dialogue pour ajouter/modifier un média"""
    
    def __init__(self, parent, title, media=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x200")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Titre
        ttk.Label(frame, text="Titre:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.titre_entry = ttk.Entry(frame, width=30)
        self.titre_entry.grid(row=0, column=1, pady=5)
        
        # Auteur
        ttk.Label(frame, text="Auteur:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.auteur_entry = ttk.Entry(frame, width=30)
        self.auteur_entry.grid(row=1, column=1, pady=5)
        
        # Type
        ttk.Label(frame, text="Type:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.type_combo = ttk.Combobox(frame, values=['Livre', 'CD', 'Vinyle'], state='readonly', width=27)
        self.type_combo.grid(row=2, column=1, pady=5)
        self.type_combo.current(0)
        
        # Remplir si modification
        if media:
            self.titre_entry.insert(0, media.get('titre', ''))
            self.auteur_entry.insert(0, media.get('auteur', '') or '')
            types = ['Livre', 'CD', 'Vinyle']
            if media.get('type') in types:
                self.type_combo.current(types.index(media.get('type')))
        
        # Boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Valider", command=self.validate).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Annuler", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)
        
        self.dialog.wait_window()
    
    def validate(self):
        titre = self.titre_entry.get().strip()
        auteur = self.auteur_entry.get().strip() or None
        type_media = self.type_combo.get()
        
        if not titre:
            messagebox.showerror("Erreur", "Le titre est obligatoire")
            return
        
        self.result = {
            'titre': titre,
            'auteur': auteur,
            'type': type_media
        }
        self.dialog.destroy()


class EmpruntDialog:
    """Dialogue pour créer un emprunt"""
    
    def __init__(self, parent):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Nouvel emprunt")
        self.dialog.geometry("500x300")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Charger les données
        try:
            self.usagers = ApiClient.get("/utilisateurs/usagers")
            self.medias = ApiClient.get("/medias/disponibles")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
            self.dialog.destroy()
            return
        
        # Usager
        ttk.Label(frame, text="Usager:").grid(row=0, column=0, sticky=tk.W, pady=10)
        self.usager_combo = ttk.Combobox(frame, width=40, state='readonly')
        self.usager_combo['values'] = [f"{u['IDENTIFIANT']} - {u['PRENOM']} {u['NOM']} ({u['LOGIN']})" for u in self.usagers]
        self.usager_combo.grid(row=0, column=1, pady=10)
        if self.usagers:
            self.usager_combo.current(0)
        
        # Média
        ttk.Label(frame, text="Média:").grid(row=1, column=0, sticky=tk.W, pady=10)
        self.media_combo = ttk.Combobox(frame, width=40, state='readonly')
        self.media_combo['values'] = [f"{m['IDENTIFIANT']} - {m['TITRE']} ({m['TYPE']})" for m in self.medias]
        self.media_combo.grid(row=1, column=1, pady=10)
        if self.medias:
            self.media_combo.current(0)
        
        # Info durée
        ttk.Label(frame, text="Rappel des durées d'emprunt:", font=('Helvetica', 10, 'bold')).grid(row=2, column=0, columnspan=2, pady=(20, 5))
        ttk.Label(frame, text="• Livre: 3 semaines").grid(row=3, column=0, columnspan=2)
        ttk.Label(frame, text="• CD/Vinyle: 1 semaine").grid(row=4, column=0, columnspan=2)
        
        # Boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Valider", command=self.validate).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Annuler", command=self.dialog.destroy).pack(side=tk.LEFT, padx=10)
        
        self.dialog.wait_window()
    
    def validate(self):
        if not self.usagers or not self.medias:
            messagebox.showerror("Erreur", "Pas d'usager ou de média disponible")
            return
        
        usager_selection = self.usager_combo.get()
        media_selection = self.media_combo.get()
        
        if not usager_selection or not media_selection:
            messagebox.showerror("Erreur", "Veuillez sélectionner un usager et un média")
            return
        
        id_utilisateur = int(usager_selection.split(' - ')[0])
        id_media = int(media_selection.split(' - ')[0])
        
        self.result = {
            'id_utilisateur': id_utilisateur,
            'id_media': id_media
        }
        self.dialog.destroy()


class EtatRetourDialog:
    """Dialogue pour choisir l'état de retour d'un média"""
    
    def __init__(self, parent, media_titre=""):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("État du retour")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=COLORS['bg_dark'])
        self.dialog.grab_set()
        
        # Frame principal
        frame = tk.Frame(self.dialog, bg=COLORS['bg_dark'], padx=30, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Titre
        tk.Label(frame, text="📋 État du média retourné",
                font=('Segoe UI', 14, 'bold'),
                fg=COLORS['text_light'], bg=COLORS['bg_dark']).pack(pady=(0, 10))
        
        if media_titre:
            tk.Label(frame, text=media_titre,
                    font=('Segoe UI', 11),
                    fg='#aaaaaa', bg=COLORS['bg_dark']).pack(pady=(0, 20))
        
        # Question
        tk.Label(frame, text="Dans quel état est l'article ?",
                font=('Segoe UI', 11),
                fg=COLORS['text_light'], bg=COLORS['bg_dark']).pack(pady=10)
        
        # Boutons d'état
        btn_frame = tk.Frame(frame, bg=COLORS['bg_dark'])
        btn_frame.pack(pady=20)
        
        # Bon état - Vert
        tk.Button(btn_frame, text="✅ Bon état",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['secondary'], fg=COLORS['text_light'],
                 activebackground='#2e7d32',
                 relief=tk.FLAT, cursor='hand2', width=15,
                 command=lambda: self.select_etat("Bon")).pack(pady=5, ipady=8)
        
        # Abîmé - Orange
        tk.Button(btn_frame, text="⚠️ Abîmé",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['warning'], fg=COLORS['text_dark'],
                 activebackground='#f57c00',
                 relief=tk.FLAT, cursor='hand2', width=15,
                 command=lambda: self.select_etat("Abîmé")).pack(pady=5, ipady=8)
        
        # Très abîmé - Rouge
        tk.Button(btn_frame, text="❌ Très abîmé",
                 font=('Segoe UI', 11, 'bold'),
                 bg=COLORS['danger'], fg=COLORS['text_light'],
                 activebackground='#c62828',
                 relief=tk.FLAT, cursor='hand2', width=15,
                 command=lambda: self.select_etat("Très abîmé")).pack(pady=5, ipady=8)
        
        # Bouton annuler
        tk.Button(frame, text="Annuler",
                 font=('Segoe UI', 9),
                 bg=COLORS['bg_medium'], fg=COLORS['text_light'],
                 relief=tk.FLAT, cursor='hand2',
                 command=self.dialog.destroy).pack(pady=10)
        
        self.dialog.wait_window()
    
    def select_etat(self, etat):
        self.result = etat
        self.dialog.destroy()


def main():
    """Point d'entrée de l'application"""
    root = tk.Tk()
    
    def on_login_success(user):
        # Fermer la fenêtre de login
        for widget in root.winfo_children():
            widget.destroy()
        
        # Créer l'application principale
        MainApplication(root, user)
    
    LoginWindow(root, on_login_success)
    root.mainloop()


if __name__ == "__main__":
    main()
