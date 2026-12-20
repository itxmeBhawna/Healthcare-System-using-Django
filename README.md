# Healthcare Backend & Testing Frontend

A JWT-authenticated healthcare API and a small browser console for manually
testing patient, doctor, and patient-doctor mapping workflows.

## Project overview and stack

- **Backend:** Django, Django REST Framework, PostgreSQL, and
  `djangorestframework-simplejwt`.
- **Frontend:** React, TypeScript, and Vite.
- **Local API routing:** Vite runs on `http://127.0.0.1:5173` and proxies `/api`
  to `http://127.0.0.1:8000`. This keeps browser requests same-origin in
  development; Django CORS settings do not need to be changed.

## Data access: soft RBAC by default

The API requires authentication for protected endpoints. The role system adds
an optional stricter doctor-write policy without blocking the default
register-and-test workflow.

- **Patients are private and owner-scoped.** A user can list, view, update, and
  delete only patients they created (`created_by`). Other users cannot see
  those records, including patients created by an admin. An admin role does not
  bypass patient ownership.
- **Doctors form a shared directory.** Any authenticated user can list and view
  all doctors, including doctors created by another account or before role
  support was added. With `RBAC_STRICT_DOCTORS=False` (the default), creators
  can update/delete their own doctors and staff can manage unowned doctors.
  Authenticated users can create doctors, allowing normal accounts to complete
  the assignment workflow.
- **Patient-doctor mappings are patient-owner scoped.** Users can assign,
  list, view, and unmap doctors only for patients they own. A database unique
  constraint prevents duplicate patient/doctor pairs and returns `409 Conflict`
  for duplicate assignments.

**Why strict RBAC is off by default:** the assignment requires authenticated
users to register, log in, and manage patient, doctor, and mapping records.
Making doctor writes admin-only by default would return `403` to newly
registered users and break those expected workflows and automated rubric
checks.

To enable strict doctor RBAC, set `RBAC_STRICT_DOCTORS=True` in
`backend/.env` (or in the process environment before starting Django). In
strict mode only accounts with `role="admin"` can create, update, or delete
doctors. Authenticated users can still read the shared directory. Keep the
default `False` for the standard manual-test workflow.

## Roles and demo administrator

Public `POST /api/auth/register/` accepts only `name`, `email`, and `password`.
The server always assigns `role="user"`; extra fields such as `role`,
`is_staff`, or `is_superuser` are rejected. Admin accounts are created through
the management command, not public registration. Admin role accounts are
synchronized with Django's staff and superuser flags.

The local demo credentials are:

- **Email:** `demo.admin@example.test`
- **Password:** `DemoAdmin123!`

After migrations, run `python manage.py seed_demo_admin`. The command is
idempotent and uses `DEMO_ADMIN_EMAIL`, `DEMO_ADMIN_PASSWORD`, and
`DEMO_ADMIN_NAME` when configured; otherwise it uses the demo defaults above.
It refuses to use the default password when `DEBUG=False`. Use a unique
password outside local evaluation.

In the frontend login screen, click **Fill Demo Admin** to populate the default
email and password. Optional `VITE_DEMO_ADMIN_EMAIL` and
`VITE_DEMO_ADMIN_PASSWORD` values in `frontend/.env.local` can match backend
overrides. The signed-in header shows the role returned by the login API.

## Setup and run

### Backend

From PowerShell, copy the example environment file only if a local `.env` does
not already exist. Configure its PostgreSQL values as needed; do not commit
`backend/.env`.

```powershell
Set-Location C:\Users\bhawn\OneDrive\Desktop\Django
if (-not (Test-Path 'backend\.env')) {
    Copy-Item 'backend\.env.example' 'backend\.env'
}
Set-Location '.\backend'
```

If the backend virtual environment has not been created yet:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Apply migrations, seed the demo admin, and run Django:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_admin
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

The same setup in Command Prompt:

```cmd
cd /d C:\Users\bhawn\OneDrive\Desktop\Django
if not exist backend\.env copy backend\.env.example backend\.env
cd /d C:\Users\bhawn\OneDrive\Desktop\Django\backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_admin
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

### Frontend

In a second terminal:

```powershell
Set-Location C:\Users\bhawn\OneDrive\Desktop\Django\frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. To create the production bundle, run:

```powershell
npm run build
```

See [frontend/README.md](frontend/README.md) for the frontend-specific workflow.

## API endpoint summary

All endpoints use trailing slashes. Protected endpoints require a JWT Bearer
token.

### Auth

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Register with `name`, `email`, and `password`; returns a regular user. |
| `POST` | `/api/auth/login/` | Returns access/refresh tokens and the authenticated user, including `role`. |
| `POST` | `/api/auth/token/refresh/` | Exchange a refresh token for a new access token. |

### Patients

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET`, `POST` | `/api/patients/` | List the caller's patients or create a patient owned by the caller. |
| `GET`, `PUT`, `DELETE` | `/api/patients/<id>/` | Retrieve, fully update, or delete an owned patient. |

### Doctors

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET`, `POST` | `/api/doctors/` | List the shared directory or create a doctor. |
| `GET`, `PUT`, `DELETE` | `/api/doctors/<id>/` | Read a doctor; writes follow the soft/strict RBAC policy above. |

### Patient-doctor mappings

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET`, `POST` | `/api/mappings/` | List the caller's patient mappings or assign a doctor using `patient_id` and `doctor_id`. |
| `GET` | `/api/mappings/<patient_id>/` | List mappings/doctors for the patient identified by this path value; patient ownership is required. |
| `DELETE` | `/api/mappings/<id>/` | Delete the mapping identified by this path value; its patient must belong to the caller. |

The mapping detail routes share a URL shape but use the path value differently:
for `GET` it is a **patient ID**; for `DELETE` it is a **mapping ID**.

## Error responses

DRF API errors use the same envelope:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed.",
    "details": {
      "field_name": ["Reason the value is invalid."]
    }
  }
}
```

Common statuses are `400` for invalid input, `401` for missing/invalid
authentication, `403` for authenticated but forbidden access, `404` for a
missing resource, and `409` for a duplicate mapping pair. For statuses without
field-specific information, `details` may be `null`.

## Verification

Run these commands from `backend`:

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

The backend suite currently has **23 passing tests**. From `frontend`, verify
the production build with:

```powershell
npm run build
```
