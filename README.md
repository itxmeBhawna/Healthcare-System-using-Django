# Healthcare System

A Django REST API and a minimal React console for manually testing patient,
doctor, and patient-doctor mapping workflows.

## Backend setup

The backend uses PostgreSQL. If `backend\.env` does not already exist, copy
`backend\.env.example` to that path and configure the database values. Keep
`backend\.env` local and untracked.

From PowerShell:

```powershell
Set-Location C:\Users\bhawn\OneDrive\Desktop\Django\backend
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations accounts
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_admin
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

The local demo administrator credentials are:

- **Email:** `demo.admin@example.test`
- **Password:** `DemoAdmin123!`

The seed command creates or resets this account using `DEMO_ADMIN_EMAIL`,
`DEMO_ADMIN_PASSWORD`, and `DEMO_ADMIN_NAME` when set; otherwise it uses the
local defaults above. It refuses to use the default password when `DEBUG=False`.
Override the password with a unique value outside local evaluation. The command
is idempotent and sets the account role to `admin`.

The `role` field defaults to `user`; admin role accounts are synchronized with
Django's staff and superuser flags. The accounts migration backfills existing
superusers as admins.

`RBAC_STRICT_DOCTORS` defaults to `False`, preserving the existing doctor
ownership behavior. Set it to `True` to require an admin role for doctor writes.

Run backend verification with:

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

## Frontend setup

In another terminal:

```powershell
Set-Location C:\Users\bhawn\OneDrive\Desktop\Django\frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`, select **Fill Demo Admin**, then sign in with the
credentials above. Vite proxies `/api` requests to `http://127.0.0.1:8000`, so
local development does not require Django CORS changes.

To build the frontend, run `npm run build` from `frontend`.
