# CLAUDE.md — Médiathèque Management System

This file provides guidance for AI assistants working on this codebase.

---

## Project Overview

A **French-language library/media management system** (Médiathèque) built as an educational project (TP — Travaux Pratiques) on event-driven programming. It manages loans of books, CDs, and vinyl records with role-based access (admin vs. regular user).

**Architecture: Two-process desktop application**
- `api.py` — FastAPI REST backend (SQLite persistence)
- `app.py` — Tkinter GUI frontend (communicates via HTTP)
- `database.py` — SQLite database layer used exclusively by the API

---

## Directory Structure

```
Projet001/
├── api.py            # FastAPI REST API (446 lines)
├── app.py            # Tkinter GUI frontend (1212 lines)
├── database.py       # SQLite database manager (452 lines)
├── requirements.txt  # Python dependencies
├── super_admin.yml   # Sample admin credentials reference
├── livres.json       # Sample book data (10 titles)
├── cd.json           # Sample CD data (10 titles)
├── vinyles.json      # Sample vinyl data (8 titles)
├── README.md         # French-language project documentation
└── .gitignore        # Excludes venv, __pycache__, *.db, logs, IDE files
```

The SQLite database (`mediatheque.db`) is generated at runtime and excluded from version control.

---

## Setup and Running

### Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Start the API server (terminal 1)

```bash
python api.py
```

Runs on `http://127.0.0.1:8000`. Interactive API docs: `http://127.0.0.1:8000/docs`.

### Start the GUI (terminal 2)

```bash
python app.py
```

The GUI connects to the API on startup. Both processes must run simultaneously.

### Default admin credentials

- Login: `adm`
- Password: `p@ssw0rd`

The admin account is created automatically when the database initialises (see `database.py:init_admin()`).

---

## Architecture Details

### `database.py` — Database Layer

Three SQLite tables:

| Table | Purpose |
|---|---|
| `UTILISATEUR` | Users (admins and borrowers) |
| `MEDIA` | Books, CDs, vinyl records |
| `HISTO_EMPRUNTS` | Loan history with return tracking |

**Key columns:**
- `UTILISATEUR.BANNI` — boolean, set automatically after 3 damaged returns
- `UTILISATEUR.NB_MAUVAIS_RETOURS` — counter incremented on each damaged return
- `UTILISATEUR.DATE_INSCRIPTION` — NULL for admins (used to distinguish roles)
- `MEDIA.DATE_EMPRUNT` — non-NULL means currently on loan
- `HISTO_EMPRUNTS.ETAT_RETOUR` — `Bon`, `Abîmé`, or `Très abîmé`

**Class:** `DatabaseManager` wraps all SQL operations. Methods include:
- User CRUD: `add_user`, `get_user`, `update_user`, `delete_user`, `ban_user`
- Auth: `authenticate`, `is_admin`
- Media CRUD: `add_media`, `get_media`, `update_media`, `delete_media`
- Loans: `create_emprunt`, `return_media` (auto-bans on 3rd damaged return)

### `api.py` — REST API

Built with FastAPI. CORS is enabled for all origins (development convenience).

**Endpoint groups:**

| Prefix | Resource |
|---|---|
| `/utilisateurs` | User CRUD |
| `/auth` | Login, password change |
| `/medias` | Media CRUD + availability filter |
| `/emprunts` | Loan creation and return |

**Pydantic models:** `UtilisateurCreate`, `UtilisateurUpdate`, `UtilisateurLogin`, `MediaCreate`, `MediaUpdate`, `EmpruntCreate`

Database is initialised on startup via the `lifespan` context manager.

### `app.py` — Tkinter GUI

**Key classes:**

| Class | Role |
|---|---|
| `ApiClient` | HTTP wrapper around `requests`; all API calls go here |
| `LoginWindow` | Initial authentication screen |
| `MainApplication` | Tabbed main window (role-aware tab visibility) |
| `MediaDialog` | Add/edit media modal |
| `EmpruntDialog` | Create loan modal |
| `EtatRetourDialog` | Return item with condition selection |

**Role-based UI:** admins see Usagers, Médias, Emprunts tabs; regular users see Catalogue and Historique tabs.

**Styling:** Dark theme using custom `ttk.Style` and `tk.Canvas`-based components. Colour constants are defined at module level.

---

## Business Rules

These rules are enforced in `database.py` and must be preserved:

1. **Loan durations:**
   - Livres (books): **3 weeks**
   - CD / Vinyle: **1 week**

2. **User banning:**
   - `NB_MAUVAIS_RETOURS` increments on each return where `ETAT_RETOUR != 'Bon'`
   - When `NB_MAUVAIS_RETOURS >= 3`, `BANNI` is set to `1` automatically
   - Banned users cannot borrow; admins can unban them

3. **Media availability:**
   - `MEDIA.DATE_EMPRUNT` is set on loan creation and cleared on return
   - A medium with a non-NULL `DATE_EMPRUNT` is unavailable

4. **Admin detection:**
   - Admins have `DATE_INSCRIPTION = NULL` in the database
   - The `is_admin` method checks this column

---

## Development Conventions

### Language

All user-visible strings, comments, variable names (domain objects), and database identifiers are in **French**. Technical identifiers (Python keywords, library names, HTTP verbs) remain in English.

### Code style

- No formatter is configured; match the existing style in each file
- No linter is configured; keep complexity reasonable
- No type annotations beyond what already exists in each file

### Adding a new media type

1. Update `MEDIA.TYPE` accepted values in `database.py`
2. Update loan duration logic in `database.py:create_emprunt()`
3. Update any GUI dropdowns in `app.py` that list media types
4. Update README.md business rules section

### Adding a new API endpoint

1. Define a Pydantic model in `api.py` if new request body fields are needed
2. Add the route function following the existing pattern
3. Call only `DatabaseManager` methods; do not write raw SQL in `api.py`
4. Document the endpoint in README.md

### Modifying database schema

- Add new columns with `ALTER TABLE` statements in `DatabaseManager.create_tables()` using `IF NOT EXISTS` guards or try/except so existing databases migrate cleanly
- Never modify the `init_admin()` method's admin credentials without updating `super_admin.yml` and the README

---

## Testing

There is **no automated test suite**. The `database.py` `__main__` block serves as an integration smoke test:

```bash
python database.py
```

This creates `mediatheque.db`, creates tables, seeds an admin, and adds sample media.

For manual end-to-end testing:
1. Start `python api.py`
2. Open `http://127.0.0.1:8000/docs` and exercise endpoints via Swagger UI
3. Start `python app.py` and test the GUI flows

---

## Git Workflow

- Main history is on the `master` branch
- AI-assisted work is done on `claude/…` feature branches and pushed back to origin
- The database file (`mediatheque.db`) is gitignored; never commit it
- `__pycache__/`, `venv/`, `*.log`, and IDE directories are also gitignored

---

## Common Pitfalls

- **Port conflict:** If `api.py` fails to start, another process may be using port 8000. Kill it or change the port in `api.py` (last line: `uvicorn.run(..., port=8000)`).
- **GUI without API:** `app.py` will fail immediately if the API is not running. Always start `api.py` first.
- **Database not found:** `mediatheque.db` is created on first run of `api.py`. If you delete it, all data is lost and a fresh admin is initialised.
- **Import order:** `database.py` must not import from `api.py` or `app.py`; the dependency graph is one-way: `app.py` → `api.py` → `database.py`.
