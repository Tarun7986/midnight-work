# Midnight Work — Backend Foundation (Step 1)

A compact Flask + SQLAlchemy foundation. The public website and private owner-only admin interface will be added in later steps. There are no client accounts.

## Windows PowerShell setup

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python init_db.py
python run.py
```

The first initialization creates `instance/midnight_work.db` (SQLite) and seeds the 10 service categories plus contact/payment settings. The Telegram entry is intentionally disabled until a public Telegram username or working invite link is supplied.

## Database areas

Admin users; service categories and services; portfolio; credentials and skills; inquiries and attachment metadata; private client contact records; cases; projects; payments; expenses; tasks; AI conversations/messages; translations; contact channels; payment methods; activity logs.

## Security notes

- No admin account is created automatically. A secure owner-account setup command will be added before the admin login is exposed.
- Do not commit `.env` or the SQLite database.
- Uploaded files should be stored outside the public web root; only metadata/path is stored in the database.
- Never store card numbers, CVVs, payment passwords, or crypto private keys.
- SQLite is for development. PostgreSQL can be configured later through `DATABASE_URL`.
