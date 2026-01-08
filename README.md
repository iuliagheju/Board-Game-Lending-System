# LudoClub · Board Game Lending System

A Flask + SQLite application for lending board games, coordinating game nights, and collecting member feedback.

## Features

- Member and admin authentication with role-based controls
- Game catalog with availability tracking and keyword search
- Borrow/return workflow for members plus admin loan overrides
- Comment threads limited to members who have actually loaned a title
- Game night planner with calendar-style listing and per-game shortcuts
- Admin panel for managing games, loans, and comment moderation

## Project Structure

```
app/
  __init__.py             # Flask factory + extensions
  models.py               # SQLAlchemy models
  routes.py               # Member-facing routes
  auth.py                 # Authentication blueprint
  admin.py                # Admin-only routes
  cli.py                  # Custom Flask CLI commands
  templates/              # Jinja templates (auth/, admin/, etc.)
  static/css/main.css     # Custom styling
run.py                    # Entry point
requirements.txt          # Python dependencies
```

## Getting Started

1. **Create and activate a virtual environment** (replace `.venv` if you prefer another name):
   ```powershell
   python -m venv .venv; .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Initialize the SQLite database** (creates `instance/boardgames.sqlite`):
   ```powershell
   flask --app run.py init-db
   ```
4. **Seed demo data** (optional but recommended; creates an admin user and sample games):
   ```powershell
   flask --app run.py seed-data
   ```
5. **Run the development server**:
   ```powershell
   flask --app run.py --debug run
   ```
6. Sign in with the seeded admin credentials `admin@ludoclub.local / adminpass` or register a new member from the UI.

## Environment Notes

- Default configuration stores the SQLite DB under the `instance/` folder. Create this folder automatically by running the app once or manually if needed.
- Override the default secret key or database URL by exporting `SECRET_KEY` or `DATABASE_URL` environment variables before starting Flask.

## Tests / Future Enhancements

- Add automated tests around the loan lifecycle and permission gates.
- Extend analytics for game popularity and waitlists.
- Introduce email notifications for overdue loans or upcoming game nights.

Enjoy lending!
